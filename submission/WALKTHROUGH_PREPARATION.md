# LeadPilot AI | Technical walkthrough

Harjapan Singh Bhatia · Prewise · AI Engineer (AI Workflows)

Use these as rehearsal notes. Review the implementation and results personally before speaking for any decision. OpenAI Codex wrote the application, tests, evaluation, documentation and demo automation with substantial autonomy.

## Opening minute

A prospect can ask about a website on Instagram and return through a contact form. The sales desk needs one record, a reason to prioritise it and a clear owner. LeadPilot treats each enquiry as an event. It checks the sender, looks for consent and safety problems, then collects evidence about the project. A services rubric decides whether to offer an appointment, ask follow-up questions or park the enquiry. A person takes over when the evidence is weak or the case is sensitive. The demo uses synthetic data and simulated delivery. The separate evaluation runs real local inference and checks whether a model adds useful evidence beyond the rules. The most important distinction in the results is between finding a Hot lead and being allowed to contact them.

## Two-minute architecture explanation

Start at main.py. FastAPI validates the incoming event against qualification.Event. The workflow opens a short CRM transaction, checks the source and event ID, resolves email, phone or an Instagram handle, then loads or creates a lead. If extraction is needed the transaction releases the lock before inference and rechecks state afterwards. The history records lifecycle transitions. An opt-out skips inference. An instruction risk or sensitive message stays with a reviewer.

For safe inputs, Ollama receives a system instruction and a separate customer message. It must return seven quoted strings. Pydantic checks the shape. Substring checks reject invented evidence and patterns constrain business signals. Supported expressions fill gaps. In offline mode the patterns work independently. Scoring and confidence are inspectable functions. High-scoring evidence can never grant the model access to an action.

The lead aggregate keeps the thread, latest evidence, owner, outstanding reminder and audit entries. Identifiers, events and slots have unique keys. The transaction commits the simulated action and the event together. If delivery were external, a database rollback could not retract it. Production would require an outbox, provider idempotency and reconciliation.

Show a Warm lead becoming Hot, then replay a slot selection. Finish with an adversarial enquiry and the reviewer inbox. Explain the STOP race in tests/test_hardening.py. The transaction rechecks consent after extraction. Remote calendar I/O still needs an outbox.

## Thirty-minute route

- 0–3 min — opening, problem, assumptions and disclosure.
- 3–10 min — Playground → Instagram Hot → slot 1 → replay. Website Warm → owner, $5000, urgent → STOP. Show a Cold student.
- 10–15 min — Injection → review → accept → correction → resolve. Inspect a trace.
- 15–20 min — Read qualification.py, workflow.py and schema.sql together. Trace the event key through rollback.
- 20–26 min — Compare evaluation/dataset.jsonl with evaluate.py, the two live JSON files and docs/EVALUATION_REPORT.md.
- 26–30 min — Discuss missed evidence, cost, reliability and production design.

## Questions to rehearse

1. **Where is the agent?** The workflow observes each reply, updates persistent evidence, selects a permitted next action and waits for another event.
2. **Why no general planner?** A small finite action set makes invalid transitions easy to reject and test.
3. **Why FastAPI?** Event validation and interactive API documentation use the same types.
4. **Why SQLite?** The evaluator can run a transactional CRM without a hosted account.
5. **How does PostgreSQL work?** storage.py uses the same ledger schema in a private namespace with a transaction advisory lock. Add finer locking and append-only history at scale.
6. **Where does the model contribute?** It proposes literal evidence, including expressions in the extended service and timeline vocabulary. Inspect provenance and supported. A field counts only if the final value is correct and attributed to the model.
7. **What happens offline?** The model call is skipped entirely. The local rules supply the supported subset.
8. **Why Qwen 0.5B?** A small CPU model makes a genuine local comparison possible with limited free memory. Language quality is constrained.
9. **How are prompts isolated?** Only a fixed system prompt and one customer string reach Ollama. Expected labels and credentials stay outside.
10. **What counts as malformed?** A missing key, extra key, wrong type or overlong value fails the Evidence contract.
11. **What is repair?** The next call appends the repair instruction and reuses the original input. No speculative JSON editing.
12. **Can quotes still be wrong?** Yes. A customer might mention another company's budget. Substring matching cannot resolve every attribution.
13. **Why deterministic scoring?** It lets a reviewer reproduce each point and prevents a generated score from authorising a meeting.
14. **What earns 75?** Fit 25, budget 20, timing 20 and contact 10 suffice.
15. **What keeps interest Warm?** A supported need, buying verb and contact total 45.
16. **What does 0.75 mean?** Fit plus contact and the base completeness score. It is not a probability of conversion.
17. **Why 0.70?** Without fit the maximum is 0.69. Fit and contact reach 0.75. This is a policy boundary pending calibration.
18. **What is missing?** The profile lists absent service, timing, budget and authority. A Warm reply asks about up to two gaps.
19. **What happens after silence?** The score stays unchanged. The periodic worker attempts one reminder after 24 hours.
20. **Why park exclusions?** A student request or spam should not consume consultation capacity.
21. **How does a lead become Hot later?** A new message contributes evidence to the same aggregate and the score is recomputed.
22. **What identifies a duplicate?** Exact normalised contact keys or a linked Instagram handle. Similar names alone never merge.
23. **What if keys disagree?** Multiple matched IDs trigger an identity hold. Human adjudication is required.
24. **How do you handle retries?** Source and event ID map to the saved lead. Replays return the current record with a duplicate flag.
25. **Can simultaneous webhooks race?** BEGIN IMMEDIATE serialises writers. The test sends four copies through a thread pool.
26. **What prevents two bookings?** A slot primary key, unique lead constraint and availability recheck inside the transaction.
27. **Is there a real Meet invitation?** The default is a simulation. The optional adapter checks free/busy and verifies a provider-returned Meet URL. It does not send guest invitations. Only mock provider responses were tested.
28. **What if a slot becomes unavailable?** The offer is refreshed when policy allows another message.
29. **How often can the system write to a prospect?** Three messages in seven days and five over the lead lifetime, including confirmations.
30. **Is consent checked again?** The dispatcher checks the permitted state and cap inside the transaction. STOP clears pending work.
31. **What if the model times out?** Three attempts at most, then review and a recovery record.
32. **What if the CRM fails?** A second SQLite file holds replay payloads. Both still share the host failure domain.
33. **What does extraction replay do?** It stores recovered evidence for human inspection without restarting messaging.
34. **How is PII handled?** Synthetic data only. Traces use character lengths, signal names and a hashed reference. The private CRM and queue still hold raw synthetic content.
35. **Can a reviewer change the model?** Feedback preserves original and corrected outcomes separately. scripts/feedback.py replays different thresholds against reviewed labels without changing production.
36. **How are test labels protected?** Only the event enters process. Labels are read by the harness for comparison.
37. **Why distinguish cases and events?** A cross-channel repeat should not earn a second classification vote. Routing is evaluated per event.
38. **What is Hot recall?** Correctly predicted Hot cases divided by all expected Hot cases. Missing a qualified buyer is expensive.
39. **What is macro F1?** Average the three per-class harmonic means so a common Cold class cannot dominate.
40. **How are blanks treated?** Known targets use case-insensitive exact matches. Expected blanks have a separate absence rate.
41. **What went wrong in development?** The baseline missed webiste and jaldi. The expanded vocabulary restored fit and timing.
42. **Does a perfect workflow score prove the LLM is reliable?** No. The dataset is small and patterns cover many labels. Compare direct evidence coverage and final results.
43. **What does latency include?** Whole scenario processing, SQLite setup and provider time. Browser rendering and external delivery are excluded.
44. **How would you measure cost?** Meter electricity and machine utilisation over representative traffic, or apply a hosted provider's separate input and output prices.
45. **What would you change first?** Collect independently adjudicated examples with negation, budget revisions and identity conflicts. Measure false merges before permitting live delivery.
46. **How did Codex help?** Codex generated and tested substantial implementation and prepared the materials. Describe personal review only after completing it.

47. **How do you test live services safely?** The suite runs against both database engines, signs local Meta events and mocks calendar and OTLP transports. No actual invitations, leads or traces leave the machine during QA.
48. **Why is model support lower than final accuracy?** The final value may come from validated patterns. The new seven-field metric also counts buying intent, authority, company and location.
49. **How can a STOP overtake inference?** No CRM write lock is held while Ollama runs. The pending transaction re-reads the current identity and opted-out status before using any result.
50. **How should we interpret perfect recall?** Sixteen Hot examples leave substantial uncertainty. Report the Wilson interval and recruit independent reviewers.

## Personal study checklist

- [ ] Start a clean instance and explain every external service that is simulated.
- [ ] Calculate two scores and their confidence values by hand.
- [ ] Read the model request, guard order, allowed transitions and database constraints.
- [ ] Trace a failure in tests/test_flow.py and practise replay.
- [ ] Inspect a live JSON row with incomplete model evidence. Explain the rule fallback.
- [ ] Read the QA report and verify every claim before submission.
- [ ] Practise the demo and disclose Codex assistance in your own words.
