---
name: build-audited-10k-visuals
description: Acquire filing-scoped SEC/EDGAR and inline-XBRL evidence, determine financial-statement taxonomy and presentation, construct a provenance-rich canonical dataset, reconcile every accounting identity, diagnose exceptions, and render auditable financial visuals. Use for 10-K Sankeys and related evidence-first finance artifacts. When a 10-K Sankey is requested without narrower scope, default to a wide combined revenue-source-to-net-income view when the filing provides reconcilable dimensional revenue.
---

# Build Audited 10-K Visuals

Treat the filing as evidence and the visual as a downstream view. Never let a chart that renders substitute for an accounting result that reconciles.

## Required output contract

Produce these layers in order:

1. SEC evidence bundle: filing manifest, inline facts, statement candidates, filing HTML, and XBRL presentation/calculation files.
2. Taxonomy decision record: statement, period, units, consolidation, operations scope, dimensions, tags, signs, and unusual presentation.
3. Mapping JSON: exact fact IDs plus explicit calculations for derived values.
4. Canonical dataset: evidence, nodes, flows, and provenance URLs.
5. Reconciliation report: one readable check per node and derived value.
6. Rendered artifact only after all checks pass.

Preserve the mapping and canonical dataset beside every rendered artifact. Make the source map understandable without reading code.

## 1. Acquire authoritative evidence

Prefer the filed 10-K and its inline XBRL over investor-relations copies or third-party data. Use the investor-relations workbook or PDF only as a corroborating or visual reference.

Run:

```bash
python scripts/sec_acquire.py \
  --cik <CIK> \
  --form 10-K \
  --user-agent "Your Name your.email@example.edu" \
  --out <workdir>/evidence
```

Add `--accession <accession>` when the target filing is known. Set `SEC_USER_AGENT` instead of passing `--user-agent` when appropriate. Do not use private credentials.

The script downloads only public SEC material, identifies the filing before selecting facts, retains exact inline-XBRL fact anchors, and writes `income_statement_candidates.csv`. If an acquisition is reused, verify that `manifest.json` names the intended accession and report date.

## 2. Determine statement taxonomy

Read [income-statement-taxonomy.md](references/income-statement-taxonomy.md) before selecting facts. Inspect both the rendered statement and filing-scoped inline facts.

Record at minimum:

- U.S. GAAP or other accounting basis;
- exact fiscal start/end dates and duration;
- currency and scale;
- consolidated entity and dimensional context;
- continuing, discontinued, and total operations scope;
- reported versus derived subtotals;
- issuer extensions and unusual presentation;
- sign normalization and rounding tolerance.

Select exact fact IDs, not the first tag whose label looks plausible. Prefer non-dimensional consolidated statement facts. Use issuer-extension facts when they are the filed statement concept; document the relationship to standard tags when available.

Do not silently mix a current-year fact with a comparative period, quarter, segment, parent-only context, or note-level disaggregation.

## 3. Construct economic relationships

### Default Sankey

When the user asks for a 10-K Sankey without limiting it to revenue sources or the income statement, default to the wide combined view in [combined-revenue-income.md](references/combined-revenue-income.md). Set `artifact_type` to `revenue_to_income_sankey` and use [pg-2025-revenue-to-income-mapping.json](assets/pg-2025-revenue-to-income-mapping.json) as a completed example. A specific user request for a narrower Sankey overrides this default.

Use the combined view only when dimensional revenue sources reconcile to consolidated revenue. If the filing lacks suitable disaggregation, use the income-statement Sankey and state why. If disclosed sources exist but do not reconcile, stop and diagnose; do not silently fall back.

Copy [income-statement-mapping-template.json](assets/income-statement-mapping-template.json) and replace every placeholder. Remove lines that the company does not report. Add company-specific lines rather than forcing the company into the template.

Use the normal economic path only when supported:

`Revenue -> operating deductions -> operating income -> nonoperating bridge -> pretax income -> tax -> net income -> attribution`

Include gross profit only when it is reported or when the task explicitly permits a transparent calculation. Mark every calculation as `derived`; never give it an XBRL concept. Model income additions as external sources and deductions as sinks so every node remains a true accounting identity.

Build the canonical dataset:

```bash
python scripts/build_canonical.py \
  --facts <workdir>/evidence/inline_facts.json \
  --manifest <workdir>/evidence/manifest.json \
  --mapping <workdir>/mapping.json \
  --out <workdir>/canonical
```

Read [canonical-schema.md](references/canonical-schema.md) when extending the schema or creating a new artifact type.

For revenue sources by reportable segment, geography, product, or customer, read [revenue-source-taxonomy.md](references/revenue-source-taxonomy.md), set `artifact_type` to `revenue_source_sankey`, and reconcile every dimensional source directly to one non-dimensional consolidated-revenue sink. Use [pg-2025-revenue-source-mapping.json](assets/pg-2025-revenue-source-mapping.json) as a completed example.

## 4. Reconcile before rendering

Run:

```bash
python scripts/validate_canonical.py \
  <workdir>/canonical/canonical.json \
  --out <workdir>/checks
```

Require `RECONCILIATION_PASS`. The validator checks metadata, evidence provenance, derived formulas, graph structure, flow direction, every source/sink/junction identity, and total external balance.

If any check fails, stop. Do not render, paste into SankeyArt, or hide the difference in an `Other` line. Diagnose the exception using the filing, contexts, dimensions, signs, and rounding policy. Document unresolved ambiguity and return no diagram. Use `scripts/self_test.py <known-good-canonical.json>` to prove that the validator accepts a valid dataset and rejects a one-unit flow mutation.

## 5. Render and preserve provenance

Render a standalone, clickable SVG only after reconciliation passes:

```bash
python scripts/render_svg.py \
  <workdir>/canonical/canonical.json \
  --out <workdir>/artifact.svg \
  --checks-out <workdir>/checks
```

Hovering shows concept/context/accession details; clicking opens the SEC fact or filing. Keep the SVG and its canonical dataset together.

For SankeyArt, Excel, PowerPoint, PNG, or PDF, read [renderers.md](references/renderers.md). Treat `sankeyart.tsv` as a presentation export, not a source of truth. Recheck the final artifact visually without changing reconciled numbers or labels.

## 6. Diagnose common exceptions

Check these causes before changing the economic model:

- duplicate facts with different contexts or dimensions;
- statement facts versus note disaggregations;
- fiscal-year versus trailing/quarterly periods;
- positive presentation of deductions versus negative XBRL values;
- net versus gross nonoperating presentation;
- continuing operations, discontinued operations, and total net income;
- noncontrolling interests and parent attribution;
- missing custom concepts from aggregate APIs;
- rounding across values reported in thousands, millions, or billions;
- a subtotal that is discussed in MD&A but not reported on the GAAP statement.

Use a documented rounding tolerance. Never use tolerance to excuse a conceptual mismatch.

## 7. Apply the teaching controls

Read [teaching-controls.md](references/teaching-controls.md) for student-facing submissions, REM disclosure, code annotations, clean-run testing, teammate reproduction, and cross-examination prompts.

Require students to distinguish four claims:

- reported by the filer;
- tagged in XBRL;
- calculated transparently;
- interpreted by the team.

Reward a documented correction. Reject unexplained plugs, invented subtotals, unsupported causal claims, and visuals that cannot be reproduced from a clean start.

## Extension rule

Reuse the evidence, taxonomy, canonical, reconciliation, and provenance layers for other financial visuals. Add a new mapping/schema reference and deterministic validator for the new accounting identity before adding a renderer. Rendering variety is downstream; audit logic is the reusable core.
