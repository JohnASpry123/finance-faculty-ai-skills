#!/usr/bin/env python3
"""Confirm the validator accepts the example and rejects an inverted ratio."""

from __future__ import annotations

import copy
from pathlib import Path

from validate_formula_catalog import load_json, validate


def main() -> int:
    skill_dir = Path(__file__).resolve().parents[1]
    catalog = load_json(skill_dir / "assets" / "finance-310-example-catalog.json")
    registry = load_json(skill_dir / "assets" / "known-formulas.json")
    passing = validate(catalog, registry)

    broken = copy.deepcopy(catalog)
    current_ratio = next(item for item in broken["formulas"] if item["id"] == "current-ratio")
    current_ratio["expression"]["args"].reverse()
    failing = validate(broken, registry)

    if passing["status"] != "PASS" or failing["status"] != "FAIL":
        print(f"Unexpected results: valid={passing['status']}; inverted={failing['status']}")
        return 1
    print("PASS: valid catalog accepted; inverted current ratio rejected")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
