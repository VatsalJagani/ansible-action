from ansible_action.main import _configuration_failure_hint


def test_configuration_failure_hint_for_repo_not_found() -> None:
    hint = _configuration_failure_hint("fatal: repository not found")
    assert "private cross-repo" in hint
    assert "automation_token" in hint


def test_configuration_failure_hint_default() -> None:
    hint = _configuration_failure_hint("bad input")
    assert hint == "Verify action inputs, repository access tokens, and repository refs."
