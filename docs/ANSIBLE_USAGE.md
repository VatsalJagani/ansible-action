# Ansible Usage Guide

This action is designed to cover common operator workflows for `ansible-playbook` execution inside GitHub Actions.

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

## Conditional Input Rules

- `execution_mode=install_or_upgrade_ansible`:
   - No playbook/ad-hoc input is required.
- `execution_mode=run_playbook`:
   - Required: `playbook_path`, `inventory_path`.
   - Invalid in this mode: `ad_hoc_module`, `ad_hoc_module_args`.
- `execution_mode=run_ad_hoc_command`:
   - Required: `inventory_path`, `host_pattern`.
   - Invalid in this mode: `playbook_path`, `start_at_task`, `tags`, `skip_tags`.

## GitHub UI Limitations

- Composite action inputs in `action.yml` do not support dynamic conditional UI fields.
- Recommended pattern:
   1. Expose a `workflow_dispatch` input as `type: choice` for `execution_mode` in the calling workflow.
   2. Keep all potential fields optional in the workflow UI.
   3. Rely on this action's runtime validation to enforce mode-specific requirements.
   4. Optionally split into separate wrapper workflows (`install`, `playbook`, `ad-hoc`) for cleaner user-facing forms.

## Ansible Package Selection

- Install mode uses `ansible_install_type` + `ansible_version`.
- Default package is `ansible_install_type: core` (`ansible-core`) with `ansible_version: latest`.
- Use `ansible_install_type: full` to install the full `ansible` meta-package when your playbooks rely on content bundled there.
- Optional explicit pinning is supported through `ansible_version` for both install types.

## Repository Split Model

The action supports a two-repository execution pattern:

1. **Automation Repository** (`automation_repo`, `automation_ref`)
   - Contains playbooks, roles, and Ansible automation logic.
2. **Inventory Repository** (`inventory_repo`, `inventory_ref`, `inventory_path`)
   - Contains inventory, group vars, and host vars.

Defaults for `automation_repo`, `automation_ref`, `inventory_repo`, and `inventory_ref` resolve to the current workflow repository and current ref when omitted.

## Typical Command Shape

For playbook mode, the action builds a command similar to:

```bash
ansible-playbook -i <inventory_path> <playbook_path> [options]
```

For ad-hoc mode, the action builds a command similar to:

```bash
ansible <host_pattern> -i <inventory_path> -m <module> [-a <module_args>] [options]
```

Where options are added from action inputs (`check_mode`, `diff_mode`, `host_pattern`, `tags`, `skip_tags`, `become`, `forks`, etc.) where applicable.

## Runner Support

- GitHub-hosted Ubuntu runners
- Linux self-hosted runners

Windows runners are not supported in the current contract.
