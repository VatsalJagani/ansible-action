from __future__ import annotations

import os
from pathlib import Path

import github_action_toolkit as toolkit_core


class GitHubClient:
    def info(self, message: str) -> None:
        toolkit_core.info(message)

    def warning(self, message: str) -> None:
        toolkit_core.warning(message)

    def error(self, message: str) -> None:
        toolkit_core.error(message)

    def add_mask(self, value: str | None) -> None:
        if not value:
            return
        toolkit_core.add_mask(value)

    def set_output(self, name: str, value: str) -> None:
        toolkit_core.set_output(name, value)

    def write_step_summary(self, markdown_text: str) -> None:
        summary_file = os.getenv("GITHUB_STEP_SUMMARY")
        if not summary_file:
            return
        with Path(summary_file).open("a", encoding="utf-8") as handle:
            handle.write(markdown_text)
            if not markdown_text.endswith("\n"):
                handle.write("\n")
