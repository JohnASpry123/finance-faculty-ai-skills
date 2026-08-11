---
name: fx-exposure-map
description: Create filing-grounded foreign-exchange exposure maps separating transaction, translation, and economic exposure and the effects of disclosed hedges. Use for currency risk maps, notional/sensitivity summaries, and teaching FX risk from SEC disclosures.
---

# FX Exposure Map

Map only exposures the filing supports. Geography is not a currency, revenue is not net exposure, and derivative notional is not the same as risk eliminated.

## Required workflow

1. Acquire foreign-currency, derivatives, market-risk, segment/geography, OCI, and risk-factor disclosures from the SEC filing. Use exact table and narrative locators when XBRL facts are unavailable.
2. Read `references/accounting-identity.md`. Classify each item as transaction, translation, or broader economic exposure; identify currency, gross exposure basis, hedge notional/fair value, hedge designation, period, and measurement method.
3. Populate canonical JSON using `references/canonical-contract.md`, `assets/canonical-template.json`, and `assets/artifact-spec.json`. A qualitative disclosure may be annotated but cannot be converted to a numeric exposure without filed evidence.
4. Reconcile mutually exclusive exposure buckets to disclosed totals and gross exposure less qualifying hedge effects to net exposure when the filing supplies both sides. Keep derivative notional, fair value, and sensitivity outputs separate.
5. Diagnose missing currencies, overlapping categories, unmatched hedge scopes, and scenario assumptions. If a material numeric map cannot reconcile, deliver a qualitative evidence map and state that the quantitative render is blocked.
6. Validate and render numeric artifacts only on `PASS`.

## Rendering

Default to a currency-by-exposure-type map or network, with a separate hedge layer and source-linked tooltips/table. Use geographic labels only when the filing explicitly connects them to currencies. State whether values represent sales, net assets, notional, fair value, or sensitivity.

Deliver canonical JSON, checks, exposure dictionary, provenance table, and accessible map/table output.

```text
python scripts/validate_finance_artifact.py canonical.json --spec assets/artifact-spec.json --out checks
```
