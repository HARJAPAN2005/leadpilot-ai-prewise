# Reflection

The most informative result was a tie. Both live workflows recovered all 45 labels, yet the guided prompt supplied accepted evidence for only 35 of 49 target facts. On Hot4 the quoted deadline survived while the service and amount still came from rules. A dashboard that showed only accuracy would conceal that dependency.

Keeping reservations, logged messages and the event ledger inside SQLite made replay and concurrency straightforward to test. It also held a write lock during inference. The guided run averaged 5.05 seconds per scenario with a 9.60-second P95. A busy inbox could delay a stop request behind a slow extraction. That is the first reliability issue to address before connecting a real channel.

Local inference avoided a hosted API bill. An illustrative electricity-only estimate is about ₹0.00067 per guided scenario, excluding hardware, idle capacity and maintenance. Real operating cost needs metering under realistic load.

The next experiment should use independently labelled messages with revised budgets, multiple stakeholders, less familiar Hindi phrasing and conflicting identifiers. Measure how often the model adds a correct fact unavailable to the rules. Pair that with verified sender identity, priority suppression and a provider outbox before allowing external actions.

This reflection is a Codex-prepared draft for candidate review.
