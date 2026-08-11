#!/usr/bin/env python3
"""Validate a canonical financial visual and emit auditable checks."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from finance_visuals import load_json, validate_canonical, write_check_exports


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("canonical", help="Canonical JSON file")
    parser.add_argument("--out", required=True, help="Output directory for checks.json/checks.csv")
    parser.add_argument("--tolerance", type=float, default=None, help="Override reconciliation tolerance")
    args = parser.parse_args()

    report = validate_canonical(load_json(args.canonical), args.tolerance)
    write_check_exports(report, Path(args.out))
    print(f"RECONCILIATION_{report['status']} checks={report['check_count']} failures={report['failure_count']}")
    if report["status"] != "PASS":
        for item in report["checks"]:
            if item["status"] == "FAIL":
                print(f"FAIL {item['check_id']}: actual={item['actual']} expected={item['expected']}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
