---
name: fcf-reconciliation
description: Build transparent free-cash-flow reconciliations from SEC-filed operating cash flow and capital spending evidence. Use for CFO-to-FCF bridges, FCF margin analysis, multi-year FCF comparisons, and teaching non-GAAP definition choices.
---

# FCF Reconciliation

Create a reconciliation that labels free cash flow as a derived, non-GAAP measure and defines capital expenditures explicitly.

## Required workflow

1. Acquire operating cash flow and every included capital-spending line from the filed cash-flow statement and notes. If using management’s definition, acquire the filed earnings release or furnished 8-K exhibit containing that definition.
2. Read `references/accounting-identity.md`. Choose a definition and state whether capitalized software, acquisitions, asset-sale proceeds, or finance-lease additions are included. Do not silently switch definitions across periods.
3. Populate canonical JSON using `references/canonical-contract.md`, `assets/canonical-template.json`, and `assets/artifact-spec.json`. Mark FCF and FCF margin as derived.
4. Reconcile the included capex components, CFO minus capex to FCF, and FCF divided by revenue to FCF margin. Keep acquisition cash flows out unless the stated definition includes them.
5. Diagnose sign, classification, period, and definition mismatches. Validate and render only on `PASS`.

## Rendering

Default to a CFO-to-FCF waterfall with a definition box and, when useful, a small margin or multi-year companion chart. Label management-defined and analyst-defined variants separately rather than blending them.

Deliver canonical JSON, checks, definition memo, provenance table, and visual output.

```text
python scripts/validate_finance_artifact.py canonical.json --spec assets/artifact-spec.json --out checks
```
