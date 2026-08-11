# DuPont identity specification

Use decimal ratios in canonical data and format as percentages/multiples only in the visual.

## Required identities

- `average-assets`: average assets = (beginning total assets + ending total assets) / 2.
- `average-equity`: average equity = (beginning matched equity + ending matched equity) / 2.
- `net-margin`: net margin = selected net-income numerator / revenue.
- `asset-turnover`: asset turnover = revenue / average assets.
- `equity-multiplier`: equity multiplier = average assets / average matched equity.
- `dupont-roe`: ROE = net margin × asset turnover × equity multiplier.
- `direct-roe`: ROE = selected net-income numerator / average matched equity.

The `dupont-roe` and `direct-roe` values must agree within ratio precision.

## Scope controls

Match consolidated net income to consolidated equity, or parent/common income to corresponding parent/common equity. Use fiscal-year beginning and end balance sheets. Flag negative equity, a near-zero denominator, 53-week years, major acquisitions, and restatements because the tree can be mathematically correct but economically hard to interpret.
