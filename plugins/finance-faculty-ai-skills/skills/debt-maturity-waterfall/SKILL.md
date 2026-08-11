---
name: debt-maturity-waterfall
description: Build audited debt-maturity waterfalls from SEC debt notes, reconciling contractual principal maturities to total principal and carrying value. Use for maturity walls, liquidity analysis, refinancing profiles, and covenant discussions.
---

# Debt Maturity Waterfall

Create a source-linked maturity schedule that keeps contractual principal, finance leases, interest, discounts/premiums, issuance costs, and carrying amount conceptually separate.

## Required workflow

1. Acquire the filed debt footnote, balance-sheet debt totals, and maturity table from the same SEC filing. Capture table/page locators when facts are not tagged.
2. Read `references/accounting-identity.md`. Identify whether buckets are calendar or fiscal years, whether “thereafter” is included, and whether finance leases or commercial paper are inside the table.
3. Populate the canonical contract using `references/canonical-contract.md`, `assets/canonical-template.json`, and `assets/artifact-spec.json`. Give each maturity bucket its own evidence record.
4. Reconcile maturity buckets to contractual principal; reconcile principal through unamortized discounts, premiums, issuance costs, and other filed adjustments to carrying value; reconcile current plus long-term debt to carrying value.
5. Investigate scope/date/classification differences. Do not plug carrying-value differences into a maturity bucket. Validate and render only on `PASS`.

## Rendering

Default to chronological columns or a waterfall with a separate “thereafter” bucket. Show total principal and, separately, the bridge to carrying value. State as-of date, currency, scale, debt types included, and whether interest or leases are excluded.

Deliver canonical JSON, checks, source map, accessible maturity table, and SVG/PNG/PDF or spreadsheet/slide output.

```text
python scripts/validate_finance_artifact.py canonical.json --spec assets/artifact-spec.json --out checks
```
