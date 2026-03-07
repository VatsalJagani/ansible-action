# Action Contract (Draft)

This contract is for pre-v1 releases and will be stabilized before `v1.0.0`.

## Token Resolution Precedence

For repo access, resolve in this order:
1. specific token input (`automation_token` / `inventory_token`),
2. generic `github_token` input,
3. environment `GITHUB_TOKEN`.

Fail with explicit message if no valid token is available for private repository access.

## Required Behaviors

1. Stream `ansible-playbook` stdout/stderr live to job logs.
2. Redact sensitive values from logs and summary.
3. Always publish summary (success/failure).
4. Always emit machine-readable recap artifact when parser can run.
5. Cleanup temp vault files regardless of run result.
6. Git network clone/fetch operations retry with exponential backoff on transient errors.
7. Failure runs include categorized reason and remediation hint in outputs and summary.

## Failure Output Fields

When a run fails, action outputs include the following fields:

- `failure_category`: high-level failure type classification.
- `failure_reason`: concise failure reason.
- `failure_hint`: remediation guidance.
- `first_failed_task`: first failed task name when available.

