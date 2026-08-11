#!/usr/bin/env python3
"""Run a synthetic pass case and a deliberately corrupted fail case."""

from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

from validate_finance_artifact import load_json, validate


def fixture(spec: dict) -> dict:
    identities = [
        {
            "id": identity_id,
            "label": f"Synthetic fixture for {identity_id}",
            "lhs": {"ref": "total"},
            "rhs": {"op": "add", "args": [{"ref": "part-a"}, {"ref": "part-b"}]},
            "tolerance": 0.01,
        }
        for identity_id in spec.get("required_identity_ids", [])
    ]
    evidence = []
    series = []
    periods = max(1, int(spec.get("minimum_series_periods", 0)))
    metrics = spec.get("required_series_metrics", [])
    for evidence_id, label, value in (("part-a", "Part A", 60.0), ("part-b", "Part B", 40.0), ("total", "Total", 100.0)):
        evidence.append(
            {
                "id": evidence_id,
                "label": label,
                "kind": "reported",
                "value": value,
                "unit": "USD millions",
                "period_end": "2025-12-31",
                "provenance": {
                    "authority": "SEC",
                    "accession_number": "0000000000-25-000001",
                    "url": "https://www.sec.gov/Archives/edgar/data/1/synthetic-fixture.htm",
                    "document": "Synthetic validator fixture",
                    "locator": f"fixture#{evidence_id}",
                    "evidence_type": "xbrl",
                    "concept": f"fixture:{evidence_id}",
                    "context_ref": "FY2025",
                },
            }
        )
    for metric in metrics:
        for index in range(periods):
            evidence_id = f"series-{metric}-{index}"
            year = 2025 - index
            evidence.append(
                {
                    "id": evidence_id,
                    "label": f"{metric} {year}",
                    "kind": "reported",
                    "value": float(100 + index),
                    "unit": "USD millions" if metric != "diluted_eps" else "USD/share",
                    "period_end": f"{year}-12-31",
                    "provenance": {
                        "authority": "SEC",
                        "accession_number": "0000000000-25-000001",
                        "url": "https://www.sec.gov/Archives/edgar/data/1/synthetic-fixture.htm",
                        "document": "Synthetic validator fixture",
                        "locator": f"fixture#{evidence_id}",
                        "evidence_type": "xbrl",
                        "concept": f"fixture:{metric}",
                        "context_ref": f"FY{year}",
                    },
                }
            )
            series.append({"metric": metric, "period_end": f"{year}-12-31", "value": float(100 + index), "evidence_id": evidence_id})
    return {
        "schema_version": "1.0",
        "artifact_type": spec["artifact_type"],
        "metadata": {
            "entity_name": "Synthetic Validator Fixture",
            "cik": "0000000001",
            "accession_number": "0000000000-25-000001",
            "filing_url": "https://www.sec.gov/Archives/edgar/data/1/synthetic-fixture.htm",
            "form_type": spec.get("allowed_forms", ["10-K"])[0],
            "period_start": "2025-01-01",
            "period_end": "2025-12-31",
            "currency": "USD",
            "unit_scale": 1000000,
            "consolidation_scope": "Consolidated synthetic fixture",
            "operations_scope": "Continuing operations",
            "fixture_notice": "Synthetic data used only to test validator behavior.",
        },
        "evidence": evidence,
        "identities": identities,
        "series": series,
        "exceptions": [],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, required=True)
    args = parser.parse_args()
    spec = load_json(args.spec)
    passing = fixture(spec)
    pass_result = validate(passing, spec)
    broken = copy.deepcopy(passing)
    next(record for record in broken["evidence"] if record["id"] == "total")["value"] += 1.0
    fail_result = validate(broken, spec)
    if pass_result["status"] != "PASS" or fail_result["status"] != "FAIL":
        print(json.dumps({"pass_case": pass_result, "broken_case": fail_result}, indent=2))
        return 1
    print(f"PASS: valid fixture accepted; corrupted fixture rejected ({spec['artifact_type']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
