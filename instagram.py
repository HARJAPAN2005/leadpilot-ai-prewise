"""Opt-in Instagram webhook adapter. Only signed text and comment events enter the CRM."""

import asyncio
import hashlib
import hmac
import json
import os
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import PlainTextResponse
from pydantic import ValidationError
from workflow import Event, process

router = APIRouter()


def config():
    secret = os.getenv("META_APP_SECRET")
    token = os.getenv("META_VERIFY_TOKEN")
    account = os.getenv("INSTAGRAM_ACCOUNT_ID")
    if not all((secret, token, account)):
        raise HTTPException(404)
    return secret, token, account


@router.get("/meta/instagram")
def verify(request: Request):
    _, token, _ = config()
    p = request.query_params
    if p.get("hub.mode") != "subscribe" or not hmac.compare_digest(
        p.get("hub.verify_token", "").encode(), token.encode()
    ):
        raise HTTPException(403)
    return PlainTextResponse(p.get("hub.challenge", ""))


def normalize(payload, account):
    if payload["object"] != "instagram":
        raise ValueError

    def event(key, user, text, kind):
        if not isinstance(text, str) or not user or not key:
            raise ValueError
        # Scope the numeric sender ID to this connected account.
        handle = hashlib.sha256((account + ":" + str(user)).encode()).hexdigest()[:28]
        return Event(
            event=hashlib.sha256(str(key).encode()).hexdigest(),
            source="Instagram",
            handle=handle,
            kind=kind,
            message=text,
        )

    for entry in payload["entry"]:
        if str(entry["id"]) != account:
            raise ValueError
        for item in entry.get("messaging", []):
            message = item.get("message", {})
            if message.get("is_echo") or not message.get("text"):
                continue
            yield event(message["mid"], item["sender"]["id"], message["text"], "dm")
        for change in entry.get("changes", []):
            if change.get("field") != "comments":
                continue
            value = change["value"]
            if str(value["from"]["id"]) != account:
                yield event(value["id"], value["from"]["id"], value["text"], "comment")


@router.post("/meta/instagram")
async def webhook(request: Request):
    secret, _, account = config()
    raw = await request.body()
    if len(raw) > 262144:
        raise HTTPException(413)
    expected = "sha256=" + hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(
        expected.encode(), request.headers.get("x-hub-signature-256", "").encode()
    ):
        raise HTTPException(403)
    try:
        events = list(normalize(json.loads(raw), account))
    except (TypeError, ValueError, KeyError, AttributeError, ValidationError):
        raise HTTPException(422) from None
    for e in events:
        await asyncio.to_thread(process, e)
    return {"accepted": len(events)}
