# Changelog

## [0.1.0] - 2026-03-06

### Added
- Initial Python-based GitHub Action runner for Ansible with execution modes for install-only, playbook runs, and ad-hoc commands.
- Input parsing/validation, token resolution, repository fetch logic, and Ansible installation.
- Streaming ansible logs, summary generation, recap outputs (including failure classification and fetch observability).
- Vault password handling, artifact uploads, and structured outputs.
- Contract snapshot tests with updater script, CI workflows (lint/type/tests/contract), reusable workflow skeleton, and release automation configuration.
