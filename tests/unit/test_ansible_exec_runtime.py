from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest

from ansible_runner_action.ansible_exec import build_ad_hoc_command, run_ansible_command
from ansible_runner_action.inputs import ActionInputs


class _FakeStdout:
    def __iter__(self):
        return iter(["TOKEN line\n", "ok line\n"])


class _FakeProcess:
    def __init__(self) -> None:
        self.stdout = _FakeStdout()

    def wait(self) -> int:
        return 0


def _sample_inputs() -> ActionInputs:
    return ActionInputs(
        execution_mode="run_ad_hoc_command",
        working_directory=".",
        ansible_version="latest",
        ansible_install_type="core",
        python_version="3.11",
        automation_repo="org/automation",
        automation_ref="main",
        automation_token=None,
        inventory_repo="org/inventory",
        inventory_ref="main",
        inventory_token=None,
        playbook_path="",
        inventory_path="inventory/dev/hosts.yml",
        host_pattern="all",
        ad_hoc_module="shell",
        ad_hoc_module_args="echo hi",
        check_mode=False,
        enforce_check_mode_on_pr=True,
        tags=None,
        skip_tags=None,
        verbosity=1,
        extra_vars=None,
        extra_vars_file=None,
        diff_mode=False,
        become=False,
        become_user=None,
        forks=5,
        timeout=10,
        start_at_task=None,
        ansible_config_path="/tmp/ansible.cfg",
        vault_password_secret_env=None,
        github_token=None,
        ca_bundle_path="/tmp/ca.pem",
        artifact_name="ansible-run-artifacts",
    )


def test_run_ansible_command_redacts_output(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    captured_env = {}

    def fake_popen(command, cwd, stdout, stderr, text, bufsize, env):
        captured_env.update(env)
        return _FakeProcess()

    monkeypatch.setattr("ansible_runner_action.ansible_exec.subprocess.Popen", fake_popen)

    log_path = tmp_path / "ansible.log"
    result = run_ansible_command(
        inputs=_sample_inputs(),
        cwd=tmp_path,
        command=["ansible", "all", "-m", "ping"],
        log_path=log_path,
        secrets_to_mask=["TOKEN"],
    )

    assert result.exit_code == 0
    assert "TOKEN" not in "\n".join(result.lines)
    assert "***" in "\n".join(result.lines)
    assert captured_env["REQUESTS_CA_BUNDLE"] == "/tmp/ca.pem"
    assert captured_env["ANSIBLE_CONFIG"] == "/tmp/ansible.cfg"


def test_build_ad_hoc_command_defaults_module() -> None:
    inputs = _sample_inputs()
    inputs = replace(inputs, ad_hoc_module=None)

    cmd = build_ad_hoc_command(inputs, Path("/tmp/inventory.yml"), None)

    assert cmd[0] == "ansible"
    assert "-m" in cmd
    assert "shell" in cmd
