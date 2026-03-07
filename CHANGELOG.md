# Changelog

## [0.3.0] - 2026-03-06

### Added
- Common Ansible operator inputs: `diff_mode`, `become`, `become_user`, `forks`, `timeout`, `start_at_task`, and `ansible_config_path`.
- Execution mode input: `execution_mode` with values `install_or_upgrade_ansible`, `run_playbook`, `run_ad_hoc_command`.
- Ad-hoc command inputs: `ad_hoc_module` and `ad_hoc_module_args`.
- Unified host targeting input: `host_pattern` (replaces separate playbook/ad-hoc host selectors).
- Ansible package selection input: `ansible_install_type` (`core` or `full`).
- New Ansible usage documentation: `docs/ANSIBLE_USAGE.md`.
- Task plan tracking document: `tasks.md`.

### Changed
- `automation_repo` and `automation_ref` now default to the current repository and current ref at runtime.
- Runtime command builder now maps additional Ansible CLI options and `ANSIBLE_CONFIG` support.
- Runtime installer supports both `ansible-core` and full `ansible` package installation in install mode.
- Runtime now uses explicit execution modes instead of `is_install_ansible` toggle.
- README expanded with purpose/features and command mapping guidance.
- Input contract snapshots and tests updated for the expanded interface.

## [0.2.0] - 2026-03-06

### Added
- Failure classification module with category, reason, hint, and first failed task detection.
- Centralized output contract module and contract verification tests.
- Additional unit tests for failure analysis, repo fetch transient detection, and contract docs.
- Snapshot-based output contract test to prevent interface drift.
- Snapshot-based input contract test for input names/defaults drift prevention.
- Snapshot updater script (`scripts/update_contract_snapshots.py`) and `make update-snapshots` workflow.
- Repository Copilot instructions in `.github/copilot-instructions.md`.

### Changed
- Git clone/fetch now retries transient failures using exponential backoff.
- Summary now includes failure analysis and per-host recap table.
- Action outputs extended with failure insight fields.
- Action outputs and summary now include fetch observability (attempts, retries, elapsed ms).
- CI now enforces snapshot freshness using `make verify-snapshots`.

## [0.1.0] - 2026-03-06

### Added
- Initial v0.1.0 implementation scaffold for a generic Ansible GitHub Action runner.
- Python runtime orchestration, input parsing, repo fetch, ansible execution, summary, and outputs.
- CI, E2E workflow, reusable workflow skeleton, and release-please configuration.
