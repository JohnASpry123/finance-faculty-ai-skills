#!/usr/bin/env python3
"""Confirm that a canonical dataset passes and a one-unit mutation fails."""

from __future__ import annotations

import argparse
import copy

from finance_visuals import load_json, validate_canonical


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("canonical", help="A known-good canonical income-statement JSON file")
    args = parser.parse_args()

    canonical = load_json(args.canonical)
    valid_report = validate_canonical(canonical)
    if valid_report["status"] != "PASS":
        print(
            "SELF_TEST_FAIL known-good dataset did not pass: "
            f"failures={valid_report['failure_count']}"
        )
        return 1

    broken = copy.deepcopy(canonical)
    broken["flows"][0]["value"] = float(broken["flows"][0]["value"]) + 1.0
    broken_report = validate_canonical(broken)
    if broken_report["status"] != "FAIL" or broken_report["failure_count"] < 1:
        print("SELF_TEST_FAIL a one-unit flow mutation was not rejected")
        return 1

    print(
        "SELF_TEST_PASS "
        f"valid_checks={valid_report['check_count']} "
        f"mutation_failures={broken_report['failure_count']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
