from __future__ import annotations

import os
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

from .errors import ActionRuntimeError


@dataclass(frozen=True)
class GitCommandResult:
    stdout: str
    attempts: int
    retries_used: int
    elapsed_ms: int


@dataclass(frozen=True)
class RepoFetchResult:
    resolved_ref: str
    attempts: int
    retries_used: int
    elapsed_ms: int


def _repo_url(repo: str, token: str | None) -> str:
    if repo.startswith("http://") or repo.startswith("https://"):
        return repo
    if "/" not in repo:
        raise ActionRuntimeError(f"Invalid repository format: {repo}. Expected owner/repo")
    if token:
        return f"https://x-access-token:{token}@github.com/{repo}.git"
    return f"https://github.com/{repo}.git"


def _is_transient_git_error(stderr: str) -> bool:
    transient_markers = [
        "could not resolve host",
        "connection timed out",
        "operation timed out",
        "failed to connect",
        "connection reset",
        "tls handshake timeout",
        "early eof",
        "remote end hung up unexpectedly",
    ]
    lower = stderr.lower()
    return any(marker in lower for marker in transient_markers)


def _is_repo_not_found_error(stderr: str) -> bool:
    lower = stderr.lower()
    return "repository not found" in lower or "not found" in lower


def _run_git(
    cmd: list[str],
    cwd: Path | None = None,
    retries: int = 1,
    backoff_seconds: float = 1.0,
    redacted_values: list[str] | None = None,
) -> GitCommandResult:
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    redactions = redacted_values or []
    safe_cmd = " ".join(cmd[:3])
    started = time.perf_counter()

    for attempt in range(1, retries + 1):
        process = subprocess.run(
            cmd,
            cwd=str(cwd) if cwd else None,
            env=env,
            check=False,
            capture_output=True,
            text=True,
        )
        if process.returncode == 0:
            elapsed_ms = int((time.perf_counter() - started) * 1000)
            return GitCommandResult(
                stdout=process.stdout.strip(),
                attempts=attempt,
                retries_used=attempt - 1,
                elapsed_ms=elapsed_ms,
            )

        stderr = process.stderr.strip()
        for value in redactions:
            if value:
                stderr = stderr.replace(value, "***")

        transient = _is_transient_git_error(stderr)
        if transient and attempt < retries:
            sleep_for = backoff_seconds * (2 ** (attempt - 1))
            time.sleep(sleep_for)
            continue

        raise ActionRuntimeError(f"Git command failed: {safe_cmd}\\n{stderr}")

    raise ActionRuntimeError(f"Git command failed: {safe_cmd}")


def clone_repository(repo: str, ref: str, token: str | None, target_dir: Path) -> RepoFetchResult:
    if target_dir.exists():
        raise ActionRuntimeError(f"Target directory already exists: {target_dir}")

    total_attempts = 0
    total_retries = 0
    total_elapsed_ms = 0

    repo_path = Path(repo)
    if repo_path.exists() and repo_path.is_dir():
        clone_result = _run_git(["git", "clone", str(repo_path), str(target_dir)])
        checkout_result = _run_git(["git", "checkout", ref], cwd=target_dir)
        head_result = _run_git(["git", "rev-parse", "HEAD"], cwd=target_dir)

        for result in [clone_result, checkout_result, head_result]:
            total_attempts += result.attempts
            total_retries += result.retries_used
            total_elapsed_ms += result.elapsed_ms

        return RepoFetchResult(
            resolved_ref=head_result.stdout,
            attempts=total_attempts,
            retries_used=total_retries,
            elapsed_ms=total_elapsed_ms,
        )

    effective_token = token
    url = _repo_url(repo, effective_token)
    try:
        clone_result = _run_git(
            ["git", "clone", "--no-checkout", url, str(target_dir)],
            retries=3,
            backoff_seconds=1.0,
            redacted_values=[effective_token] if effective_token else [],
        )
    except ActionRuntimeError as exc:
        if effective_token and _is_repo_not_found_error(str(exc)):
            effective_token = None
            clone_result = _run_git(
                ["git", "clone", "--no-checkout", _repo_url(repo, None), str(target_dir)],
                retries=1,
                backoff_seconds=1.0,
            )
        else:
            raise
    fetch_result = _run_git(
        ["git", "fetch", "--depth", "1", "origin", ref],
        cwd=target_dir,
        retries=3,
        backoff_seconds=1.0,
        redacted_values=[effective_token] if effective_token else [],
    )
    checkout_result = _run_git(["git", "checkout", "--detach", "FETCH_HEAD"], cwd=target_dir)
    head_result = _run_git(["git", "rev-parse", "HEAD"], cwd=target_dir)

    for result in [clone_result, fetch_result, checkout_result, head_result]:
        total_attempts += result.attempts
        total_retries += result.retries_used
        total_elapsed_ms += result.elapsed_ms

    return RepoFetchResult(
        resolved_ref=head_result.stdout,
        attempts=total_attempts,
        retries_used=total_retries,
        elapsed_ms=total_elapsed_ms,
    )
