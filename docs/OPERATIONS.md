# Sandbox operations

Use synthetic data throughout. Start in offline mode. The core service never sends a message to a customer. Optional calendar creation and trace export do have external effects. Configure dedicated test accounts only.

## Before enabling any external adapter

1. Keep the application on loopback until authentication, TLS and an allowlisted reverse proxy are ready. Set independent random ADMIN_KEY and WEBHOOK_KEY values in the process environment. The current admin model is single-user. Do not share a browser session across users.
2. Put the CRM and recovery file on encrypted storage. The recovery store holds raw synthetic payloads for replay. Public logs must exclude headers, query strings, raw webhook bodies and credentials. Avoid logging the Meta verification challenge.
3. Keep seed and test workspaces separate from any persistent CRM. Set DB and RECOVERY to absolute paths for service use. For hosted PostgreSQL use a dedicated application role and schema. Verify the connection with TLS, restrict grants and snapshot the database before an upgrade.
4. Confirm the correct workspace, data-retention period and scope of any provider consent. No Meta app review, sandbox invitation or Langfuse project was exercised during local testing.

## Failure handling

| Symptom | Check | Recovery |
|---|---|---|
| Review reason is Extraction failure | Inspect trace attempt count, configured model and Ollama health | Restore inference and use Retry. Inspect recovered evidence, then resolve manually |
| CRM or adapter error | Check the recovery file and event reference. Confirm storage permissions and provider availability | Restore CRM first. Replay the same reference once. The transaction observes the original event key |
| Unconfirmed Google event | Search the sandbox calendar for an existing reservation. Verify token permissions and conferencing status | Replay with the same channel and event ID. The adapter looks up the existing event and requires a confirmed Meet URL |
| Conflicting identity | Compare the original channel records with verified identity evidence | Leave automation paused. Do not reassign identifiers without a documented manual review |
| Duplicate callback | Inspect source event ID and existing activity | An exact replay returns the previous lead. No new outreach is required |
| Reviewer disagreement | Export feedback from Review inbox | Run the offline threshold study. Check every missed Hot case on a separate sample |

If the CRM cannot be opened, the dashboard cannot list its leads. The independent queue persists on disk. Restore the CRM before using the UI to replay. A shared disk loss can affect both local stores. External retries must preserve event identifiers.

## Release checks

- Verify that the dashboard names the expected provider and database. POST only synthetic payloads from the sample directory.
- Run the complete clean CI job. Compare the dataset hash and the guarded case counts with the previous release.
- Review both message limits, explicit STOP and a STOP while inference is in progress. Disable intake if consent cannot be verified.
- For production, route provider calls through an outbox with per-lead locks and reconcile provider-side bookings. Calendar availability can change between the free/busy query and insertion. OAuth token refresh, revocation, individual access roles, formal retention and erasure workflows remain deployment work.

