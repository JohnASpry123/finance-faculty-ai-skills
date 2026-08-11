---
name: five-year-financial-dashboard
description: Produce source-linked five-year financial dashboards from consistent SEC-filed annual facts. Use for trend analysis of revenue, margins, EPS, cash flow, leverage, returns, or other defined metrics across five fiscal years.
---

# Five-Year Financial Dashboard

Create a compact dashboard backed by period-consistent facts and explicit formulas. The validator requires five distinct annual observations for revenue and diluted EPS; add other metrics only when their definitions remain comparable.

## Required workflow

1. Acquire five fiscal years from filing-scoped SEC evidence. Prefer the most recent filing’s comparative facts where available, then earlier filings. Record the accession that actually supports each observation.
2. Read `references/accounting-identity.md`. Build a period-definition matrix before calculating trends: fiscal year-end, weeks, currency, units, continuing operations, recasts, and segment changes.
3. Populate the canonical contract in `references/canonical-contract.md` from `assets/canonical-template.json`; set the artifact type from `assets/artifact-spec.json`. Every series row must link to an evidence record.
4. Calculate ratios as derived evidence from same-period inputs. Do not splice a recast series to an unrecast series without a visible boundary and explanation.
5. Validate coverage, provenance, identities, units, and linked series. A missing year is not zero. Render only on `PASS`.

## Rendering

Default to a landscape dashboard with a clearly labeled five-year axis, revenue and diluted EPS trends, and a small set of decision-useful metrics. Avoid dual axes unless unavoidable and labeled. Distinguish reported amounts, derived ratios, and definition breaks. Include a data table accessible without the charts.

Deliver canonical JSON, checks, metric dictionary, provenance table, dashboard image/PDF, and optional Excel or PowerPoint version.

```text
python scripts/validate_finance_artifact.py canonical.json --spec assets/artifact-spec.json --out checks
```
