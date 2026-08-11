---
name: dupont-roe-tree
description: Build reconciled three-step DuPont ROE trees using filed net income, revenue, average assets, and average equity. Use to explain return on equity, compare issuers or years, or diagnose margin, efficiency, and leverage drivers.
---

# DuPont ROE Tree

Create a source-linked tree in which ROE equals net margin × asset turnover × equity multiplier and also agrees with the direct average-equity calculation.

## Required workflow

1. Acquire SEC-filed income statements and balance sheets for the target year and prior-year ending balances. Record exact facts, contexts, units, and attribution scope.
2. Choose and state the numerator: normally net income attributable to common shareholders when the denominator is common equity. Do not mix consolidated net income with parent-only or common-only equity.
3. Read `references/accounting-identity.md`; calculate simple average assets and equity from matched beginning/end dates unless a different method is explicitly requested.
4. Build canonical JSON using `references/canonical-contract.md`, `assets/canonical-template.json`, and the artifact type in `assets/artifact-spec.json`. Mark ratios and averages as derived with formulas and source IDs.
5. Validate both the component product and direct ROE. Treat negative or near-zero equity as a diagnostic exception; a mathematically valid but economically misleading tree requires a warning.
6. Render only after `PASS`.

## Rendering

Use a left-to-right or top-down tree: ROE branches to net margin, asset turnover, and equity multiplier, with each ratio branching to its filed numerator and denominator. Show percentages/multiples with calculation precision and filing amounts at reported scale. For comparisons, keep denominator definitions constant and place periods or companies in aligned columns.

Deliver canonical JSON, checks, source map, formula table, and SVG/PNG/PDF or slide/spreadsheet output.

```text
python scripts/validate_finance_artifact.py canonical.json --spec assets/artifact-spec.json --out checks
```
