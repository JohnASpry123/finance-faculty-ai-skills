# Cash-flow identity specification

Use filed signs in equations. Convert to positive-width waterfall bars only during rendering.

## Required identities

- `indirect-operating-cash-flow`: net income + noncash adjustments + signed operating-asset/liability changes + other filed operating adjustments = net cash from operating activities.
- `net-change-in-cash`: CFO + CFI + CFF + exchange-rate effect + other explicitly filed cash-change components = net change in the statement's cash definition.
- `cash-rollforward`: beginning cash and cash equivalents, including restricted cash when the statement defines it that way, + net change = ending cash on the same basis.

## Diagnostic rules

Distinguish depreciation from capex, stock compensation from financing cash, acquisitions from capex, and debt extinguishment from repayment. Verify whether discontinued operations are separated. Do not compare balance-sheet cash to a cash-flow rollforward that includes restricted cash without the filed reconciliation.
