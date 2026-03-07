# Action Contract (Draft)

This contract is for pre-v1 releases and will be stabilized before `v1.0.0`.

## Inputs

| Input | Required | Default | Description |
|---|---:|---|---|
| `execution_mode` | No | `run_playbook` | Execution mode: `install_or_upgrade_ansible`, `run_playbook`, or `run_ad_hoc_command`. |
| `working_directory` | No | `.` | Base working directory for execution. |
| `ansible_version` | No | `latest` | Selected package version (`latest` or explicit version), used by install mode. |
| `ansible_install_type` | No | `core` | Package flavor to install: `core` (`ansible-core`) or `full` (`ansible`). |
| `python_version` | No | `3.11` | Python version for runtime setup. |
| `automation_repo` | No | runtime default: `${{ github.repository }}` | Owner/repo containing Ansible roles and playbooks. |
| `automation_ref` | No | runtime default: `${{ github.ref_name }}` | Git ref for automation repo. |
| `automation_token` | No | - | Optional token for automation repo checkout. Falls back to `github_token`/`GITHUB_TOKEN`. |
| `inventory_repo` | No | runtime default: `${{ github.repository }}` | Owner/repo for inventory and environment vars. |
| `inventory_ref` | No | runtime default: `${{ github.ref_name }}` | Git ref for inventory repo. |
| `inventory_token` | No | - | Optional token for inventory repo checkout. Falls back to `github_token`/`GITHUB_TOKEN`. |
| `playbook_path` | No | - | Path to the playbook inside automation repo; required for `execution_mode=run_playbook`. |
| `inventory_path` | No | - | Inventory path inside inventory repo; required for `run_playbook` and `run_ad_hoc_command`. |
| `host_pattern` | No | - | Unified host targeting input: playbook mode uses it as `-l` and ad-hoc mode uses it as host pattern (required for `run_ad_hoc_command`). |
| `ad_hoc_module` | No | - | Module name for ad-hoc mode (`shell`, `command`, `ping`, etc.). Defaults to `shell` at runtime. |
| `ad_hoc_module_args` | No | - | Module arguments for ad-hoc mode (for example `uname -a`). |
| `check_mode` | No | `false` | Run with `--check`. Recommended true for PR validation. |
| `enforce_check_mode_on_pr` | No | `true` | If true, PR runs fail when `check_mode` is false. |
| `tags` | No | - | Comma-separated tags for `--tags`. |
| `skip_tags` | No | - | Comma-separated tags for `--skip-tags`. |
| `verbosity` | No | `1` | 0..4 mapped to `-v` options. |
| `extra_vars` | No | - | Extra vars YAML/JSON or `key=value` pairs. |
| `extra_vars_file` | No | - | Extra vars file path from inventory repo. |
| `diff_mode` | No | `false` | Run with `--diff`. |
| `become` | No | `false` | Run with `--become`. |
| `become_user` | No | - | User for `--become-user`. |
| `forks` | No | `5` | Parallel forks (`--forks`). |
| `timeout` | No | `10` | SSH timeout in seconds (`--timeout`). |
| `start_at_task` | No | - | Start from task name (`--start-at-task`). |
| `ansible_config_path` | No | - | Sets `ANSIBLE_CONFIG` for runtime execution. |
| `vault_password_secret_env` | No | - | Env var name that holds vault password secret. |
| `github_token` | No | - | Optional user-provided GitHub token; fallback is default `GITHUB_TOKEN`. |
| `ca_bundle_path` | No | - | Optional CA bundle path for enterprise TLS. |
| `artifact_name` | No | `ansible-run-artifacts` | Artifact bundle name for logs/JSON outputs. |

## Output Variables

| Output | Description |
|---|---|
| `status` | `success` or `failure`. |
| `exit_code` | Process exit code from `ansible-playbook`. |
| `changed` | Number of changed hosts/tasks from recap. |
| `failed` | Number of failed hosts/tasks from recap. |
| `unreachable` | Number of unreachable hosts from recap. |
| `ok` | Number of ok hosts/tasks from recap. |
| `skipped` | Number of skipped hosts/tasks from recap. |
| `rescued` | Number of rescued hosts/tasks from recap. |
| `ignored` | Number of ignored hosts/tasks from recap. |
| `play_recap_json` | Path to generated JSON recap file. |
| `summary_path` | Path to generated markdown summary file. |
| `log_path` | Path to raw ansible log file. |
| `automation_repo_resolved_ref` | Final resolved automation ref/sha. |
| `inventory_repo_resolved_ref` | Final resolved inventory ref/sha. |
| `automation_fetch_attempts` | Total git command attempts used during automation repo fetch. |
| `automation_fetch_retries` | Total retries consumed during automation repo fetch. |
| `automation_fetch_elapsed_ms` | Elapsed milliseconds for automation repo fetch operations. |
| `inventory_fetch_attempts` | Total git command attempts used during inventory repo fetch. |
| `inventory_fetch_retries` | Total retries consumed during inventory repo fetch. |
| `inventory_fetch_elapsed_ms` | Elapsed milliseconds for inventory repo fetch operations. |
| `failure_category` | `none` on success, otherwise classified category (`configuration`, `connectivity`, `authentication`, `syntax`, `dependency`, `timeout`, `execution`, `runtime`). |
| `failure_reason` | Short failure reason summary. |
| `failure_hint` | Suggested remediation hint. |
| `first_failed_task` | First failed Ansible task name when detectable. |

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

## Conditional Input Dependencies

- `execution_mode=install_or_upgrade_ansible`
	- No playbook/ad-hoc inputs are required.
- `execution_mode=run_playbook`
	- Requires: `playbook_path`, `inventory_path`.
	- Rejects: `ad_hoc_module`, `ad_hoc_module_args`.
- `execution_mode=run_ad_hoc_command`
	- Requires: `inventory_path`, `host_pattern`.
	- Rejects: `playbook_path`, `start_at_task`, `tags`, `skip_tags`.
