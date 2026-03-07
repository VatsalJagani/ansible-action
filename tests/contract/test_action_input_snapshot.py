import json
from pathlib import Path

import yaml

from ansible_runner_action.inputs import ACTION_INPUT_NAMES


def test_action_input_snapshot_matches_action_yml_and_runtime_contract() -> None:
    snapshot = json.loads(
        Path("tests/contract/action_inputs_snapshot.json").read_text(encoding="utf-8")
    )
    snapshot_inputs = snapshot["inputs"]
    snapshot_defaults = snapshot["defaults"]

    action_data = yaml.safe_load(Path("action.yml").read_text(encoding="utf-8"))
    action_inputs = action_data["inputs"]

    assert list(action_inputs.keys()) == snapshot_inputs
    assert ACTION_INPUT_NAMES == snapshot_inputs

    for input_name, expected_default in snapshot_defaults.items():
        assert str(action_inputs[input_name].get("default", "")) == str(expected_default)
