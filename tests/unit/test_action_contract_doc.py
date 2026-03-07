from pathlib import Path


def test_action_contract_mentions_v02_failure_outputs() -> None:
    content = Path("docs/ACTION_CONTRACT.md").read_text(encoding="utf-8")
    assert "failure_category" in content
    assert "failure_reason" in content
    assert "failure_hint" in content
    assert "first_failed_task" in content
