# LeadPilot AI

**Prewise · Agentic AI Lead Automation · Harjapan Singh Bhatia**

A services prospect can enquire through Instagram, add a budget on the website and choose a consultation time without creating three CRM records. LeadPilot keeps evidence, scores and consent together. A human takes over on uncertainty, complaints or identity conflicts.

[Watch or download the captioned demo](submission/06_DEMO_VIDEO.mp4) · [Submission index](submission/00_SUBMISSION_INDEX.pdf) · [Evaluation](docs/EVALUATION_REPORT.md) · [QA](docs/QA_REPORT.md) · [Walkthrough](submission/WALKTHROUGH_PREPARATION.md)

![Workspace with synthetic leads](docs/screenshots/overview.png)

## Run locally

Use Python 3.10 and Node 24. Run from the repository root. Windows PowerShell works without activating a virtual environment.

```powershell
py -3.10 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
npm ci
node build.mjs
.venv\Scripts\python seed.py
.venv\Scripts\python -m uvicorn main:app --host 127.0.0.1 --port 8126 --no-access-log
```

On macOS or Linux create the environment with `python3.10 -m venv .venv` and replace the Python executable above with `.venv/bin/python`. For Windows set `$env:PYTHONUTF8="1"` before running evaluation and document scripts. Alternatively run `docker compose up --build` with Docker Desktop and then `docker compose exec pilot python seed.py`. The container path was configuration-checked only.

Open [the dashboard](http://127.0.0.1:8126) and [OpenAPI](http://127.0.0.1:8126/docs). The first run creates the SQLite schema automatically. Seeding is optional and repeatable. Choose a fresh DB and RECOVERY path for a blank workspace.

1. In Playground choose Hot, process the enquiry, select Slot 1 and replay the event. Check the single simulated confirmation.
2. Open a fresh Playground, choose Website and Warm. Reply with “Founder, $5000 urgent” and try STOP.
3. Try Cold and Injection. Open the review inbox, accept the held case, correct an outcome, resolve it and export feedback.
4. Inspect Activity and Evaluation. Offline runs use rules only. Saved live results are independent of the current application mode.

## Real local extraction

Install Ollama, run `ollama pull qwen2.5:0.5b` and ensure the service is running. Copy .env.example to .env and set MODEL=qwen2.5:0.5b. Restart the API. OLLAMA_URL defaults to http://127.0.0.1:11434. PROMPT selects v1 or v2. Use only the trusted local endpoint. An empty MODEL disables inference. The live runs use model digest prefix a8b0c5157701. The first cold start can be slow.

Set ADMIN_KEY to protect CRM operations. Set WEBHOOK_KEY separately for ingress. Send the appropriate credential in X-Key. The dashboard prompts for the admin key and keeps it in memory. A webhook-specific key alone does not protect the CRM. Keep the unconfigured demo bound to loopback. Never send real customer data. DB and RECOVERY select separate SQLite files. No provider account or outbound channel is required.

## API examples

POST /hooks/instagram accepts dm, comment or form. POST /hooks/website accepts an enquiry in the shared envelope. Preserve the source event ID on redelivery. Timestamps are optional ISO strings. Receipt time drives policy.

```json
{"event":"ig-001","source":"Instagram","kind":"dm","handle":"demo_studio","email":"studio@example.test","message":"Need CRM"}
```

```json
{"event":"site-02","source":"Website","kind":"form","email":"studio@example.test","message":"Founder with $5000 urgent"}
```

POST /reply/{id} accepts another envelope with a fresh event ID. Use the message “1” or “2” after a slot offer. GET /state supplies the admin dashboard. POST /review/{id} accepts Accepted, Correct, Closed or New in action. GET /feedback exports corrections. POST /retry/{ref} replays unresolved errors.

## Architecture and assumptions

![Workflow](docs/WORKFLOW.png)

- **main.py** exposes FastAPI endpoints and a minute-based reminder worker. TypeScript and CSS compile into a single same-origin dashboard with esbuild. This keeps the interface small enough to inspect without a separate web server.
- **qualification.py** defines the Pydantic event and quote contracts. Ollama handles language evidence. Code verifies quotes and supported expressions, fills known gaps and computes the score. Name and contact come from the envelope. The need is an excerpt. Location and company are best effort. Unknown fields are omitted. Language and urgency are heuristic. Never treat a quoted amount as a validated spending commitment.
- **workflow.py** contains the state machine, message templates and calendar. No model output can call a tool. The ledger, identity keys, lead document and reservation commit together. See [schema](schema.sql), [relationships](docs/ER.mmd) and [editable workflow](docs/WORKFLOW.mmd). The JSON aggregate embeds messages, evidence, status history, policy traces, feedback and next reminder. This avoids a distributed transaction for the demonstration.
- Exact lowercased email, digits-only phone and Instagram handle are trusted simulator keys. Provide international numbers with country code. Unmatched repeated names stay separate for review. Identity ownership must be verified in production.
- Consultations are simulated Google Meet reservations at 10:00 UTC on future days, including weekends. No invitation or URL is generated. Messages are CRM entries. Every outbound entry including booking confirmations counts toward three in seven days and five lifetime. Warm contacts get up to two questions and one reminder after 24 hours. Silence adds no points. Missing or ambiguous needs go directly to a person.
- Three bounded attempts use 100 and 200 ms backoff. Adapter retries sit inside a transaction retry. Failures roll back local effects and go to the separate recovery database. Extraction failures retain a held record. Replay recovers evidence for inspection. The reminder loop retries rolled-back work next minute.
- The write lock spans inference. This prioritises serial correctness over throughput and can delay concurrent opt-outs. Production requires priority consent intake, provider idempotency, an outbox, a managed CRM, stronger authorisation, retention controls and verification of signed webhooks. Both local stores share one failure domain. The guard is pattern-based and cannot guarantee detection of paraphrases or novel attacks.

## Reproduce checks

In an activated environment run the following. The Playwright script requires Chrome and a running local server. It writes synthetic leads and screenshots, so use a disposable DB. Recording also requires FFmpeg. Set APP for another local URL.

```sh
python -m pytest -q --cov=workflow --cov=qualification --cov=main
npx tsc
node build.mjs
node demo/run.mjs
node demo/run.mjs --film
python evaluate.py dev
python evaluate.py
python scripts/render.py
node scripts/print.mjs
python scripts/scan.py
```

Run evaluate.py once with MODEL empty for offline rules and again with MODEL=qwen2.5:0.5b for the two prompts. The runner uses fresh temporary databases, overwrites matching JSON results and prints summaries. The development subset uses odd positions within each group. Even positions are held out. Use [the evaluation report](docs/EVALUATION_REPORT.md) for denominators and weaknesses. To refresh the narrative, review the generated JSON before editing the Markdown and rebuilding PDFs.

## Review material

[Prompt pack](prompts/README.md) · [Rubric](docs/SCORING_RUBRIC.md) · [Mini PRD](docs/MINI_PRD.md) · [Reflection](docs/REFLECTION.md) · [Traceability](submission/REQUIREMENT_TRACEABILITY.md) · [Mobile screenshots](docs/screenshots/mobile-0.png)

## AI assistance

OpenAI Codex performed extensive autonomous work on architecture, implementation, synthetic labels, prompt design, browser and backend tests, debugging, model evaluation, document generation, recording and repository preparation. The candidate supplied the brief and goals. Candidate review, understanding and approval of these choices and the submission remain necessary. The labels are synthetic and AI-authored. No external human validation or live sales outcomes are claimed.
