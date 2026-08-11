# Canonical evidence contract

Build the canonical JSON before rendering. It is the audit trail, not a chart-specific export.

## Required top-level fields

- `schema_version`: use `1.0`.
- `artifact_type`: must equal the value in `assets/artifact-spec.json`.
- `metadata`: filing identity, period, units, consolidation scope, and operations scope.
- `evidence`: reported and derived facts with stable IDs.
- `identities`: equations expressed as machine-evaluable expression trees.
- `series`: period/metric rows linked back to evidence when a multi-period artifact requires them.
- `exceptions`: unresolved taxonomy, scope, sign, or reconciliation issues. An unresolved material exception blocks rendering.

## Evidence records

A reported fact must include `id`, `label`, `kind: reported`, numeric `value`, `unit`, `period_end`, and `provenance`. Provenance must identify the SEC authority, accession number, filing URL, document, locator, evidence type, and concept. When `evidence_type` is `xbrl`, include the exact `context_ref`. For a filing table or narrative disclosure, use a durable table/page/section locator and a descriptive concept such as `disclosure:debt-maturity-2028`.

A derived fact must include `formula` and exactly matching `source_evidence_ids`. Never present a derived amount as reported.

## Expressions

Reference evidence with `{"ref":"evidence-id"}`. Constants use `{"constant":1}`. Supported operators are `add`, `subtract`, `multiply`, `divide`, `average`, `absolute`, and `negate`; each operator takes an `args` array.

Example:

```json
{
  "id": "revenue-to-gross-profit",
  "lhs": {"ref": "gross-profit"},
  "rhs": {
    "op": "subtract",
    "args": [{"ref": "revenue"}, {"ref": "cost-of-revenue"}]
  },
  "tolerance": 0.5
}
```

## Units, signs, and tolerance

Normalize values to the metadata currency and `unit_scale`, but retain the filed unit in each evidence record. State the sign convention. Use positive flow magnitudes in a visual only after the signed accounting identity reconciles. Set tolerances no looser than filing precision permits; explain any tolerance larger than half the displayed unit.

## Validation gate

Run:

```text
python scripts/validate_finance_artifact.py canonical.json --spec assets/artifact-spec.json --out checks
```

Render only when the command exits successfully and `checks/checks.json` says `PASS`. A material unresolved exception, missing required identity, broken source link, or unexplained residual is a stop condition.
