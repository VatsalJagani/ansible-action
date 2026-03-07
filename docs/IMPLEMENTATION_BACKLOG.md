# Implementation Backlog

## P0 - Must Have for v0.1.0

1. Create `action.yml` with finalized v0 inputs/outputs.
2. Build Python entrypoint with:
   - input parsing and validation,
   - token resolution precedence,
   - working directory setup.
3. Implement repository fetch for:
   - automation repo + ref,
   - inventory repo + ref.
4. Implement ansible installation:
   - resolve `latest` or explicit `ansible-core` version,
   - python compatibility checks.
5. Implement ansible execution:
   - streamed logs,
   - support `-l` host limit,
   - support tags/skip-tags/check-mode.
6. Implement credential handling:
   - github secret env passthrough,
   - vault password file creation + cleanup.
7. Implement summary and outputs:
   - markdown summary generation,
   - structured recap JSON,
   - critical output variables.
8. Add unit tests for parser, token resolution, vault, and summary renderer.
9. Add CI workflow for lint/type/tests on `ubuntu-latest`.
10. Add initial README examples for internal token and custom token flows.

## P1 - Reliability Enhancements (v0.2.x+)

1. Add integration tests using fixture playbooks/inventory.
2. Add E2E action workflow test in `.github/workflows`.
3. Add retry/backoff on transient git network failures.
4. Add parser improvements for task-level failure highlights.
5. Add reusable workflow (`workflow_call`) wrapper.

## P2 - v1 Readiness

1. Freeze and document stable interface for v1.
2. Add deprecation/change policy in README.
3. Add compatibility matrix (Python x ansible-core).
4. Add contract tests to prevent output/input regressions.
5. Add migration notes from v0.x to v1.0.0.

## Definition of Done for v0.1.0

- Action runs one playbook successfully on Linux runner.
- PR check-mode enforcement works.
- Vault password mode works (password-only).
- Recap JSON and key outputs are available.
- Release-please configured and first tagged release produced.

===============================


# 3 - Special logging from ansible playbook

- document special way of logging from ansible playbooks.

- later when generating github summary this can be used to put in github summaries and notes.

- this will help user with many use-cases.

- figure-out 2-3 use-cases where this will be very useful. Document it. Prepare examples and document those as well.

- implement the solution/feature.
