from __future__ import annotations

from types import SimpleNamespace

import pytest

from ansible_runner_action.ansible_install import get_ansible_version, install_ansible
from ansible_runner_action.errors import ActionRuntimeError


class _Result(SimpleNamespace):
    returncode: int
    stdout: str
    stderr: str


def test_get_ansible_version_success(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_run(*args, **kwargs):
        return _Result(returncode=0, stdout="ansible-playbook [core 2.17.1]\n", stderr="")

    monkeypatch.setattr("ansible_runner_action.ansible_install.subprocess.run", fake_run)

    assert get_ansible_version() == "ansible-playbook [core 2.17.1]"


def test_get_ansible_version_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_run(*args, **kwargs):
        return _Result(returncode=1, stdout="", stderr="not found")

    monkeypatch.setattr("ansible_runner_action.ansible_install.subprocess.run", fake_run)

    with pytest.raises(ActionRuntimeError):
        get_ansible_version()


def test_install_ansible_full_with_pin(monkeypatch: pytest.MonkeyPatch) -> None:
    commands: list[list[str]] = []

    def fake_run(cmd, **kwargs):
        commands.append(cmd)
        if cmd[:2] == ["ansible-playbook", "--version"]:
            return _Result(returncode=0, stdout="ansible-playbook [core 2.17.1]\n", stderr="")
        return _Result(returncode=0, stdout="ok", stderr="")

    monkeypatch.setattr("ansible_runner_action.ansible_install.subprocess.run", fake_run)

    version_line = install_ansible("9.3.0", "full")

    assert version_line == "ansible-playbook [core 2.17.1]"
    assert any(cmd[-1] == "ansible==9.3.0" for cmd in commands)


def test_install_ansible_pip_upgrade_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_run(cmd, **kwargs):
        if "--upgrade" in cmd:
            return _Result(returncode=1, stdout="", stderr="upgrade failed")
        return _Result(returncode=0, stdout="", stderr="")

    monkeypatch.setattr("ansible_runner_action.ansible_install.subprocess.run", fake_run)

    with pytest.raises(ActionRuntimeError):
        install_ansible("latest", "core")


def test_install_ansible_install_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_run(cmd, **kwargs):
        if "--upgrade" in cmd:
            return _Result(returncode=0, stdout="", stderr="")
        if cmd[:2] != ["ansible-playbook", "--version"]:
            return _Result(returncode=1, stdout="", stderr="install failed")
        return _Result(returncode=0, stdout="ansible-playbook [core 2.17.1]\n", stderr="")

    monkeypatch.setattr("ansible_runner_action.ansible_install.subprocess.run", fake_run)

    with pytest.raises(ActionRuntimeError):
        install_ansible("latest", "core")
