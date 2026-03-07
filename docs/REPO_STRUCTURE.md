# Repository Structure Blueprint

## Action Repository (this repo)

```text
.github/
  workflows/
    ci.yml
    e2e-action.yml
    release-please.yml
    reusable-run-playbook.yml
src/
  ansible_runner_action/
    __init__.py
    main.py
    inputs.py
    token_resolver.py
    repo_fetch.py
    ansible_install.py
    ansible_exec.py
    vault.py
    recap_parser.py
    summary.py
    outputs.py
tests/
  unit/
    test_inputs.py
    test_token_resolver.py
    test_vault.py
    test_summary.py
    test_recap_parser.py
  integration/
    test_action_workflow.py
fixtures/
  ansible/
    inventory/
    playbooks/
docs/
  PROJECT_PLAN.md
  ACTION_CONTRACT.md
  ANSIBLE_USAGE.md
  REPO_STRUCTURE.md
README.md
CHANGELOG.md
action.yml
pyproject.toml
```

## User Environment Repository (example)

```text
.github/
  workflows/
    ansible-automation.yml
inventory/
  dev/
    hosts.yml
  prod/
    hosts.yml
group_vars/
  dev.yml
  prod.yml
host_vars/
  <host>.yml
ansible_runner_action_config.yml
README.md
```

## Ansible Automation Repository (separate)

```text
playbooks/
  upgrade.yml
  restart.yml
roles/
  platform_role_a/
  platform_role_b/
collections/
requirements.yml
README.md
```

## Reusable Workflow Contract (planned)

`reusable-run-playbook.yml` will expose typed inputs and call this action internally, reducing complexity in user repos.

Benefits:
1. Centralized defaults and policy enforcement.
2. Simpler consumer workflows.
3. Faster rollout of improvements.
