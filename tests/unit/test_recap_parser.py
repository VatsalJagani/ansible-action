from ansible_runner_action.recap_parser import parse_recap


def test_parse_recap_aggregates_hosts() -> None:
    lines = [
        "PLAY RECAP *********************************************************************",
        "host1 : ok=10 changed=1 unreachable=0 failed=0 skipped=2 rescued=0 ignored=0",
        "host2 : ok=8 changed=0 unreachable=0 failed=1 skipped=1 rescued=0 ignored=0",
    ]
    recap = parse_recap(lines)
    assert recap.ok == 18
    assert recap.changed == 1
    assert recap.failed == 1
    assert recap.hosts["host1"]["ok"] == 10
