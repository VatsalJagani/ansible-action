from ansible_runner_action.repo_fetch import RepoFetchResult


def test_repo_fetch_result_fields() -> None:
    result = RepoFetchResult(
        resolved_ref="abc123",
        attempts=4,
        retries_used=1,
        elapsed_ms=250,
    )
    assert result.resolved_ref == "abc123"
    assert result.attempts == 4
    assert result.retries_used == 1
    assert result.elapsed_ms == 250
