from __future__ import annotations

from pathlib import Path

OUTPUT_NAMES = [
    "status",
    "exit_code",
    "changed",
    "failed",
    "unreachable",
    "ok",
    "skipped",
    "rescued",
    "ignored",
    "play_recap_json",
    "summary_path",
    "log_path",
    "automation_repo_resolved_ref",
    "inventory_repo_resolved_ref",
    "automation_fetch_attempts",
    "automation_fetch_retries",
    "automation_fetch_elapsed_ms",
    "inventory_fetch_attempts",
    "inventory_fetch_retries",
    "inventory_fetch_elapsed_ms",
    "failure_category",
    "failure_reason",
    "failure_hint",
    "first_failed_task",
]


def default_outputs(summary_path: Path, log_path: Path, recap_json_path: Path) -> dict[str, str]:
    return {
        "status": "failure",
        "exit_code": "1",
        "changed": "0",
        "failed": "0",
        "unreachable": "0",
        "ok": "0",
        "skipped": "0",
        "rescued": "0",
        "ignored": "0",
        "play_recap_json": str(recap_json_path),
        "summary_path": str(summary_path),
        "log_path": str(log_path),
        "automation_repo_resolved_ref": "",
        "inventory_repo_resolved_ref": "",
        "automation_fetch_attempts": "0",
        "automation_fetch_retries": "0",
        "automation_fetch_elapsed_ms": "0",
        "inventory_fetch_attempts": "0",
        "inventory_fetch_retries": "0",
        "inventory_fetch_elapsed_ms": "0",
        "failure_category": "execution",
        "failure_reason": "Action did not complete successfully",
        "failure_hint": "Review logs and summary for details",
        "first_failed_task": "",
    }
