from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass, field

RECAP_PATTERN = re.compile(
    r"^(?P<host>[^\s]+)\s*:\s*ok=(?P<ok>\d+)\s+changed=(?P<changed>\d+)\s+"
    r"unreachable=(?P<unreachable>\d+)\s+failed=(?P<failed>\d+)\s+"
    r"skipped=(?P<skipped>\d+)\s+rescued=(?P<rescued>\d+)\s+ignored=(?P<ignored>\d+)"
)


@dataclass
class Recap:
    ok: int = 0
    changed: int = 0
    unreachable: int = 0
    failed: int = 0
    skipped: int = 0
    rescued: int = 0
    ignored: int = 0
    hosts: dict[str, dict[str, int]] = field(default_factory=dict)


def parse_recap(lines: Iterable[str]) -> Recap:
    recap = Recap()
    for line in lines:
        match = RECAP_PATTERN.search(line.strip())
        if not match:
            continue

        host = match.group("host")
        host_stats = {
            "ok": int(match.group("ok")),
            "changed": int(match.group("changed")),
            "unreachable": int(match.group("unreachable")),
            "failed": int(match.group("failed")),
            "skipped": int(match.group("skipped")),
            "rescued": int(match.group("rescued")),
            "ignored": int(match.group("ignored")),
        }
        recap.hosts[host] = host_stats
        recap.ok += host_stats["ok"]
        recap.changed += host_stats["changed"]
        recap.unreachable += host_stats["unreachable"]
        recap.failed += host_stats["failed"]
        recap.skipped += host_stats["skipped"]
        recap.rescued += host_stats["rescued"]
        recap.ignored += host_stats["ignored"]

    return recap
