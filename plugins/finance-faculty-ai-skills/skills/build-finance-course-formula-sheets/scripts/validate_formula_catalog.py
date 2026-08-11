#!/usr/bin/env python3
"""Validate finance formula catalogs and reject inverted or untested formulas."""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from pathlib import Path
from typing import Any


ALLOWED_UNITS = {
    "currency",
    "currency_per_share",
    "days",
    "decimal",
    "percentage",
    "times",
    "years",
    "other",
}
BROKEN_TEXT_MARKERS = ("Ã", "â€", "âˆ", "Î", "�", "TODO", "TBD")


class FormulaError(Exception):
    pass


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return data


def finite(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def evaluate(expr: Any, inputs: dict[str, float]) -> float:
    if not isinstance(expr, dict):
        raise FormulaError("expression must be an object")
    if "var" in expr:
        name = expr["var"]
        if name not in inputs or not finite(inputs[name]):
            raise FormulaError(f"missing finite input: {name}")
        return float(inputs[name])
    if "constant" in expr:
        if not finite(expr["constant"]):
            raise FormulaError("constant must be finite")
        return float(expr["constant"])
    op = expr.get("op")
    args = expr.get("args")
    if not isinstance(args, list):
        raise FormulaError(f"operator {op!r} requires args")
    values = [evaluate(arg, inputs) for arg in args]
    if op == "add" and values:
        return sum(values)
    if op == "subtract" and len(values) == 2:
        return values[0] - values[1]
    if op == "multiply" and values:
        result = 1.0
        for value in values:
            result *= value
        return result
    if op == "divide" and len(values) == 2:
        if values[1] == 0:
            raise FormulaError("division by zero")
        return values[0] / values[1]
    if op == "power" and len(values) == 2:
        return values[0] ** values[1]
    if op == "average" and values:
        return sum(values) / len(values)
    if op == "negate" and len(values) == 1:
        return -values[0]
    raise FormulaError(f"unsupported operator or arity: {op!r}")


def collect_vars(expr: Any) -> set[str]:
    if not isinstance(expr, dict):
        return set()
    variables = {expr["var"]} if isinstance(expr.get("var"), str) else set()
    for arg in expr.get("args", []):
        variables.update(collect_vars(arg))
    return variables


def signature(expr: Any) -> str:
    return json.dumps(expr, sort_keys=True, separators=(",", ":"))


def add_check(checks: list[dict[str, str]], check_id: str, passed: bool, detail: str) -> None:
    checks.append({"check_id": check_id, "status": "PASS" if passed else "FAIL", "detail": detail})


def valid_source(source: Any) -> bool:
    return isinstance(source, dict) and all(isinstance(source.get(key), str) and source[key].strip() for key in ("document", "locator"))


def validate(catalog: dict[str, Any], registry: dict[str, Any]) -> dict[str, Any]:
    checks: list[dict[str, str]] = []
    add_check(checks, "schema-version", catalog.get("schema_version") == "1.0", "schema_version must be 1.0")
    course = catalog.get("course")
    course_ok = isinstance(course, dict) and all(course.get(key) for key in ("title", "topics", "audience"))
    add_check(checks, "course-metadata", course_ok, "course title, topics, and audience are required")
    documents = catalog.get("source_documents")
    add_check(checks, "source-documents", isinstance(documents, list) and bool(documents), "at least one source document is required")
    questions = catalog.get("organizing_questions")
    add_check(checks, "organizing-questions", isinstance(questions, list) and bool(questions), "organize the sheet around at least one question or decision")

    known = registry.get("formulas", {}) if isinstance(registry.get("formulas"), dict) else {}
    formulas = catalog.get("formulas")
    if not isinstance(formulas, list) or not formulas:
        add_check(checks, "formulas-present", False, "formulas must be a nonempty array")
        formulas = []
    else:
        add_check(checks, "formulas-present", True, f"{len(formulas)} formula(s)")

    seen: set[str] = set()
    for index, formula in enumerate(formulas):
        prefix = f"formula-{index}"
        if not isinstance(formula, dict):
            add_check(checks, prefix, False, "formula must be an object")
            continue
        formula_id = formula.get("id")
        if not isinstance(formula_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", formula_id):
            add_check(checks, f"{prefix}-id", False, "id must be lowercase hyphen-case")
            continue
        unique = formula_id not in seen
        seen.add(formula_id)
        add_check(checks, f"{formula_id}-unique", unique, "formula id must be unique")

        text_fields = ("name", "category", "equation_text", "plain_meaning", "interpretation", "common_mistake", "answer_label")
        text_ok = all(isinstance(formula.get(field), str) and formula[field].strip() for field in text_fields)
        combined_text = " ".join(str(formula.get(field, "")) for field in text_fields)
        clean_text = not any(marker in combined_text for marker in BROKEN_TEXT_MARKERS)
        add_check(checks, f"{formula_id}-teaching-content", text_ok and clean_text, "required teaching fields must be complete and free of broken encoding/placeholders")

        result_unit = formula.get("result_unit")
        multiplier = formula.get("display_multiplier")
        unit_ok = result_unit in ALLOWED_UNITS and finite(multiplier)
        if unit_ok:
            expected_multiplier = 100.0 if result_unit == "percentage" else 1.0
            unit_ok = float(multiplier) == expected_multiplier
        add_check(checks, f"{formula_id}-unit", unit_ok, "percentages require multiplier 100; other units require multiplier 1")

        expression = formula.get("expression")
        expression_vars = collect_vars(expression)
        variables = formula.get("variables")
        if isinstance(variables, list):
            variable_ids = {item.get("id") for item in variables if isinstance(item, dict)}
            variable_fields_ok = all(
                isinstance(item, dict)
                and all(isinstance(item.get(field), str) and item[field].strip() for field in ("id", "label", "unit", "basis"))
                for item in variables
            )
        else:
            variable_ids = set()
            variable_fields_ok = False
        add_check(
            checks,
            f"{formula_id}-variables",
            variable_fields_ok and variable_ids == expression_vars,
            f"declared={sorted(str(v) for v in variable_ids)}; expression={sorted(expression_vars)}",
        )

        tests = formula.get("tests")
        tests_ok = isinstance(tests, list) and bool(tests)
        test_details: list[str] = []
        if tests_ok:
            for test_index, test in enumerate(tests):
                try:
                    inputs = test["inputs"]
                    expected = test["expected"]
                    tolerance = float(test.get("tolerance", 1e-9))
                    calculated = evaluate(expression, inputs)
                    passed = finite(expected) and abs(calculated - float(expected)) <= tolerance
                    tests_ok = tests_ok and passed
                    test_details.append(f"{test_index}: calculated={calculated}, expected={expected}")
                except (KeyError, TypeError, ValueError, FormulaError) as exc:
                    tests_ok = False
                    test_details.append(f"{test_index}: {exc}")
        add_check(checks, f"{formula_id}-tests", tests_ok, "; ".join(test_details) or "at least one numeric test is required")

        source_ok = valid_source(formula.get("source"))
        caveats = formula.get("caveats")
        add_check(checks, f"{formula_id}-source-caveats", source_ok and isinstance(caveats, list) and bool(caveats), "source locator and at least one caveat are required")

        if formula_id in known:
            canonical = known[formula_id]
            registry_ok = (
                signature(expression) == signature(canonical.get("expression"))
                and result_unit == canonical.get("result_unit")
                and float(multiplier) == float(canonical.get("display_multiplier"))
            )
            detail = "matches canonical registry" if registry_ok else "expression, unit, or display multiplier differs from canonical registry"
        else:
            verification = formula.get("verification")
            registry_ok = (
                isinstance(verification, dict)
                and verification.get("status") == "verified"
                and isinstance(verification.get("method"), str)
                and len(verification["method"].strip()) >= 20
            )
            detail = "course-specific formula includes verification" if registry_ok else "unregistered formula requires verified method of at least 20 characters"
        add_check(checks, f"{formula_id}-verification", registry_ok, detail)

    failures = [check for check in checks if check["status"] == "FAIL"]
    return {
        "status": "PASS" if not failures else "FAIL",
        "summary": {"total": len(checks), "passed": len(checks) - len(failures), "failed": len(failures)},
        "checks": checks,
    }


def write_reports(result: dict[str, Any], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "checks.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    with (output_dir / "checks.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=("check_id", "status", "detail"))
        writer.writeheader()
        writer.writerows(result["checks"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("checks"))
    args = parser.parse_args()
    try:
        result = validate(load_json(args.catalog), load_json(args.registry))
        write_reports(result, args.out)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    print(f"{result['status']}: {result['summary']['passed']}/{result['summary']['total']} checks passed")
    return 0 if result["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
