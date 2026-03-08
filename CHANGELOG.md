# Changelog

## [0.2.0](https://github.com/VatsalJagani/ansible-action/compare/v0.1.0...v0.2.0) (2026-03-08)


### Features

* add integration test cases for install, upgrade, playbook run, and ad-hoc command ([ddb47c3](https://github.com/VatsalJagani/ansible-action/commit/ddb47c3cb06cdd728af8725475fc3e87542c0472))


### Bug Fixes

* add --upgrade flag to pip install ansible to ensure upgrades work correctly ([01a7eb0](https://github.com/VatsalJagani/ansible-action/commit/01a7eb0a7f5b61bb862b8f923ed1782a790bd91d))

## [Unreleased]

### Added
- Special logging mechanism to capture custom messages from Ansible playbooks for display in GitHub summary
- New `SUMMARIZE:` marker pattern for playbook authors to highlight important events
- Automatic redaction of sensitive information in special log messages
- Comprehensive documentation for special logging patterns and examples

### Changed
- **BREAKING**: Renamed `github_token` secret parameter to `action_github_token` in the reusable workflow (`reusable-run-playbook.yml`) to avoid collision with GitHub's system-reserved `GITHUB_TOKEN` name. Users calling the reusable workflow must update their `secrets:` mapping from `github_token:` to `action_github_token:`. The action input `github_token` remains unchanged.
- README now clarifies same-owner cross-repo access setup where `GITHUB_TOKEN` can be used without passing explicit `automation_token`, including required repository Actions access settings.

## [0.1.0] - 2026-03-07

### Added
- First public release of a Python-based GitHub Action runner for Ansible.
- Supports execution modes for Ansible install/upgrade, playbook runs, and ad-hoc command runs.
- Supports split repository model (`automation_repo` + `inventory_repo`) with token fallback to `GITHUB_TOKEN`.
- Streams Ansible logs live and publishes artifacts (summary, raw logs, recap JSON).
- Produces structured outputs for recap metrics, resolved refs, fetch observability, and failure analysis.
- Includes failure classification with remediation hints and first-failed-task detection.
- Adds retry/backoff handling for transient git fetch/clone failures.
- Adds vault password secret support and runtime masking for sensitive values.
- Default verbosity follows Ansible defaults (`verbosity: 0`) unless users opt into higher verbosity.
- Improves GitHub Step Summary readability with emoji labels and status/category badges.
- README now documents direct action usage as default, with reusable workflow usage as an optional pattern.
