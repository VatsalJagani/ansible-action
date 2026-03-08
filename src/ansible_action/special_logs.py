from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class SpecialLog:
    """Represents a special log entry captured from Ansible output."""

    message: str
    line_number: int


# Pattern to match special log markers in Ansible output
# Matches: ANSIBLE_ACTION_LOG: <message>
# This can appear in debug output, shell command output, or any stdout
SPECIAL_LOG_PATTERN = re.compile(r"ANSIBLE_ACTION_LOG:\s*(.+)")


def extract_special_logs(lines: list[str]) -> list[SpecialLog]:
    """
    Extract special log entries from Ansible output lines.

    Args:
        lines: List of output lines from Ansible execution

    Returns:
        List of SpecialLog objects containing extracted messages
    """
    special_logs: list[SpecialLog] = []

    for idx, line in enumerate(lines, start=1):
        match = SPECIAL_LOG_PATTERN.search(line)
        if match:
            message = match.group(1).strip()
            special_logs.append(SpecialLog(message=message, line_number=idx))

    return special_logs
