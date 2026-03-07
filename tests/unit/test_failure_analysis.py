from ansible_runner_action.failure_analysis import analyze_failure


def test_failure_classification_connectivity() -> None:
    lines = [
        "TASK [Ping] *********************************************************",
        "fatal: [host1]: UNREACHABLE! => {\"changed\": false}",
    ]
    analysis = analyze_failure(lines, exit_code=2)
    assert analysis.category == "connectivity"
    assert analysis.first_failed_task == "Ping"


def test_failure_classification_authentication() -> None:
    lines = ["fatal: [host1]: FAILED! => permission denied"]
    analysis = analyze_failure(lines, exit_code=2)
    assert analysis.category == "authentication"


def test_failure_analysis_success() -> None:
    analysis = analyze_failure([], exit_code=0)
    assert analysis.category == "none"
