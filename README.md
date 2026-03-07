# GitHub Action Ansible Runner

Custom GitHub Action (Python-based) to run generic Ansible automation from GitHub Actions with strong summaries, secure credential handling, and support for both GitHub-hosted Linux and self-hosted Linux runners.

This repository contains the action runner implementation and release automation.
Ansible roles/playbooks and environment inventory remain in separate repositories.

## Purpose

This action is an open-source Ansible runner for CI/CD pipelines. It focuses on reliable Ansible execution, strong observability, and stable contract-driven behavior rather than domain-specific playbook logic.

## Key Features

- Supports explicit execution modes via `execution_mode`:
  - `install_or_upgrade_ansible`
  - `run_playbook`
  - `run_ad_hoc_command`
- Runs playbook and ad-hoc Ansible commands with live log streaming.
- Supports split repository model:
  - one repo for automation content (roles/playbooks),
  - one repo for environment inventory/vars.
- Supports GitHub-hosted Ubuntu and Linux self-hosted runners.
- Supports both `GITHUB_TOKEN` and user-provided repo tokens.
- Supports vault-password mode using GitHub Secrets.
- Produces rich GitHub Step Summary + machine-readable recap outputs.

## Runner Support

- GitHub-hosted: Ubuntu runners
- Self-hosted: Linux runners
- Not in scope: Windows runners

## Baseline Architecture

### Repository Model
- **Action repo (this repo):** Python action orchestration, validations, summaries, release/versioning, CI tests.
- **Ansible automation repo (separate):** roles/playbooks/automation logic.
- **User environment repo(s):** inventory, group vars, host vars, environment-specific data; invokes this action.

### Runtime Flow
1. Resolve and validate action inputs.
2. Checkout/copy Ansible automation repository at requested ref.
3. Resolve inventory source (current repo or dedicated inventory repo + ref).
4. Execute selected `execution_mode`:
  - install/upgrade Ansible package only,
  - run playbook,
  - run ad-hoc command (`ansible` module mode).
5. Prepare credential mode:
   - GitHub secrets direct variables.
   - Ansible Vault password from GitHub Secret (password-only in v0.x).
6. Run pre-checks (optional): lint/syntax and mandatory PR check-mode gate.
7. Execute `ansible-playbook` with streamed logs to GitHub Action output.
8. Parse play recap and publish:
   - Rich GitHub Step Summary.
   - JSON artifacts.
   - Important outputs as action output variables.

### Security Defaults
- Linux-only runners for v0.x/v1 baseline.
- Allow both `GITHUB_TOKEN` (default internal access) and optional user-provided token.
- Short-lived temp files for vault password; delete after run.
- Support enterprise networking via standard proxy env (`HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY`) and optional CA bundle input.

## Current Release Strategy
- Start at `v0.1.0`.
- Use `release-please` for versioning and release notes.
- Enforce backward compatibility for inputs/outputs from `v1.0.0` onward.

## Documentation Map
- Detailed plan: [docs/PROJECT_PLAN.md](docs/PROJECT_PLAN.md)
- Action inputs/outputs contract: [docs/ACTION_CONTRACT.md](docs/ACTION_CONTRACT.md)
- Ansible usage guide: [docs/ANSIBLE_USAGE.md](docs/ANSIBLE_USAGE.md)
- Repo structure blueprint: [docs/REPO_STRUCTURE.md](docs/REPO_STRUCTURE.md)
- Prioritized implementation backlog: [docs/IMPLEMENTATION_BACKLOG.md](docs/IMPLEMENTATION_BACKLOG.md)
- Open decisions for next round: [docs/OPEN_QUESTIONS.md](docs/OPEN_QUESTIONS.md)

## Generic Example (User Repository)

```yaml
name: Ansible Deploy

on:
  workflow_dispatch:
    inputs:
      env:
        required: true
        type: choice
        options: [dev, prod]

jobs:
  run-playbook:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Run Ansible automation
        uses: your-org/github-action-ansible-runner@v0
        with:
          # defaults to current repository/ref when omitted
          playbook_path: playbooks/deploy.yml
          inventory_path: inventory/${{ github.event.inputs.env }}/hosts.yml
          diff_mode: true
          become: true
          become_user: root
          forks: "20"
          timeout: "30"
          execution_mode: run_playbook
          check_mode: ${{ github.ref != 'refs/heads/main' }}
          host_pattern: "app_servers"
          vault_password_secret_env: ANSIBLE_VAULT_PASSWORD
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          ANSIBLE_VAULT_PASSWORD: ${{ secrets.ANSIBLE_VAULT_PASSWORD }}
```

## Generic Custom Token Example (Private Cross-Repo Access)

```yaml
name: Ansible Deploy with PAT

on:
  workflow_dispatch:

jobs:
  run-playbook:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Run Ansible automation
        uses: your-org/github-action-ansible-runner@v0
        with:
          automation_repo: your-org/ansible-automation
          automation_ref: main
          automation_token: ${{ secrets.ANSIBLE_AUTOMATION_REPO_TOKEN }}
          inventory_repo: my-org/ansible-env-config
          inventory_ref: main
          inventory_token: ${{ secrets.ANSIBLE_ENV_REPO_TOKEN }}
          playbook_path: playbooks/deploy.yml
          inventory_path: inventory/prod/hosts.yml
          check_mode: false
          host_pattern: "web"
          verbosity: "2"
          vault_password_secret_env: ANSIBLE_VAULT_PASSWORD
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          ANSIBLE_VAULT_PASSWORD: ${{ secrets.ANSIBLE_VAULT_PASSWORD }}
```

## Splunk-Specific Example

Use this same runner for Splunk automation by pointing `automation_repo` to your Splunk playbook repository.

```yaml
name: Splunk Deploy

on:
  workflow_dispatch:

jobs:
  run-playbook:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Run Splunk automation
        uses: VatsalJagani/github-action-for-splunk-automation@v0
        with:
          automation_repo: VatsalJagani/splunk-ansible-automation
          automation_ref: main
          playbook_path: playbooks/upgrade.yml
          inventory_path: inventory/prod/hosts.yml
          host_pattern: "indexers"
          vault_password_secret_env: ANSIBLE_VAULT_PASSWORD
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          ANSIBLE_VAULT_PASSWORD: ${{ secrets.ANSIBLE_VAULT_PASSWORD }}
```

## v0.1.0 Implemented Capabilities

- Python action runtime with real-time ansible log streaming.
- Explicit mode-based execution: install/upgrade only, playbook run, and ad-hoc command run.
- Install mode supports package type `core` (`ansible-core`) or `full` (`ansible`) with version pinning.
- Inventory source from same repo or external `inventory_repo` + `inventory_ref`.
- Host targeting support (`host_pattern` -> ansible `-l` in playbook mode, host selector in ad-hoc mode).
- PR check-mode enforcement (`enforce_check_mode_on_pr`).
- GitHub Summary generation and output variables for key recap stats.
- Artifact upload of summary, raw logs, and recap JSON.
- Credential model with token precedence and vault password-file mode.

## v0.2 Hardening Enhancements

- Git clone/fetch transient failure retries with exponential backoff.
- Failure classification for actionable categories (`connectivity`, `authentication`, `syntax`, `dependency`, `timeout`, etc.).
- Step summary includes failure analysis and first failed task when detectable.
- Step summary includes repository fetch observability (attempts, retries, elapsed ms).
- Extended output contract for downstream automation:
  - `failure_category`, `failure_reason`, `failure_hint`, `first_failed_task`
- Extended fetch observability outputs:
  - `automation_fetch_attempts`, `automation_fetch_retries`, `automation_fetch_elapsed_ms`
  - `inventory_fetch_attempts`, `inventory_fetch_retries`, `inventory_fetch_elapsed_ms`
- Strict output contract test ensures `action.yml` outputs stay aligned with runtime contract.
- Snapshot-based contract tests now enforce stable output interface across runtime and `action.yml`.
- Snapshot-based input contract tests enforce stable input names/defaults across `action.yml` and runtime parser contract.

## Inputs and Outputs

Canonical contract is maintained in [docs/ACTION_CONTRACT.md](docs/ACTION_CONTRACT.md).

High-value outputs for downstream jobs:
- `status`, `exit_code`
- `changed`, `failed`, `unreachable`, `ok`, `skipped`, `rescued`, `ignored`
- `play_recap_json`, `summary_path`, `log_path`
- `automation_repo_resolved_ref`, `inventory_repo_resolved_ref`

Common operator-focused inputs:
- mode and workspace: `execution_mode`, `working_directory`
- install and runtime: `ansible_version`, `ansible_install_type`, `python_version`
- repository access: `automation_repo`, `automation_ref`, `automation_token`, `inventory_repo`, `inventory_ref`, `inventory_token`
- execution and targeting: `playbook_path`, `inventory_path`, `host_pattern`, `ad_hoc_module`, `ad_hoc_module_args`
- playbook and ansible options: `check_mode`, `enforce_check_mode_on_pr`, `tags`, `skip_tags`, `verbosity`, `extra_vars`, `extra_vars_file`, `diff_mode`, `become`, `become_user`, `forks`, `timeout`, `start_at_task`, `ansible_config_path`, `vault_password_secret_env`, `github_token`, `ca_bundle_path`, `artifact_name`

Input/output ordering in this README follows the same logical group order used in `action.yml`, runtime contracts, reusable workflows, and contract docs.

Default mode is `execution_mode: run_playbook`, which skips install/upgrade and uses runner Ansible. Use `install_or_upgrade_ansible` when you want package management only, and `run_ad_hoc_command` for non-playbook operations.

## Developer Commands

- Install dev dependencies: `make install`
- Run full validation: `make verify`
- Regenerate contract snapshots intentionally: `make update-snapshots`
- Verify snapshots are current (fails on stale snapshots): `make verify-snapshots`

When changing `action.yml` inputs or outputs:
1. update runtime contract constants (if needed),
2. run `make update-snapshots`,
3. run `make verify`.

CI also runs `make verify-snapshots` on every PR/push to ensure snapshot drift is caught early.

## Implemented Repository Files

- Action metadata: [action.yml](action.yml)
- Runtime package: [src/ansible_runner_action](src/ansible_runner_action)
- Test workflows: [.github/workflows/ci.yml](.github/workflows/ci.yml), [.github/workflows/e2e-action.yml](.github/workflows/e2e-action.yml)
- Release automation: [.github/workflows/release-please.yml](.github/workflows/release-please.yml)
- Reusable workflow: [.github/workflows/reusable-run-playbook.yml](.github/workflows/reusable-run-playbook.yml)
- Unit/integration tests: [tests](tests)