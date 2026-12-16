"""Opt-in Google Calendar adapter for a dedicated synthetic sandbox calendar."""

import hashlib
import os
from datetime import datetime, timedelta, timezone
from urllib.parse import quote, urlparse
import httpx

API = "https://www.googleapis.com/calendar/v3"
FORMAT = "%Y-%m-%d %H:%M UTC"


def enabled():
    return bool(os.getenv("GOOGLE_CALENDAR_TOKEN") and os.getenv("GOOGLE_CALENDAR_ID"))


def request(method, path, **kwargs):
    return httpx.request(
        method,
        API + path,
        timeout=8,
        headers={"Authorization": "Bearer " + os.environ["GOOGLE_CALENDAR_TOKEN"]},
        **kwargs,
    )


def instant(slot):
    return datetime.strptime(slot, FORMAT).replace(tzinfo=timezone.utc)


def iso(dt):
    return dt.isoformat().replace("+00:00", "Z")


def parse(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def available(options):
    cal = os.environ["GOOGLE_CALENDAR_ID"]
    body = dict(
        timeMin=iso(instant(options[0])),
        timeMax=iso(instant(options[-1]) + timedelta(minutes=30)),
        items=[dict(id=cal)],
    )
    data = (
        request("POST", "/freeBusy", json=body)
        .raise_for_status()
        .json()["calendars"][cal]
    )
    if data.get("errors"):
        raise RuntimeError("Calendar access failed")

    def free(slot):
        start = instant(slot)
        return all(
            parse(b["start"]) >= start + timedelta(minutes=30)
            or parse(b["end"]) <= start
            for b in data["busy"]
        )

    return [slot for slot in options if free(slot)][:2]


def reserve(ref, slot):
    """Reconcile a previous insert before attempting another external action."""
    key = hashlib.sha256(("pilot:" + ref).encode()).hexdigest()
    path = "/calendars/" + quote(os.environ["GOOGLE_CALENDAR_ID"], safe="") + "/events"
    response = request("GET", path + "/" + key)
    start = instant(slot)
    if response.status_code == 404:
        if not available([slot]):
            return None
        payload = {
            "id": key,
            "summary": "LeadPilot consultation",
            "start": {"dateTime": iso(start)},
            "end": {"dateTime": iso(start + timedelta(minutes=30))},
            "conferenceData": {
                "createRequest": {
                    "requestId": key,
                    "conferenceSolutionKey": {"type": "hangoutsMeet"},
                }
            },
        }
        response = request(
            "POST",
            path,
            params={"conferenceDataVersion": 1, "sendUpdates": "none"},
            json=payload,
        )
        if response.status_code == 409:
            response = request("GET", path + "/" + key)
    event = response.raise_for_status().json()
    url = event.get("hangoutLink", "")
    if (
        event.get("status") != "confirmed"
        or event["id"] != key
        or parse(event["start"]["dateTime"]) != start
        or urlparse(url).netloc != "meet.google.com"
        or not url.startswith("https://")
    ):
        raise RuntimeError("Pending or invalid Meet reservation")
    return url
