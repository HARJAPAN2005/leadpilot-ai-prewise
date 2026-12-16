from instagram import router
import calendar_adapter
import asyncio
import json
import os
import secrets
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from workflow import Event, all_leads, db, get, move, process, replay, save, tick


async def worker():
    while True:
        await asyncio.sleep(60)
        try:
            await asyncio.to_thread(tick, time.time())
        except Exception:
            print("Reminder transaction failed. Retrying next cycle.")


@asynccontextmanager
async def lifespan(app):
    task = asyncio.create_task(worker())
    yield
    task.cancel()


app = FastAPI(lifespan=lifespan)
app.include_router(router)


def admin(request: Request):
    key = os.getenv("ADMIN_KEY")
    if key and not secrets.compare_digest(request.headers.get("x-key", ""), key):
        raise HTTPException(401)


def webhook(request: Request):
    key = os.getenv("WEBHOOK_KEY")
    if key and secrets.compare_digest(request.headers.get("x-key", ""), key):
        return
    if key and not os.getenv("ADMIN_KEY"):
        raise HTTPException(401)
    admin(request)


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return JSONResponse({"detail": "Check required fields and contact format"}, 422)


@app.exception_handler(ValueError)
async def conflict(request, exc):
    return JSONResponse({"detail": "Invalid action or record"}, 409)


@app.exception_handler(RuntimeError)
async def failure(request, exc):
    return JSONResponse(
        {"detail": "Delivery or storage failed. Check recovery queue."}, 503
    )


@app.post("/hooks/{channel}", dependencies=[Depends(webhook)])
def ingest(channel: Literal["instagram", "website"], event: Event):
    if channel != event.source.lower():
        raise HTTPException(422)
    l = process(event)
    return dict(id=l["id"], duplicate=l.get("duplicate", False))


@app.post("/reply/{id}", dependencies=[Depends(admin)])
def reply(id: str, event: Event):
    return process(event, id)


@app.get("/state", dependencies=[Depends(admin)])
def state():
    with db() as c:
        leads = sorted(all_leads(c), key=lambda l: -l["updated"])
    with db(True) as c:
        errors = [json.loads(x[0]) for x in c.execute("select info from errors")]
    return dict(
        leads=leads,
        storage="PostgreSQL" if os.getenv("DATABASE_URL") else "SQLite",
        calendar="Google Meet" if calendar_adapter.enabled() else "Simulated",
        errors=errors,
        model=os.getenv("MODEL") or "Offline rules",
        reports={
            p.stem: json.loads(p.read_text())["summary"]
            for p in Path("evaluation").glob("*.json")
        },
    )


@app.post("/retry/{ref}", dependencies=[Depends(admin)])
def recover(ref: str):
    return replay(ref)


class Decision(BaseModel):
    action: Literal["Accepted", "Closed", "New", "Correct"]
    label: Literal["Hot", "Warm", "Cold"] = "Cold"
    corrections: dict[
        Literal["budget", "service", "timeline", "authority", "company", "location"],
        str,
    ] = {}
    note: str = Field(default="", max_length=400)


@app.post("/review/{id}", dependencies=[Depends(admin)])
def review(id: str, d: Decision):
    with db() as c:
        l = get(c, id)
        l["updated"] = time.time()
        if d.action == "Correct":
            if not d.note.strip():
                raise HTTPException(422)
            l["feedback"].append(
                dict(
                    original=l["label"],
                    total=l["total"],
                    excluded=bool(l["fields"].get("excluded")),
                    fields=l["fields"],
                    at=l["updated"],
                    corrections=d.corrections,
                    corrected=d.label,
                    note=d.note,
                )
            )
        else:
            move(l, d.action)
            if d.action == "Accepted":
                l["owner"] = "Reviewer"
            if d.action == "New":
                l["review"] = ""
        save(c, l)
        return l


@app.get("/feedback", dependencies=[Depends(admin)])
def export():
    with db() as c:
        return [dict(id=l["id"], **f) for l in all_leads(c) for f in l["feedback"]]


app.mount("/", StaticFiles(directory="dist", html=True))
