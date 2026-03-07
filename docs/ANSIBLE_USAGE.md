# Ansible Usage Guide

This action is designed to cover common operator workflows for `ansible-playbook` execution inside GitHub Actions.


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
