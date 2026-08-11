# GAAP-to-non-GAAP identity specification

## Required identity

- `gaap-to-adjusted-measure`: GAAP starting measure + individually disclosed signed adjustments = company-defined non-GAAP endpoint.

## Conditional identities

- `pretax-to-aftertax-adjustments`: pretax adjustments − disclosed tax effects = after-tax adjustments.
- `adjusted-eps`: adjusted income available to common / adjusted diluted share denominator = adjusted EPS.

## Controls

Use the company reconciliation filed or furnished with the SEC. Preserve labels and periods. Do not infer an adjustment, tax rate, or denominator change. If the company changes the definition across periods, build separate definition maps and mark the break. Exclusion from a non-GAAP measure does not by itself establish that an item is unusual or nonrecurring.
