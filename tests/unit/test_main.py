from __future__ import annotations

from pathlib import Path

import pytest

import ansible_runner_action.main as main_module
from ansible_runner_action.errors import ActionInputError
from ansible_runner_action.failure_analysis import FailureAnalysis
from ansible_runner_action.inputs import ActionInputs
from ansible_runner_action.recap_parser import Recap


class _FakeGitHubClient:
    def __init__(self) -> None:
        self.outputs: dict[str, str] = {}
        self.summaries: list[str] = []
        self.errors: list[str] = []

    def info(self, message: str) -> None:
        return None

    def warning(self, message: str) -> None:
        return None

    def error(self, message: str) -> None:
        self.errors.append(message)

    def add_mask(self, value: str | None) -> None:
        return None

    def set_output(self, name: str, value: str) -> None:
        self.outputs[name] = value

    def write_step_summary(self, markdown_text: str) -> None:
        self.summaries.append(markdown_text)


def _install_mode_inputs() -> ActionInputs:
    return ActionInputs(
        execution_mode="install_or_upgrade_ansible",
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
        inventory_path=None,
        host_pattern=None,
        ad_hoc_module=None,
        ad_hoc_module_args=None,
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
        ansible_config_path=None,
        vault_password_secret_env=None,
        github_token=None,
        ca_bundle_path=None,
        artifact_name="ansible-run-artifacts",
    )


def test_main_install_mode_success(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    fake_gh = _FakeGitHubClient()

    monkeypatch.setenv("RUNNER_TEMP", str(tmp_path))
    monkeypatch.setattr(main_module, "GitHubClient", lambda: fake_gh)
    monkeypatch.setattr(main_module, "parse_inputs", lambda: _install_mode_inputs())
    monkeypatch.setattr(main_module, "install_ansible", lambda *_: "ansible-playbook [core 2.17.0]")
    monkeypatch.setattr(main_module, "get_ansible_version", lambda: "unused")
    monkeypatch.setattr(main_module, "parse_recap", lambda lines: Recap())
    monkeypatch.setattr(
        main_module,
        "analyze_failure",
        lambda lines, exit_code: FailureAnalysis(
            category="none",
            reason="Execution completed successfully",
            hint="No remediation required",
            first_failed_task=None,
        ),
    )
    monkeypatch.setattr(main_module, "build_summary", lambda **_: "summary")
    monkeypatch.setattr(main_module, "cleanup_vault_file", lambda *_: None)

    exit_code = main_module.main()

    assert exit_code == 0
    assert fake_gh.outputs["status"] == "success"
    assert fake_gh.outputs["exit_code"] == "0"
    assert fake_gh.summaries


def test_main_configuration_error_sets_outputs(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    fake_gh = _FakeGitHubClient()

    monkeypatch.setenv("RUNNER_TEMP", str(tmp_path))
    monkeypatch.setattr(main_module, "GitHubClient", lambda: fake_gh)

    def _raise_input_error() -> ActionInputs:
        raise ActionInputError("bad input")

    monkeypatch.setattr(main_module, "parse_inputs", _raise_input_error)
    monkeypatch.setattr(main_module, "cleanup_vault_file", lambda *_: None)

    exit_code = main_module.main()

    assert exit_code == 1
    assert fake_gh.outputs["status"] == "failure"
    assert fake_gh.outputs["failure_category"] == "configuration"
    assert "bad input" in fake_gh.outputs["failure_reason"]
