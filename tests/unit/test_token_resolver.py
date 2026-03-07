from ansible_runner_action.token_resolver import resolve_token


def test_specific_token_precedence(monkeypatch) -> None:
    monkeypatch.setenv("GITHUB_TOKEN", "env-token")
    assert resolve_token("specific", "generic") == "specific"


def test_generic_token_precedence(monkeypatch) -> None:
    monkeypatch.setenv("GITHUB_TOKEN", "env-token")
    assert resolve_token(None, "generic") == "generic"


def test_env_fallback(monkeypatch) -> None:
    monkeypatch.setenv("GITHUB_TOKEN", "env-token")
    assert resolve_token(None, None) == "env-token"


def test_no_token(monkeypatch) -> None:
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    assert resolve_token(None, None) is None
