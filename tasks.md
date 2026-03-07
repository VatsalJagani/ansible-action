# 1 - current repo as default

Let's do this now:
- automation_repo, automation_ref, inventory_repo, inventory_ref - these make it optional and use the current repo (repo in which custom github action is being used) and branch on which action is triggered as default values.

Update the documents, README, codebase and other files for this regard.

Status: ✅ Completed in v0.3 update.

# 2

## v0.3 - Ansible Usability Expansion Plan

Goal: Align the action with common Ansible CLI usage patterns and real-world operator needs.

### Phase A: Contract and Runtime
- [x] Add runtime defaults for `automation_repo` and `automation_ref` (current repo/ref).
- [x] Add common Ansible options:
  - `diff_mode` -> `--diff`
  - `become`, `become_user` -> `--become`, `--become-user`
  - `forks` -> `--forks`
  - `timeout` -> `--timeout`
  - `start_at_task` -> `--start-at-task`
  - `ansible_config_path` -> `ANSIBLE_CONFIG`

### Phase B: Tests and Contracts
- [x] Extend unit/integration tests for new CLI option mapping and parsing.
- [x] Update contract snapshots for input defaults and added inputs.

### Phase C: Docs
- [x] Expand README with Ansible usage model and command mapping.
- [x] Add dedicated Ansible usage guide for common operator workflows.
- [x] Keep Splunk example as optional domain-specific reference only.

### Validation
- [x] Run `make update-snapshots`
- [x] Run `make verify`
