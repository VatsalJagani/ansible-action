from __future__ import annotations

import json
from pathlib import Path

import yaml

from ansible_runner_action.inputs import ACTION_INPUT_NAMES
from ansible_runner_action.outputs import OUTPUT_NAMES

ROOT = Path(__file__).resolve().parents[1]
ACTION_YML = ROOT / "action.yml"
INPUT_SNAPSHOT = ROOT / "tests/contract/action_inputs_snapshot.json"
OUTPUT_SNAPSHOT = ROOT / "tests/contract/action_outputs_snapshot.json"


def _read_action_yml() -> dict:
    return yaml.safe_load(ACTION_YML.read_text(encoding="utf-8"))


def _build_input_snapshot(action_data: dict) -> dict:
    action_inputs = action_data["inputs"]
    input_names = list(action_inputs.keys())

    runtime_names = ACTION_INPUT_NAMES
    if input_names != runtime_names:
        raise RuntimeError(
            "Input contract mismatch between action.yml and runtime parser contract. "
            f"action.yml={input_names}, runtime={runtime_names}"
        )

    defaults: dict[str, str] = {}
    for input_name, payload in action_inputs.items():
        if "default" in payload:
            defaults[input_name] = str(payload["default"])

    return {
        "inputs": input_names,
        "defaults": defaults,
    }


def _build_output_snapshot(action_data: dict) -> dict:
    action_outputs = list(action_data["outputs"].keys())

    runtime_outputs = OUTPUT_NAMES
    if action_outputs != runtime_outputs:
        raise RuntimeError(
            "Output contract mismatch between action.yml and runtime output contract. "
            f"action.yml={action_outputs}, runtime={runtime_outputs}"
        )

    return {"outputs": action_outputs}


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    action_data = _read_action_yml()

    input_snapshot = _build_input_snapshot(action_data)
    output_snapshot = _build_output_snapshot(action_data)

    _write_json(INPUT_SNAPSHOT, input_snapshot)
    _write_json(OUTPUT_SNAPSHOT, output_snapshot)

    print(f"Updated: {INPUT_SNAPSHOT.relative_to(ROOT)}")
    print(f"Updated: {OUTPUT_SNAPSHOT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
