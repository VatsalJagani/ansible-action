from pathlib import Path

from ansible_action.failure_analysis import FailureAnalysis
from ansible_action.inputs import ActionInputs
from ansible_action.recap_parser import Recap
from ansible_action.special_logs import SpecialLog
from ansible_action.summary import build_summary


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
    assert "Status:** ✅ Success" in output
    assert "changed" in output
    assert "Automation repo & ref" in output
    assert "org/automation (abc123)" in output
    assert "Inventory repo & ref" in output
    assert "org/inventory (def456)" in output
    assert "Play Recap Totals (Playbook - playbooks/a.yml)" in output
    assert "Repository Fetch Observability" in output
    assert "Failure Analysis" in output
    assert "token1" not in output
    assert "token2" not in output
    assert "token3" not in output

    assert output.index("### 📦 Repository Fetch Observability") > output.index(
        "### ⚙️ Inputs Snapshot"
    )


def test_summary_redacts_sensitive_key_value_pairs() -> None:
    inputs = ActionInputs(
        automation_repo="org/automation",
        automation_ref="main",
        automation_token=None,
        inventory_repo="org/inventory",
        inventory_ref="main",
        inventory_token=None,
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
        verbosity=0,
        extra_vars="db_password=super-secret api_key=abc123",
        extra_vars_file=None,
        diff_mode=False,
        become=False,
        become_user=None,
        forks=5,
        timeout=10,
        start_at_task=None,
        ansible_config_path=None,
        vault_password_secret_env="ANSIBLE_VAULT_PASSWORD",
        github_token=None,
        ca_bundle_path=None,
        artifact_name="artifact",
    )
    recap = Recap(ok=1, changed=0, unreachable=0, failed=0, skipped=0, rescued=0, ignored=0)
    failure_analysis = FailureAnalysis(
        category="none",
        reason="Execution completed successfully",
        hint="No remediation required",
        first_failed_task=None,
    )

    output = build_summary(
        inputs=inputs,
        ansible_version_line="ansible-playbook [core 2.17.0]",
        command_string=(
            "ansible-playbook -e db_password=super-secret "
            "-e api_key=abc123 -i inv play.yml"
        ),
        automation_sha="abc123",
        inventory_sha="def456",
        automation_fetch_attempts=1,
        automation_fetch_retries=0,
        automation_fetch_elapsed_ms=50,
        inventory_fetch_attempts=1,
        inventory_fetch_retries=0,
        inventory_fetch_elapsed_ms=50,
        recap=recap,
        failure_analysis=failure_analysis,
        exit_code=0,
        log_path=Path("/tmp/ansible.log"),
        recap_json_path=Path("/tmp/play_recap.json"),
    )

    assert "db_password=super-secret" not in output
    assert "api_key=abc123" not in output
    assert "db_password=***" in output
    assert "api_key=***" in output


def test_summary_uses_adhoc_context_in_recap_heading() -> None:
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
        ad_hoc_module_args="pwd",
        ansible_install_type="core",
        ansible_version="latest",
        python_version="3.11",
        check_mode=False,
        enforce_check_mode_on_pr=True,
        tags=None,
        skip_tags=None,
        verbosity=0,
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
        artifact_name="artifact",
    )
    recap = Recap(ok=1, changed=0, unreachable=0, failed=0, skipped=0, rescued=0, ignored=0)
    failure_analysis = FailureAnalysis(
        category="none",
        reason="Execution completed successfully",
        hint="No remediation required",
        first_failed_task=None,
    )

    output = build_summary(
        inputs=inputs,
        ansible_version_line="ansible [core 2.17.0]",
        command_string="ansible all -m shell -a pwd -i inv",
        automation_sha="abc123",
        inventory_sha="def456",
        automation_fetch_attempts=1,
        automation_fetch_retries=0,
        automation_fetch_elapsed_ms=50,
        inventory_fetch_attempts=1,
        inventory_fetch_retries=0,
        inventory_fetch_elapsed_ms=50,
        recap=recap,
        failure_analysis=failure_analysis,
        exit_code=0,
        log_path=Path("/tmp/ansible.log"),
        recap_json_path=Path("/tmp/play_recap.json"),
    )

    assert "Play Recap Totals (Adhoc Command - pwd)" in output
    assert "Playbook -" not in output


def test_summary_includes_special_logs() -> None:
    """Test that special logs are included in the summary when present."""
    inputs = ActionInputs(
        automation_repo="org/automation",
        automation_ref="main",
        automation_token=None,
        inventory_repo="org/inventory",
        inventory_ref="main",
        inventory_token=None,
        playbook_path="playbooks/deploy.yml",
        inventory_path="inventory/prod/hosts.yml",
        working_directory=".",
        execution_mode="run_playbook",
        host_pattern="all",
        ad_hoc_module=None,
        ad_hoc_module_args=None,
        ansible_install_type="core",
        ansible_version="latest",
        python_version="3.11",
        check_mode=False,
        enforce_check_mode_on_pr=True,
        tags=None,
        skip_tags=None,
        verbosity=0,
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
        artifact_name="artifact",
    )
    recap = Recap(ok=5, changed=2, unreachable=0, failed=0, skipped=0, rescued=0, ignored=0)
    failure_analysis = FailureAnalysis(
        category="none",
        reason="Execution completed successfully",
        hint="No remediation required",
        first_failed_task=None,
    )
    special_logs = [
        SpecialLog(message="Starting deployment to production", line_number=10),
        SpecialLog(message="Database backup completed successfully", line_number=45),
        SpecialLog(message="Application deployed to version 2.5.0", line_number=78),
    ]

    output = build_summary(
        inputs=inputs,
        ansible_version_line="ansible-playbook [core 2.17.0]",
        command_string="ansible-playbook -i inv play.yml",
        automation_sha="abc123",
        inventory_sha="def456",
        automation_fetch_attempts=1,
        automation_fetch_retries=0,
        automation_fetch_elapsed_ms=50,
        inventory_fetch_attempts=1,
        inventory_fetch_retries=0,
        inventory_fetch_elapsed_ms=50,
        recap=recap,
        failure_analysis=failure_analysis,
        exit_code=0,
        log_path=Path("/tmp/ansible.log"),
        recap_json_path=Path("/tmp/play_recap.json"),
        special_logs=special_logs,
    )

    assert "### 📝 Special Logs" in output
    assert "Starting deployment to production" in output
    assert "Database backup completed successfully" in output
    assert "Application deployed to version 2.5.0" in output
    assert "Custom log messages captured from playbook execution:" in output


def test_summary_excludes_special_logs_when_empty() -> None:
    """Test that special logs section is not included when no special logs exist."""
    inputs = ActionInputs(
        automation_repo="org/automation",
        automation_ref="main",
        automation_token=None,
        inventory_repo="org/inventory",
        inventory_ref="main",
        inventory_token=None,
        playbook_path="playbooks/deploy.yml",
        inventory_path="inventory/prod/hosts.yml",
        working_directory=".",
        execution_mode="run_playbook",
        host_pattern="all",
        ad_hoc_module=None,
        ad_hoc_module_args=None,
        ansible_install_type="core",
        ansible_version="latest",
        python_version="3.11",
        check_mode=False,
        enforce_check_mode_on_pr=True,
        tags=None,
        skip_tags=None,
        verbosity=0,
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
        automation_fetch_attempts=1,
        automation_fetch_retries=0,
        automation_fetch_elapsed_ms=50,
        inventory_fetch_attempts=1,
        inventory_fetch_retries=0,
        inventory_fetch_elapsed_ms=50,
        recap=recap,
        failure_analysis=failure_analysis,
        exit_code=0,
        log_path=Path("/tmp/ansible.log"),
        recap_json_path=Path("/tmp/play_recap.json"),
        special_logs=[],
    )

    assert "### 📝 Special Logs" not in output


def test_summary_redacts_special_logs_with_sensitive_data() -> None:
    """Test that special logs containing sensitive data are redacted."""
    inputs = ActionInputs(
        automation_repo="org/automation",
        automation_ref="main",
        automation_token=None,
        inventory_repo="org/inventory",
        inventory_ref="main",
        inventory_token=None,
        playbook_path="playbooks/deploy.yml",
        inventory_path="inventory/prod/hosts.yml",
        working_directory=".",
        execution_mode="run_playbook",
        host_pattern="all",
        ad_hoc_module=None,
        ad_hoc_module_args=None,
        ansible_install_type="core",
        ansible_version="latest",
        python_version="3.11",
        check_mode=False,
        enforce_check_mode_on_pr=True,
        tags=None,
        skip_tags=None,
        verbosity=0,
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
        artifact_name="artifact",
    )
    recap = Recap(ok=1, changed=0, unreachable=0, failed=0, skipped=0, rescued=0, ignored=0)
    failure_analysis = FailureAnalysis(
        category="none",
        reason="Execution completed successfully",
        hint="No remediation required",
        first_failed_task=None,
    )
    special_logs = [
        SpecialLog(message="Connecting with api_key=secret123 password=pass456", line_number=10),
    ]

    output = build_summary(
        inputs=inputs,
        ansible_version_line="ansible-playbook [core 2.17.0]",
        command_string="ansible-playbook -i inv play.yml",
        automation_sha="abc123",
        inventory_sha="def456",
        automation_fetch_attempts=1,
        automation_fetch_retries=0,
        automation_fetch_elapsed_ms=50,
        inventory_fetch_attempts=1,
        inventory_fetch_retries=0,
        inventory_fetch_elapsed_ms=50,
        recap=recap,
        failure_analysis=failure_analysis,
        exit_code=0,
        log_path=Path("/tmp/ansible.log"),
        recap_json_path=Path("/tmp/play_recap.json"),
        special_logs=special_logs,
    )

    assert "### 📝 Special Logs" in output
    assert "secret123" not in output
    assert "pass456" not in output
    assert "api_key=***" in output
    assert "password=***" in output

