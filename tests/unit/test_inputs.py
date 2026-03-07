import os

import pytest

from ansible_action.inputs import ACTION_INPUT_NAMES, ActionInputs, parse_inputs


@pytest.fixture(autouse=True)
def clear_input_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in list(os.environ.keys()):
        if key.startswith("INPUT_"):
            monkeypatch.delenv(key, raising=False)


def _set_required(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("INPUT_PLAYBOOK_PATH", "playbooks/main.yml")
    monkeypatch.setenv("INPUT_INVENTORY_PATH", "inventory/dev/hosts.yml")
    monkeypatch.setenv("GITHUB_REPOSITORY", "org/env-repo")
    monkeypatch.setenv("GITHUB_REF_NAME", "main")


def test_parse_inputs_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_required(monkeypatch)
    monkeypatch.setenv("GITHUB_EVENT_NAME", "push")
    parsed = parse_inputs()
    assert parsed.automation_repo == "org/env-repo"
    assert parsed.automation_ref == "main"
    assert parsed.execution_mode == "run_playbook"
    assert parsed.ansible_install_type == "core"
    assert parsed.ansible_version == "latest"
    assert parsed.inventory_repo == "org/env-repo"
    assert parsed.inventory_ref == "main"
    assert parsed.verbosity == 0
    assert parsed.forks == 5
    assert parsed.timeout == 10


def test_parse_inputs_invalid_ansible_install_type(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_required(monkeypatch)
    monkeypatch.setenv("INPUT_ANSIBLE_INSTALL_TYPE", "invalid")
    with pytest.raises(ValueError):
        parse_inputs()


def test_parse_inputs_install_only_mode(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_required(monkeypatch)
    monkeypatch.setenv("INPUT_EXECUTION_MODE", "install_or_upgrade_ansible")
    parsed = parse_inputs()
    assert parsed.execution_mode == "install_or_upgrade_ansible"


def test_parse_inputs_install_only_mode_without_playbook_and_inventory(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("GITHUB_REPOSITORY", "org/env-repo")
    monkeypatch.setenv("GITHUB_REF_NAME", "main")
    monkeypatch.setenv("INPUT_EXECUTION_MODE", "install_or_upgrade_ansible")
    parsed = parse_inputs()
    assert parsed.execution_mode == "install_or_upgrade_ansible"


def test_parse_inputs_invalid_execution_mode(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_required(monkeypatch)
    monkeypatch.setenv("INPUT_EXECUTION_MODE", "invalid_mode")
    with pytest.raises(ValueError):
        parse_inputs()


def test_parse_inputs_ad_hoc_requires_host_pattern(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_required(monkeypatch)
    monkeypatch.setenv("INPUT_EXECUTION_MODE", "run_ad_hoc_command")
    with pytest.raises(ValueError):
        parse_inputs()


def test_parse_inputs_ad_hoc_requires_inventory_path(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_required(monkeypatch)
    monkeypatch.delenv("INPUT_INVENTORY_PATH", raising=False)
    monkeypatch.setenv("INPUT_EXECUTION_MODE", "run_ad_hoc_command")
    monkeypatch.setenv("INPUT_HOST_PATTERN", "all")
    with pytest.raises(ValueError):
        parse_inputs()


def test_parse_inputs_ad_hoc_mode(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("INPUT_INVENTORY_PATH", "inventory/dev/hosts.yml")
    monkeypatch.setenv("GITHUB_REPOSITORY", "org/env-repo")
    monkeypatch.setenv("GITHUB_REF_NAME", "main")
    monkeypatch.setenv("INPUT_EXECUTION_MODE", "run_ad_hoc_command")
    monkeypatch.setenv("INPUT_HOST_PATTERN", "all")
    monkeypatch.setenv("INPUT_AD_HOC_MODULE", "shell")
    monkeypatch.setenv("INPUT_AD_HOC_MODULE_ARGS", "uname -a")
    parsed = parse_inputs()
    assert parsed.execution_mode == "run_ad_hoc_command"
    assert parsed.host_pattern == "all"
    assert parsed.ad_hoc_module == "shell"
    assert parsed.ad_hoc_module_args == "uname -a"


def test_parse_inputs_ad_hoc_rejects_playbook_path(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_required(monkeypatch)
    monkeypatch.setenv("INPUT_EXECUTION_MODE", "run_ad_hoc_command")
    monkeypatch.setenv("INPUT_HOST_PATTERN", "all")
    with pytest.raises(ValueError):
        parse_inputs()


def test_parse_inputs_run_playbook_rejects_ad_hoc_fields(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_required(monkeypatch)
    monkeypatch.setenv("INPUT_EXECUTION_MODE", "run_playbook")
    monkeypatch.setenv("INPUT_AD_HOC_MODULE", "shell")
    with pytest.raises(ValueError):
        parse_inputs()


def test_parse_inputs_common_ansible_options(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_required(monkeypatch)
    monkeypatch.setenv("GITHUB_EVENT_NAME", "push")
    monkeypatch.setenv("INPUT_DIFF_MODE", "true")
    monkeypatch.setenv("INPUT_BECOME", "true")
    monkeypatch.setenv("INPUT_BECOME_USER", "root")
    monkeypatch.setenv("INPUT_FORKS", "20")
    monkeypatch.setenv("INPUT_TIMEOUT", "45")
    monkeypatch.setenv("INPUT_START_AT_TASK", "Configure app")
    monkeypatch.setenv("INPUT_ANSIBLE_CONFIG_PATH", "/tmp/ansible.cfg")

    parsed = parse_inputs()
    assert parsed.diff_mode is True
    assert parsed.become is True
    assert parsed.become_user == "root"
    assert parsed.forks == 20
    assert parsed.timeout == 45
    assert parsed.start_at_task == "Configure app"
    assert parsed.ansible_config_path == "/tmp/ansible.cfg"


def test_parse_inputs_check_mode_required_on_pr(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_required(monkeypatch)
    monkeypatch.setenv("GITHUB_EVENT_NAME", "pull_request")
    with pytest.raises(ValueError):
        parse_inputs()


def test_parse_inputs_allow_pr_when_check_mode_enabled(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_required(monkeypatch)
    monkeypatch.setenv("GITHUB_EVENT_NAME", "pull_request")
    monkeypatch.setenv("INPUT_CHECK_MODE", "true")
    parsed = parse_inputs()
    assert parsed.check_mode is True


def test_action_input_names_match_dataclass_fields() -> None:
    assert ACTION_INPUT_NAMES == list(ActionInputs.__dataclass_fields__.keys())
