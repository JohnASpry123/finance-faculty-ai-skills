#!/usr/bin/env python3
"""Fail-closed validator for provenance-rich finance visualization datasets."""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path
from typing import Any


REQUIRED_METADATA = (
    "entity_name",
    "cik",
    "accession_number",
    "filing_url",
    "form_type",
    "period_end",
    "currency",
    "unit_scale",
    "consolidation_scope",
    "operations_scope",
)


class ValidationError(Exception):
    """Raised when an expression cannot be evaluated."""


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def finite_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def expression_refs(expr: Any) -> set[str]:
    if not isinstance(expr, dict):
        return set()
    refs = {expr["ref"]} if isinstance(expr.get("ref"), str) else set()
    for arg in expr.get("args", []):
        refs.update(expression_refs(arg))
    return refs


def evaluate(expr: Any, values: dict[str, float]) -> float:
    if not isinstance(expr, dict):
        raise ValidationError("expression must be an object")
    if "ref" in expr:
        ref = expr["ref"]
        if ref not in values:
            raise ValidationError(f"unknown evidence reference: {ref}")
        return values[ref]
    if "constant" in expr:
        constant = expr["constant"]
        if not finite_number(constant):
            raise ValidationError("constant must be a finite number")
        return float(constant)

    op = expr.get("op")
    args = expr.get("args")
    if not isinstance(args, list):
        raise ValidationError(f"operator {op!r} requires an args array")
    evaluated = [evaluate(arg, values) for arg in args]
    if op == "add":
        if not evaluated:
            raise ValidationError("add requires at least one argument")
        return sum(evaluated)
    if op == "subtract":
        if len(evaluated) != 2:
            raise ValidationError("subtract requires exactly two arguments")
        return evaluated[0] - evaluated[1]
    if op == "multiply":
        if not evaluated:
            raise ValidationError("multiply requires at least one argument")
        product = 1.0
        for value in evaluated:
            product *= value
        return product
    if op == "divide":
        if len(evaluated) != 2:
            raise ValidationError("divide requires exactly two arguments")
        if evaluated[1] == 0:
            raise ValidationError("division by zero")
        return evaluated[0] / evaluated[1]
    if op == "average":
        if not evaluated:
            raise ValidationError("average requires at least one argument")
        return sum(evaluated) / len(evaluated)
    if op == "absolute":
        if len(evaluated) != 1:
            raise ValidationError("absolute requires exactly one argument")
        return abs(evaluated[0])
    if op == "negate":
        if len(evaluated) != 1:
            raise ValidationError("negate requires exactly one argument")
        return -evaluated[0]
    raise ValidationError(f"unsupported operator: {op!r}")


def add_check(checks: list[dict[str, Any]], check_id: str, passed: bool, detail: str) -> None:
    checks.append({"check_id": check_id, "status": "PASS" if passed else "FAIL", "detail": detail})


def validate(dataset: dict[str, Any], spec: dict[str, Any]) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    expected_type = spec.get("artifact_type")
    add_check(
        checks,
        "artifact-type",
        dataset.get("artifact_type") == expected_type,
        f"expected {expected_type!r}; found {dataset.get('artifact_type')!r}",
    )

    metadata = dataset.get("metadata")
    metadata_ok = isinstance(metadata, dict) and all(metadata.get(field) not in (None, "") for field in REQUIRED_METADATA)
    add_check(checks, "metadata-completeness", metadata_ok, "required filing and scope fields must be populated")
    if isinstance(metadata, dict):
        allowed_forms = spec.get("allowed_forms", [])
        if allowed_forms:
            add_check(
                checks,
                "allowed-form",
                metadata.get("form_type") in allowed_forms,
                f"form_type must be one of {allowed_forms}",
            )
        filing_url = metadata.get("filing_url", "")
        add_check(
            checks,
            "filing-url",
            isinstance(filing_url, str) and filing_url.startswith("https://www.sec.gov/"),
            "filing_url must be an SEC HTTPS URL",
        )

    evidence = dataset.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        add_check(checks, "evidence-present", False, "evidence must be a nonempty array")
        evidence = []
    else:
        add_check(checks, "evidence-present", True, f"{len(evidence)} evidence records")

    values: dict[str, float] = {}
    evidence_records: dict[str, dict[str, Any]] = {}
    duplicate_ids: set[str] = set()
    for index, item in enumerate(evidence):
        if not isinstance(item, dict):
            continue
        evidence_id = item.get("id")
        if not isinstance(evidence_id, str) or not evidence_id:
            continue
        if evidence_id in evidence_records:
            duplicate_ids.add(evidence_id)
        evidence_records[evidence_id] = item
        if finite_number(item.get("value")):
            values[evidence_id] = float(item["value"])

    for index, item in enumerate(evidence):
        if not isinstance(item, dict):
            add_check(checks, f"evidence-{index}", False, "record must be an object")
            continue
        evidence_id = item.get("id")
        if not isinstance(evidence_id, str) or not evidence_id:
            add_check(checks, f"evidence-{index}-id", False, "record requires a nonempty id")
            continue
        value = item.get("value")
        if not finite_number(value):
            add_check(checks, f"evidence-{evidence_id}-value", False, "value must be finite numeric")
            continue

        kind = item.get("kind")
        if kind == "reported":
            provenance = item.get("provenance")
            required_provenance = ("authority", "accession_number", "url", "document", "locator", "evidence_type", "concept")
            provenance_ok = isinstance(provenance, dict) and all(provenance.get(field) not in (None, "") for field in required_provenance)
            if provenance_ok and spec.get("require_sec_authority", True):
                provenance_ok = provenance.get("authority") == "SEC" and str(provenance.get("url", "")).startswith("https://www.sec.gov/")
            if provenance_ok and provenance.get("evidence_type") == "xbrl":
                provenance_ok = bool(provenance.get("context_ref"))
            period_ok = bool(item.get("period_end"))
            unit_ok = bool(item.get("unit"))
            add_check(
                checks,
                f"evidence-{evidence_id}-provenance",
                provenance_ok and period_ok and unit_ok,
                "reported facts require SEC source, accession, locator, concept, period, and unit; XBRL requires context_ref",
            )
        elif kind == "derived":
            formula = item.get("formula")
            source_ids = item.get("source_evidence_ids")
            try:
                calculated = evaluate(formula, values)
                refs = expression_refs(formula)
                sources_ok = isinstance(source_ids, list) and refs == set(source_ids)
                tolerance = float(item.get("tolerance", spec.get("default_tolerance", 0.5)))
                passed = abs(calculated - float(value)) <= tolerance and sources_ok
                detail = f"reported={value}; calculated={calculated}; tolerance={tolerance}; source ids match={sources_ok}"
            except (ValidationError, TypeError, ValueError) as exc:
                passed = False
                detail = str(exc)
            add_check(checks, f"derived-{evidence_id}", passed, detail)
        else:
            add_check(checks, f"evidence-{evidence_id}-kind", False, "kind must be reported or derived")

    add_check(checks, "unique-evidence-ids", not duplicate_ids, f"duplicates: {sorted(duplicate_ids)}")

    identities = dataset.get("identities")
    if not isinstance(identities, list):
        identities = []
        add_check(checks, "identities-present", False, "identities must be an array")
    identity_ids: set[str] = set()
    for index, identity in enumerate(identities):
        if not isinstance(identity, dict):
            add_check(checks, f"identity-{index}", False, "identity must be an object")
            continue
        identity_id = identity.get("id")
        if not isinstance(identity_id, str) or not identity_id:
            add_check(checks, f"identity-{index}-id", False, "identity requires an id")
            continue
        identity_ids.add(identity_id)
        try:
            lhs = evaluate(identity.get("lhs"), values)
            rhs = evaluate(identity.get("rhs"), values)
            tolerance = float(identity.get("tolerance", spec.get("default_tolerance", 0.5)))
            difference = lhs - rhs
            passed = abs(difference) <= tolerance
            detail = f"lhs={lhs}; rhs={rhs}; difference={difference}; tolerance={tolerance}"
        except (ValidationError, TypeError, ValueError) as exc:
            passed = False
            detail = str(exc)
        add_check(checks, f"identity-{identity_id}", passed, detail)

    required_ids = set(spec.get("required_identity_ids", []))
    missing_ids = sorted(required_ids - identity_ids)
    add_check(checks, "required-identities", not missing_ids, f"missing: {missing_ids}")

    series = dataset.get("series", [])
    if not isinstance(series, list):
        series = []
        add_check(checks, "series-shape", False, "series must be an array")
    series_metrics: dict[str, set[str]] = {}
    series_ok = True
    for index, row in enumerate(series):
        if not isinstance(row, dict):
            series_ok = False
            continue
        metric = row.get("metric")
        period_end = row.get("period_end")
        evidence_id = row.get("evidence_id")
        if not isinstance(metric, str) or not period_end or evidence_id not in values:
            series_ok = False
            continue
        if "value" in row and (not finite_number(row["value"]) or abs(float(row["value"]) - values[evidence_id]) > float(spec.get("default_tolerance", 0.5))):
            series_ok = False
        series_metrics.setdefault(metric, set()).add(str(period_end))
    add_check(checks, "series-links", series_ok, "every series row must link to matching evidence")
    minimum_periods = int(spec.get("minimum_series_periods", 0))
    for metric in spec.get("required_series_metrics", []):
        count = len(series_metrics.get(metric, set()))
        add_check(checks, f"series-{metric}", count >= minimum_periods, f"{count} distinct periods; minimum {minimum_periods}")

    exceptions = dataset.get("exceptions", [])
    if not isinstance(exceptions, list):
        add_check(checks, "exceptions-shape", False, "exceptions must be an array")
    else:
        blockers = [
            item
            for item in exceptions
            if not isinstance(item, dict)
            or (item.get("material", True) and item.get("status", "open") not in ("resolved", "accepted-immaterial"))
        ]
        add_check(
            checks,
            "unresolved-material-exceptions",
            not blockers,
            f"{len(blockers)} unresolved material exception(s)",
        )

    failures = [check for check in checks if check["status"] == "FAIL"]
    return {
        "status": "PASS" if not failures else "FAIL",
        "artifact_type": dataset.get("artifact_type"),
        "checks": checks,
        "summary": {"total": len(checks), "passed": len(checks) - len(failures), "failed": len(failures)},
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
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("checks"))
    args = parser.parse_args()
    try:
        result = validate(load_json(args.dataset), load_json(args.spec))
        write_reports(result, args.out)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    print(f"{result['status']}: {result['summary']['passed']}/{result['summary']['total']} checks passed")
    return 0 if result["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
