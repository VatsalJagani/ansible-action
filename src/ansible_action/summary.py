from __future__ import annotations

import re
from dataclasses import asdict
from pathlib import Path

from .failure_analysis import FailureAnalysis
from .inputs import ActionInputs
from .recap_parser import Recap

SENSITIVE_KEYWORD_PATTERN = (
    r"(?:password|passwd|passphrase|secret|token|api[_-]?key|access[_-]?key|"
    r"secret[_-]?key|private[_-]?key|client[_-]?secret|vault[_-]?password)"
)

SENSITIVE_ASSIGNMENT_PATTERN = re.compile(
    rf"(?i)(?P<key>\b[A-Za-z0-9_.-]*{SENSITIVE_KEYWORD_PATTERN}[A-Za-z0-9_.-]*\b\s*[:=]\s*)"
    r"(?P<value>(?:\"[^\"]*\"|'[^']*'|[^\s,;]+))"
)


def _redact_sensitive_assignments(value: str) -> str:
    return SENSITIVE_ASSIGNMENT_PATTERN.sub(r"\g<key>***", value)


def _safe_inputs_snapshot(inputs: ActionInputs) -> dict[str, str]:
    data = asdict(inputs)
    sensitive_fields = {"automation_token", "inventory_token", "github_token"}
    for field in sensitive_fields:
        if data.get(field):
            data[field] = "***"
    return {
        key: _redact_sensitive_assignments(str(value))
        for key, value in data.items()
        if value is not None
    }


def build_summary(
    inputs: ActionInputs,
    ansible_version_line: str,
    command_string: str,
    automation_sha: str,
    inventory_sha: str,
    automation_fetch_attempts: int,
    automation_fetch_retries: int,
    automation_fetch_elapsed_ms: int,
    inventory_fetch_attempts: int,
    inventory_fetch_retries: int,
    inventory_fetch_elapsed_ms: int,
    recap: Recap,
    failure_analysis: FailureAnalysis,
    exit_code: int,
    log_path: Path,
    recap_json_path: Path,
) -> str:
    status = "Success" if exit_code == 0 else "Failure"
    safe_inputs = _safe_inputs_snapshot(inputs)

    lines = [
        "## Ansible Action Summary",
        "",
        f"- **Status:** {status}",
        f"- **Exit code:** {exit_code}",
        f"- **Execution mode:** {inputs.execution_mode}",
        f"- **Ansible:** {ansible_version_line}",
        f"- **Automation ref (resolved):** `{automation_sha}`",
        f"- **Inventory ref (resolved):** `{inventory_sha}`",
        "",
        "### Play Recap Totals",
        "",
        "| ok | changed | unreachable | failed | skipped | rescued | ignored |",
        "|---:|---:|---:|---:|---:|---:|---:|",
        (
            f"| {recap.ok} | {recap.changed} | {recap.unreachable} | {recap.failed} "
            f"| {recap.skipped} | {recap.rescued} | {recap.ignored} |"
        ),
        "",
        "### Repository Fetch Observability",
        "",
        "| repo | attempts | retries | elapsed_ms |",
        "|---|---:|---:|---:|",
        (
            f"| automation | {automation_fetch_attempts} | {automation_fetch_retries} | "
            f"{automation_fetch_elapsed_ms} |"
        ),
        (
            f"| inventory | {inventory_fetch_attempts} | {inventory_fetch_retries} | "
            f"{inventory_fetch_elapsed_ms} |"
        ),
        "",
        "### Failure Analysis",
        "",
        f"- **Category:** {failure_analysis.category}",
        f"- **Reason:** {failure_analysis.reason}",
        f"- **Hint:** {failure_analysis.hint}",
        (
            f"- **First failed task:** {failure_analysis.first_failed_task}"
            if failure_analysis.first_failed_task
            else "- **First failed task:** n/a"
        ),
        "",
        "### Hosts",
        "",
        "| host | ok | changed | unreachable | failed | skipped | rescued | ignored |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]

    if recap.hosts:
        for host, host_stats in sorted(recap.hosts.items()):
            lines.append(
                f"| {host} | {host_stats['ok']} | {host_stats['changed']} | "
                f"{host_stats['unreachable']} | {host_stats['failed']} | "
                f"{host_stats['skipped']} | {host_stats['rescued']} | "
                f"{host_stats['ignored']} |"
            )
    else:
        lines.append("| n/a | 0 | 0 | 0 | 0 | 0 | 0 | 0 |")

    lines.extend([
        "",
        "### Execution",
        "",
        f"- **Command:** `{_redact_sensitive_assignments(command_string)}`",
        f"- **Raw log path:** `{log_path}`",
        f"- **Recap JSON path:** `{recap_json_path}`",
        "",
        "### Inputs Snapshot",
        "",
    ])

    for key in sorted(safe_inputs.keys()):
        lines.append(f"- **{key}:** `{safe_inputs[key]}`")

    return "\n".join(lines) + "\n"
