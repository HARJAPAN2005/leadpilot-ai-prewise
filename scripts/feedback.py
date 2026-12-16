"""Score reviewed outcomes offline. No changes to production or contact data."""

import collections
import json
import sys
from pathlib import Path


def compare(feedback):
    latest = {row["id"]: row for row in sorted(feedback, key=lambda x: x["at"])}
    labels = ["Hot", "Warm", "Cold"]

    def metrics(hot, warm):
        rows = [r for r in latest.values() if "total" in r and not r.get("excluded")]

        def predict(r):
            return (
                "Hot" if r["total"] >= hot else "Warm" if r["total"] >= warm else "Cold"
            )

        return dict(
            hot=hot,
            warm=warm,
            eligible=len(rows),
            correct=sum(predict(r) == r["corrected"] for r in rows),
            missedHot=sum(
                r["corrected"] == "Hot" and predict(r) != "Hot" for r in rows
            ),
        )

    return dict(
        reviewed=len(latest),
        labels=labels,
        matrix=[
            [
                sum(r["original"] == a and r["corrected"] == b for r in latest.values())
                for b in labels
            ]
            for a in labels
        ],
        correctionFrequency=dict(
            collections.Counter(
                k for r in latest.values() for k in r.get("corrections", {})
            )
        ),
        thresholdStudy=[metrics(h, w) for h, w in [(75, 40), (70, 40), (80, 45)]],
        note="Selected reviews are biased. Confirm on independent labels before any change.",
    )


if __name__ == "__main__":
    print(
        json.dumps(
            compare(json.loads(Path(sys.argv[1]).read_text(encoding="utf8"))), indent=2
        )
    )
