# Revenue bridge identity specification

Choose exactly one mutually exclusive taxonomy and one bridge mode.

## Required identity

- `revenue-bridge-reconciliation`: in composition mode, mutually exclusive components + eliminations = consolidated revenue. In period-change mode, prior-period consolidated revenue + signed component changes = current-period consolidated revenue.

## Recommended explicit identities

- `segments-to-consolidated` for a segment/product/geography composition.
- `prior-to-current` for a year-over-year change bridge.

## Diagnostic rules

Do not add segment revenue, geography revenue, and product revenue in the same identity. Identify external versus intersegment sales. Treat eliminations, recasts, acquisitions/disposals, FX, volume, price/mix, and a filed “Other” as distinct when supported. An unlabelled computed residual is not a revenue source.
