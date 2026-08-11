# Five-year dashboard identity specification

The artifact specification requires five distinct annual observations for both `revenue` and `diluted_eps` series, with each series row linked to a filed evidence record.

## Required identity

- `latest-year-diluted-eps`: latest-year income available to common shareholders, adjusted for diluted numerator effects when applicable, / diluted weighted-average shares = latest-year diluted EPS.

## Metric rules

For every added ratio, store numerator and denominator as evidence and the ratio as derived evidence with a formula. Use average balance-sheet denominators for ROA/ROE when possible. Make capital spending and FCF definitions explicit. Do not treat missing values as zero.

## Comparability controls

Create a five-row period matrix covering fiscal year-end, weeks, accession, currency/scale, continuing-operations scope, recasts, and major definition changes. A recast must either be applied across the displayed series or marked as a visible comparability break.
