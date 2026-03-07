from __future__ import annotations

from pathlib import Path

import pytest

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

    def set_secret(self, value: str) -> None:
        self.calls.append(("set_secret", value, None))

    def set_output(self, name: str, value: str) -> None:
        self.calls.append(("set_output", name, value))


def test_github_client_fallback_output_file(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "github_output.txt"
    monkeypatch.setenv("GITHUB_OUTPUT", str(output_file))
    monkeypatch.setattr(gh_module, "toolkit_core", None)

    client = GitHubClient()
    client.set_output("status", "success")

    content = output_file.read_text(encoding="utf-8")
    # Delimiter-based format: name<<DELIM\nvalue\nDELIM\n
    lines = content.splitlines()
    assert len(lines) == 3
    assert lines[0].startswith("status<<")
    delimiter = lines[0][len("status<<"):]
    assert lines[1] == "success"
    assert lines[2] == delimiter


def test_github_client_fallback_output_file_multiline(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "github_output.txt"
    monkeypatch.setenv("GITHUB_OUTPUT", str(output_file))
    monkeypatch.setattr(gh_module, "toolkit_core", None)

    client = GitHubClient()
    client.set_output("failure_reason", "line one\nline two\nline three")

    content = output_file.read_text(encoding="utf-8")
    lines = content.splitlines()
    # name<<DELIM, line one, line two, line three, DELIM
    assert len(lines) == 5
    assert lines[0].startswith("failure_reason<<")
    delimiter = lines[0][len("failure_reason<<"):]
    assert lines[1] == "line one"
    assert lines[2] == "line two"
    assert lines[3] == "line three"
    assert lines[4] == delimiter


def test_github_client_writes_step_summary(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    summary_file = tmp_path / "step_summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary_file))
    monkeypatch.setattr(gh_module, "toolkit_core", None)

    client = GitHubClient()
    client.write_step_summary("hello")

    assert summary_file.read_text(encoding="utf-8") == "hello\n"


def test_github_client_toolkit_core_path(monkeypatch: pytest.MonkeyPatch) -> None:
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
    assert ("set_secret", "s", None) in core.calls
    assert ("set_output", "k", "v") in core.calls


def test_github_client_add_mask_fallback_prints(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(gh_module, "toolkit_core", None)

    client = GitHubClient()
    client.add_mask("secret")

    captured = capsys.readouterr()
    assert "::add-mask::secret" in captured.out
