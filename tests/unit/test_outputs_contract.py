from pathlib import Path

import yaml

from ansible_runner_action.outputs import OUTPUT_NAMES, default_outputs


def test_default_outputs_match_contract_keys() -> None:
    outputs = default_outputs(
        Path("/tmp/summary.md"),
        Path("/tmp/ansible.log"),
        Path("/tmp/recap.json"),
    )
    assert sorted(outputs.keys()) == sorted(OUTPUT_NAMES)


def test_action_yml_outputs_match_contract() -> None:
    action_data = yaml.safe_load(Path("action.yml").read_text(encoding="utf-8"))
    action_outputs = sorted(action_data["outputs"].keys())
    assert action_outputs == sorted(OUTPUT_NAMES)
