# Engineering reflection

The most useful result was the difference between the model and the complete workflow. Both prompts yielded 63 correct final labels. The guided version supplied 92 of 138 known facts, including 20 of 40 purchase cues. Patterns still supplied the rest. This benchmark makes a good regression suite, but it cannot establish that a model increases conversion.

The first implementation held a database lock while waiting for inference. With a mean of 5.19 seconds per guided scenario, that could delay a STOP. Releasing the lock and checking identity and consent again made it possible to test an opt-out overtaking a slow extraction. Both SQLite and PostgreSQL passed that race. A calendar call can still block a writer, so the next change should separate provider execution and reconciliation.

An illustrative electricity estimate is ₹0.000692 per guided scenario. That excludes hardware, monitoring, support and idle power. Real cost should be measured during a representative pilot.

The next dataset should be labelled by independent bilingual reviewers and include changing budgets, indirect roles and conflicting identities. The feedback comparison can identify recurring disagreements. A separate validation sample should decide whether any threshold change ships.

Codex prepared this draft for candidate review.
