import calendar_adapter as calendar
import hashlib
import json
import os
import sqlite3
import time
import uuid
from contextlib import contextmanager
from pathlib import Path

from qualification import Event, extract, guard, retry, score

DAY = 86400
FLOW = {
    "New": ["Qualifying"],
    "Qualifying": ["Scored"],
    "Scored": [
        "Booking pending",
        "Follow-up sent",
        "Parked",
        "Human review",
        "Opted out",
    ],
    "Booking pending": ["Booked"],
    "Human review": ["Accepted"],
    "Accepted": ["Closed"],
    "Closed": ["New"],
    "Parked": ["New"],
    "Booked": [],
    "Opted out": [],
    "Follow-up sent": [],
}
for s in (
    "Booking pending",
    "Follow-up sent",
    "Parked",
    "Booked",
    "Accepted",
    "Human review",
    "Closed",
):
    FLOW[s].append("Qualifying")


def move(l, s):
    if s not in FLOW[l["status"]]:
        raise ValueError("Invalid transition")
    l["status"] = s
    l["history"].append([l["updated"], s])


@contextmanager
def db(queue=False):
    dsn = os.getenv("DATABASE_URL")
    if dsn and not queue:
        from storage import postgres

        with postgres(dsn) as conn:
            yield conn
        return
    c = sqlite3.connect(
        os.getenv("RECOVERY", "recovery.db") if queue else os.getenv("DB", "pilot.db"),
        timeout=120,
    )
    try:
        if queue:
            c.execute(
                "CREATE TABLE IF NOT EXISTS errors(id TEXT PRIMARY KEY, payload TEXT, info TEXT)"
            )
        else:
            c.execute("PRAGMA foreign_keys=ON")
            c.executescript(Path("schema.sql").read_text())
        c.execute("BEGIN IMMEDIATE")
        yield c
        c.commit()
    finally:
        c.close()


def all_leads(c):
    return [json.loads(row[0]) for row in c.execute("select body from leads")]


def get(c, id):
    row = c.execute("select body from leads where id=?", (id,)).fetchone()
    if not row:
        raise ValueError("Unknown lead")
    return json.loads(row[0])


def save(c, l):
    c.execute(
        "insert into leads values(?,?) on conflict(id) do update set body=excluded.body",
        (l["id"], json.dumps(l)),
    )


def slots(c, now):
    used = {r[0] for r in c.execute("select slot from meetings")}
    candidates = [
        s
        for i in range(1, len(used) + 32)
        for s in [time.strftime("%Y-%m-%d 10:00 UTC", time.gmtime(now + i * DAY))]
        if s not in used
    ]
    if calendar.enabled():
        free = calendar.available(candidates)
        if len(free) < 2:
            raise RuntimeError("Insufficient slots")
        return free
    return candidates[:2]


def book(c, l, slot):
    c.execute("insert into meetings values(?,?)", (slot, l["id"]))
    l["meeting"] = "Simulated Google Meet • " + slot
    move(l, "Booked")


def deliver(l, text):
    l["messages"].append(dict(at=l["updated"], direction="out", text=text))


def allowed(l):
    times = [m["at"] for m in l["messages"] if m["direction"] == "out"]
    return (
        l["status"] in ("Booking pending", "Booked", "Follow-up sent")
        and len(times) < 5
        and sum(t > l["updated"] - 7 * DAY for t in times) < 3
    )


def send(l, text):
    if allowed(l):
        retry(lambda _: deliver(l, text))
        return "Logged"
    return "Suppressed"


def route(c, l, e, block, previous):
    d = l["fields"]
    l["due"] = None
    l["review"] = block
    if not block and l["label"] != "Cold":
        times = [m["at"] for m in l["messages"] if m["direction"] == "out"]
        if len(times) >= 5 or sum(t > l["updated"] - 7 * DAY for t in times) >= 3:
            trace_note = "Message limit reached"
            l["history"].append([l["updated"], trace_note])
            l["limited"] = True
        else:
            l["limited"] = False
    if block == "Opted out":
        move(l, block)
    elif (
        block or l["confidence"] < 0.7 or (l["label"] == "Hot" and not d.get("service"))
    ):
        l["review"] = block or "Low evidence • verify need and contact"
        l["owner"] = "Sales desk"
        move(l, "Human review")
    elif l["label"] == "Hot":
        move(l, "Booking pending")
        if l.get("meeting"):
            move(l, "Booked")
        elif (
            previous == "Booking pending" and e.message in ("1", "2") and l.get("slots")
        ):
            slot = l["slots"][int(e.message) - 1]
            if not allowed(l):
                return "Suppressed"
            provider = calendar.enabled()
            if provider != l.get("live_offer", False):
                raise RuntimeError("Calendar configuration changed")
            link = None
            if (
                provider
                and calendar.instant(slot).timestamp() > l["updated"]
                and not c.execute(
                    "select lead from meetings where slot=?", (slot,)
                ).fetchone()
            ):
                link = calendar.reserve(e.source + ":" + e.event, slot)
            if link or (not provider and slot in slots(c, l["updated"])):
                retry(lambda _: book(c, l, slot))
                if link:
                    l["meeting"] = slot + " • " + link
                return send(l, "Confirmed • " + l["meeting"])
            l["slots"] = []
        if l["status"] != "Booked":
            if not allowed(l):
                return "Suppressed"
            l["live_offer"] = calendar.enabled()
            kind = "Google" if calendar.enabled() else "simulated"
            l["slots"] = slots(c, l["updated"])
            return send(
                l,
                f"Discuss your {d['service']} project? Reply 1 or 2 for a {kind} Meet consultation. 1 • {l['slots'][0]}   2 • {l['slots'][1]}",
            )
    elif l["label"] == "Warm":
        move(l, "Follow-up sent")
        asks = {
            "budget": "What budget range works?",
            "timeline": "When would you like to start?",
            "authority": "Who approves the project?",
        }
        result = send(
            l,
            f"Thanks for asking about {d['service']}. "
            + " ".join(asks[k] for k in l["missing"][:2]),
        )
        if result == "Logged":
            l["due"] = l["updated"] + DAY
        return result
    else:
        move(l, "Parked")
    return "No outreach"


class InferenceRequired(Exception):
    """Release the write lock before inference. Recheck all policy on re-entry."""


def transaction(e, now, target, trace, evidence=None):
    with db() as c:
        key = e.source + ":" + e.event
        row = c.execute("select lead from events where event=?", (key,)).fetchone()
        if row:
            if target and target != row[0]:
                raise ValueError("Unrelated event")
            return dict(get(c, row[0]), duplicate=True)
        ids = [
            k + ":" + v.lower().strip("@")
            for k, v in [
                ("email", e.email),
                ("phone", e.phone),
                ("ig", e.handle if e.source == "Instagram" else ""),
            ]
            if v
        ]
        matches = {
            r[0]
            for i in ids
            for r in c.execute("select lead from identities where identity=?", (i,))
        }
        if target:
            matches.add(target)
        if not matches and e.name:
            similar = any(
                a["contact"].get("name", "").casefold() == e.name.casefold()
                for a in all_leads(c)
            )
        else:
            similar = False
        conflict = len(matches) > 1
        l = (
            get(c, sorted(matches)[0])
            if matches
            else dict(
                id=uuid.uuid4().hex,
                status="New",
                created=now,
                owner="Pilot",
                sources=[],
                fields={},
                messages=[],
                history=[],
                traces=[],
                feedback=[],
                contact={},
            )
        )
        old = l["status"]
        l["updated"] = now
        if e.source not in l["sources"]:
            l["sources"].append(e.source)
        l["messages"].append(
            dict(
                at=now,
                direction="in",
                text=e.message,
                source=e.source,
                kind=e.kind,
                sent=e.timestamp.isoformat() if e.timestamp else None,
            )
        )
        if not conflict:
            l["contact"].update(
                {
                    k: v
                    for k, v in e.model_dump(
                        include={"email", "phone", "name", "handle"}
                    ).items()
                    if v
                }
            )
        block = guard(e.message)
        if block != "Opted out":
            if conflict:
                block = "Identity conflict"
            elif similar:
                block = "Possible duplicate name"
            elif old in ("Human review", "Accepted", "Closed"):
                block = l.get("review") or "Owner review"
        if old != "Opted out":
            move(l, "Qualifying")
            if not block and not (old == "Booking pending" and e.message in ("1", "2")):
                if evidence is None:
                    raise InferenceRequired
                if trace.get("error"):
                    block = "Extraction failure"
                else:
                    l["fields"].update(evidence)
                    for field in evidence:
                        l.setdefault("provenance", {})[field] = (
                            "model" if field in trace.get("used", []) else "rule"
                        )
                    if "budget" in evidence and "currency" not in evidence:
                        l["fields"].pop("currency", None)
            if (
                not block
                and not (ids or set(l["contact"]) - {"name"})
                and not l["fields"].get("excluded")
            ):
                block = "No verified contact"
            l.update(score(l["fields"], bool(ids or set(l["contact"]) - {"name"})))
            move(l, "Scored")
            trace["action"] = route(c, l, e, block, old)
        else:
            trace["action"] = "Suppressed"
        if trace["action"] == "Logged":
            l["messages"][-1]["latency"] = round(
                time.perf_counter() - trace["start"], 3
            )
        trace.update(
            signals=l["points"],
            confidence=l["confidence"],
            source=e.source,
            at=now,
            status=l["status"],
            score=l["total"],
            policy=l["review"] or "Cap check / routing",
            ms=round((time.perf_counter() - trace.pop("start")) * 1000, 2),
        )
        l["traces"].append(trace.copy())
        if l["status"] == "Human review":
            l["handover"] = dict(
                at=now,
                reason=l["review"],
                next="Verify identity and evidence before responding",
                owner=l["owner"],
            )
        save(c, l)
        if not conflict:
            for i in ids:
                c.execute(
                    "insert into identities values(?,?) on conflict(identity) do nothing",
                    (i, l["id"]),
                )
        else:
            for other in matches - {l["id"]}:
                a = get(c, other)
                if a["status"] != "Opted out":
                    a.update(
                        updated=now,
                        due=None,
                        review="Identity conflict",
                        owner="Sales desk",
                    )
                    for s in [
                        "Qualifying",
                        "Scored",
                        "Opted out" if block == "Opted out" else "Human review",
                    ]:
                        move(a, s)
                    save(c, a)
        c.execute("insert into events values(?,?)", (key, l["id"]))
        return l


def enqueue(e, target, tr, err, stage):
    info = dict(
        id=tr["ref"],
        stage=stage,
        error=err,
        attempts=tr["attempts"],
        at=time.time(),
        resolved=False,
        target=target,
    )
    with db(True) as c:
        c.execute(
            "insert or replace into errors values(?,?,?)",
            (info["id"], e.model_dump_json(), json.dumps(info)),
        )


def process(e, target=None, now=None):
    tr = dict(
        ref=hashlib.sha256((e.source + e.event).encode()).hexdigest()[:16],
        model=os.getenv("MODEL", ""),
        prompt=os.getenv("PROMPT", "v2"),
        tokens=0,
        attempts=0,
        chars=len(e.message),
    )

    evidence = None
    started = time.perf_counter()

    def run(i):
        nonlocal evidence
        tr.update(start=started, attempts=i + 1)
        try:
            return transaction(
                e, now if now is not None else time.time(), target, tr, evidence
            )
        except InferenceRequired:
            try:
                evidence = extract(e.message, tr)
            except Exception as ex:
                evidence = {}
                tr["error"] = type(ex).__name__
            return transaction(
                e, now if now is not None else time.time(), target, tr, evidence
            )

    try:
        l = retry(run)
    except ValueError:
        raise
    except Exception as ex:
        enqueue(e, target, tr, type(ex).__name__, "CRM or adapter")
        raise RuntimeError("Queued for recovery") from None
    if tr.get("error") and l.get("review") == "Extraction failure":
        enqueue(e, l["id"], tr, tr["error"], "Extraction")
    return l


def replay(ref):
    with db(True) as c:
        row = c.execute("select payload,info from errors where id=?", (ref,)).fetchone()
        if not row:
            raise ValueError("Unknown error")
        raw, info = row[0], json.loads(row[1])
    if info["resolved"]:
        raise ValueError("Already resolved")
    e = Event.model_validate_json(raw)
    if info["stage"] == "Extraction":
        # A reviewer must inspect recovered evidence before releasing outreach.
        tr = dict(
            model=os.getenv("MODEL", ""), prompt=os.getenv("PROMPT", "v2"), tokens=0
        )
        data = extract(e.message, tr)
        with db() as c:
            l = get(c, info["target"])
            if l["status"] != "Human review":
                raise ValueError("Review closed")
            l["recovered"] = data
            save(c, l)
    else:
        process(e, info["target"])
    info.update(resolved=True, resolved_at=time.time())
    with db(True) as c:
        c.execute("update errors set info=? where id=?", (json.dumps(info), ref))
    return info


def tick(now):
    with db() as c:
        for l in all_leads(c):
            if l.get("due") and l["due"] <= now and l["status"] == "Follow-up sent":
                l.update(updated=now, due=None)
                result = send(
                    l,
                    "Still interested in "
                    + l["fields"]["service"]
                    + "? Reply with any project updates.",
                )
                l["history"].append([now, "24h reminder • " + result])
                save(c, l)
