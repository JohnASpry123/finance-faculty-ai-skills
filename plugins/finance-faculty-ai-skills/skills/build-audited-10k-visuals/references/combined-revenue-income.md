# Combined revenue-to-income Sankey

Use this as the default 10-K Sankey when the request does not specify a narrower view and the filing provides reconcilable dimensional revenue sources.

## Required topology

1. Dimensional revenue sources and any explicit derived reconciliation flow into one consolidated-revenue junction.
2. Consolidated revenue branches into reported operating deductions and operating income.
3. Operating income and reported nonoperating income sources flow into a transparent pretax conservation junction.
4. Interest or other nonoperating deductions flow out before reported pretax income.
5. Pretax income branches into tax and net income.
6. Net income branches into noncontrolling interests and parent-attributable income when reported.

Every source, sink, and junction must reconcile. Use `artifact_type: revenue_to_income_sankey`. Prefer a wide canvas of at least 2,000 pixels so the combined stages remain legible.

Do not add a gross-profit, EBITDA, adjusted-income, or other subtotal unless it is reported or transparently derived under the assignment's rules. If revenue disaggregation cannot be reconciled to consolidated revenue, stop; do not fall back silently. If the company provides no suitable dimensional revenue disclosure, use the income-statement-only Sankey and explain the limitation.
