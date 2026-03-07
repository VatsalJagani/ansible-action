from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class FailureAnalysis:
    category: str
    reason: str
    hint: str
    first_failed_task: str | None


def _extract_first_failed_task(lines: list[str]) -> str | None:
    last_task: str | None = None
    task_pattern = re.compile(r"^TASK \[(.+)\] \*+")

    for line in lines:
        task_match = task_pattern.search(line)
        if task_match:
            last_task = task_match.group(1)
        if "FAILED!" in line or "fatal:" in line:
            return last_task
    return None


def analyze_failure(lines: list[str], exit_code: int) -> FailureAnalysis:
    if exit_code == 0:
        return FailureAnalysis(
            category="none",
            reason="Execution completed successfully",
            hint="No remediation required",
            first_failed_task=None,
        )

    joined = "\n".join(lines).lower()
    first_failed_task = _extract_first_failed_task(lines)

    if "unreachable=" in joined or "unreachable!" in joined:
        return FailureAnalysis(
            category="connectivity",
            reason="Ansible reported unreachable hosts",
            hint=(
                "Validate inventory targets, runner network routes, SSH/WinRM "
                "connectivity, and firewall rules."
            ),
            first_failed_task=first_failed_task,
        )

    if "permission denied" in joined or "authentication failed" in joined:
        return FailureAnalysis(
            category="authentication",
            reason="Authentication failed while running Ansible tasks",
            hint="Verify credentials, vault password secret, and privilege escalation settings.",
            first_failed_task=first_failed_task,
        )

    if "couldn't resolve module/action" in joined or "syntax error" in joined:
        return FailureAnalysis(
            category="syntax",
            reason="Playbook or task syntax/module resolution failed",
            hint=(
                "Run ansible-lint and ansible-playbook --syntax-check on the "
                "automation repository."
            ),
            first_failed_task=first_failed_task,
        )

    if "the role" in joined and "was not found" in joined:
        return FailureAnalysis(
            category="dependency",
            reason="Required Ansible role or collection was not found",
            hint=(
                "Confirm role/collection requirements and ensure dependencies are "
                "installed before execution."
            ),
            first_failed_task=first_failed_task,
        )

    if "timed out" in joined or "timeout" in joined:
        return FailureAnalysis(
            category="timeout",
            reason="Execution timed out during one or more tasks",
            hint=(
                "Increase timeout settings or optimize long-running tasks and "
                "remote endpoint responsiveness."
            ),
            first_failed_task=first_failed_task,
        )

    return FailureAnalysis(
        category="execution",
        reason="Ansible execution failed",
        hint="Inspect the first failed task and recap output for root cause details.",
        first_failed_task=first_failed_task,
    )
