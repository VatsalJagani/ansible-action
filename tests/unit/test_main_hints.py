from ansible_action.main import _configuration_failure_hint


def test_configuration_failure_hint_for_repo_not_found() -> None:
    hint = _configuration_failure_hint("fatal: repository not found")
    assert "secrets.GITHUB_TOKEN" in hint
    assert "automation_token" in hint
    assert "inventory_token" in hint


def test_configuration_failure_hint_for_git_username_prompt_failure() -> None:
    hint = _configuration_failure_hint("fatal: could not read Username for 'https://github.com'")
    assert "secrets.GITHUB_TOKEN" in hint
    assert "cross-repo/private" in hint


def test_configuration_failure_hint_default() -> None:
    hint = _configuration_failure_hint("bad input")
    assert hint == "Verify action inputs, repository access tokens, and repository refs."
