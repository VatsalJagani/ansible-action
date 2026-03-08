"""Integration tests for Ansible installation and version management."""

from __future__ import annotations

import subprocess
import sys

from ansible_action.ansible_install import get_ansible_version, install_ansible


def test_ansible_install_specific_version() -> None:
    """Test installing a specific Ansible version."""
    # Install a specific older version of ansible-core
    version_to_install = "2.15.0"
    version_line = install_ansible(version_to_install, "core")

    # Validate that ansible-playbook is available
    assert "ansible-playbook" in version_line
    assert "[core" in version_line

    # Get version again to confirm it's installed
    current_version = get_ansible_version()
    assert "ansible-playbook" in current_version
    assert "[core" in current_version


def test_ansible_upgrade_from_specific_to_latest() -> None:
    """Test upgrading Ansible from a specific version to latest."""
    # First install a specific older version
    old_version = "2.15.0"
    old_version_line = install_ansible(old_version, "core")
    assert "ansible-playbook" in old_version_line
    assert "2.15" in old_version_line

    # Now upgrade to latest using pip with --upgrade flag
    upgrade_result = subprocess.run(
        [sys.executable, "-m", "pip", "install", "--upgrade", "ansible-core"],
        check=True,
        capture_output=True,
        text=True,
    )
    assert upgrade_result.returncode == 0

    # Get the new version
    new_version_line = get_ansible_version()
    assert "ansible-playbook" in new_version_line
    assert "[core" in new_version_line

    # The version string should be different
    # (Latest should be newer than 2.15.0)
    # We verify the upgrade happened by checking it doesn't say 2.15.0
    assert old_version_line != new_version_line or "2.15.0" not in new_version_line


def test_get_ansible_version_after_install() -> None:
    """Test that get_ansible_version works after installation."""
    # Install latest ansible-core
    install_ansible("latest", "core")

    # Get the version
    version_line = get_ansible_version()

    # Should contain expected format
    assert "ansible-playbook" in version_line
    assert "[core" in version_line.lower()

    # Should be able to run ansible-playbook --version directly
    result = subprocess.run(
        ["ansible-playbook", "--version"],
        check=True,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "ansible-playbook" in result.stdout
