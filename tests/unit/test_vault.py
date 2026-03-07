from pathlib import Path

import pytest

from ansible_runner_action.vault import cleanup_vault_file, prepare_vault_password_file


def test_prepare_and_cleanup_vault_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANSIBLE_VAULT_PASSWORD", "supersecret")
    context = prepare_vault_password_file("ANSIBLE_VAULT_PASSWORD", tmp_path)
    assert context.password_file is not None
    assert context.password_file.exists()
    assert context.password_file.read_text(encoding="utf-8") == "supersecret"

    cleanup_vault_file(context)
    assert not context.password_file.exists()


def test_prepare_vault_file_missing_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ANSIBLE_VAULT_PASSWORD", raising=False)
    with pytest.raises(ValueError):
        prepare_vault_password_file("ANSIBLE_VAULT_PASSWORD", tmp_path)
