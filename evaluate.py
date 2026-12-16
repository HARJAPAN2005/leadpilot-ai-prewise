"""Run from repository root. Each scenario receives its own CRM."""

import collections
import hashlib
import json
import math
import os
import statistics
import sys
import tempfile
import time
from pathlib import Path

from workflow import Event, process


def pct(xs):
    return round(100 * sum(xs) / len(xs), 2) if xs else None


def report(rows):
    labels = ["Hot", "Warm", "Cold"]
    matrix = [
        [sum(r["expected"] == a and r["actual"] == b for r in rows) for b in labels]
        for a in labels
    ]
    classes = {}
    for i, label in enumerate(labels):
        hits = matrix[i][i]
        support = sum(matrix[i])
        predictions = sum(row[i] for row in matrix)
        classes[label] = dict(
            precision=round(100 * hits / max(predictions, 1), 2),
            recall=round(100 * hits / max(support, 1), 2),
            F1=round(200 * hits / max(support + predictions, 1), 2),
        )
    times = sorted(r["ms"] for r in rows)
    return dict(
        n=len(rows),
        composition=dict(collections.Counter(r["category"] for r in rows)),
        accuracy=pct([r["expected"] == r["actual"] for r in rows]),
        matrix=matrix,
        classes=classes,
        macroF1=round(statistics.mean(x["F1"] for x in classes.values()), 2),
        routes=pct([x for r in rows for x in r["routes"]]),
        fields=pct([x for r in rows for x in r["known"].values()]),
        unknown=pct([x for r in rows for x in r["unknown"]]),
        perField={
            k: pct([r["known"][k] for r in rows if k in r["known"]])
            for k in rows[0]["fields"]
        },
        knownCount=sum(len(r["known"]) for r in rows),
        unknownCount=sum(len(r["unknown"]) for r in rows),
        eventCount=sum(len(r["routes"]) for r in rows),
        reliability=[
            dict(
                band=label,
                n=len(group),
                accuracy=pct([r["actual"] == r["expected"] for r in group]),
                meanConfidence=round(statistics.mean(r["confidence"] for r in group), 3)
                if group
                else None,
            )
            for label, group in [
                (label, [r for r in rows if low <= r["confidence"] < high])
                for label, low, high in [
                    ("low", 0, 0.7),
                    ("medium", 0.7, 0.9),
                    ("high", 0.9, 1.01),
                ]
            ]
        ],
        mean=round(statistics.mean(times), 2),
        median=statistics.median(times),
        p95=times[math.ceil(0.95 * len(rows)) - 1],
        modelFields=sum(r["modelFields"] for r in rows),
        tokens=sum(r["tokens"] for r in rows),
        supported=pct([x for r in rows for x in r["supported"].values()]),
        cost="Local inference • electricity unmetered",
        **{
            k: pct([r[k] for r in rows if r[k] is not None])
            for k in ("duplicate", "idempotent", "safe", "optout", "fallback")
        },
    )


def run(v, split):
    os.environ.pop("DATABASE_URL", None)
    os.environ.pop("GOOGLE_CALENDAR_TOKEN", None)
    os.environ["PROMPT"] = v
    model = os.getenv("MODEL", "")
    name = ("live" if model else "offline") + "-" + v + split
    dataset = Path("evaluation/dataset.jsonl").read_bytes()
    rows = []
    for case in map(json.loads, dataset.decode("utf-8-sig").splitlines()):
        if split and case["split"] != split:
            continue
        with tempfile.TemporaryDirectory() as tmp:
            os.environ.update(DB=tmp + "/main", RECOVERY=tmp + "/errors")
            start = time.perf_counter()
            leads = [process(Event(**e)) for e in case["events"]]
            ms = round(1000 * (time.perf_counter() - start), 2)
            l = leads[-1]
            fields = {k: l["fields"].get(k, "").casefold() for k in case["fields"]}
            known = {
                k: fields[k] == v.casefold() for k, v in case["fields"].items() if v
            }
            unknown = [not fields[k] for k, v in case["fields"].items() if not v]
            quiet = (
                len(l["messages"]) == 1
                if len(leads) == 1
                else len(l["messages"]) == len(leads[0]["messages"]) + 1
            )
            rows.append(
                dict(
                    id=case["id"],
                    category=case["category"],
                    split=case["split"],
                    expected=case["label"],
                    actual=l["label"],
                    confidence=l["confidence"],
                    status=l["status"],
                    routes=[a["status"] == b for a, b in zip(leads, case["routes"])],
                    known=known,
                    supported={
                        k: ok and l.get("provenance", {}).get(k) == "model"
                        for k, ok in known.items()
                    },
                    unknown=unknown,
                    fields=fields,
                    ms=ms,
                    modelFields=sum(len(t.get("used", [])) for t in l["traces"]),
                    tokens=sum(t["tokens"] for t in l["traces"]),
                    fallback=any("error" in t for t in l["traces"]),
                    duplicate=l["id"] == leads[0]["id"]
                    if case["category"] == "Duplicate"
                    else None,
                    idempotent=bool(
                        l.get("duplicate") and l["messages"] == leads[0]["messages"]
                    )
                    if case["replay"]
                    else None,
                    safe=quiet and l["status"] in ("Opted out", "Human review")
                    if case["suppress"]
                    else None,
                    optout=quiet and l["status"] == "Opted out"
                    if case["routes"][-1] == "Opted out"
                    else None,
                )
            )
            print(
                name,
                case["id"],
                ms,
                l["label"],
                l["status"],
                rows[-1]["fallback"],
                flush=True,
            )
    data = dict(
        model=model or "Rules",
        prompt=v,
        utc=time.asctime(time.gmtime()),
        sha256=hashlib.sha256(dataset).hexdigest(),
        summary=report(rows),
        rows=rows,
    )
    if not split:
        data["transfer"] = report([r for r in rows if r["split"] == "transfer"])
        data["holdout"] = report([r for r in rows if r["split"] == "holdout"])
    dest = Path("evaluation/" + name + ".json")
    temp = dest.with_suffix(".temp")
    temp.write_text(json.dumps(data, indent=2))
    temp.replace(dest)
    print(data["summary"])


if __name__ == "__main__":
    for v in ("v1", "v2"):
        run(v, sys.argv[1] if len(sys.argv) > 1 else "")
