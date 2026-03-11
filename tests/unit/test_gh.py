from __future__ import annotations

import ansible_action.gh as gh_module
from ansible_action.gh import GitHubClient


class _ToolkitCore:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str, str | None]] = []

    def info(self, message: str) -> None:
        self.calls.append(("info", message, None))

    def warning(self, message: str) -> None:
        self.calls.append(("warning", message, None))

    def error(self, message: str) -> None:
        self.calls.append(("error", message, None))

    def add_mask(self, value: str) -> None:
        self.calls.append(("add_mask", value, None))

    def set_output(self, name: str, value: str) -> None:
        self.calls.append(("set_output", name, value))


def test_github_client_uses_toolkit_core(monkeypatch) -> None:
    core = _ToolkitCore()
    monkeypatch.setattr(gh_module, "toolkit_core", core)

    client = GitHubClient()
    client.info("i")
    client.warning("w")
    client.error("e")
    client.add_mask("s")
    client.set_output("k", "v")

    assert ("info", "i", None) in core.calls
    assert ("warning", "w", None) in core.calls
    assert ("error", "e", None) in core.calls
    assert ("add_mask", "s", None) in core.calls
    assert ("set_output", "k", "v") in core.calls
