---
name: revenue-segment-bridge
description: Create audited revenue composition or period-change bridges from SEC segment and disaggregated-revenue disclosures. Use for segment mix, geography/product/channel sources, year-over-year bridges, and reconciliations to consolidated revenue.
---

# Revenue Segment Bridge

Build a bridge from one mutually exclusive revenue taxonomy at a time and reconcile it to consolidated revenue.

## Required workflow

1. Acquire the consolidated revenue fact and the segment or disaggregated-revenue note from the same SEC filing. Preserve dimensions, members, contexts, units, and table locators.
2. Select one mode: composition (components → consolidated revenue) or period change (prior revenue + component changes → current revenue). State the taxonomy used.
3. Read `references/accounting-identity.md`. Reject overlapping dimensions, including a mix of segment, geography, and product members that double count the same sales.
4. Populate the canonical contract using `references/canonical-contract.md`, `assets/canonical-template.json`, and `assets/artifact-spec.json`.
5. Reconcile components to consolidated revenue and, for change mode, prior to current revenue. Diagnose eliminations, intersegment sales, “other,” recasts, acquisitions, and currency effects separately.
6. Validate and render only on `PASS`.

## Rendering

Default to a composition Sankey when the request concerns revenue sources and a waterfall when the request concerns change. Order categories consistently, disclose any filed “Other,” and do not invent component attribution for a consolidated residual. Use the combined 10-K income-statement skill when the desired Sankey continues from revenue sources through profit.

Deliver canonical JSON, checks, provenance table, accessible component table, and visual output.

```text
python scripts/validate_finance_artifact.py canonical.json --spec assets/artifact-spec.json --out checks
```
