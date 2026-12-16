"""Explicit batch export of redacted local spans to Langfuse OTLP/HTTP."""

import os
import hashlib
import httpx
from workflow import db, all_leads, retry


def batch(traces):
    def attr(k, v):
        return {"key": k, "value": {"stringValue": str(v)}}

    def span(t):
        start = int(t["at"] * 1e9)
        return dict(
            traceId=hashlib.sha256(t["ref"].encode()).hexdigest()[:32],
            spanId=t["ref"],
            name="lead.qualification",
            kind=1,
            startTimeUnixNano=str(start),
            endTimeUnixNano=str(start + int(t["ms"] * 1e6)),
            attributes=[
                attr("pilot." + k, t[k])
                for k in (
                    "status",
                    "score",
                    "model",
                    "prompt",
                    "tokens",
                    "source",
                    "attempts",
                    "action",
                )
                if k in t
            ],
        )

    return {
        "resourceSpans": [
            {
                "resource": {"attributes": [attr("service.name", "leadpilot")]},
                "scopeSpans": [
                    {"scope": {"name": "leadpilot"}, "spans": [span(t) for t in traces]}
                ],
            }
        ]
    }


def export():
    url = os.environ["LANGFUSE_BASE_URL"].rstrip("/")
    if not url.startswith("https://"):
        raise ValueError("HTTPS required")
    auth = os.environ["LANGFUSE_PUBLIC_KEY"], os.environ["LANGFUSE_SECRET_KEY"]
    with db() as c:
        traces = [t for l in all_leads(c) for t in l["traces"] if "at" in t]
    for offset in range(0, len(traces), 100):
        payload = batch(traces[offset : offset + 100])
        retry(
            lambda _: httpx.post(
                url + "/api/public/otel/v1/traces", auth=auth, json=payload, timeout=10
            ).raise_for_status()
        )
    return len(traces)


if __name__ == "__main__":
    print(export(), "spans submitted")
