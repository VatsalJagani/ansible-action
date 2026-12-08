# ansible-action

GitHub Action for Ansible install, upgrade, playbook runs, and ad-hoc execution.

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
- **Special logging**: Capture custom messages from playbooks for GitHub summary (see [SPECIAL_LOGGING.md](docs/SPECIAL_LOGGING.md)).

## Runner Support

- GitHub-hosted: Ubuntu runners
- Self-hosted: Linux runners
- Not in scope: Windows runners

## Self-Hosted Runner Setup (Linux Server, Manual Registration)

Use this flow when you want to register a Linux server as a GitHub self-hosted runner.

Run setup as a dedicated non-root runner user (for example `runner`) with a home directory like `/home/runner`.

### Configure Runner Manually

1. In GitHub, go to repository (or organization) runner setup:
`Settings -> Actions -> Runners -> New self-hosted runner`

OR Organization level runner setup: `Organization Settings -> Actions -> Runners -> New self-hosted runner`

2. Choose `Linux` and your server architecture (`x64` or `ARM64`), then copy the setup commands from GitHub.

3. On your Linux server, run the copied commands (`mkdir`, `curl`, `tar`, `./config.sh`, `./run.sh`) as the runner user.

If you used the wrong architecture package or did something wrong, clean and retry with the matching commands:

```bash
cd /home/runner
rm -rf actions-runner
mkdir actions-runner && cd actions-runner
# then run architecture-matching commands from GitHub UI
```

### Troubleshooting: Installed In Workflow, Missing In Shell

Install mode can succeed in workflow logs while `python`/`ansible` are not directly available in your manual shell because the workflow uses the runner toolcache path (`/home/runner/actions-runner/_work/_tool/...`) and job-specific environment.

To use the latest toolcache Python/Ansible in an interactive shell:

```bash
TOOL=$(ls -d /home/runner/actions-runner/_work/_tool/Python/*/arm64 | sort -V | tail -n 1)
export PATH="$TOOL/bin:$PATH"
export LD_LIBRARY_PATH="$TOOL/lib:${LD_LIBRARY_PATH:-}"

python --version
ansible --version
```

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
6. Apply mandatory PR check-mode gate when configured.
7. Execute `ansible-playbook` with streamed logs to GitHub Action output.
8. Parse play recap and publish:
   - Rich GitHub Step Summary.
   - JSON artifacts.
   - Important outputs as action output variables.

## Usage Notes

- GitHub workflow inputs are static; keep optional fields in the UI and let this action's runtime validation enforce mode-specific requirements. A `workflow_dispatch` choice for `execution_mode` keeps the form tidy.
- Default package install uses `ansible_install_type: core` and `ansible_version: latest`; switch `ansible_install_type` to `full` when you need the meta `ansible` package or pin `ansible_version` to a specific release.
- Automation and inventory repo/ref inputs default to the current workflow repository and ref when omitted.
- This action performs its own `git clone` calls, so pass explicit `automation_token` and/or `inventory_token` even when those repos default to the current workflow repository (for example `${{ secrets.GITHUB_TOKEN }}`).
- Playbook runs map to `ansible-playbook -i <inventory_path> <playbook_path>`, and ad-hoc runs map to `ansible <host_pattern> -i <inventory_path> -m <module> [-a <module_args>]` plus selected options.
- Uploaded artifacts use a default retention of 14 days.

### Security Defaults
- Linux-only runners for v0.x/v1 baseline.
- Supports both explicit `${{ secrets.GITHUB_TOKEN }}` and user-provided repo tokens.
- Short-lived temp files for vault password; delete after run.
- Support enterprise networking via standard proxy env (`HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY`) and optional CA bundle input.

## Workflow Permissions and Cross-Repo Access

Use `permissions: contents: read` as the baseline for workflows that call this action.

This action fetches repositories with direct `git clone` into temporary directories. To avoid authentication surprises, pass explicit `automation_token` and `inventory_token` for repositories used in the run, including when `automation_repo` or `inventory_repo` are omitted and default to the current workflow repository.

Recommended explicit configuration for same-repo defaults:

- `automation_token: ${{ secrets.GITHUB_TOKEN }}`
- `inventory_token: ${{ secrets.GITHUB_TOKEN }}`

If `automation_repo` is private, repository Actions access settings are still important for sharing actions/workflows, but git clone access for this runner typically requires an explicit token (`automation_token`, `inventory_token`, or `github_token`) with read access to the target repository.

For private cross-repo access, prefer a fine-grained PAT with only the required repository permissions (or a GitHub App installation token) instead of relying only on the default `GITHUB_TOKEN`.

Recommended fine-grained PAT setup (least privilege):

- Repository access: `Only select repositories` and include just the private `automation_repo` and/or `inventory_repo` used by this workflow.
- Repository permissions: `Contents: Read-only` (required for clone/fetch).
- Repository permissions: `Metadata: Read-only` (typically granted automatically for fine-grained PATs).
- No additional repository permissions are required for this action's repository checkout behavior.

For same-owner private repository setups, configure the automation repository access policy:

- `Settings` -> `Actions` -> `General` -> `Access`
- Select `Accessible from repositories owned by <owner>` (or the equivalent organization policy).

Token resolution follows this order:

- Automation repo: `automation_token` -> `github_token` -> environment `GITHUB_TOKEN`.
- Inventory repo: `inventory_token` -> `github_token` -> environment `GITHUB_TOKEN`.

Use explicit `automation_token` and/or `inventory_token` when repositories are private, outside allowed access scope, in a different org/user boundary, or require credentials with different permissions.

If `automation_repo` and/or `inventory_repo` are omitted, they default to the current workflow repository; token guidance still applies because the runtime performs independent clone operations.

Reference: the official `actions/checkout` guidance for "Checkout multiple repos (private)" states that `${{ github.token }}` is scoped to the current repository and a dedicated token is required for a different private repository.

## Example Workflow Templates

For the common setup where:

- `automation_repo` is a separate repository, and
- the current workflow repository acts as `inventory_repo`,

use these templates with minimal required configuration:

- Install/upgrade only: [`docs/examples/ansible-install-or-upgrade.yml`](docs/examples/ansible-install-or-upgrade.yml)
- Run ad-hoc command: [`docs/examples/ansible-run-ad-hoc-command.yml`](docs/examples/ansible-run-ad-hoc-command.yml)
- Run playbook: [`docs/examples/ansible-run-playbook.yml`](docs/examples/ansible-run-playbook.yml)


## Action Inputs

| Input | Required | Default | Description |
|---|---:|---|---|
| `execution_mode` | No | `run_playbook` | Execution mode (install_or_upgrade_ansible, run_playbook, run_ad_hoc_command). |
| `working_directory` | No | `.` | Working directory inside automation repo. |
| `ansible_version` | No | `latest` | Ansible package version selector (latest or explicit version). |
| `ansible_install_type` | No | `core` | Ansible package to install (core or full). |
| `python_version` | No | `3.11` | Python version used by setup-python. |
| `automation_repo` | No | - | Owner/repo containing Ansible roles and playbooks (defaults to current workflow repository when omitted). |
| `automation_ref` | No | - | Git ref for automation repo (defaults to current workflow ref when omitted). |
| `automation_token` | No | - | Token for automation repo checkout; when automation_repo defaults to current workflow repository, pass an explicit token (for example secrets.GITHUB_TOKEN). |
| `inventory_repo` | No | - | Owner/repo containing inventory and environment vars (defaults to current workflow repository when omitted). |
| `inventory_ref` | No | - | Git ref for inventory repo (defaults to current workflow ref when omitted). |
| `inventory_token` | No | - | Token for inventory repo checkout; when inventory_repo defaults to current workflow repository, pass an explicit token (for example secrets.GITHUB_TOKEN). |
| `playbook_path` | No | - | Playbook path inside automation repo (required for execution_mode=run_playbook). |
| `inventory_path` | No | - | Inventory path inside inventory repo (required for run_playbook and run_ad_hoc_command). |
| `host_pattern` | No | - | Host targeting pattern (`-l` for playbook mode; positional host pattern for ad-hoc mode). |
| `ad_hoc_module` | No | - | Ansible ad-hoc module name for command mode (default shell). |
| `ad_hoc_module_args` | No | - | Module arguments for ad-hoc command mode (for example uname -a). |
| `check_mode` | No | `false` | Run ansible in check mode. |
| `enforce_check_mode_on_pr` | No | `true` | Fail PR run if check_mode is false. |
| `tags` | No | - | Comma-separated ansible tags. |
| `skip_tags` | No | - | Comma-separated ansible skip-tags. |
| `verbosity` | No | `0` | Verbosity level 0..4. |
| `extra_vars` | No | - | Extra vars YAML/JSON or key=value list. |
| `extra_vars_file` | No | - | Extra vars file path in inventory repo. |
| `diff_mode` | No | `false` | Run ansible with --diff. |
| `become` | No | `false` | Run tasks with privilege escalation (--become). |
| `become_user` | No | - | User to become with --become-user. |
| `forks` | No | `5` | Number of parallel forks (--forks). |
| `timeout` | No | `10` | SSH timeout in seconds (`--timeout`). |
| `start_at_task` | No | - | Start execution at specific task name (--start-at-task). |
| `ansible_config_path` | No | - | Optional ANSIBLE_CONFIG path for runtime. |
| `vault_password_secret_env` | No | - | Env var name that contains ansible vault password. |
| `github_token` | No | - | Optional generic token; defaults to GITHUB_TOKEN. |
| `ca_bundle_path` | No | - | Optional CA bundle path for enterprise TLS. |
| `artifact_name` | No | `ansible-run-artifacts` | Name for uploaded action artifacts. |


## Conditional Input Dependencies

- `execution_mode=install_or_upgrade_ansible`
	- No playbook/ad-hoc inputs are required.
- `execution_mode=run_playbook`
	- Requires: `playbook_path`, `inventory_path`.
	- Rejects: `ad_hoc_module`, `ad_hoc_module_args`.
- `execution_mode=run_ad_hoc_command`
	- Requires: `inventory_path`, `host_pattern`.
	- Rejects: `playbook_path`, `start_at_task`, `tags`, `skip_tags`.


## Action Output Variables

| Output | Description |
|---|---|
| `status` | success or failure |
| `exit_code` | ansible-playbook process exit code |
| `changed` | changed total from play recap |
| `failed` | failed total from play recap |
| `unreachable` | unreachable total from play recap |
| `ok` | ok total from play recap |
| `skipped` | skipped total from play recap |
| `rescued` | rescued total from play recap |
| `ignored` | ignored total from play recap |
| `play_recap_json` | path to recap json file |
| `summary_path` | path to markdown summary file |
| `log_path` | path to raw ansible log |
| `automation_repo_resolved_ref` | resolved automation commit sha |
| `inventory_repo_resolved_ref` | resolved inventory commit sha |
| `automation_fetch_attempts` | total git command attempts used to fetch automation repository |
| `automation_fetch_retries` | total retries consumed during automation repository fetch |
| `automation_fetch_elapsed_ms` | elapsed milliseconds spent fetching automation repository |
| `inventory_fetch_attempts` | total git command attempts used to fetch inventory repository |
| `inventory_fetch_retries` | total retries consumed during inventory repository fetch |
| `inventory_fetch_elapsed_ms` | elapsed milliseconds spent fetching inventory repository |
| `failure_category` | classified failure category (none on success) |
| `failure_reason` | failure reason summary |
| `failure_hint` | remediation hint for failures |
| `first_failed_task` | first failed ansible task when detectable |

## Output Behavior by Execution Mode

- `run_playbook` and `run_ad_hoc_command`: recap fields (`ok`, `changed`, `failed`, etc.) are populated from parsed command output when available.
- `install_or_upgrade_ansible`: no playbook/ad-hoc run occurs, so recap counters remain `0` and resolved refs remain `n/a`.
- On successful install-only runs, `status=success`, `exit_code=0`, and `failure_category=none`.


## Common User Needs and Supported Inputs

| User Need | Ansible CLI | Action Input |
|---|---|---|
| Run playbook against specific inventory | `-i inventory/hosts.yml` | `execution_mode=run_playbook` + `inventory_path` |
| Limit/target hosts | `-l web` or ad-hoc host selector | `host_pattern` |
| Run only selected tags | `--tags deploy` | `tags` |
| Skip specific tags | `--skip-tags dangerous` | `skip_tags` |
| Preview changes | `--check` | `check_mode` |
| Show config diffs | `--diff` | `diff_mode` |
| Run with sudo/become | `--become` | `become` |
| Become explicit user | `--become-user root` | `become_user` |
| Increase parallelism | `--forks 20` | `forks` |
| Tune SSH timeout | `--timeout 45` | `timeout` |
| Resume from a task | `--start-at-task "Configure app"` | `start_at_task` |
| Pass inline vars | `-e key=value` | `extra_vars` |
| Pass vars file | `-e @vars.yml` | `extra_vars_file` |
| Use custom ansible config | `ANSIBLE_CONFIG=/path/ansible.cfg` | `ansible_config_path` |
| Use vault password file | `--vault-password-file ...` | `vault_password_secret_env` |
| Install/upgrade Ansible only | `pip install ...` | `execution_mode: install_or_upgrade_ansible` |
| Run playbook only (skip install) | `ansible-playbook ...` | `execution_mode: run_playbook` |
| Run ad-hoc command | `ansible all -m shell -a ...` | `execution_mode: run_ad_hoc_command` |
| Set ad-hoc host scope | `ansible <pattern> ...` | `host_pattern` |
| Set ad-hoc module | `-m shell` | `ad_hoc_module` |
| Set ad-hoc module args | `-a "uname -a"` | `ad_hoc_module_args` |
| Select package flavor | install `ansible-core`/`ansible` | `ansible_install_type` |
| Pin package version | `pip install <package>==X.Y.Z` | `ansible_version` |

## Execution Modes

- `install_or_upgrade_ansible`: installs/upgrades selected package and exits without running playbook.
- `run_playbook`: runs `ansible-playbook` using runner-installed Ansible and skips install step.
- `run_ad_hoc_command`: runs `ansible` ad-hoc command (`host pattern + module + args`) and skips install step.

## Current Release Strategy
- A release starts when the maintainer runs the Prepare release workflow with the new version. It opens a release PR that sets the version in the examples below and in `pyproject.toml`, and turns the Unreleased notes in [CHANGELOG.md](CHANGELOG.md) into that version's section. After that PR is merged, the maintainer runs the Release workflow, which tags `vX.Y.Z` and publishes the GitHub release with those notes. See "Releasing" in [DEV.md](DEV.md).
- Pin a release tag (`@vX.Y.Z`) or its full commit SHA. While the version is `0.x`, a minor release can change inputs or outputs.
- Enforce backward compatibility for inputs/outputs from `v1.0.0` onward.

## Developer Documentation
- Maintainer notes, contract details, backlog, and open questions: [DEV.md](DEV.md)
- Special logging patterns for custom playbook messages: [SPECIAL_LOGGING.md](docs/SPECIAL_LOGGING.md)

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
    runs-on: [self-hosted, linux]
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@v4

      - name: Run Ansible automation
        uses: VatsalJagani/ansible-action@v0.4.2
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

## Reusable Workflow Example (Optional)

You can call the reusable workflow if you prefer workflow composition over calling the action directly.
The direct workflow examples in this README use on-prem runners (`[self-hosted, linux]`).

```yaml
name: Ansible Deploy with PAT

on:
  workflow_dispatch:

jobs:
  run-playbook:
    uses: VatsalJagani/ansible-action/.github/workflows/reusable-run-playbook.yml@v0.4.2
    with:
      automation_repo: your-org/ansible-automation
      automation_ref: main
      inventory_repo: my-org/ansible-env-config
      inventory_ref: main
      playbook_path: playbooks/deploy.yml
      inventory_path: inventory/prod/hosts.yml
      check_mode: false
      host_pattern: "web"
      verbosity: "2"
    secrets:
      action_github_token: ${{ secrets.GITHUB_TOKEN }}
      automation_token: ${{ secrets.ANSIBLE_AUTOMATION_REPO_TOKEN }}
      inventory_token: ${{ secrets.ANSIBLE_ENV_REPO_TOKEN }}
      ansible_vault_password: ${{ secrets.ANSIBLE_VAULT_PASSWORD }}
```

## Splunk-Specific Example

Use this same runner for Splunk automation by pointing `automation_repo` to your Splunk playbook repository.

```yaml
name: Splunk Deploy

on:
  workflow_dispatch:

jobs:
  run-playbook:
    runs-on: [self-hosted, linux]
    permissions:
      contents: read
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
- GitHub Summary generation with emoji/badge-enhanced visual status and key recap stats.
- Artifact upload of summary, raw logs, and recap JSON.
- Credential model with token precedence and vault password-file mode.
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
- Runtime package: [src/ansible_action](src/ansible_action)
- Test workflows: [.github/workflows/ci.yml](.github/workflows/ci.yml), [.github/workflows/e2e-action.yml](.github/workflows/e2e-action.yml)
- Release automation: [.github/workflows/prepare-release.yml](.github/workflows/prepare-release.yml), [.github/workflows/release.yml](.github/workflows/release.yml), [.github/scripts/release.py](.github/scripts/release.py)
- Reusable workflow: [.github/workflows/reusable-run-playbook.yml](.github/workflows/reusable-run-playbook.yml)
- Unit/integration tests: [tests](tests)
