# Changelog

Each PR adds a line about its change under Unreleased. When a version is released, those
lines become its notes here and on its GitHub release. See "Releasing" in [DEV.md](DEV.md).

## Unreleased

### Developer & Internal Changes
- Releases now start from the Prepare release workflow, run by hand with the new version, instead of release-please. It opens a release PR that sets the version in `pyproject.toml` and the README examples and turns the lines under Unreleased into that version's notes. After the PR is merged, running the Release workflow by hand tags the release and publishes it on GitHub with those notes; neither workflow runs on its own. A check now makes sure each PR adds its line here, except Dependabot's.

## [0.4.2](https://github.com/VatsalJagani/ansible-action/compare/v0.4.1...v0.4.2) (2026-12-08)

### Fixed
- README examples now name the current release: one pointed at `v0.1.0`, and the reusable workflow example at `v0`, a tag still on 0.2.0. Each release now updates them, and the version in `pyproject.toml` (which still said `0.4.0`). ([#27](https://github.com/VatsalJagani/ansible-action/pull/27))

### Developer & Internal Changes
- The release workflow no longer passes `release-type`, which made release-please ignore `.release-please-config.json` and `.release-please-manifest.json`. `googleapis/release-please-action` is pinned to the `v5.0.0` commit SHA. ([#27](https://github.com/VatsalJagani/ansible-action/pull/27))

## [0.4.1](https://github.com/VatsalJagani/ansible-action/compare/v0.4.0...v0.4.1) (2026-12-08)

### Fixed
- Security: the reusable workflow (`reusable-run-playbook.yml`) now passes its repo and ref inputs to shell steps through environment variables instead of expanding `${{ }}` inside the script, and rejects multi-line values, so a crafted input can no longer run shell code or add extra step outputs. `action.yml` passes `github.action_path` the same way. ([#24](https://github.com/VatsalJagani/ansible-action/pull/24))
- CI and E2E workflows now use a read-only `GITHUB_TOKEN` and check out without persisted credentials. ([#24](https://github.com/VatsalJagani/ansible-action/pull/24))
- README's reusable workflow example now points at this repository. ([#24](https://github.com/VatsalJagani/ansible-action/pull/24))

### Changed
- The action now uses `actions/setup-python@v7` and `actions/upload-artifact@v7` (were `v5` and `v4`). These run on Node 24, so self-hosted runners need a recent runner version. ([#26](https://github.com/VatsalJagani/ansible-action/pull/26))

### Developer & Internal Changes
- Workflows bumped to `actions/checkout@v7`, `VatsalJagani/pytest-cov-action@v1.4` and `googleapis/release-please-action@v5`. ([#26](https://github.com/VatsalJagani/ansible-action/pull/26))
- Added Dependabot for pip and GitHub Actions, weekly and grouped. ([#23](https://github.com/VatsalJagani/ansible-action/pull/23))

## [0.4.0](https://github.com/VatsalJagani/ansible-action/compare/v0.3.0...v0.4.0) (2026-03-11)

### Changed
- GitHub Step Summary layout is now cleaner: combined repo/ref lines, mode-aware recap context (playbook vs ad-hoc), and fetch observability moved to the end.
- Added recommended example workflow templates under `docs/examples/` for install/upgrade, playbook run, and ad-hoc run in the split-repo model.
- Added README instructions for manual Linux server self-hosted runner registration and troubleshooting.


## [0.3.0](https://github.com/VatsalJagani/ansible-action/compare/v0.2.0...v0.3.0) (2026-03-11)


### Fixed
- E2E workflow tests now use the branch name (`github.head_ref || github.ref_name`) instead of `github.sha` for `automation_ref` and `inventory_ref`. In pull request contexts `github.sha` resolves to the auto-generated PR merge commit (`refs/pull/N/merge`), which is not accessible through a standard `git clone` and caused `fatal: unable to read tree` failures.

### Changed
- README now explicitly recommends using a fine-grained PAT (or GitHub App installation token) for private cross-repo repository access, aligning with `actions/checkout` private repository behavior.
- README now documents a least-privilege fine-grained PAT checklist, including the minimal repository permissions needed (`Contents: read`, plus default metadata access) for private repository clone/fetch.
- Remote repository clone now uses `github_action_toolkit` git manager (`Repo`) with existing retry/error/redaction behavior preserved by the action runtime wrapper.

### Fixed
- Authentication guidance now consistently states that when `automation_repo` and/or `inventory_repo` are omitted (defaulting to the current workflow repository), workflows should still pass explicit `automation_token` and/or `inventory_token` (for example `${{ secrets.GITHUB_TOKEN }}`) because runtime repository fetches are performed via direct clone operations.
- Configuration failure hints now explicitly cover git auth prompt failures (`could not read Username`) and recommend explicit token wiring for same-repo defaults and cross-repo/private access.


## [0.2.0] - 2026-03-08

### Added
- Special logging mechanism to capture custom messages from Ansible playbooks for display in GitHub summary
- New `SUMMARIZE:` marker pattern for playbook authors to highlight important events
- Automatic redaction of sensitive information in special log messages
- Comprehensive documentation for special logging patterns and examples

### Changed
- **BREAKING**: Renamed `github_token` secret parameter to `action_github_token` in the reusable workflow (`reusable-run-playbook.yml`) to avoid collision with GitHub's system-reserved `GITHUB_TOKEN` name. Users calling the reusable workflow must update their `secrets:` mapping from `github_token:` to `action_github_token:`. The action input `github_token` remains unchanged.
- README now clarifies same-owner cross-repo access setup where `GITHUB_TOKEN` can be used without passing explicit `automation_token`, including required repository Actions access settings.
- Clone behavior now falls back to unauthenticated remote clone when token-authenticated clone returns `repository not found`, improving public cross-repo compatibility.
- Configuration failure hints now explicitly call out private cross-repo token requirements when repository access fails.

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
