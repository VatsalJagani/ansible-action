# Detailed Project Plan

## 1) Objectives

### Primary Objective
Build a reliable Python-based GitHub Action that executes Ansible playbooks from GitHub workflows, with secure credential handling and excellent execution visibility.

### Non-Goals (v0.x)
- Multi-playbook orchestration in a single action run.
- Windows runner support.
- Advanced `vault-id` plugins/scripts.

## 2) Architecture and Boundaries

### Components
1. **Action Runtime (this repo)**
   - Input validation, dependency installation, playbook execution, summaries, output variables.
2. **Ansible Automation Repo**
   - Playbooks, roles, and domain-specific automation logic.
3. **User Environment Repo(s)**
   - Inventory and env-specific vars.
4. **GitHub Actions Infrastructure**
   - GitHub-hosted Ubuntu and self-hosted Linux runners.

### Integration Contracts
- Action receives `automation_repo` + `automation_ref` for automation source.
- Action receives `inventory_repo` + `inventory_ref` + `inventory_path` for inventory source.
- Action executes exactly one requested playbook per run.

## 3) Functional Requirements

1. Install `ansible-core` with user-selectable version (`latest` default).
2. Execute a single playbook with streamed logs in real time.
3. Support host targeting via Ansible `-l` (`limit_hosts` input).
4. Generate rich GitHub Step Summary including:
   - Inputs snapshot (safe fields only),
   - Environment metadata,
   - Command and options used,
   - Play recap stats,
   - Failure section with task context,
   - Artifact links.
5. Support credentials via:
   - Standard GitHub secrets/env vars,
   - Ansible Vault encrypted vars/files using vault password from secret.
6. Support both default `GITHUB_TOKEN` and user-provided token.
7. Enforce PR check-mode policy when configured.
8. Publish structured outputs and machine-readable artifacts.

## 4) Non-Functional Requirements

- Linux runner compatibility (GitHub-hosted + self-hosted).
- Deterministic behavior and explicit validation errors.
- Backward-compatible action interface from `v1.0.0`.
- Test coverage: unit + integration + action E2E workflow.
- Release automation using `release-please`.

## 5) Delivery Phases

## Phase A: Foundation (v0.1.0)

### Scope
- Input parsing/validation module.
- Ansible install and version resolution.
- Repo checkout/access logic for automation + inventory repos.
- Playbook run with log streaming.
- Basic summary and outputs.
- Unit tests for inputs, vault handling, summary renderer.

### Exit Criteria
- Action successfully runs a sample playbook in CI.
- Summary and core outputs are generated on success/failure.

## Phase B: Reliability and UX (v0.2.x - v0.4.x)

### Scope
- Strong failure classification and remediation hints in summary.
- JSON recap parser + artifact bundle.
- PR check-mode enforcement and guardrails.
- Reusable workflow wrapper for easier user adoption.
- Compatibility matrix documentation.

### Exit Criteria
- Stable behavior across at least 2 ansible-core versions.
- Integration tests validate fail/changed/no-change scenarios.

## Phase C: v1 Readiness (v0.5.x - v0.9.x)

### Scope
- Finalize input/output schema.
- Add deprecation policy and contract tests.
- Harden security docs and token guidance.
- Improve examples for common Ansible operations.

### Exit Criteria
- Interface freeze announcement.
- Contract tests ensure no accidental breaking changes.

## Phase D: v1.0.0

### Scope
- Backward compatibility commitment starts.
- Stable docs and migration notes from v0.x.

### Exit Criteria
- Release-please generated v1.0.0 with complete release notes.
- Publicly documented support policy.

## 6) Work Breakdown Structure (Implementation)

1. **Bootstrap**
   - `pyproject.toml`, package layout, lint/type/test tools.
2. **Action Interface**
   - `action.yml`, input/output schema, defaults.
3. **Runtime Core**
   - token resolver, repo fetcher, ansible installer, process runner.
4. **Credential Handlers**
   - vault password temp file lifecycle and cleanup.
5. **Summary/Artifacts**
   - markdown summary generator + JSON output writing.
6. **CI and Release**
   - test workflow, E2E workflow, `release-please` workflow.
7. **Documentation**
   - usage examples, security, versioning policy.

## 7) Risks and Mitigations

- **Ansible/Python compatibility drift**
  - Mitigation: matrix tests for key Python/Ansible combinations.
- **Cross-repo permission failures**
  - Mitigation: clear token precedence and validation errors.
- **Self-hosted environment variance**
  - Mitigation: explicit preflight checks and proxy/CA options.
- **Leaking secrets in logs**
  - Mitigation: masking + strict redaction + never echo vault password.

## 8) Open Design Questions (Next Round)

1. Minimum Python version to support (`3.10` vs `3.11`).
2. Whether to fail when selected `ansible_version` is unavailable or fallback to latest.
3. Artifact retention duration default (e.g., 14 vs 30 days).
4. Optional support for ansible config path input in v0.x.
5. Required default verbosity level for normal runs.
