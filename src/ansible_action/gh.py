from __future__ import annotations

import os
import uuid
from pathlib import Path

try:
    from github_action_toolkit import core as toolkit_core  # type: ignore
except Exception:
    toolkit_core = None


class GitHubClient:
    def info(self, message: str) -> None:
        if toolkit_core:
            toolkit_core.info(message)
            return
        print(message, flush=True)

    def warning(self, message: str) -> None:
        if toolkit_core:
            toolkit_core.warning(message)
            return
        print(f"::warning::{message}", flush=True)

    def error(self, message: str) -> None:
        if toolkit_core:
            toolkit_core.error(message)
            return
        print(f"::error::{message}", flush=True)

    def add_mask(self, value: str | None) -> None:
        if not value:
            return
        if toolkit_core:
            toolkit_core.set_secret(value)
            return
        print(f"::add-mask::{value}", flush=True)

    def set_output(self, name: str, value: str) -> None:
        if toolkit_core:
            toolkit_core.set_output(name, value)
            return
        output_file = os.getenv("GITHUB_OUTPUT")
        if not output_file:
            return
        delimiter = uuid.uuid4().hex
        with Path(output_file).open("a", encoding="utf-8") as handle:
            handle.write(f"{name}<<{delimiter}\n{value}\n{delimiter}\n")

    def write_step_summary(self, markdown_text: str) -> None:
        summary_file = os.getenv("GITHUB_STEP_SUMMARY")
        if not summary_file:
            return
        with Path(summary_file).open("a", encoding="utf-8") as handle:
            handle.write(markdown_text)
            if not markdown_text.endswith("\n"):
                handle.write("\n")
