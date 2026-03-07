# Developer Notes

Internal references for maintaining the Ansible action.

## Contract (pre-v1)

- Python baseline: 3.11+.
- Token resolution precedence for repo access: `automation_token` / `inventory_token` → `github_token` → `GITHUB_TOKEN`; fail explicitly when nothing valid is provided for private repos.
- Required behaviors: live stdout/stderr streaming, secret redaction, summary generation on success/failure, recap artifact emission when parsable, vault temp file cleanup, git fetch retry with backoff, and failure classification with remediation hints.
- Failure output fields: `failure_category`, `failure_reason`, `failure_hint`, `first_failed_task`.

## Repository Blueprint

```
.github/workflows/ci.yml
.github/workflows/e2e-action.yml
.github/workflows/reusable-run-playbook.yml
.github/workflows/release-please.yml
src/ansible_action/
tests/{unit,integration,contract,fixtures}
DEV.md
README.md
CHANGELOG.md
action.yml
pyproject.toml
```

## Project Plan (condensed)

- Objective: reliable Python GitHub Action for Ansible with secure credential handling and strong observability.
- Scope guardrails (v0.x): Linux runners only, one playbook per run, password-only vault support, no Windows.
- Delivery focus:
  - v0.1: input parsing, repo fetch, Ansible install/run, summaries/outputs, core tests.
  - v0.2+: failure classification, recap artifacts, retry/backoff, reusable workflow.
  - v1 readiness: interface freeze, compatibility policy, docs hardening.

## Implementation Backlog (high level)

- P0: finalized action contract, runtime orchestration, repo fetch, Ansible install/execute, vault handling, summaries/outputs, CI + README examples.
- P1: integration tests, E2E workflow, fetch retry hardening, summary task highlights, reusable workflow wrapper.
- P2: interface freeze/deprecations, compatibility matrix, contract tests, migration notes.
- Special logging from Ansible playbook: document patterns, examples, and summary integration.

## Open Questions

1. Should Ansible version installation fail hard or fall back to `latest`?
2. Keep default verbosity at `1` or lower to `0` for quieter logs?
3. Artifact retention target (14 vs 30 days)?
4. Should reusable workflow be the default entry point for user repos?
5. Is sparse checkout needed for large inventory repos in v0.x?
6. What exact sensitive key patterns should be redacted in summaries?
7. Should parser emit partial outputs when ansible exits early, or fail output generation?
8. Should proxy/CA guidance remain env-var-only or grow explicit inputs?
9. Preferred release cadence during v0.x hardening?
