# Copilot Instructions for This Repository

## Project Purpose
- This repo implements a **Python-based custom GitHub Action** that runs generic Ansible automation.
- It does **not** own Ansible roles/playbooks logic; that lives in a separate automation repo.
- Primary goals: reliable execution, secure credential handling, rich summaries, stable action contract.

## Core Concepts to Understand First
1. `action.yml` defines the external contract (inputs/outputs).
2. Runtime lives in `src/ansible_action/`.
3. Contract stability is enforced by snapshot tests in `tests/contract/`.
4. Linux runner support only (GitHub-hosted Ubuntu + self-hosted Linux).
5. One playbook per run; no multi-playbook orchestration.

## Most Important Files
- External contract: `action.yml`
- Runtime orchestrator: `src/ansible_action/main.py`
- Input contract: `src/ansible_action/inputs.py`
- Output contract: `src/ansible_action/outputs.py`
- Repo fetch + retry observability: `src/ansible_action/repo_fetch.py`
- Summary rendering: `src/ansible_action/summary.py`
- Failure classification: `src/ansible_action/failure_analysis.py`
- Contract snapshots: `tests/contract/action_inputs_snapshot.json`, `tests/contract/action_outputs_snapshot.json`
- Snapshot updater: `scripts/update_contract_snapshots.py`

## Change Rules
- If you change any input/output in `action.yml`, update runtime contract constants and run snapshot updater.
- If you change action inputs related to execution behavior, also update `.github/workflows/reusable-run-playbook.yml` so the reusable workflow stays aligned with `action.yml`.
- Keep action inputs and outputs in stable logical groups and order across all relevant files (`action.yml`, runtime input/output contracts in `src/`, reusable workflows, docs, README, tests/snapshots). Do not reorder casually.
- Always update `CHANGELOG.md` when changes affect user-visible behavior, UX, action defaults, outputs, or documentation-driven usage expectations.
- Never remove or rename v1-bound contract fields without explicit migration/deprecation plan.
- Keep secrets masked; never log tokens/vault passwords.
- Keep changes minimal and scoped; avoid unrelated refactors.

## Required Commands
Use these after every change:
1. `make verify`

If changing contract (`action.yml`, input/output constants):
1. `make update-snapshots`
2. `make verify`

Initial setup (once per environment):
1. `make install`

## Developer Workflow
1. Read `README.md`, `docs/ACTION_CONTRACT.md`, and `docs/ANSIBLE_USAGE.md` before coding.
2. Implement focused change in runtime and tests.
3. Update snapshots when contract changes.
4. Run `make verify` locally.
5. Ensure CI workflows still reflect behavior (`.github/workflows/*.yml`).
6. Update docs/changelog when behavior or contract changes.

## PR Checklist
- [ ] Contract changes intentional and reflected in snapshots.
- [ ] Unit/contract tests updated.
- [ ] `make verify` passes.
- [ ] README/docs updated if user-facing behavior changed.
- [ ] `CHANGELOG.md` updated for user-facing behavior changes.
- [ ] No secret leakage in logs or summaries.
