# Canonical financial-visual schema

## Purpose

Use one vendor-neutral JSON dataset between evidence selection and rendering. Preserve the underlying XBRL numeric value separately from the normalized economic magnitude and the rendered display string.

## Top-level fields

- `schema_version`: `1.0`.
- `artifact_id`: stable, descriptive identifier.
- `artifact_type`: `income_statement_sankey`, `revenue_source_sankey`, or `revenue_to_income_sankey` for the included validators.
- `title`: rendered title.
- `entity`: name, 10-digit CIK, ticker, accession, form, filing date, and primary filing URL.
- `statement`: taxonomy and presentation decisions.
- `taxonomy_decisions`: short records of consequential tag/context choices.
- `presentation_exceptions`: unusual or omitted presentation choices.
- `evidence`: reported and derived evidence records.
- `nodes`: economic quantities with `source`, `sink`, or `junction` roles.
- `flows`: directed, nonnegative economic magnitudes.
- `reconciliation`: numeric tolerance in statement units.
- `build`: file hashes and builder metadata.

## Statement fields

Require:

- `statement_type`
- `gaap_basis`
- `period_start`, `period_end`
- `currency`, `unit_scale`, optional `display_suffix`
- `consolidation`
- `operations_scope`
- `rounding_policy`

## Evidence records

For reported evidence, retain:

- `id`, `label`, `kind: reported`
- normalized `value` and scaled XBRL numeric `reported_value`
- `concept`, `taxonomy`, `fact_id`, `context_ref`, `unit_ref`
- period, dimensions, decimals, scale
- accession, form, display value, and clickable `source_url`

For derived evidence, retain:

- `kind: derived`
- formula terms with evidence IDs, fields, transforms, and multipliers
- `source_evidence_ids`
- no XBRL concept

## Graph roles

- `source`: no inflows; outflows equal node value.
- `sink`: inflows equal node value; no outflows.
- `junction`: inflows and outflows both equal node value.

Assign each node a numeric `stage` and `order`. Every flow must move to a higher stage. Store `evidence_ids` on every node and flow.

## Sign convention

Keep the numeric XBRL value in `reported_value`; do not infer debit/credit or economic direction from its sign alone. Inline XBRL often tags an expense as a positive number while the surrounding HTML supplies parentheses. Preserve that rendered text separately in `display_value`. Use a nonnegative `value` for Sankey magnitudes and encode economic direction explicitly with graph structure and mapping transforms.

## Extension pattern

Do not overload the income-statement validator for a different identity. Define the new artifact type, canonical fields, and checks for FCF, DuPont, EPS, FX, debt, or other bridges, while reusing evidence and provenance records unchanged.

For `revenue_source_sankey`, require two or more dimensional or transparently derived sources, one non-dimensional reported consolidated-revenue sink, no junctions, and exactly one direct flow from every source to the sink. Read `revenue-source-taxonomy.md` before mapping the facts.

For `revenue_to_income_sankey`, require dimensional revenue sources to flow into the `consolidated_net_sales` junction, require that junction to branch into both operating deductions and continuing income, and require at least six stages through final income attribution. Read `combined-revenue-income.md` before mapping the facts.
