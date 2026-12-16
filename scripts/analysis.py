"""Derive tables, confidence diagnostics and executable acceptance checks from saved runs."""

from pathlib import Path
from statistics import mean
from math import sqrt
import json
import hashlib


def interval(k, n):
    z = 1.96
    center = (k + z * z / 2) / (n + z * z)
    half = z * sqrt(k * (n - k) / n + z * z / 4) / (n + z * z)
    return [round(100 * x, 2) for x in (center - half, center + half)]


raw = Path("evaluation/dataset.jsonl").read_bytes()
cases = list(map(json.loads, raw.splitlines()))
runs = {}
for name in ["offline-v1", "offline-v2", "live-v1", "live-v2"]:
    run = json.loads(Path("evaluation/" + name + ".json").read_text())
    assert run["sha256"] == hashlib.sha256(raw).hexdigest(), (
        name + " needs a fresh evaluation"
    )
    rows = run["rows"]
    assert len(cases) == len(rows)
    for case, r in zip(cases, rows):
        assert case["id"] == r["id"] and len(case["events"]) == len(r["routes"])
        assert len(r["known"]) + len(r["unknown"]) == 7
    if name.startswith("live"):
        assert run["summary"]["tokens"] > 0 and run["summary"]["fallback"] == 0
    assert (
        run["summary"]["optout"]
        == run["summary"]["safe"]
        == run["summary"]["idempotent"]
        == run["summary"]["duplicate"]
        == 100
    )
    hot = [r for r in rows if r["expected"] == "Hot"]
    known = {k: [r for r in rows if k in r["known"]] for k in cases[0]["fields"]}
    metrics = {
        k: dict(
            n=len(rs),
            correct=sum(r["known"][k] for r in rs),
            supported=sum(r["supported"][k] for r in rs),
        )
        for k, rs in known.items()
    }
    study = []
    for cut in [0.60, 0.70, 0.80, 0.90]:
        # Estimate additional review burden if the current cutoff were tightened.
        routed = [
            r
            for r in rows
            if r["status"] in ("Booking pending", "Follow-up sent", "Booked")
        ]
        study.append(
            dict(
                cut=cut,
                newHolds=sum(r["confidence"] < cut for r in routed),
                newHotHolds=sum(
                    r["confidence"] < cut and r["expected"] == "Hot" for r in routed
                ),
            )
        )
    runs[name] = dict(
        facts=metrics,
        reviewSensitivity=study,
        hotRecallWilson95=interval(sum(r["actual"] == "Hot" for r in hot), len(hot)),
        accuracyWilson95=interval(
            sum(r["expected"] == r["actual"] for r in rows), len(rows)
        ),
        supportCount=sum(x["supported"] for x in metrics.values()),
        costINR=round(run["summary"]["mean"] / 1000 * 0.06 * 8 / 3600, 6),
        missedLabels=[r["id"] for r in rows if r["actual"] != r["expected"]],
        missedRoutes=[r["id"] for r in rows if not all(r["routes"])],
        unsupported=[r["id"] for r in rows if not all(r["supported"].values())],
        slices={
            split: dict(
                n=len(rs),
                accuracy=round(mean(r["actual"] == r["expected"] for r in rs) * 100, 2),
                support=round(
                    mean(v for r in rs for v in r["supported"].values()) * 100, 2
                ),
            )
            for split, rs in [
                (s, [r for r in rows if r["split"] == s])
                for s in ("dev", "holdout", "transfer")
            ]
        },
    )
Path("evaluation/diagnostics.txt").write_text(json.dumps(runs, indent=2))
print(
    "Matched",
    len(cases),
    "scenarios across four runs. All safety, replay and model invocation checks passed.",
)
