from __future__ import annotations

import re
from dataclasses import asdict
from pathlib import Path

from .failure_analysis import FailureAnalysis
from .inputs import ActionInputs
from .recap_parser import Recap
from .special_logs import SpecialLog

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


def _badge(label: str, message: str, color: str) -> str:
    normalized_message = message.replace("-", "--").replace(" ", "%20")
    normalized_label = label.replace("-", "--").replace(" ", "%20")
    return (
        f"![{label}: {message}]"
        f"(https://img.shields.io/badge/{normalized_label}-{normalized_message}-{color})"
    )


def _status_present(exit_code: int) -> tuple[str, str]:
    if exit_code == 0:
        return "✅ Success", _badge("Status", "Success", "brightgreen")
    return "❌ Failure", _badge("Status", "Failure", "red")


def _category_color(category: str) -> str:
    mapping = {
        "none": "brightgreen",
        "configuration": "orange",
        "authentication": "red",
        "connectivity": "orange",
        "syntax": "yellow",
        "dependency": "yellow",
        "timeout": "orange",
        "runtime": "red",
    }
    return mapping.get(category.lower(), "blue")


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
    special_logs: list[SpecialLog] | None = None,
) -> str:
    status_label, status_badge = _status_present(exit_code)
    safe_inputs = _safe_inputs_snapshot(inputs)
    category_badge = _badge(
        "Category",
        failure_analysis.category,
        _category_color(failure_analysis.category),
    )
    recap_context_detail = ""
    if inputs.execution_mode == "run_playbook":
        recap_context_detail = f"Playbook - {inputs.playbook_path or 'n/a'}"
    elif inputs.execution_mode == "run_ad_hoc_command":
        recap_context_detail = f"Adhoc Command - {inputs.ad_hoc_module_args or 'n/a'}"

    recap_context = "### 📊 Play Recap Totals"
    if recap_context_detail:
        recap_context = f"{recap_context} ({recap_context_detail})"

    lines = [
        "## 📘 Ansible Action Summary",
        "",
        f"{status_badge} {category_badge}",
        "",
        f"- **Status:** {status_label}",
        f"- **Exit code:** `{exit_code}`",
        f"- **Execution mode:** `{inputs.execution_mode}`",
        f"- **Ansible:** `{ansible_version_line}`",
        (
            "- **Automation repo & ref:** "
            f"`{inputs.automation_repo} ({automation_sha})`"
        ),
        (
            "- **Inventory repo & ref:** "
            f"`{inputs.inventory_repo} ({inventory_sha})`"
        ),
        "",
        recap_context,
        "",
        "| ✅ ok | 🔄 changed | 🚫 unreachable | ❌ failed | ⏭️ skipped | 🛟 rescued | 🙈 ignored |",
        "|---:|---:|---:|---:|---:|---:|---:|",
        (
            f"| {recap.ok} | {recap.changed} | {recap.unreachable} | {recap.failed} "
            f"| {recap.skipped} | {recap.rescued} | {recap.ignored} |"
        ),
        "",
        "### 🩺 Failure Analysis",
        "",
        f"- **Category:** `{failure_analysis.category}`",
        f"- **Reason:** {failure_analysis.reason}",
        f"- **Hint:** {failure_analysis.hint}",
        (
            f"- **First failed task:** ⚠️ {failure_analysis.first_failed_task}"
            if failure_analysis.first_failed_task
            else "- **First failed task:** n/a"
        ),
        "",
        "### 🖥️ Hosts",
        "",
        (
            "| host | ok ✅ | changed 🔄 | unreach 🚫 | failed ❌ | "
            "skipped ⏭️ | rescued 🛟 | ignored 🙈 |"
        ),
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

    # Add special logs section if any special logs were captured
    if special_logs:
        lines.extend([
            "",
            "### 📝 Special Logs",
            "",
            "Custom log messages captured from playbook execution:",
            "",
        ])
        for log in special_logs:
            # Redact any sensitive information in special log messages
            safe_message = _redact_sensitive_assignments(log.message)
            lines.append(f"- {safe_message}")

    lines.extend([
        "",
        "### ▶️ Execution",
        "",
        f"- **Command:** `{_redact_sensitive_assignments(command_string)}`",
        f"- **Raw log path:** `{log_path}`",
        f"- **Recap JSON path:** `{recap_json_path}`",
        "",
        "### ⚙️ Inputs Snapshot",
        "",
    ])

    for key in sorted(safe_inputs.keys()):
        lines.append(f"- **{key}:** `{safe_inputs[key]}`")

    lines.extend([
        "",
        "### 📦 Repository Fetch Observability",
        "",
        "| repo | 🔁 attempts | ♻️ retries | ⏱️ elapsed_ms |",
        "|---|---:|---:|---:|",
        (
            f"| automation | {automation_fetch_attempts} | {automation_fetch_retries} | "
            f"{automation_fetch_elapsed_ms} |"
        ),
        (
            f"| inventory | {inventory_fetch_attempts} | {inventory_fetch_retries} | "
            f"{inventory_fetch_elapsed_ms} |"
        ),
    ])

    return "\n".join(lines) + "\n"
