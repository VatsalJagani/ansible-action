from __future__ import annotations

import json
import os
import sys
import traceback
from pathlib import Path

from .ansible_exec import AnsibleRunResult, build_ad_hoc_command, run_ansible, run_ansible_command
from .ansible_install import get_ansible_version, install_ansible
from .errors import ActionInputError, ActionRuntimeError
from .failure_analysis import analyze_failure
from .gh import GitHubClient
from .inputs import parse_inputs
from .outputs import default_outputs
from .recap_parser import parse_recap
from .repo_fetch import clone_repository
from .special_logs import extract_special_logs
from .summary import build_summary
from .token_resolver import resolve_token
from .vault import VaultContext, cleanup_vault_file, prepare_vault_password_file


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _configuration_failure_hint(error_message: str) -> str:
    lower = error_message.lower()
    if "repository not found" in lower or "could not read username" in lower:
        return (
            "Verify repository name/ref and credentials. Pass explicit automation_token and/or "
            "inventory_token (for example ${{ secrets.GITHUB_TOKEN }} for current workflow repo "
            "defaults, or a PAT/app token for cross-repo/private access)."
        )
    return "Verify action inputs, repository access tokens, and repository refs."


def main() -> int:
    gh = GitHubClient()

    run_dir = Path(os.getenv("RUNNER_TEMP", "/tmp")) / "ansible-action-run"
    run_dir.mkdir(parents=True, exist_ok=True)

    summary_path = run_dir / "summary.md"
    log_path = run_dir / "ansible.log"
    recap_json_path = run_dir / "play_recap.json"

    vault_context = VaultContext(password_file=None, password_value=None)
    exit_code = 1

    outputs = default_outputs(
        summary_path=summary_path,
        log_path=log_path,
        recap_json_path=recap_json_path,
    )

    try:
        inputs = parse_inputs()

        automation_sha = "n/a"
        inventory_sha = "n/a"
        automation_fetch_attempts = 0
        automation_fetch_retries = 0
        automation_fetch_elapsed_ms = 0
        inventory_fetch_attempts = 0
        inventory_fetch_retries = 0
        inventory_fetch_elapsed_ms = 0

        ansible_result = AnsibleRunResult(
            exit_code=0,
            command_string="n/a (install_or_upgrade_ansible mode)",
            log_path=log_path,
            lines=[],
        )

        if inputs.execution_mode in {"run_playbook", "run_ad_hoc_command"}:
            automation_token = resolve_token(inputs.automation_token, inputs.github_token)
            inventory_token = resolve_token(inputs.inventory_token, inputs.github_token)

            gh.add_mask(automation_token)
            gh.add_mask(inventory_token)

            automation_dir = run_dir / "automation-repo"
            inventory_dir = run_dir / "inventory-repo"

            gh.info(f"Cloning automation repo: {inputs.automation_repo}@{inputs.automation_ref}")
            automation_fetch = clone_repository(
                repo=inputs.automation_repo,
                ref=inputs.automation_ref,
                token=automation_token,
                target_dir=automation_dir,
            )

            gh.info(f"Cloning inventory repo: {inputs.inventory_repo}@{inputs.inventory_ref}")
            inventory_fetch = clone_repository(
                repo=inputs.inventory_repo,
                ref=inputs.inventory_ref,
                token=inventory_token,
                target_dir=inventory_dir,
            )

            automation_sha = automation_fetch.resolved_ref
            inventory_sha = inventory_fetch.resolved_ref
            automation_fetch_attempts = automation_fetch.attempts
            automation_fetch_retries = automation_fetch.retries_used
            automation_fetch_elapsed_ms = automation_fetch.elapsed_ms
            inventory_fetch_attempts = inventory_fetch.attempts
            inventory_fetch_retries = inventory_fetch.retries_used
            inventory_fetch_elapsed_ms = inventory_fetch.elapsed_ms

            outputs["automation_repo_resolved_ref"] = automation_sha
            outputs["inventory_repo_resolved_ref"] = inventory_sha
            outputs["automation_fetch_attempts"] = str(automation_fetch_attempts)
            outputs["automation_fetch_retries"] = str(automation_fetch_retries)
            outputs["automation_fetch_elapsed_ms"] = str(automation_fetch_elapsed_ms)
            outputs["inventory_fetch_attempts"] = str(inventory_fetch_attempts)
            outputs["inventory_fetch_retries"] = str(inventory_fetch_retries)
            outputs["inventory_fetch_elapsed_ms"] = str(inventory_fetch_elapsed_ms)

        if inputs.execution_mode == "install_or_upgrade_ansible":
            gh.info(
                "Installing ansible package "
                f"(type={inputs.ansible_install_type}, version={inputs.ansible_version})"
            )
            ansible_version_line = install_ansible(
                inputs.ansible_version,
                inputs.ansible_install_type,
            )
        else:
            gh.info("Using ansible available on runner without install/upgrade step")
            ansible_version_line = get_ansible_version()

        if inputs.execution_mode in {"run_playbook", "run_ad_hoc_command"}:
            vault_context = prepare_vault_password_file(inputs.vault_password_secret_env, run_dir)
            gh.add_mask(vault_context.password_value)

            automation_token = resolve_token(inputs.automation_token, inputs.github_token)
            inventory_token = resolve_token(inputs.inventory_token, inputs.github_token)

            automation_dir = run_dir / "automation-repo"
            inventory_dir = run_dir / "inventory-repo"
            inventory_path = inventory_dir / (inputs.inventory_path or "")
            if not inventory_path.exists():
                raise ActionInputError(f"inventory_path not found: {inventory_path}")

            secrets_to_mask = [
                item
                for item in [
                    automation_token,
                    inventory_token,
                    inputs.github_token,
                    vault_context.password_value,
                ]
                if item
            ]

            if inputs.execution_mode == "run_playbook":
                playbook_path = automation_dir / inputs.playbook_path
                if not playbook_path.exists():
                    raise ActionInputError(f"playbook_path not found: {playbook_path}")

                ansible_result = run_ansible(
                    inputs=inputs,
                    cwd=automation_dir / inputs.working_directory,
                    playbook_path=playbook_path,
                    inventory_path=inventory_path,
                    vault_password_file=vault_context.password_file,
                    log_path=log_path,
                    secrets_to_mask=secrets_to_mask,
                )
            else:
                command = build_ad_hoc_command(
                    inputs=inputs,
                    inventory_path=inventory_path,
                    vault_password_file=vault_context.password_file,
                )
                ansible_result = run_ansible_command(
                    inputs=inputs,
                    cwd=automation_dir / inputs.working_directory,
                    command=command,
                    log_path=log_path,
                    secrets_to_mask=secrets_to_mask,
                )

        recap = parse_recap(ansible_result.lines)
        failure_analysis = analyze_failure(ansible_result.lines, ansible_result.exit_code)
        special_logs = extract_special_logs(ansible_result.lines)
        recap_payload = {
            "ok": recap.ok,
            "changed": recap.changed,
            "unreachable": recap.unreachable,
            "failed": recap.failed,
            "skipped": recap.skipped,
            "rescued": recap.rescued,
            "ignored": recap.ignored,
            "hosts": recap.hosts,
            "failure_category": failure_analysis.category,
            "failure_reason": failure_analysis.reason,
            "failure_hint": failure_analysis.hint,
            "first_failed_task": failure_analysis.first_failed_task,
        }
        _write_json(recap_json_path, recap_payload)

        summary_text = build_summary(
            inputs=inputs,
            ansible_version_line=ansible_version_line,
            command_string=ansible_result.command_string,
            automation_sha=automation_sha,
            inventory_sha=inventory_sha,
            automation_fetch_attempts=automation_fetch_attempts,
            automation_fetch_retries=automation_fetch_retries,
            automation_fetch_elapsed_ms=automation_fetch_elapsed_ms,
            inventory_fetch_attempts=inventory_fetch_attempts,
            inventory_fetch_retries=inventory_fetch_retries,
            inventory_fetch_elapsed_ms=inventory_fetch_elapsed_ms,
            recap=recap,
            failure_analysis=failure_analysis,
            exit_code=ansible_result.exit_code,
            log_path=log_path,
            recap_json_path=recap_json_path,
            special_logs=special_logs,
        )
        summary_path.write_text(summary_text, encoding="utf-8")
        gh.write_step_summary(summary_text)

        exit_code = ansible_result.exit_code
        outputs["status"] = "success" if exit_code == 0 else "failure"
        outputs["exit_code"] = str(exit_code)
        outputs["changed"] = str(recap.changed)
        outputs["failed"] = str(recap.failed)
        outputs["unreachable"] = str(recap.unreachable)
        outputs["ok"] = str(recap.ok)
        outputs["skipped"] = str(recap.skipped)
        outputs["rescued"] = str(recap.rescued)
        outputs["ignored"] = str(recap.ignored)
        outputs["failure_category"] = failure_analysis.category
        outputs["failure_reason"] = failure_analysis.reason
        outputs["failure_hint"] = failure_analysis.hint
        outputs["first_failed_task"] = failure_analysis.first_failed_task or ""

    except (ActionInputError, ActionRuntimeError) as exc:
        gh.error(str(exc))
        outputs["failure_reason"] = str(exc)
        outputs["failure_hint"] = _configuration_failure_hint(str(exc))
        outputs["failure_category"] = "configuration"
        summary_path.write_text(
            "## 📘 Ansible Action Summary\n\n"
            "![Status: Failure](https://img.shields.io/badge/Status-Failure-red) "
            "![Category: configuration](https://img.shields.io/badge/Category-configuration-orange)\n\n"
            "- **Status:** ❌ Failure\n"
            "- **Category:** `configuration`\n"
            f"- **Error:** {exc}\n",
            encoding="utf-8",
        )
        gh.write_step_summary(summary_path.read_text(encoding="utf-8"))
    except Exception as exc:
        gh.error(f"Unexpected error: {exc}")
        gh.error(traceback.format_exc())
        outputs["failure_reason"] = str(exc)
        outputs["failure_hint"] = (
            "Check runtime logs for stack trace details and retry after fixing the root cause."
        )
        outputs["failure_category"] = "runtime"
        summary_path.write_text(
            "## 📘 Ansible Action Summary\n\n"
            "![Status: Failure](https://img.shields.io/badge/Status-Failure-red) "
            "![Category: runtime](https://img.shields.io/badge/Category-runtime-red)\n\n"
            "- **Status:** ❌ Failure\n"
            "- **Category:** `runtime`\n"
            f"- **Error:** {exc}\n",
            encoding="utf-8",
        )
        gh.write_step_summary(summary_path.read_text(encoding="utf-8"))
    finally:
        cleanup_vault_file(vault_context)
        if not recap_json_path.exists():
            _write_json(
                recap_json_path,
                {
                    "ok": 0,
                    "changed": 0,
                    "unreachable": 0,
                    "failed": 0,
                    "skipped": 0,
                    "rescued": 0,
                    "ignored": 0,
                    "hosts": {},
                    "failure_category": outputs.get("failure_category", ""),
                    "failure_reason": outputs.get("failure_reason", ""),
                    "failure_hint": outputs.get("failure_hint", ""),
                    "first_failed_task": outputs.get("first_failed_task") or None,
                },
            )
        for key, value in outputs.items():
            gh.set_output(key, value)
        _write_json(run_dir / "outputs.json", outputs)

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
