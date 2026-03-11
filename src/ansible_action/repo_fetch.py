from __future__ import annotations

import os
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

from github_action_toolkit import Repo as ToolkitRepo

from .errors import ActionRuntimeError
from .gh import GitHubClient

_gh = GitHubClient()


def _safe_text(value: str, redacted_values: list[str] | None = None) -> str:
    # debug note: this helper and logger wiring are intentionally added
    # for repo fetch troubleshooting.
    # debug note: .gh GitHubClient import and _gh init are intentional.
    safe_value = value
    for redaction in redacted_values or []:
        if redaction:
            safe_value = safe_value.replace(redaction, "***")
    return safe_value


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


def _repo_url(repo: str) -> str:
    _gh.info(f"[repo_fetch][debug] resolving repository value: {repo}")
    if repo.startswith("http://") or repo.startswith("https://"):
        _gh.info("[repo_fetch][debug] repository input is already a URL")
        return repo
    if "/" not in repo:
        _gh.error("[repo_fetch][debug] repository input is not owner/repo and not URL")
        raise ActionRuntimeError(f"Invalid repository format: {repo}. Expected owner/repo")
    _gh.info("[repo_fetch][debug] repository input is owner/repo; converted to https URL")
    return f"https://github.com/{repo}.git"


def _metadata_value(meta: dict[str, int | bool] | None, key: str, default: int) -> int:
    if not meta:
        _gh.info(
            "[repo_fetch][debug] metadata missing while reading "
            f"key={key}; using default={default}"
        )
        return default
    value = meta.get(key)
    if not isinstance(value, int):
        _gh.info(
            f"[repo_fetch][debug] metadata key={key} is absent/non-int; using default={default}"
        )
    return value if isinstance(value, int) else default


def _operation_meta(
    repo_manager: ToolkitRepo,
    operation_name: str,
) -> dict[str, int | bool] | None:
    _gh.info(f"[repo_fetch][debug] reading operation metadata for {operation_name}")
    raw = repo_manager.get_operation_metadata(operation_name)
    if not isinstance(raw, dict):
        _gh.info(
            f"[repo_fetch][debug] operation metadata for {operation_name} is unavailable or invalid"
        )
        return None
    normalized: dict[str, int | bool] = {}
    for key, value in raw.items():
        if isinstance(key, str) and isinstance(value, (int, bool)):
            normalized[key] = value
    _gh.info(
        f"[repo_fetch][debug] normalized operation metadata for {operation_name}: {normalized}"
    )
    return normalized


def _run_git(
    cmd: list[str],
    cwd: Path | None = None,
    redacted_values: list[str] | None = None,
) -> GitCommandResult:
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    redactions = redacted_values or []
    safe_cmd = " ".join(cmd[:3])
    safe_cmd_full = _safe_text(" ".join(cmd), redactions)
    safe_cwd = str(cwd) if cwd else "<workspace>"
    _gh.info(
        f"[repo_fetch][debug] running git command: cmd='{safe_cmd_full}' cwd='{safe_cwd}'"
    )
    started = time.perf_counter()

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
        _gh.info(
            f"[repo_fetch][debug] git command succeeded: cmd='{safe_cmd}' elapsed_ms={elapsed_ms}"
        )
        return GitCommandResult(
            stdout=process.stdout.strip(),
            attempts=1,
            retries_used=0,
            elapsed_ms=elapsed_ms,
        )

    stderr = process.stderr.strip()
    for value in redactions:
        if value:
            stderr = stderr.replace(value, "***")

    _gh.error(
        "[repo_fetch][debug] git command failed: "
        f"cmd='{safe_cmd}' returncode={process.returncode} stderr='{stderr}'"
    )

    raise ActionRuntimeError(f"Git command failed: {safe_cmd}\\n{stderr}")


def clone_repository(repo: str, ref: str, token: str | None, target_dir: Path) -> RepoFetchResult:
    _gh.info(
        "[repo_fetch][debug] clone_repository start: "
        f"repo='{repo}' ref='{ref}' target_dir='{target_dir}' token_provided={bool(token)}"
    )
    if target_dir.exists():
        _gh.error(
            "[repo_fetch][debug] target directory already exists; "
            f"aborting: target_dir='{target_dir}'"
        )
        raise ActionRuntimeError(f"Target directory already exists: {target_dir}")

    total_attempts = 0
    total_retries = 0
    total_elapsed_ms = 0

    repo_path = Path(repo)
    if repo_path.exists() and repo_path.is_dir():
        _gh.info(
            f"[repo_fetch][debug] detected local repository path flow: source='{repo_path}'"
        )
        clone_result = _run_git(
            ["git", "clone", str(repo_path), str(target_dir)],
            redacted_values=[token or ""],
        )
        checkout_result = _run_git(["git", "checkout", ref], cwd=target_dir)
        head_result = _run_git(["git", "rev-parse", "HEAD"], cwd=target_dir)

        for result in [clone_result, checkout_result, head_result]:
            total_attempts += result.attempts
            total_retries += result.retries_used
            total_elapsed_ms += result.elapsed_ms

        _gh.info(
            "[repo_fetch][debug] local repository flow complete: "
            f"resolved_ref='{head_result.stdout}' attempts={total_attempts} "
            f"retries_used={total_retries} elapsed_ms={total_elapsed_ms}"
        )

        return RepoFetchResult(
            resolved_ref=head_result.stdout,
            attempts=total_attempts,
            retries_used=total_retries,
            elapsed_ms=total_elapsed_ms,
        )

    started = time.perf_counter()
    url = _repo_url(repo)
    _gh.info(
        "[repo_fetch][debug] using toolkit clone flow: "
        f"url='{_safe_text(url, [token or ''])}' ref='{ref}' target_dir='{target_dir}'"
    )
    try:
        repo_manager = ToolkitRepo(
            url=url,
            path=str(target_dir),
            clone_branch=None,
            clone_ref=ref,
            github_token=token,
            clone_no_checkout=True,
            retry_attempts=3,
            retry_backoff_seconds=1.0,
            retry_backoff_multiplier=2.0,
        )
        _gh.info("[repo_fetch][debug] toolkit clone+checkout initialization completed")
    except ActionRuntimeError:
        _gh.error("[repo_fetch][debug] toolkit clone raised ActionRuntimeError")
        raise
    except Exception as exc:
        msg = str(exc)
        if token:
            msg = msg.replace(token, "***")
        _gh.error(f"[repo_fetch][debug] toolkit clone failed with exception: {msg}")
        raise ActionRuntimeError(f"Git command failed: git clone --no-checkout\\n{msg}") from exc

    clone_meta = _operation_meta(repo_manager, "clone")
    checkout_meta = _operation_meta(repo_manager, "checkout_ref")

    clone_attempts = _metadata_value(clone_meta, "attempts", 1)
    clone_retries = _metadata_value(clone_meta, "retries", max(clone_attempts - 1, 0))
    clone_elapsed_ms = _metadata_value(clone_meta, "elapsed_ms", 0)

    checkout_attempts = _metadata_value(checkout_meta, "attempts", 0)
    checkout_retries = _metadata_value(checkout_meta, "retries", 0)
    checkout_elapsed_ms = _metadata_value(checkout_meta, "elapsed_ms", 0)

    _gh.info(
        "[repo_fetch][debug] toolkit operation metrics: "
        f"clone_attempts={clone_attempts} clone_retries={clone_retries} "
        f"clone_elapsed_ms={clone_elapsed_ms} checkout_attempts={checkout_attempts} "
        f"checkout_retries={checkout_retries} checkout_elapsed_ms={checkout_elapsed_ms}"
    )

    head_started = time.perf_counter()
    _gh.info("[repo_fetch][debug] resolving HEAD after toolkit checkout")
    head_sha = repo_manager.repo.git.rev_parse("HEAD").strip()
    head_elapsed_ms = int((time.perf_counter() - head_started) * 1000)
    _gh.info(
        f"[repo_fetch][debug] resolved HEAD sha='{head_sha}' head_elapsed_ms={head_elapsed_ms}"
    )

    total_attempts = clone_attempts + checkout_attempts + 1
    total_retries = clone_retries + checkout_retries
    total_elapsed_ms = clone_elapsed_ms + checkout_elapsed_ms + head_elapsed_ms
    if total_elapsed_ms == 0:
        total_elapsed_ms = int((time.perf_counter() - started) * 1000)
        _gh.info(
            "[repo_fetch][debug] operation metadata had zero elapsed time; "
            f"using fallback elapsed_ms={total_elapsed_ms}"
        )

    _gh.info(
        "[repo_fetch][debug] clone_repository complete: "
        f"resolved_ref='{head_sha}' attempts={total_attempts} retries_used={total_retries} "
        f"elapsed_ms={total_elapsed_ms}"
    )

    return RepoFetchResult(
        resolved_ref=head_sha,
        attempts=total_attempts,
        retries_used=total_retries,
        elapsed_ms=total_elapsed_ms,
    )
