from pathlib import Path

from ansible_runner_action.failure_analysis import FailureAnalysis
from ansible_runner_action.inputs import ActionInputs
from ansible_runner_action.recap_parser import Recap
from ansible_runner_action.summary import build_summary


def test_summary_contains_core_fields() -> None:
    inputs = ActionInputs(
        automation_repo="org/automation",
        automation_ref="main",
        automation_token="token1",
        inventory_repo="org/inventory",
        inventory_ref="main",
        inventory_token="token2",
        playbook_path="playbooks/a.yml",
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
        vault_password_secret_env="ANSIBLE_VAULT_PASSWORD",
        github_token="token3",
        ca_bundle_path=None,
        artifact_name="artifact",
    )
    recap = Recap(ok=3, changed=1, unreachable=0, failed=0, skipped=0, rescued=0, ignored=0)
    failure_analysis = FailureAnalysis(
        category="none",
        reason="Execution completed successfully",
        hint="No remediation required",
        first_failed_task=None,
    )

    output = build_summary(
        inputs=inputs,
        ansible_version_line="ansible-playbook [core 2.17.0]",
        command_string="ansible-playbook -i inv play.yml",
        automation_sha="abc123",
        inventory_sha="def456",
        automation_fetch_attempts=4,
        automation_fetch_retries=1,
        automation_fetch_elapsed_ms=220,
        inventory_fetch_attempts=3,
        inventory_fetch_retries=0,
        inventory_fetch_elapsed_ms=130,
        recap=recap,
        failure_analysis=failure_analysis,
        exit_code=0,
        log_path=Path("/tmp/ansible.log"),
        recap_json_path=Path("/tmp/play_recap.json"),
    )

    assert "Ansible Action Summary" in output
    assert "Status:** Success" in output
    assert "changed" in output
    assert "Repository Fetch Observability" in output
    assert "Failure Analysis" in output
    assert "token1" not in output
    assert "token2" not in output
    assert "token3" not in output
