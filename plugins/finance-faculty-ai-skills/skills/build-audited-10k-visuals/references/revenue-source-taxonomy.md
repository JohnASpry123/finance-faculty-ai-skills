# Revenue-source taxonomy

## Scope

Use a revenue-source Sankey to reconcile dimensional revenue facts—normally reportable segments, products, customers, or geographies—to one consolidated revenue fact for the same fiscal period and unit.

## Evidence selection

- Use the filing-scoped inline-XBRL facts from the audited segment or revenue-disaggregation note.
- Keep every dimension and member exactly as filed. A label alone is not enough to distinguish a segment, geography, product, or Corporate reconciliation.
- Use one non-dimensional consolidated revenue fact as the sink.
- Confirm that every source and the consolidated sink share the same duration, currency, scale, and filing accession.
- Do not mix segment measures with consolidated net sales when the note says they use a different management-reporting basis.

## Reconciliation

Require:

`sum(reported dimensional sources) + disclosed derived reconciliation = consolidated reported revenue`

If displayed components differ from the displayed consolidated total only because every fact is rounded, create a separately labeled `Rounding reconciliation` derived source. Its formula must cite the consolidated fact and every displayed component. Never bury this difference in `Other` or increase the tolerance until the graph passes.

## Canonical topology

- Every reported dimensional component is a `source`.
- A transparent rounding or other disclosed reconciliation may be a derived `source`.
- Consolidated revenue is the only `sink`.
- Every flow moves directly from a source to the consolidated sink.
- No intermediate junction is permitted for the simple revenue-source artifact type.

For multi-level product-to-segment-to-company diagrams, define a separate artifact type and validator because intermediate junctions introduce additional identities.
