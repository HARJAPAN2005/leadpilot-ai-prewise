import threading
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import Mock
import pytest
import calendar_adapter as ca
import workflow as w
from qualification import Event


@pytest.fixture(autouse=True)
def setup(tmp_path, monkeypatch):
    monkeypatch.setenv("DB", str(tmp_path / "new.db"))
    monkeypatch.setenv("RECOVERY", str(tmp_path / "recovery.db"))
    monkeypatch.setenv("MODEL", "")


def msg(key, text):
    return Event(
        event=key, source="Website", message=text, email="priority@example.test"
    )


def test_interrupt(monkeypatch):
    entered, release = threading.Event(), threading.Event()

    def slow(*args):
        entered.set()
        assert release.wait(8)
        return {"service": "CRM", "budget": "$1000", "timeline": "urgent"}

    monkeypatch.setattr(w, "extract", slow)
    with ThreadPoolExecutor(2) as pool:
        pending = pool.submit(w.process, msg("first", "Need CRM"))
        assert entered.wait(5)
        try:
            stop = pool.submit(w.process, msg("second", "STOP")).result(timeout=4)
            assert stop["status"] == "Opted out"
        finally:
            release.set()
        result = pending.result()
        assert (
            result["id"] == stop["id"]
            and not result["fields"]
            and all(m["direction"] == "in" for m in result["messages"])
        )


def test_missing_contact():
    e = msg("noid", "Founder need CRM $3000 urgent")
    e.email = ""
    assert w.process(e)["status"] == "Human review"


def test_booking_api(monkeypatch):
    monkeypatch.setenv("GOOGLE_CALENDAR_TOKEN", "fixture")
    monkeypatch.setenv("GOOGLE_CALENDAR_ID", "sandbox")
    inserts = []

    def request(method, path, **kw):
        r = Mock(status_code=200)
        r.raise_for_status.return_value = r
        if path == "/freeBusy":
            r.json.return_value = {
                "calendars": {
                    "sandbox": {
                        "busy": [
                            dict(
                                start="2030-02-01T10:15:00Z", end="2030-02-01T11:00:00Z"
                            )
                        ]
                    }
                }
            }
        elif method == "GET":
            if not inserts:
                r.status_code = 404
            else:
                r.json.return_value = inserts[0]
        else:
            assert kw["params"]["sendUpdates"] == "none"
            inserts.append(
                dict(
                    kw["json"],
                    status="confirmed",
                    hangoutLink="https://meet.google.com/test-only",
                )
            )
            r.json.return_value = inserts[0]
        return r

    monkeypatch.setattr(ca, "request", request)
    assert ca.reserve("attempt", "2030-02-01 10:00 UTC") is None
    lead = w.process(msg("a", "Owner need CRM urgent $5000"))
    assert "simulated" not in lead["messages"][-1]["text"]
    booked = w.process(msg("b", "1"))
    assert "meet.google.com" in booked["meeting"]
    assert ca.reserve("Website:b", lead["slots"][0]) in booked["meeting"]
    assert len(inserts) == 1
    inserts[0]["hangoutLink"] = ""
    with pytest.raises(RuntimeError):
        ca.reserve("Website:b", lead["slots"][0])


def test_feedback_snapshot():
    from main import Decision, review, export

    lead = w.process(msg("qual", "Need website"))
    review(
        lead["id"],
        Decision(
            action="Correct",
            label="Hot",
            note="confirmed",
            corrections={"budget": "₹30000"},
        ),
    )
    assert export()[0]["corrections"]["budget"] == "₹30000"
    assert "budget" not in export()[0]["fields"]
