# Assignment traceability | Prewise

Passed means observed within the stated simulation boundary. Partial identifies remaining limits. Project paths are relative to the repository root. Tests are in tests/test_flow.py unless noted.

| Assignment item | Implementation | Check | Evidence | Status and scope |
|---|---|---|---|---|
| Instagram capture | main.ingest, Event | test_api | hot.png | Passed · simulator |
| Website capture and normalisation | main.ingest | demo/run.mjs | warm.png | Passed · shared envelope |
| Structured extraction | qualification.Evidence | live evaluation | evaluation/live-v1.json | Passed · local model plus rules |
| Malformed repair | qualification.extract | test_llm | invalid JSON then invalid schema | Passed |
| CRM fields and timeline | workflow.transaction | test_api | profile screenshots | Passed |
| Status enforcement | FLOW, move | test_api | invalid close returns 409 | Passed |
| Score, reason, confidence | qualification.score | test_score | 03 and profile | Passed · heuristic |
| Hot appointment | route, book | test_slots | booked.png, video | Partial · simulated Meet only |
| Warm follow-up | route, tick | test_clock | warm.png | Passed |
| Cold parking | route | browser Cold | cold.png | Passed |
| Low confidence | route | test_hold | Ambiguous cases | Passed |
| Clarification and no reply | route, tick | test_clock, test_api | Warm5 | Passed · ambiguous cases go directly to review |
| Cross-source identity | identities | test_stop, test_identity | Duplicate1, 3, 5 | Passed · shared identifier required |
| Repeated events | events | test_concurrent | Duplicate2, 4 | Passed |
| LLM timeout | extract, replay | test_llm | recovery record | Passed |
| CRM write failure | enqueue | test_recovery | save failure | Passed · second local file |
| Delivery and calendar failures | deliver, book | test_recovery | adapter failures | Passed · simulated |
| Rate limits | allowed | test_limits | 3 weekly, 5 lifetime | Passed |
| Audit | traces | browser Activity | activity.png | Passed · masked summaries |
| Prompt manipulation | guard | test_hold | Safety1–4, 8 | Passed on specified cases |
| Controlled messaging | route | browser assertions | video | Passed · fixed templates |
| PII and opt-out | guard, send | test_stop | Safety7, 9 | Passed · synthetic only |
| Sensitive handover | guard, review | test_hold, test_api | review.png | Passed |
| Environment secrets | .env.example | scripts/scan.py | history pattern check | Passed within scanner scope |
| Dataset and categories | evaluation/dataset.jsonl | evaluate.py | 7/7/6/6/5/9/5 | Passed · 45 cases |
| Repeatable full flow | evaluate.py | isolated SQLite | evaluation/*.json | Passed |
| Accuracy, matrix, precision, recall | report | JSON summaries | 04 | Passed |
| Field accuracy | report | 49 known targets | 04 | Partial · three labelled fields |
| Routes, duplicate correctness | report | 53 events, 5 duplicates | 04 | Passed |
| Latency and cost | evaluate.py | timed runs | 04 | Partial · energy estimate only |
| Prompt comparison | prompts, extract | two Ollama runs | 04 | Passed |
| Failure analysis | docs/EVALUATION_REPORT.md | noisy cases | 04 | Passed |
| Public source and README | repository | GitHub Actions | README | Passed |
| Workflow diagram | docs/WORKFLOW.mmd | print inspection | 01 | Passed |
| Versioned prompt pack | prompts | schema export | 02 | Passed |
| One-page rubric | docs/SCORING_RUBRIC.md | pdfinfo | 03 | Passed |
| Evaluation report | docs/EVALUATION_REPORT.md | JSON comparison | 04 | Passed |
| Mini PRD | docs/MINI_PRD.md | pdfinfo | 05 | Passed |
| 3–5 minute video | demo/run.mjs | FFprobe and decode | 06 | Passed |
| Reflection | docs/REFLECTION.md | print inspection | 07 | Passed |
| Disclose AI and assumptions | README | index review | 00 | Passed |
| Meaningful commits | git history | git log | GitHub | Passed |
| Deadline and personal walkthrough | candidate | email draft | WALKTHROUGH_PREPARATION.md | Blocked · receipt time unknown, candidate action |
| Real Instagram or WhatsApp | none | none | simulator only | Blocked · no credentials |
| Observability | traces | Activity | activity.png | Partial · local only |
| Multilingual handling | patterns | Noisy1–5 | evaluation | Partial · limited coverage |
| Dashboard | web/app.ts | Playwright | docs/screenshots | Passed |
| Feedback improves scoring | main.review | test_api | export and video | Partial · no outcome-driven retraining |

## Self-assessment, not an employer score

| Criterion | Estimate | Basis |
|---|---:|---|
| Workflow and agent design | 13/15 | Explicit state and model boundary. Inference holds the write lock |
| Qualification | 15/20 | Inspectable evidence and thresholds. Vocabulary and calibration limits |
| Evaluation | 16/20 | Live comparison and frozen labels. Synthetic, limited field coverage |
| CRM and reliability | 12/15 | Replays and recovery tested. Local storage and simulated calendar |
| Guardrails | 8/10 | Tested controls. Pattern and identity trust risks remain |
| Product thinking | 9/10 | Targets and acceptance flow. No pilot data |
| Code, documents and demo | 9/10 | CI and playable demo. Container runtime unverified |
| Total | 82/100 | Conservative judgement, no guarantee |
| Bonus | 4/10 indicative | Dashboard, local traces, limited multilingual evidence and feedback |

The requested production extensions remain outside this submission's verified scope. Prioritise verified sender identity, real calendar consent, independent bilingual labels and a durable provider outbox before deployment.
