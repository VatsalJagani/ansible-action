from __future__ import annotations

import os
from dataclasses import dataclass

from .errors import ActionInputError

ACTION_INPUT_NAMES = [
    "execution_mode",
    "working_directory",
    "ansible_version",
    "ansible_install_type",
    "python_version",
    "automation_repo",
    "automation_ref",
    "automation_token",
    "inventory_repo",
    "inventory_ref",
    "inventory_token",
    "playbook_path",
    "inventory_path",
    "host_pattern",
    "ad_hoc_module",
    "ad_hoc_module_args",
    "check_mode",
    "enforce_check_mode_on_pr",
    "tags",
    "skip_tags",
    "verbosity",
    "extra_vars",
    "extra_vars_file",
    "diff_mode",
    "become",
    "become_user",
    "forks",
    "timeout",
    "start_at_task",
    "ansible_config_path",
    "vault_password_secret_env",
    "github_token",
    "ca_bundle_path",
    "artifact_name",
]


@dataclass(frozen=True)
class ActionInputs:
    execution_mode: str
    working_directory: str
    ansible_version: str
    ansible_install_type: str
    python_version: str
    automation_repo: str
    automation_ref: str
    automation_token: str | None
    inventory_repo: str
    inventory_ref: str
    inventory_token: str | None
    playbook_path: str
    inventory_path: str | None
    host_pattern: str | None
    ad_hoc_module: str | None
    ad_hoc_module_args: str | None
    check_mode: bool
    enforce_check_mode_on_pr: bool
    tags: str | None
    skip_tags: str | None
    verbosity: int
    extra_vars: str | None
    extra_vars_file: str | None
    diff_mode: bool
    become: bool
    become_user: str | None
    forks: int
    timeout: int
    start_at_task: str | None
    ansible_config_path: str | None
    vault_password_secret_env: str | None
    github_token: str | None
    ca_bundle_path: str | None
    artifact_name: str


def _read_input(name: str, default: str | None = None) -> str | None:
    env_name = f"INPUT_{name.upper().replace('-', '_')}"
    value = os.getenv(env_name)
    if value is None or value == "":
        return default
    return value


def _read_required_input(name: str) -> str:
    value = _read_input(name)
    if not value:
        raise ActionInputError(f"Missing required input: {name}")
    return value


def _read_bool(name: str, default: bool) -> bool:
    value = _read_input(name)
    if value is None:
        return default
    normalized = value.strip().lower()
    if normalized in {"true", "1", "yes", "y"}:
        return True
    if normalized in {"false", "0", "no", "n"}:
        return False
    raise ActionInputError(f"Invalid boolean for input {name}: {value}")


def _read_int(name: str, default: int) -> int:
    value = _read_input(name)
    if value is None:
        return default
    try:
        parsed = int(value)
    except ValueError as exc:
        raise ActionInputError(f"Invalid integer for input {name}: {value}") from exc
    return parsed


def parse_inputs() -> ActionInputs:
    verbosity = _read_int("verbosity", 0)
    if verbosity < 0 or verbosity > 4:
        raise ActionInputError("verbosity must be between 0 and 4")

    forks = _read_int("forks", 5)
    if forks < 1:
        raise ActionInputError("forks must be >= 1")

    timeout = _read_int("timeout", 10)
    if timeout < 1:
        raise ActionInputError("timeout must be >= 1")

    inventory_repo_default = os.getenv("GITHUB_REPOSITORY", "")
    inventory_ref_default = os.getenv("GITHUB_REF_NAME", "main")
    automation_repo_default = os.getenv("GITHUB_REPOSITORY", "")
    automation_ref_default = os.getenv("GITHUB_REF_NAME", "main")

    inputs = ActionInputs(
        execution_mode=_read_input("execution_mode", "run_playbook") or "run_playbook",
        working_directory=_read_input("working_directory", ".") or ".",
        ansible_version=_read_input("ansible_version", "latest") or "latest",
        ansible_install_type=_read_input("ansible_install_type", "core") or "core",
        python_version=_read_input("python_version", "3.11") or "3.11",
        automation_repo=(
            _read_input("automation_repo", automation_repo_default) or automation_repo_default
        ),
        automation_ref=(
            _read_input("automation_ref", automation_ref_default) or automation_ref_default
        ),
        automation_token=_read_input("automation_token"),
        inventory_repo=(
            _read_input("inventory_repo", inventory_repo_default) or inventory_repo_default
        ),
        inventory_ref=_read_input("inventory_ref", inventory_ref_default) or inventory_ref_default,
        inventory_token=_read_input("inventory_token"),
        playbook_path=_read_input("playbook_path") or "",
        inventory_path=_read_input("inventory_path"),
        host_pattern=_read_input("host_pattern"),
        ad_hoc_module=_read_input("ad_hoc_module"),
        ad_hoc_module_args=_read_input("ad_hoc_module_args"),
        check_mode=_read_bool("check_mode", False),
        enforce_check_mode_on_pr=_read_bool("enforce_check_mode_on_pr", True),
        tags=_read_input("tags"),
        skip_tags=_read_input("skip_tags"),
        verbosity=verbosity,
        extra_vars=_read_input("extra_vars"),
        extra_vars_file=_read_input("extra_vars_file"),
        diff_mode=_read_bool("diff_mode", False),
        become=_read_bool("become", False),
        become_user=_read_input("become_user"),
        forks=forks,
        timeout=timeout,
        start_at_task=_read_input("start_at_task"),
        ansible_config_path=_read_input("ansible_config_path"),
        vault_password_secret_env=_read_input("vault_password_secret_env"),
        github_token=_read_input("github_token"),
        ca_bundle_path=_read_input("ca_bundle_path"),
        artifact_name=_read_input("artifact_name", "ansible-run-artifacts")
        or "ansible-run-artifacts",
    )

    if not inputs.automation_repo:
        raise ActionInputError("automation_repo is empty and could not be defaulted")

    if not inputs.inventory_repo:
        raise ActionInputError("inventory_repo is empty and could not be defaulted")

    if inputs.ansible_install_type not in {"core", "full"}:
        raise ActionInputError("ansible_install_type must be one of: core, full")

    valid_execution_modes = {
        "install_or_upgrade_ansible",
        "run_playbook",
        "run_ad_hoc_command",
    }
    if inputs.execution_mode not in valid_execution_modes:
        raise ActionInputError(
            "execution_mode must be one of: "
            "install_or_upgrade_ansible, run_playbook, run_ad_hoc_command"
        )

    if inputs.execution_mode == "run_playbook":
        if not inputs.playbook_path:
            raise ActionInputError("playbook_path is required when execution_mode=run_playbook")
        if not inputs.inventory_path:
            raise ActionInputError("inventory_path is required when execution_mode=run_playbook")
        if inputs.ad_hoc_module or inputs.ad_hoc_module_args:
            raise ActionInputError(
                "ad_hoc_module and ad_hoc_module_args are only valid "
                "when execution_mode=run_ad_hoc_command"
            )

    if inputs.execution_mode == "run_ad_hoc_command":
        if not inputs.inventory_path:
            raise ActionInputError(
                "inventory_path is required when execution_mode=run_ad_hoc_command"
            )
        if not inputs.host_pattern:
            raise ActionInputError(
                "host_pattern is required when execution_mode=run_ad_hoc_command"
            )
        if inputs.playbook_path:
            raise ActionInputError(
                "playbook_path must be empty when execution_mode=run_ad_hoc_command"
            )
        if inputs.start_at_task:
            raise ActionInputError(
                "start_at_task is only valid when execution_mode=run_playbook"
            )
        if inputs.tags or inputs.skip_tags:
            raise ActionInputError(
                "tags and skip_tags are only valid when execution_mode=run_playbook"
            )

    if inputs.execution_mode == "install_or_upgrade_ansible":
        if inputs.ad_hoc_module or inputs.ad_hoc_module_args:
            raise ActionInputError(
                "ad_hoc_module and ad_hoc_module_args are only valid "
                "when execution_mode=run_ad_hoc_command"
            )

    event_name = os.getenv("GITHUB_EVENT_NAME", "")
    if (
        event_name == "pull_request"
        and inputs.execution_mode == "run_playbook"
        and inputs.enforce_check_mode_on_pr
        and not inputs.check_mode
    ):
        raise ActionInputError(
            "check_mode must be true for pull_request when enforce_check_mode_on_pr is enabled"
        )

    return inputs
