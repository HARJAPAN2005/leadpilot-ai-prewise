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

On macOS or Linux create the environment with `python3.10 -m venv .venv` and replace the Python executable above with `.venv/bin/python`. For Windows set `$env:PYTHONUTF8="1"` before running evaluation and document scripts. Alternatively run `docker compose up --build` with Docker Desktop and then `docker compose exec pilot python seed.py`. The CI workflow also builds and smoke tests the container on Linux.

Open [the dashboard](http://127.0.0.1:8126) and [OpenAPI](http://127.0.0.1:8126/docs). The first run creates the configured schema automatically. Press / to search, Enter to open a focused row and Escape to return. Select a metric, day or score group to filter leads. Seeding is optional and repeatable. Choose a fresh DB and RECOVERY path for a blank workspace.

1. In Playground choose Hot, process the enquiry, select Slot 1 and replay the event. Check the single simulated confirmation.
2. Open a fresh Playground, choose Website and Warm. Reply with “Founder, $5000 urgent” and try STOP.
3. Try Cold and Injection. Open the review inbox, accept the held case, correct an outcome, resolve it and export feedback.
4. Inspect Activity and Evaluation. Offline runs use rules only. Saved live results are independent of the current application mode.

## Real local extraction

Install Ollama, run `ollama pull qwen2.5:0.5b` and ensure the service is running. Copy .env.example to .env and set MODEL=qwen2.5:0.5b. Restart the API. OLLAMA_URL defaults to http://127.0.0.1:11434. PROMPT selects v1 or v2. Use only the trusted local endpoint. An empty MODEL disables inference. The app uses a separate model call outside the CRM write transaction. The live runs use model digest prefix a8b0c5157701. The first cold start can be slow.

Set ADMIN_KEY to protect CRM operations. Set WEBHOOK_KEY separately for ingress. Send the appropriate credential in X-Key. The dashboard prompts for the admin key and keeps it in memory. A webhook-specific key alone does not protect the CRM. Keep the unconfigured demo bound to loopback. Never send real customer data. DB and RECOVERY select separate SQLite files. No provider account or outbound channel is required.

## Quick replay

The [sample payloads](sample_payloads/) describe one synthetic buyer. Use a fresh database with external accounts disabled. Replace curl.exe with curl on Linux.

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@sample_payloads/instagram.json" http://127.0.0.1:8126/hooks/instagram
curl.exe -s -H "Content-Type: application/json" --data-binary "@sample_payloads/website.json" http://127.0.0.1:8126/hooks/website
curl.exe -s -H "Content-Type: application/json" --data-binary "@sample_payloads/stop.json" http://127.0.0.1:8126/hooks/instagram
```

All responses should carry the same lead ID. The first request asks for missing facts, the second offers consultation times and the third suppresses outreach. Repeating a request returns duplicate=true. See [sandbox operations](docs/OPERATIONS.md) for failure handling.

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
- Consultations are simulated Google Meet reservations at 10:00 UTC on future days, including weekends. The default simulator generates no invitation or URL. Messages are CRM entries. Every outbound entry including booking confirmations counts toward three in seven days and five lifetime. Warm contacts get up to two questions and one reminder after 24 hours. Silence adds no points. Missing or ambiguous needs go directly to a person.
- Three bounded attempts use 100 and 200 ms backoff. Adapter retries sit inside a transaction retry. Failures roll back local effects and go to the separate recovery database. Extraction failures retain a held record. Replay recovers evidence for inspection. The reminder loop retries rolled-back work next minute.
- When evidence is needed the first transaction exits without writing. Model inference happens outside the lock. The second transaction rechecks event uniqueness, identity, consent and state against current data. A STOP arriving during inference can commit first. Concurrent duplicates may spend extra model tokens but only one action commits. An opt-out cannot recall a message already committed.
- PostgreSQL uses a transaction advisory lock for the small shared ledger. Deployment at higher volume needs per-identity locking, a prioritised queue and a transactional outbox for external delivery. Calendar requests still hold the transaction and a provider outage can delay unrelated writers. The private recovery file contains synthetic payloads. Protect and expire both data stores.
- Normalisation and negative-phrase checks are heuristic. Credentials, identity ownership, retention and authorisation need production controls. Unknown Meta events are ignored. Notification delivery is simulated in every mode.

## Optional integrations

The default experience requires none of these. Provider contract tests use synthetic fixtures. No public callback deployment or calendar access is claimed.

| Integration | Configuration and boundaries |
|---|---|
| PostgreSQL 17 or Supabase-compatible PostgreSQL | Set DATABASE_URL to a dedicated connection URI with TLS for hosted use. The role must be able to create the private leadpilot schema. Never expose that schema through the public REST API. The errors file stays local. SQLite and PostgreSQL are alternatives, with no automatic data migration. |
| Google Meet | Set GOOGLE_CALENDAR_ID and GOOGLE_CALENDAR_TOKEN for a dedicated sandbox calendar using an access token with free/busy and event write permissions. Enable ADMIN_KEY and WEBHOOK_KEY before use. A slot reply can create a real event. No guest invitation or contact data is sent. Refresh expired credentials externally. Reconcile by event ID on retry. Pending conference generation goes to recovery. |
| Instagram | Set META_APP_SECRET, META_VERIFY_TOKEN and INSTAGRAM_ACCOUNT_ID. Configure HTTPS GET and POST /meta/instagram for test messages and comments. The adapter verifies the challenge, raw-body HMAC and account, skips echoes and hashes scoped sender IDs. This synchronous sandbox endpoint may exceed provider timeouts. Suppress request logging including verification queries. Approval and callback registration are external. |
| Langfuse | Configure LANGFUSE_BASE_URL, LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY for a trusted HTTPS project. Running python telemetry.py explicitly exports allowlisted span attributes in batches. No contact, text, correction or payload is sent. No automatic remote export. |
| Reviewer loop | In Review inbox export JSON, then run python scripts/feedback.py feedback.json. This compares three thresholds on the latest outcome per lead, shows disagreement counts and identifies frequently corrected fields. Do not promote rule changes from self-selected reviews. |

For PostgreSQL QA only, TEST_POSTGRES_URL selects an isolated test server. Pytest uses disposable random schemas and never uses DATABASE_URL. Local calendar access is disabled for seeding and benchmarking. The default calendar reserves 30 minutes. Download a local calendar file from the booked profile.

Provider references include [Google free/busy](https://developers.google.com/workspace/calendar/api/v3/reference/freebusy/query), [event creation](https://developers.google.com/workspace/calendar/api/v3/reference/events/insert), [Meta webhook setup](https://developers.facebook.com/docs/graph-api/webhooks/getting-started) and [Langfuse OTLP](https://langfuse.com/integrations/native/opentelemetry).

## Reproduce checks

In an activated environment run the following. The Playwright script requires Chrome and a running local server. It writes synthetic leads and screenshots, so use a disposable DB. Recording also requires FFmpeg. Set APP for another local URL.

```sh
python -m pytest -q --cov=workflow --cov=qualification --cov=main
npx tsc
node build.mjs
node demo/run.mjs
node demo/controls.mjs
node demo/run.mjs --film
python evaluate.py dev
python evaluate.py
python scripts/render.py
node scripts/print.mjs
python scripts/scan.py
```

Run evaluate.py once with MODEL empty for offline rules and again with MODEL=qwen2.5:0.5b for the two prompts. The runner uses fresh temporary databases, overwrites matching JSON results and prints summaries. The development subset uses odd positions within each group. Even positions in the original set are held out. An additional 18 synthetic transfer cases exercise unfamiliar phrasing. Run python scripts/analysis.py after regenerating both modes to check identical dataset hashes, safety and evidence metrics. Use [the evaluation report](docs/EVALUATION_REPORT.md) for denominators and weaknesses. To refresh the narrative, review the generated JSON before editing the Markdown and rebuilding PDFs.

## Measured results

| Check | Result |
|---|---|
| Backend | 43 tests passed on each of SQLite and PostgreSQL 17 |
| Browser | Four recorded journeys, exports, cross-channel merge and 30 layout checks |
| Dataset | 63 synthetic cases, 71 events and 138 known field targets |
| Guided model evidence | 92 of 138 facts, compared with 49 for the short prompt |
| Guided workflow | 63 correct labels after rule completion, 16 of 16 Hot cases recovered |
| Limits | No independently labelled customer sample or live account verification |

The expanded offline baseline also classified all 63 cases correctly. This small benchmark shows why evidence attribution matters. Inspect [the raw diagnostics](evaluation/diagnostics.txt) for per-field support, threshold sensitivity and uncertainty intervals.

## Review material

[Prompt pack](prompts/README.md) · [Rubric](docs/SCORING_RUBRIC.md) · [Mini PRD](docs/MINI_PRD.md) · [Reflection](docs/REFLECTION.md) · [Traceability](submission/REQUIREMENT_TRACEABILITY.md) · [Mobile screenshots](docs/screenshots/mobile-0.png)

## AI assistance

OpenAI Codex performed extensive autonomous work on architecture, implementation, synthetic labels, prompt design, browser and backend tests, debugging, model evaluation, document generation, recording and repository preparation. The candidate supplied the brief and goals. Candidate review, understanding and approval of these choices and the submission remain necessary. The labels are synthetic and AI-authored. No external human validation or live sales outcomes are claimed.
