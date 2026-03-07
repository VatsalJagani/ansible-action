from ansible_runner_action.repo_fetch import _is_transient_git_error, _repo_url


def test_transient_git_error_detection() -> None:
    assert _is_transient_git_error("Connection timed out while accessing repo") is True
    assert _is_transient_git_error("TLS handshake timeout") is True
    assert _is_transient_git_error("fatal: repository not found") is False


def test_repo_url_with_token_redaction_compatible() -> None:
    url = _repo_url("org/repo", "secret-token")
    assert url.startswith("https://x-access-token:")
    assert url.endswith("@github.com/org/repo.git")


def test_repo_url_without_token() -> None:
    url = _repo_url("org/repo", None)
    assert url == "https://github.com/org/repo.git"


def test_repo_url_invalid_repo() -> None:
    try:
        _repo_url("invalidrepo", None)
    except Exception as exc:  # noqa: BLE001
        assert "owner/repo" in str(exc)
    else:
        raise AssertionError("Expected invalid repository format to fail")
