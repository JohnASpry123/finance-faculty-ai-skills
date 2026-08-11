---
name: gaap-to-nongaap-bridge
description: Build source-linked GAAP-to-non-GAAP bridges using company reconciliations filed or furnished with the SEC. Use for adjusted earnings, adjusted operating income, adjusted EBITDA, adjusted EPS, and recurring-versus-excluded item analysis.
---

# GAAP to Non-GAAP Bridge

Reproduce and audit a disclosed reconciliation; never invent adjustments or infer a company-defined measure from news summaries.

## Required workflow

1. Acquire the GAAP measure from the financial statements and the company’s reconciliation from an SEC filing or furnished exhibit. Record each document, accession, table locator, period, unit, and definition.
2. Read `references/accounting-identity.md`. Identify the exact GAAP starting point, non-GAAP endpoint, sign of each adjustment, tax treatment, per-share treatment, and any denominator change.
3. Populate canonical JSON using `references/canonical-contract.md`, `assets/canonical-template.json`, and `assets/artifact-spec.json`. Preserve management’s labels and distinguish reported adjustments from derived tax effects.
4. Reconcile GAAP to adjusted measure, pretax to after-tax adjustments, and adjusted EPS when presented. Compare definitions across periods before making a trend chart.
5. Treat an undisclosed tax rate, inconsistent endpoint, or unexplained residual as a stop condition. Validate and render only on `PASS`.

## Rendering

Default to a waterfall from the GAAP measure through individually labeled adjustments to the company-defined endpoint. State that the endpoint is non-GAAP, name the source exhibit, and show tax/per-share mechanics when relevant. Do not visually imply that exclusions are inherently nonrecurring.

Deliver canonical JSON, checks, definition/transparency note, provenance table, and visual output.

```text
python scripts/validate_finance_artifact.py canonical.json --spec assets/artifact-spec.json --out checks
```
