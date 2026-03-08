from __future__ import annotations

import subprocess
import sys

from .errors import ActionRuntimeError


def get_ansible_version() -> str:
    version_cmd = subprocess.run(
        ["ansible-playbook", "--version"],
        check=False,
        capture_output=True,
        text=True,
    )
    if version_cmd.returncode != 0:
        raise ActionRuntimeError(f"ansible-playbook not available: {version_cmd.stderr.strip()}")
    return version_cmd.stdout.splitlines()[0].strip()


def install_ansible(ansible_version: str, ansible_install_type: str) -> str:
    base_package = "ansible" if ansible_install_type == "full" else "ansible-core"
    package = base_package if ansible_version == "latest" else f"{base_package}=={ansible_version}"
    pip_upgrade = subprocess.run(
        [sys.executable, "-m", "pip", "install", "--upgrade", "pip"],
        check=False,
        capture_output=True,
        text=True,
    )
    if pip_upgrade.returncode != 0:
        raise ActionRuntimeError(f"Failed to upgrade pip: {pip_upgrade.stderr.strip()}")

    install = subprocess.run(
        [sys.executable, "-m", "pip", "install", "--upgrade", package],
        check=False,
        capture_output=True,
        text=True,
    )
    if install.returncode != 0:
        raise ActionRuntimeError(f"Failed to install {package}: {install.stderr.strip()}")

    return get_ansible_version()
