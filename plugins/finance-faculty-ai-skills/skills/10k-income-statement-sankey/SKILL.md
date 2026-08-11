---
name: 10k-income-statement-sankey
description: Create evidence-first, fully reconciled 10-K income-statement Sankeys from SEC filing and XBRL facts. Use for revenue-source Sankeys, expense/profit Sankeys, and especially a combined revenue-source-to-net-income Sankey. Default to the wide combined view when reconcilable dimensional revenue is available.
---

# 10-K Income Statement Sankey

Build an auditable Sankey whose flows are accounting identities, not decorative approximations. The default artifact is a wide combined diagram: revenue sources on the left, consolidated revenue in the middle, and the path from costs through net income on the right.

## Required workflow

1. Acquire the exact filed 10-K, inline XBRL instance/facts, and relevant notes from SEC EDGAR. Record CIK, accession, filing date, fiscal period, document URL, and fact context.
2. Determine taxonomy before selecting numbers: consolidated versus segment scope, annual duration contexts, currency and scale, continuing/discontinued operations, attributable income, and unusual subtotals. Prefer facts as presented in the audited statement; use note dimensions only for revenue sources.
3. Read `references/accounting-identity.md` and construct the required identities. Do not force gross profit if the issuer does not present or cleanly support it.
4. Copy `assets/canonical-template.json`, set its artifact type from `assets/artifact-spec.json`, and populate the evidence contract described in `references/canonical-contract.md`.
5. Run the bundled validator. Diagnose every failure by checking context, sign, scale, dimensional overlap, scope, or a missing item. Never plug an unexplained residual into “Other.”
6. Render only after validation passes. Preserve a fact-level source map alongside every output.

## Default visual design

Use a landscape canvas, normally at least 16:9. Place segment/geographic/product revenue sources at left, consolidated revenue near the first third, cost and profit stages across the center, and net income attribution at right. Use positive visual widths but retain signed values in the canonical data. Give income/profit flows a consistent positive color and expense/outflow branches a contrasting family. Label values, fiscal period, currency, scale, and rounding.

If dimensional revenue does not reconcile to consolidated revenue, produce the reconciled consolidated-income Sankey only and disclose why the combined view was blocked. Never mix overlapping segment and geographic taxonomies in one source split.

## Deliverables

- Canonical JSON and validation reports (`checks.json`, `checks.csv`).
- A wide combined SVG/PNG/PDF by default, plus an accessible table of nodes and flows.
- A provenance table mapping each visible number to accession, concept, context/locator, unit, and URL.
- Optional SankeyArt import text, Excel chart, or PowerPoint version derived from the same passed dataset.

Run the validation gate:

```text
python scripts/validate_finance_artifact.py canonical.json --spec assets/artifact-spec.json --out checks
```

Run `python scripts/self_test.py --spec assets/artifact-spec.json` after modifying the validator or specification.
