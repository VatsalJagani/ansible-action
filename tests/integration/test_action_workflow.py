from pathlib import Path

from ansible_runner_action.ansible_exec import build_ad_hoc_command, build_ansible_command
from ansible_runner_action.inputs import ActionInputs


def test_build_ansible_command_includes_limit_and_check_mode() -> None:
    inputs = ActionInputs(
        automation_repo="org/automation",
        automation_ref="main",
        automation_token=None,
        inventory_repo="org/inventory",
        inventory_ref="main",
        inventory_token=None,
        playbook_path="playbooks/run.yml",
        inventory_path="inventory/dev/hosts.yml",
        working_directory=".",
        execution_mode="run_playbook",
        host_pattern="indexers",
        ad_hoc_module=None,
        ad_hoc_module_args=None,
        ansible_install_type="core",
        ansible_version="latest",
        python_version="3.11",
        check_mode=True,
        enforce_check_mode_on_pr=True,
        tags="upgrade",
        skip_tags="danger",
        verbosity=2,
        extra_vars="env=dev",
        extra_vars_file=None,
        diff_mode=True,
        become=True,
        become_user="root",
        forks=12,
        timeout=30,
        start_at_task="Configure app",
        ansible_config_path="/tmp/ansible.cfg",
        vault_password_secret_env=None,
        github_token=None,
        ca_bundle_path=None,
        artifact_name="ansible-run-artifacts",
    )

    cmd = build_ansible_command(
        inputs=inputs,
        playbook_path=Path("/tmp/playbooks/run.yml"),
        inventory_path=Path("/tmp/inventory/hosts.yml"),
        vault_password_file=None,
    )

    assert "--check" in cmd
    assert "-l" in cmd
    assert "indexers" in cmd
    assert "--tags" in cmd
    assert "upgrade" in cmd
    assert "--skip-tags" in cmd
    assert "danger" in cmd
    assert "--diff" in cmd
    assert "--become" in cmd
    assert "--become-user" in cmd
    assert "root" in cmd
    assert "--forks" in cmd
    assert "12" in cmd
    assert "--timeout" in cmd
    assert "30" in cmd
    assert "--start-at-task" in cmd
    assert "Configure app" in cmd
    assert "-vv" in cmd


def test_build_ad_hoc_command_includes_module_and_args() -> None:
    inputs = ActionInputs(
        automation_repo="org/automation",
        automation_ref="main",
        automation_token=None,
        inventory_repo="org/inventory",
        inventory_ref="main",
        inventory_token=None,
        playbook_path="",
        inventory_path="inventory/dev/hosts.yml",
        working_directory=".",
        execution_mode="run_ad_hoc_command",
        host_pattern="all",
        ad_hoc_module="shell",
        ad_hoc_module_args="uname -a",
        ansible_install_type="core",
        ansible_version="latest",
        python_version="3.11",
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

    cmd = build_ad_hoc_command(
        inputs=inputs,
        inventory_path=Path("/tmp/inventory/hosts.yml"),
        vault_password_file=None,
    )

    assert cmd[0] == "ansible"
    assert "all" in cmd
    assert "-m" in cmd
    assert "shell" in cmd
    assert "-a" in cmd
    assert "uname -a" in cmd
