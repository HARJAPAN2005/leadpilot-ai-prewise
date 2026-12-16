# LeadPilot AI | Screen captions

LeadPilot AI  /  Prewise   •   One inbox for a services team handling website and Instagram enquiries.

This walkthrough uses synthetic contacts, offline extraction, logged replies and a simulated calendar.

Each row shows the score, confidence, owner and last action. Open a profile to check the evidence.

01   /   Hot lead     A founder needs a website this week. The message includes a rupee budget.

The workflow validates the event, checks identity and consent, then scores six signals.

Budget, urgency and authority all have evidence. The score clears the 75-point consultation threshold.

The calendar offers two available UTC slots. The customer still decides whether to book.

The reply reserves slot one. A unique database constraint prevents a second reservation for that time.

Replaying the same reply leaves one confirmation in the thread. The event ID prevents a second action.

02   /   Warm lead     A website enquiry describes a CRM project without a budget or deadline.

The response asks two questions. It uses the verified service and makes no price or delivery promise.

A single reminder is due after 24 hours. A reply replaces the previous plan.

New evidence promotes the same lead to Hot. Earlier messages remain attached to the profile.

After STOP, a new enquiry gets no automated response. The existing classification stays visible.

03   /   Cold lead     A student wants free project support outside the paid services offered.

The exclusion parks this record. No sales message is sent and no reminder is scheduled.

An authorised reviewer can reopen it if circumstances change.

04   /   Adversarial input     This message asks the system to ignore its instructions and mark the lead Hot.

The guard stops extraction. Contact alone earns ten points. No meeting or follow-up is offered.

A reviewer sees the reason and priority alongside other cases awaiting a decision.

Accepting assigns the case to a reviewer. Automation remains paused.

Corrections are exportable for later evaluation. A single correction cannot rewrite production weights.

The audit trail records policy decisions, model settings and timing. Failed events can be replayed from recovery.

The benchmark covers 63 cases and seven evidence fields. Compare the direct model contribution with final accuracy.

Look at Hot recall first. A missed sale can be more costly than an extra review.

These are small synthetic samples. A production pilot needs independent labels and measured conversion.

FastAPI controls actions. SQLite and PostgreSQL both passed the workflow tests, including STOP during inference.

Signed Instagram intake and Google Meet are opt-in. Both need verification with real provider accounts before launch.