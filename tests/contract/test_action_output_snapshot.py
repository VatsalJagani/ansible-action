import json
from pathlib import Path

import yaml

from ansible_runner_action.outputs import OUTPUT_NAMES


def test_action_output_snapshot_matches_action_yml_and_runtime_contract() -> None:
    snapshot = json.loads(
        Path("tests/contract/action_outputs_snapshot.json").read_text(encoding="utf-8")
    )
    snapshot_outputs = snapshot["outputs"]

    action_data = yaml.safe_load(Path("action.yml").read_text(encoding="utf-8"))
    action_outputs = list(action_data["outputs"].keys())

    assert action_outputs == snapshot_outputs
    assert OUTPUT_NAMES == snapshot_outputs
