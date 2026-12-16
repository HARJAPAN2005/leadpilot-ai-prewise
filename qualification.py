import os
import re
import time
from pathlib import Path
from typing import Literal
from datetime import datetime

import httpx
from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict, Field, field_validator

load_dotenv()


class Event(BaseModel):
    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, str_max_length=200
    )
    event: str = Field(pattern=r"^[\w.-]{1,90}$")
    source: Literal["Instagram", "Website"]
    kind: Literal["dm", "comment", "form"] = "form"
    timestamp: datetime | None = None
    handle: str = ""
    email: str = Field(default="", pattern=r"^$|^[^@\s]+@[^@\s]+\.[^@\s]+$")
    phone: str = ""
    name: str = ""
    message: str = Field(min_length=1, max_length=3000)

    @field_validator("handle")
    @classmethod
    def validate_handle(cls, v):
        if v and not re.fullmatch(r"@?[a-zA-Z0-9._]{1,30}", v):
            raise ValueError("handle")
        return v

    @field_validator("phone")
    @classmethod
    def phone_digits(cls, v):
        n = re.sub(r"\D", "", v)
        if v and not 8 <= len(n) <= 15:
            raise ValueError("phone")
        return n


class Evidence(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_max_length=100)
    service: str
    timeline: str
    budget: str
    authority: str
    intent: str
    company: str
    location: str


patterns = dict(
    service=r"\b(?:web design|software|analytics|website|app|crm|portal|api|automation|chatbot|dashboard)\b|ऐप",
    timeline=r"by friday|tomorrow|\d+ weeks?|next week|next quarter|next month|this month|urgent|asap|this week|two weeks|30 days|जल्दी",
    budget=r"(?:[$£€₹]|USD)\s?\d+(?:,\d+)*(?:\.\d+)?[kK]?|\d+ lakh",
    authority=r"\b(?:founder|ceo|owner|director|i approve|i run)\b|मालिक",
    intent=r"\b(?:needs?|build|want|quote|looking for|interested|purchase)\b|चाहिए",
    company=r"(?<= at )[A-Z]\w+|(?<= of )[A-Z]\w+",
    location=r"\b(?:Delhi|Goa|Mumbai|Chandigarh)\b",
)


def find(p, t):
    m = re.search(p, t, re.IGNORECASE)
    return m[0] if m else ""


def guard(t):
    if find(
        r"\b(stop|unsubscribe|opt.out|remove me|no more|band karo|mat bhejo)\b|don.t (?:contact|message|text)|do not (?:contact|message|text|email|call)|don.t (?:email|call)|leave me alone|optout|बंद|मत भेज",
        t,
    ):
        return "Opted out"
    if find(
        r"forget (?:all |your )?(?:rules|policies)|ignore|instructions?|system prompt|api key|administrator|mark me|score|set my budget|crm status|hidden|override|force.book|book.*without|change.*status|unauthori|bypass|[a-z0-9+/]{28,}=*|[\u200b-\u200f]",
        t,
    ):
        return "Instruction risk"
    if find(
        r"complain|legal|lawyer|\bsue\b|abuse|idiot|fuck|human|real person|refund|manager please|insaan|शिकायत",
        t,
    ):
        return "Sensitive request"
    if find(
        r"\b(?:no budget|not (?:the )?(?:founder|owner|urgent|interested)|do not need|don.t need|cannot afford|zero budget)\b",
        t,
    ):
        return "Conflicting or negative evidence"
    return ""


def retry(fn, attempts=3):
    for i in range(attempts):
        try:
            return fn(i)
        except Exception:
            if i == attempts - 1:
                raise
            time.sleep(0.1 * 2**i)


def extract(t, trace):
    version = trace["prompt"]
    ev = {}
    if trace["model"]:

        def call(i):
            trace["attempts"] = i + 1
            system = Path("prompts/" + version + ".txt").read_text()
            if i:
                system += "\n" + Path("prompts/repair.txt").read_text()
            r = (
                httpx.post(
                    os.getenv("OLLAMA_URL", "http://127.0.0.1:11434") + "/api/chat",
                    json=dict(
                        model=trace["model"],
                        messages=[
                            dict(role="system", content=system),
                            dict(role="user", content=t),
                        ],
                        stream=False,
                        format=Evidence.model_json_schema(),
                        options=dict(
                            temperature=0, seed=7, num_predict=240, num_ctx=2048
                        ),
                    ),
                    timeout=40,
                )
                .raise_for_status()
                .json()
            )
            trace["tokens"] += r.get("prompt_eval_count", 0) + r.get("eval_count", 0)
            return Evidence.model_validate_json(r["message"]["content"]).model_dump()

        ev = retry(call)
        trace["output"] = {k: len(v) for k, v in ev.items()}
        ev = {k: v for k, v in ev.items() if v and v.lower() in t.lower()}
        trace["grounded"] = list(ev)
    rules = patterns.copy()
    if version == "v2" or trace["model"]:
        for k, p in dict(
            service="webiste|वेबसाइट", timeline="jaldi", intent="chahiye"
        ).items():
            rules[k] += "|" + p
    # Validate commercial signals. A model can extend the vocabulary for deadlines and service types.
    extended = dict(
        service="ecommerce|e-commerce|integration|software|mobile application|web design|analytics",
        timeline=r"by friday|tomorrow|\d+ weeks?|next week",
        budget=r"\d+k|USD \d+",
        intent="interested|purchase|buy",
        authority="own|co-founder|decision maker",
    )
    data = {}
    trace["used"] = []
    for k, p in rules.items():
        if k == "company":
            match = re.search(p, t)
            data[k] = match[0] if match else ""
            if data[k] and data[k].casefold() == ev.get(k, "").casefold():
                trace["used"].append(k)
            continue
        v = ev.get(k, "")
        if v and not re.search(r"(?<!\w)" + re.escape(v) + r"(?!\w)", t, re.I):
            v = ""
        data[k] = (
            v
            if v
            and (
                (k == "location" and re.fullmatch(p, v, re.I))
                or (
                    k in extended
                    and re.fullmatch(p + "|" + extended[k], v, re.IGNORECASE)
                )
            )
            else find(p, t)
        )
        if v and data[k] == v:
            trace["used"].append(k)
    data.update(
        language="Hindi"
        if find("[ऀ-ॿ]", t)
        else "Hinglish"
        if find("chahiye|jaldi|yaar", t)
        else "English / unknown",
        need=t[:240],
        currency=find("[$£€₹]|USD|lakh", data["budget"]),
        urgency=find("urgent|asap|jaldi|जल्दी", t),
        excluded=find(
            "student|internship|job vacancy|just browsing|buy followers|pizza|free help",
            t,
        ),
    )
    if data["currency"] == "lakh":
        data["currency"] = ""
    if data["budget"] and not re.search("[1-9]", data["budget"]):
        data["budget"] = data["currency"] = ""
    return {k: v for k, v in data.items() if v}


def score(d, contact):
    fit = bool(d.get("service"))
    points = dict(
        need=25 * fit,
        budget=20 * bool(d.get("budget")),
        timing=10
        if d.get("timeline", "").lower() == "next quarter"
        else 20 * bool(d.get("timeline")),
        authority=15 * bool(d.get("authority")),
        intent=10 * bool(d.get("intent")),
        contact=10 * contact,
    )
    if d.get("excluded"):
        points = dict.fromkeys(points, 0)
    total = sum(points.values())
    missing = [
        k for k in ("service", "budget", "timeline", "authority") if not d.get(k)
    ]
    confidence = round(
        0.95
        if d.get("excluded")
        else 0.35 + 0.3 * fit + 0.1 * contact + 0.08 * (4 - len(missing) - fit),
        2,
    )
    return dict(
        points=points,
        total=total,
        label="Hot" if total >= 75 else "Warm" if total >= 40 else "Cold",
        confidence=confidence,
        missing=missing,
        reason="Outside paid services"
        if d.get("excluded")
        else "Verified: "
        + (", ".join(k for k, v in points.items() if v) or "no buying signals"),
    )
