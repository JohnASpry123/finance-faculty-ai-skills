# Debt-maturity identity specification

## Required identities

- `maturities-to-principal`: all contractual maturity buckets, including “thereafter” and explicit unallocated principal when filed, = total contractual principal in scope.
- `principal-to-carrying-value`: contractual principal +/− unamortized premiums/discounts, issuance costs, fair-value hedge adjustments, and other disclosed carrying adjustments = carrying value.
- `current-plus-long-term-debt`: current debt + long-term debt = carrying value on the matched balance-sheet scope.

## Scope controls

State whether the maturity table includes commercial paper, revolving borrowings, finance leases, convertible debt, securitizations, interest, or guarantees. Do not mix a principal maturity table with carrying-value balance-sheet amounts without the second bridge. Keep fiscal-year and calendar-year buckets explicit.
