from __future__ import annotations

from pathlib import Path

import yaml


def _normalize_text(value: str) -> str:
    return " ".join(value.replace("`", "").strip(" .").split()).lower()


def _parse_markdown_table(section_title: str) -> list[dict[str, str]]:
    lines = Path("README.md").read_text(encoding="utf-8").splitlines()
    start = None
    for idx, line in enumerate(lines):
        if line.strip() == f"## {section_title}":
            start = idx + 1
            break
    if start is None:
        raise AssertionError(f"Section '{section_title}' not found in README.md")

    table_lines: list[str] = []
    for line in lines[start:]:
        stripped = line.strip()
        if stripped.startswith("## "):
            break
        if stripped.startswith("|"):
            table_lines.append(stripped)
        elif table_lines and stripped == "":
            break

    if not table_lines:
        raise AssertionError(f"No table found under section '{section_title}'")

    header_cells = [cell.strip() for cell in table_lines[0].strip("|").split("|")]
    rows: list[dict[str, str]] = []
    for line in table_lines[1:]:
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if all(cell.startswith("---") for cell in cells):
            continue
        if len(cells) != len(header_cells):
            continue
        rows.append(dict(zip(header_cells, cells, strict=False)))

    if not rows:
        raise AssertionError(f"No data rows parsed for section '{section_title}'")

    return rows


def test_readme_inputs_match_action_yml_contract() -> None:
    readme_rows = _parse_markdown_table("Action Inputs")
    action_data = yaml.safe_load(Path("action.yml").read_text(encoding="utf-8"))
    action_inputs = action_data["inputs"]

    readme_input_names = [row["Input"].strip("`") for row in readme_rows]
    assert readme_input_names == list(action_inputs.keys())

    description_mismatches: list[str] = []

    for row in readme_rows:
        name = row["Input"].strip("`")
        input_data = action_inputs[name]

        readme_required = row["Required"].strip("`").lower()
        expected_required = "yes" if input_data.get("required", False) else "no"
        assert readme_required == expected_required

        readme_default = row["Default"].strip("`").strip()
        if readme_default == "-" or readme_default == "":
            readme_default = ""
        expected_default = str(input_data.get("default", ""))
        assert readme_default == expected_default

        expected_desc = _normalize_text(input_data["description"])
        readme_desc = _normalize_text(row["Description"])
        if readme_desc != expected_desc:
            description_mismatches.append(
                f"{name}: README='{row['Description']}' vs action.yml='{input_data['description']}'"
            )

    assert not description_mismatches, "Input description mismatches:\n" + "\n".join(
        description_mismatches
    )


def test_readme_outputs_match_action_yml_contract() -> None:
    readme_rows = _parse_markdown_table("Action Output Variables")
    action_data = yaml.safe_load(Path("action.yml").read_text(encoding="utf-8"))
    action_outputs = action_data["outputs"]

    readme_output_names = [row["Output"].strip("`") for row in readme_rows]
    assert readme_output_names == list(action_outputs.keys())

    description_mismatches: list[str] = []

    for row in readme_rows:
        name = row["Output"].strip("`")
        expected_desc = _normalize_text(action_outputs[name]["description"])
        readme_desc = _normalize_text(row["Description"])
        if readme_desc != expected_desc:
            description_mismatches.append(
                f"{name}: README='{row['Description']}' vs "
                f"action.yml='{action_outputs[name]['description']}'"
            )

    assert not description_mismatches, "Output description mismatches:\n" + "\n".join(
        description_mismatches
    )
