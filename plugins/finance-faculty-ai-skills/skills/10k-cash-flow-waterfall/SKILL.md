---
name: 10k-cash-flow-waterfall
description: Build audited indirect cash-flow waterfalls from a 10-K or 10-Q, reconciling net income to operating cash flow and beginning to ending cash. Use for CFO bridges, full cash movement waterfalls, and cash-flow teaching visuals.
---

# 10-K Cash Flow Waterfall

Create a source-linked waterfall that distinguishes accounting classifications from economic interpretation and closes every cash identity.

## Required workflow

1. Acquire the filed cash-flow statement, cash-policy note, and relevant supplemental disclosures from SEC EDGAR. Capture the exact XBRL contexts and filing identity.
2. Determine whether the issuer uses the indirect method, how restricted cash is treated, whether cash flows include discontinued operations, and whether the statement reports an exchange-rate effect.
3. Read `references/accounting-identity.md`. Populate the canonical contract in `references/canonical-contract.md`, using `assets/canonical-template.json` and the artifact type in `assets/artifact-spec.json`.
4. Reconcile net income through noncash and working-capital adjustments to CFO; reconcile CFO + CFI + CFF + FX to the change in cash; reconcile beginning to ending cash. Keep filed signs in data.
5. Investigate scale, sign, period, cash-definition, and acquisition/disposal classification mismatches. Never conceal an unexplained difference in “Other.”
6. Run the validator and render only on `PASS`.

## Rendering

Default to two linked panels: the indirect-method bridge to CFO, followed by the full cash rollforward. Use increases/decreases consistently, label cash versus cash-and-restricted-cash precisely, and show the exchange-rate-effect bar when filed. A single-panel waterfall is acceptable for a narrower user request.

Deliver canonical JSON, checks, source map, accessible flow table, and SVG/PNG/PDF or spreadsheet/slide output from the same validated dataset.

```text
python scripts/validate_finance_artifact.py canonical.json --spec assets/artifact-spec.json --out checks
```
