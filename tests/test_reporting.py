from unittest.mock import Mock
import json
import telemetry
from scripts.feedback import compare
from workflow import Event, process


def test_redacted_export(monkeypatch, tmp_path):
    monkeypatch.setenv("DB", str(tmp_path / "db"))
    monkeypatch.setenv("LANGFUSE_BASE_URL", "https://example.test")
    monkeypatch.setenv("LANGFUSE_PUBLIC_KEY", "public")
    monkeypatch.setenv("LANGFUSE_SECRET_KEY", "fixture")
    post = Mock()
    monkeypatch.setattr(telemetry.httpx, "post", post)
    process(
        Event(
            source="Website",
            event="event",
            message="Need CRM for private-shop",
            email="contact@example.test",
        )
    )
    assert telemetry.export() == 1
    payload = json.dumps(post.call_args.kwargs["json"])
    assert (
        "private-shop" not in payload
        and "contact@" not in payload
        and "pilot.score" in payload
    )


def test_threshold_study():
    row = dict(
        id="A",
        at=1,
        total=70,
        original="Warm",
        corrected="Hot",
        corrections={"authority": "Owner"},
    )
    data = compare([row, dict(row, at=0, corrected="Cold")])
    assert (
        data["reviewed"] == 1
        and data["thresholdStudy"][0]["missedHot"] == 1
        and data["thresholdStudy"][1]["missedHot"] == 0
    )
