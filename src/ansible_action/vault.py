from __future__ import annotations

import os
import stat
import tempfile
from dataclasses import dataclass
from pathlib import Path

from .errors import ActionInputError


@dataclass
class VaultContext:
    password_file: Path | None
    password_value: str | None


def prepare_vault_password_file(secret_env_name: str | None, temp_dir: Path) -> VaultContext:
    if not secret_env_name:
        return VaultContext(password_file=None, password_value=None)

    password_value = os.getenv(secret_env_name)
    if not password_value:
        raise ActionInputError(
            f"vault_password_secret_env points to missing or empty env var: {secret_env_name}"
        )

    temp_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w", delete=False, dir=temp_dir, prefix="vault_", suffix=".txt"
    ) as f:
        f.write(password_value)
        password_file = Path(f.name)

    password_file.chmod(stat.S_IRUSR | stat.S_IWUSR)
    return VaultContext(password_file=password_file, password_value=password_value)


def cleanup_vault_file(context: VaultContext) -> None:
    if context.password_file and context.password_file.exists():
        context.password_file.unlink()
