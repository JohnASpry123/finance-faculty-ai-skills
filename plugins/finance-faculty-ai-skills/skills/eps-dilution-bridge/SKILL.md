---
name: eps-dilution-bridge
description: Build audited EPS dilution bridges from basic to diluted weighted-average shares and earnings per share. Use for option, RSU, convertible, participating-security, and if-converted dilution analysis based on SEC filings.
---

# EPS Dilution Bridge

Explain how the filed basic numerator and share count become diluted EPS while preserving anti-dilutive exclusions and numerator adjustments.

## Required workflow

1. Acquire the EPS note and income-statement attribution facts from the SEC filing. Capture basic/diluted numerators, weighted-average shares, security effects, anti-dilutive disclosures, and contexts.
2. Read `references/accounting-identity.md`. Determine whether the numerator changes under if-converted or participating-security methods and whether income available to common differs from consolidated net income.
3. Populate canonical JSON using `references/canonical-contract.md`, `assets/canonical-template.json`, and `assets/artifact-spec.json`. Keep shares, currency, and currency-per-share units distinct.
4. Reconcile basic EPS, the basic-to-diluted share bridge, and diluted EPS. Explain rounding differences from displayed amounts; do not force anti-dilutive securities into diluted shares.
5. Diagnose attribution, unit-scale, period, numerator, and rounding mismatches. Validate and render only on `PASS`.

## Rendering

Default to a two-part visual: a share-count waterfall followed by the basic-to-diluted EPS effect. Label numerator and denominator effects separately. Display filed EPS beside recalculated precision and note anti-dilutive securities outside the bridge.

Deliver canonical JSON, checks, source map, formula table, and visual output.

```text
python scripts/validate_finance_artifact.py canonical.json --spec assets/artifact-spec.json --out checks
```
