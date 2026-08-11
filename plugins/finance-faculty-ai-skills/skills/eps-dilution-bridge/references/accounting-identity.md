# EPS dilution identity specification

## Required identities

- `basic-eps`: income available to common shareholders / basic weighted-average common shares = basic EPS.
- `diluted-share-reconciliation`: basic weighted-average shares + incremental dilutive shares by security class = diluted weighted-average shares.
- `diluted-eps`: basic numerator + signed if-converted/participating-security numerator adjustments, divided by diluted weighted-average shares, = diluted EPS.

## Controls

Keep share amounts and currency amounts in distinct units. Use weighted-average shares, not period-end shares. Exclude securities the filing identifies as anti-dilutive. Capture two-class method allocations, preferred dividends, convertible interest add-backs, tax effects, and rounding at the precision actually filed.
