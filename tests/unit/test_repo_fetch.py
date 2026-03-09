from ansible_action.repo_fetch import _metadata_value, _repo_url


def test_repo_url() -> None:
    url = _repo_url("org/repo")
    assert url == "https://github.com/org/repo.git"


def test_repo_url_invalid_repo() -> None:
    try:
        _repo_url("invalidrepo")
    except Exception as exc:  # noqa: BLE001
        assert "owner/repo" in str(exc)
    else:
        raise AssertionError("Expected invalid repository format to fail")


def test_metadata_value_defaults() -> None:
    assert _metadata_value(None, "attempts", 1) == 1
    assert _metadata_value({}, "attempts", 2) == 2
    assert _metadata_value({"attempts": 3}, "attempts", 1) == 3
