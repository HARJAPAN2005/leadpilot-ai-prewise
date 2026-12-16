# Assignment traceability | Prewise

Passed means observed within the stated simulation boundary. Partial identifies remaining limits. Project paths are relative to the repository root. Tests are in tests/test_flow.py unless noted.

| Assignment item | Implementation | Check | Evidence | Status and scope |
|---|---|---|---|---|
| Instagram capture | main.ingest, Event | test_api | hot.png | Passed · simulator |
| Website capture and normalisation | main.ingest | demo/run.mjs | warm.png | Passed · shared envelope |
| Structured extraction | qualification.Evidence | live evaluation | evaluation/live-v1.json | Passed · local model plus rules |
| Malformed repair | qualification.extract | test_llm | invalid JSON then invalid schema | Passed |
| CRM fields and timeline | workflow.transaction | test_api on SQLite and PostgreSQL | profile screenshots | Passed |
| Status enforcement | FLOW, move | test_api | invalid close returns 409 | Passed |
| Score, reason, confidence | qualification.score | test_score | 03 and profile | Passed · heuristic |
| Hot appointment | route, book | test_slots | booked.png, video | Partial · simulated booking verified, Google contract tested with mocks |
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
| Dataset and categories | evaluation/dataset.jsonl | evaluate.py | 7/7/6/6/5/9/5 + 18 transfer | Passed · 63 cases |
| Repeatable full flow | evaluate.py | isolated SQLite | evaluation/*.json | Passed |
| Accuracy, matrix, precision, recall | report | JSON summaries | 04 | Passed |
| Field accuracy | report | 138 known targets | 04 | Passed · seven extraction fields and absence checks |
| Routes, duplicate correctness | report | 71 events, 5 duplicates | 04 | Passed |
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
| Real Instagram or WhatsApp | instagram.py | test_meta | signed DM and comment | Partial · no approved account |
| Observability | traces | Activity | activity.png | Partial · OTLP export mock tested, no remote workspace |
| Multilingual handling | patterns | Noisy1–5 | evaluation | Partial · limited coverage |
| Dashboard | web/app.ts | Playwright | docs/screenshots | Passed |
| Feedback improves scoring | main.review and scripts/feedback.py | test_threshold_study | export and video | Passed · offline threshold study, no automatic retraining |

| STOP during inference | workflow.transaction | test_interrupt | two database runs | Passed |
| Google Meet connector | calendar_adapter | test_booking_api | conflict, busy, retries and pending links | Partial · provider consent outstanding |
| Build and run container | Dockerfile | Actions | seeded and queried 28 leads | Passed on Linux |
| CRM portability | storage.py | 43 tests per database | SQLite and PostgreSQL 17 | Passed locally, hosted Supabase untested |
| Browser usability | demo/controls.mjs | 30 responsive checks | screenshots, ICS and feedback exports | Passed on Chrome |

## Self-assessment

These are judgement calls against the employer's rubric. They are not predictions of the hiring team's score.

| Criterion | Estimate | Evidence and deduction |
|---|---:|---|
| Workflow and agent design | 14/15 | Narrow model contract and concurrent consent test. Calendar I/O still holds the transaction |
| Qualification | 18/20 | Seven grounded fields, confidence study and limits. Closed vocabulary and no probability calibration |
| Evaluation | 18/20 | Frozen labels, paired inference, slices, error analysis, Wilson intervals and measured timings. AI-authored labels and correlated samples |
| CRM and reliability | 14/15 | Two databases, replay and recovery, calendar reconciliation. No provider sandbox run |
| Guardrails | 9/10 | Signed intake, evidence checks, caps and consent. Pattern matching cannot cover all attacks |
| Product thinking | 9/10 | Proposed KPIs, reviewer journeys and explicit rollout gates. No field pilot |
| Code, documents and demo | 10/10 | Clean CI, Docker smoke test, versioned source and verified recording |
| Core | 92/100 | Confidence depends on evaluator weighting |
| Bonus | 5/10 indicative | Dashboard, multilingual cases, feedback and local traces. No credit assumed for live accounts |

Highest-value next evidence would come from independent bilingual labels and an authorised sandbox test with an actual Instagram test account, Google Calendar and Langfuse project. Keep public webhooks disabled until identity and consent controls have been reviewed.
