# Developer Notes

Internal references for maintaining the Ansible action.

## Contract (pre-v1)

- Python baseline: 3.11+.
- Token resolution precedence for repo access: `automation_token` / `inventory_token` → `github_token` → `GITHUB_TOKEN`.
- Even when `automation_repo` / `inventory_repo` default to current workflow repository, recommend explicit `automation_token` / `inventory_token` (for example `${{ secrets.GITHUB_TOKEN }}`) because runtime uses direct clone operations.
- Required behaviors: live stdout/stderr streaming, secret redaction, summary generation on success/failure, recap artifact emission when parsable, vault temp file cleanup, git fetch retry with backoff, and failure classification with remediation hints.
- Failure output fields: `failure_category`, `failure_reason`, `failure_hint`, `first_failed_task`.

## Repository Blueprint

```
.github/workflows/ci.yml
.github/workflows/e2e-action.yml
.github/workflows/reusable-run-playbook.yml
.github/workflows/changelog_check.yml
.github/workflows/prepare-release.yml
.github/workflows/release.yml
.github/scripts/release.py
src/ansible_action/
tests/{unit,integration,contract,fixtures}
DEV.md
README.md
CHANGELOG.md
action.yml
pyproject.toml
```

## Releasing

A release is one PR, opened by a workflow. Once it's merged into `develop`, the maintainer
runs the [Release workflow](.github/workflows/release.yml), which publishes it. Neither
workflow runs on its own, so ordinary merges never release anything.

| Step | Who |
| --- | --- |
| Add a line under `## Unreleased` in `CHANGELOG.md` in each PR | The PR's author (the CHANGELOG Check enforces it, except for Dependabot) |
| Choose the version and start the release | Maintainer: run the Prepare release workflow |
| Check the notes and add the Dependabot updates in the release PR | Maintainer, then merge it |
| Start the Release workflow | Maintainer: run it on `develop` after merging the release PR |
| Run the checks, tag `vX.Y.Z`, publish the GitHub release with its notes | Release workflow |
| From `1.0.0` on, move the major tag (e.g. `v1`) to the new release | Release workflow |
| List the release on GitHub Marketplace | Maintainer, one checkbox (GitHub only offers it in the release form) |

1. Pick the version, following [Semantic Versioning](https://semver.org/). While the
   version is `0.x`, a minor release (`0.5.0`) may change inputs or outputs and a patch
   (`0.4.3`) is for fixes. A pre-release like `1.0.0rc1` is published as a GitHub
   pre-release.
2. In the Actions tab, open Prepare release, click Run workflow on `develop`, and enter
   the version without the `v` (e.g. `0.5.0`). It opens the PR "Release v0.5.0", which
   sets the version in `pyproject.toml` and in the README examples (`@v0.5.0`), and turns
   the lines under `## Unreleased` into the `v0.5.0` section of `CHANGELOG.md`. Its
   description lists the Dependabot PRs merged since the last release.
3. In that PR, check the notes, and add a line for each Dependabot update worth
   mentioning (Dependabot PRs skip the CHANGELOG Check).
4. Merge it.
5. In the Actions tab, open Release and click Run workflow on `develop`. On `develop`'s
   newest commit it runs `make verify-snapshots` and `make verify`, creates the tag
   `v0.5.0`, and publishes the GitHub release `v0.5.0`, marked Latest, with that
   version's notes and the commits since the previous release.
   0.x releases get no major tag, so users pin the full version. From `1.0.0` on, the
   workflow also moves the major tag (e.g. `v1`) to each new release.
6. To show the new version on GitHub Marketplace, open the release, click Edit, tick
   "Publish this Action to the GitHub Marketplace" and click Update release.

You can also prepare a release by hand on a branch with
`python3 .github/scripts/release.py prepare 0.5.0` and open the PR yourself.

Things to know:

- The Prepare release workflow needs the repository setting "Allow GitHub Actions to
  create and approve pull requests" (Settings, Actions, General, Workflow permissions).
- GitHub doesn't run the PR checks on a PR opened by a workflow, so the Prepare release
  workflow starts CI and the E2E Action Test on the release branch itself. Their results
  show on the PR. The Release workflow runs the checks again before tagging.
- If something merges into `develop` while the release PR is open, run Prepare release
  again with the same version. It rebuilds the release PR from the new `develop`, so add
  any changes you made in the PR again.
- Each step of the Release workflow runs only if it isn't done yet. If it fails before
  pushing the tag, nothing needs cleaning up: fix it in a PR, merge it and run Release
  again. If it fails later, run it again to finish the remaining steps. When the version
  is already released, it says so and does nothing. It stops with an error if
  `pyproject.toml` names a version older than the newest release.

## Project Plan (condensed)

- Objective: reliable Python GitHub Action for Ansible with secure credential handling and strong observability.
- Scope guardrails (v0.x): Linux runners only, one playbook per run, password-only vault support, no Windows.
- Delivery focus:
  - v0.1: input parsing, repo fetch, Ansible install/run, summaries/outputs, core tests.
  - v0.2+: failure classification, recap artifacts, retry/backoff, reusable workflow.
  - v1 readiness: interface freeze, compatibility policy, docs hardening.

## Implementation Backlog (high level)

- P0: finalized action contract, runtime orchestration, repo fetch, Ansible install/execute, vault handling, summaries/outputs, CI + README examples.
- P1: integration tests, E2E workflow, fetch retry hardening, summary task highlights, reusable workflow wrapper.
- P2: interface freeze/deprecations, compatibility matrix, contract tests, migration notes.

## Resolved Decisions (2026-03-07)

1. Reusable workflow is optional for user repositories and remains documented as an available pattern.
2. Verbosity default follows Ansible default behavior (`0` in action inputs, no extra `-v`).
3. Summary redaction includes sensitive key-pattern assignments (for example `password`, `token`, `api_key`, `secret`).
4. Parser behavior keeps emitting partial recap outputs when Ansible exits early.
5. Sparse checkout is not required for v0.x.

## Resolved Decisions (2026-03-08)

1. Special logging uses `SUMMARIZE:` marker pattern (case-sensitive, uppercase).
2. Special logs are captured from any output line and displayed in dedicated summary section.
3. Special log messages automatically redacted using same sensitive-pattern logic as command/input redaction.
4. No line number references shown in summary (simplified display for end users).
