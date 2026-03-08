"""Integration tests for Ansible playbook execution and ad-hoc commands."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from ansible_action.ansible_install import install_ansible


def test_playbook_execution_with_marker_file() -> None:
    """Test running a playbook and validating its execution."""
    # Ensure Ansible is installed
    install_ansible("latest", "core")

    # Define paths
    test_marker = Path("/tmp/ansible_playbook_test_marker.txt")
    fixtures_path = Path(__file__).parent.parent / "fixtures/ansible"
    playbook_path = fixtures_path / "playbooks/playbook_run_test.yml"
    inventory_path = fixtures_path / "inventory/hosts.yml"

    # Remove marker file if it exists from previous run
    if test_marker.exists():
        test_marker.unlink()

    # Verify playbook and inventory exist
    assert playbook_path.exists(), f"Playbook not found: {playbook_path}"
    assert inventory_path.exists(), f"Inventory not found: {inventory_path}"

    # Run the playbook
    result = subprocess.run(
        [
            "ansible-playbook",
            str(playbook_path),
            "-i",
            str(inventory_path),
            "-v",
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    # Verify playbook ran successfully
    assert result.returncode == 0, f"Playbook failed: {result.stderr}"
    assert "PLAY RECAP" in result.stdout

    # Verify the marker file was created
    assert test_marker.exists(), "Marker file was not created by playbook"

    # Verify marker file has content
    content = test_marker.read_text()
    assert len(content) > 0, "Marker file is empty"

    # Clean up
    if test_marker.exists():
        test_marker.unlink()


def test_ad_hoc_command_file_creation() -> None:
    """Test running an ad-hoc command to create a file."""
    # Ensure Ansible is installed
    install_ansible("latest", "core")

    # Create a unique test file path
    test_file = Path(f"/tmp/ansible_adhoc_test_{os.getpid()}.txt")

    # Remove file if it exists from previous run
    if test_file.exists():
        test_file.unlink()

    # Get inventory path
    fixtures_path = Path(__file__).parent.parent / "fixtures/ansible"
    inventory_path = fixtures_path / "inventory/hosts.yml"
    assert inventory_path.exists(), f"Inventory not found: {inventory_path}"

    # Run ad-hoc command to create a file using the file module
    result = subprocess.run(
        [
            "ansible",
            "all",
            "-i",
            str(inventory_path),
            "-m",
            "file",
            "-a",
            f"path={test_file} state=touch mode=0644",
            "-v",
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    # Verify command ran successfully
    assert result.returncode == 0, f"Ad-hoc command failed: {result.stderr}"

    # Verify the file was created
    assert test_file.exists(), f"File was not created by ad-hoc command: {test_file}"

    # Clean up
    if test_file.exists():
        test_file.unlink()


def test_ad_hoc_command_with_shell_module() -> None:
    """Test running an ad-hoc command with shell module."""
    # Ensure Ansible is installed
    install_ansible("latest", "core")

    # Create a unique test file path
    test_file = Path(f"/tmp/ansible_shell_test_{os.getpid()}.txt")

    # Remove file if it exists from previous run
    if test_file.exists():
        test_file.unlink()

    # Get inventory path
    fixtures_path = Path(__file__).parent.parent / "fixtures/ansible"
    inventory_path = fixtures_path / "inventory/hosts.yml"
    assert inventory_path.exists(), f"Inventory not found: {inventory_path}"

    # Run ad-hoc shell command to create a file
    result = subprocess.run(
        [
            "ansible",
            "all",
            "-i",
            str(inventory_path),
            "-m",
            "shell",
            "-a",
            f"echo 'Test content' > {test_file}",
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    # Verify command ran successfully
    assert result.returncode == 0, f"Ad-hoc shell command failed: {result.stderr}"

    # Verify the file was created
    assert test_file.exists(), f"File was not created by shell command: {test_file}"

    # Verify file has expected content
    content = test_file.read_text().strip()
    assert "Test content" in content

    # Clean up
    if test_file.exists():
        test_file.unlink()
