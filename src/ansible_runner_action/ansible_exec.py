from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .inputs import ActionInputs


@dataclass
class AnsibleRunResult:
    exit_code: int
    command_string: str
    log_path: Path
    lines: list[str]


def _redact(text: str, secrets: list[str]) -> str:
    redacted = text
    for secret in secrets:
        if not secret:
            continue
        redacted = redacted.replace(secret, "***")
    return redacted


def build_ansible_command(
    inputs: ActionInputs,
    playbook_path: Path,
    inventory_path: Path,
    vault_password_file: Path | None,
) -> list[str]:
    cmd = ["ansible-playbook", "-i", str(inventory_path), str(playbook_path)]

    if inputs.check_mode:
        cmd.append("--check")
    if inputs.diff_mode:
        cmd.append("--diff")
    if inputs.become:
        cmd.append("--become")
    if inputs.become_user:
        cmd.extend(["--become-user", inputs.become_user])
    if inputs.forks:
        cmd.extend(["--forks", str(inputs.forks)])
    if inputs.timeout:
        cmd.extend(["--timeout", str(inputs.timeout)])
    if inputs.start_at_task:
        cmd.extend(["--start-at-task", inputs.start_at_task])
    if inputs.host_pattern:
        cmd.extend(["-l", inputs.host_pattern])
    if inputs.tags:
        cmd.extend(["--tags", inputs.tags])
    if inputs.skip_tags:
        cmd.extend(["--skip-tags", inputs.skip_tags])
    if inputs.extra_vars:
        cmd.extend(["-e", inputs.extra_vars])
    if inputs.extra_vars_file:
        cmd.extend(["-e", f"@{inputs.extra_vars_file}"])
    if vault_password_file:
        cmd.extend(["--vault-password-file", str(vault_password_file)])
    if inputs.verbosity > 0:
        cmd.append("-" + "v" * inputs.verbosity)

    return cmd


def build_ad_hoc_command(
    inputs: ActionInputs,
    inventory_path: Path,
    vault_password_file: Path | None,
) -> list[str]:
    host_pattern = inputs.host_pattern or "all"
    module_name = inputs.ad_hoc_module or "shell"

    cmd = [
        "ansible",
        host_pattern,
        "-i",
        str(inventory_path),
        "-m",
        module_name,
    ]

    if inputs.ad_hoc_module_args:
        cmd.extend(["-a", inputs.ad_hoc_module_args])
    if inputs.become:
        cmd.append("--become")
    if inputs.become_user:
        cmd.extend(["--become-user", inputs.become_user])
    if inputs.forks:
        cmd.extend(["--forks", str(inputs.forks)])
    if inputs.timeout:
        cmd.extend(["--timeout", str(inputs.timeout)])
    if inputs.extra_vars:
        cmd.extend(["-e", inputs.extra_vars])
    if inputs.extra_vars_file:
        cmd.extend(["-e", f"@{inputs.extra_vars_file}"])
    if vault_password_file:
        cmd.extend(["--vault-password-file", str(vault_password_file)])
    if inputs.verbosity > 0:
        cmd.append("-" + "v" * inputs.verbosity)

    return cmd


def run_ansible_command(
    inputs: ActionInputs,
    cwd: Path,
    command: list[str],
    log_path: Path,
    secrets_to_mask: list[str],
) -> AnsibleRunResult:
    command_string = " ".join(command)

    env = os.environ.copy()
    if inputs.ca_bundle_path:
        env["REQUESTS_CA_BUNDLE"] = inputs.ca_bundle_path
    if inputs.ansible_config_path:
        env["ANSIBLE_CONFIG"] = inputs.ansible_config_path

    lines: list[str] = []
    log_path.parent.mkdir(parents=True, exist_ok=True)

    with log_path.open("w", encoding="utf-8") as log_handle:
        process = subprocess.Popen(
            command,
            cwd=str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            env=env,
        )
        assert process.stdout is not None
        for raw in process.stdout:
            line = _redact(raw.rstrip("\n"), secrets_to_mask)
            print(line, flush=True)
            log_handle.write(line + "\n")
            lines.append(line)

        exit_code = process.wait()

    return AnsibleRunResult(
        exit_code=exit_code,
        command_string=_redact(command_string, secrets_to_mask),
        log_path=log_path,
        lines=lines,
    )


def run_ansible(
    inputs: ActionInputs,
    cwd: Path,
    playbook_path: Path,
    inventory_path: Path,
    vault_password_file: Path | None,
    log_path: Path,
    secrets_to_mask: list[str],
) -> AnsibleRunResult:
    command = build_ansible_command(inputs, playbook_path, inventory_path, vault_password_file)
    return run_ansible_command(
        inputs=inputs,
        cwd=cwd,
        command=command,
        log_path=log_path,
        secrets_to_mask=secrets_to_mask,
    )
