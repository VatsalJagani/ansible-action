# Developer Notes

Internal references for maintaining the Ansible action.

## Contract (pre-v1)

- Python baseline: 3.11+.
- Token resolution precedence for repo access: `automation_token` / `inventory_token` → `github_token` → `GITHUB_TOKEN`.
- Even when `automation_repo` / `inventory_repo` default to current workflow repository, recommend explicit `automation_token` / `inventory_token` (for example `${{ secrets.GITHUB_TOKEN }}`) because runtime uses direct clone operations.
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

## Resolved Decisions (2026-03-07)

1. Reusable workflow is optional for user repositories and remains documented as an available pattern.
2. Verbosity default follows Ansible default behavior (`0` in action inputs, no extra `-v`).
3. Summary redaction includes sensitive key-pattern assignments (for example `password`, `token`, `api_key`, `secret`).
4. Parser behavior keeps emitting partial recap outputs when Ansible exits early.
5. Sparse checkout is not required for v0.x.

## Resolved Decisions (2026-03-08)

1. Special logging uses `SUMMARIZE:` marker pattern (case-sensitive, uppercase).
2. Special logs are captured from any output line and displayed in dedicated summary section.
3. Special log messages automatically redacted using same sensitive-pattern logic as command/input redaction.
4. No line number references shown in summary (simplified display for end users).
