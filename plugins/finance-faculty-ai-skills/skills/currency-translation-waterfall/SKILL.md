---
name: currency-translation-waterfall
description: Build audited currency-translation and cumulative translation adjustment waterfalls from SEC OCI and equity disclosures. Use for CTA rollforwards, translation OCI bridges, reclassification analysis, and currency effects on equity.
---

# Currency Translation Waterfall

Create a source-linked rollforward that distinguishes translation adjustments in OCI from transaction gains/losses in earnings and from cash-flow exchange-rate effects.

## Required workflow

1. Acquire the statement of comprehensive income, accumulated OCI/CTA rollforward, equity statement, tax effects, and foreign-currency note from the SEC filing. Capture exact periods, contexts, units, and ownership scope.
2. Read `references/accounting-identity.md`. Identify beginning CTA, current-period translation OCI, tax, reclassifications, noncontrolling-interest attribution, and ending CTA. Determine whether disclosed OCI amounts are pretax or net of tax.
3. Populate canonical JSON using `references/canonical-contract.md`, `assets/canonical-template.json`, and `assets/artifact-spec.json`. Preserve filed signs and label derived after-tax amounts.
4. Reconcile pretax translation OCI through tax to after-tax OCI, then roll beginning CTA through all movements to ending CTA.
5. Diagnose attribution, tax-basis, period, sign, and AOCI-component mismatches. Do not use the cash-flow FX effect as a CTA plug. Validate and render only on `PASS`.

## Rendering

Default to a waterfall from beginning to ending CTA with separate current translation, tax, reclassification, and attribution bars. Add a second small pretax-to-after-tax bridge when it improves clarity. State whether balances are parent-only or include noncontrolling interests.

Deliver canonical JSON, checks, source map, accessible rollforward table, and SVG/PNG/PDF or spreadsheet/slide output.

```text
python scripts/validate_finance_artifact.py canonical.json --spec assets/artifact-spec.json --out checks
```
