from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

from ansible_action.errors import ActionRuntimeError
from ansible_action.repo_fetch import (
    GitCommandResult,
    _run_git,
    clone_repository,
)


def test_run_git_success_single_attempt(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_run(*args, **kwargs):
        return SimpleNamespace(returncode=0, stdout="ok\n", stderr="")

    perf_values = iter([10.0, 10.05])
    monkeypatch.setattr("ansible_action.repo_fetch.subprocess.run", fake_run)
    monkeypatch.setattr(
        "ansible_action.repo_fetch.time.perf_counter",
        lambda: next(perf_values),
    )

    result = _run_git(["git", "status"])

    assert result.stdout == "ok"
    assert result.attempts == 1
    assert result.retries_used == 0
    assert result.elapsed_ms >= 0


def test_run_git_retries_transient_then_success(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = {"count": 0}

    def fake_run(*args, **kwargs):
        calls["count"] += 1
        if calls["count"] == 1:
            return SimpleNamespace(returncode=1, stdout="", stderr="connection timed out")
        return SimpleNamespace(returncode=0, stdout="done\n", stderr="")

    perf_values = iter([20.0, 20.2])
    monkeypatch.setattr("ansible_action.repo_fetch.subprocess.run", fake_run)
    monkeypatch.setattr("ansible_action.repo_fetch.time.sleep", lambda *_: None)
    monkeypatch.setattr(
        "ansible_action.repo_fetch.time.perf_counter",
        lambda: next(perf_values),
    )

    result = _run_git(["git", "fetch"], retries=3)

    assert result.stdout == "done"
    assert result.attempts == 2
    assert result.retries_used == 1


def test_run_git_non_transient_failure_with_redaction(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_run(*args, **kwargs):
        return SimpleNamespace(returncode=1, stdout="", stderr="token=secret-token invalid")

    perf_values = iter([30.0, 30.1])
    monkeypatch.setattr("ansible_action.repo_fetch.subprocess.run", fake_run)
    monkeypatch.setattr(
        "ansible_action.repo_fetch.time.perf_counter",
        lambda: next(perf_values),
    )

    with pytest.raises(ActionRuntimeError) as exc:
        _run_git(["git", "clone", "x", "y"], redacted_values=["secret-token"])

    assert "***" in str(exc.value)
    assert "secret-token" not in str(exc.value)


def test_clone_repository_local_path(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    src_repo = tmp_path / "source"
    src_repo.mkdir()
    target_dir = tmp_path / "target"

    results = iter(
        [
            GitCommandResult(stdout="", attempts=1, retries_used=0, elapsed_ms=10),
            GitCommandResult(stdout="", attempts=1, retries_used=0, elapsed_ms=11),
            GitCommandResult(stdout="abc123", attempts=1, retries_used=0, elapsed_ms=12),
        ]
    )

    def fake_run_git(*args, **kwargs):
        return next(results)

    monkeypatch.setattr("ansible_action.repo_fetch._run_git", fake_run_git)

    fetch = clone_repository(str(src_repo), "main", None, target_dir)

    assert fetch.resolved_ref == "abc123"
    assert fetch.attempts == 3
    assert fetch.retries_used == 0
    assert fetch.elapsed_ms == 33


def test_clone_repository_remote_path(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    target_dir = tmp_path / "remote-target"

    results = iter(
        [
            GitCommandResult(stdout="", attempts=1, retries_used=0, elapsed_ms=10),
            GitCommandResult(stdout="", attempts=2, retries_used=1, elapsed_ms=20),
            GitCommandResult(stdout="", attempts=1, retries_used=0, elapsed_ms=11),
            GitCommandResult(stdout="def456", attempts=1, retries_used=0, elapsed_ms=12),
        ]
    )

    def fake_run_git(*args, **kwargs):
        return next(results)

    monkeypatch.setattr("ansible_action.repo_fetch._run_git", fake_run_git)

    fetch = clone_repository("org/repo", "main", "tok", target_dir)

    assert fetch.resolved_ref == "def456"
    assert fetch.attempts == 5
    assert fetch.retries_used == 1
    assert fetch.elapsed_ms == 53


def test_clone_repository_retries_without_token_when_repo_not_found(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    target_dir = tmp_path / "remote-target"
    calls: list[list[str]] = []

    def fake_run_git(cmd, **kwargs):
        calls.append(cmd)
        if len(calls) == 1:
            raise ActionRuntimeError(
                "Git command failed: git clone --no-checkout\n"
                "repository not found"
            )
        if len(calls) == 2:
            return GitCommandResult(stdout="", attempts=1, retries_used=0, elapsed_ms=10)
        if len(calls) == 3:
            return GitCommandResult(stdout="", attempts=1, retries_used=0, elapsed_ms=11)
        if len(calls) == 4:
            return GitCommandResult(stdout="", attempts=1, retries_used=0, elapsed_ms=12)
        return GitCommandResult(stdout="abc123", attempts=1, retries_used=0, elapsed_ms=13)

    monkeypatch.setattr("ansible_action.repo_fetch._run_git", fake_run_git)

    fetch = clone_repository("org/repo", "main", "tok", target_dir)

    assert fetch.resolved_ref == "abc123"
    assert calls[0][3].startswith("https://x-access-token:")
    assert calls[1][3] == "https://github.com/org/repo.git"
