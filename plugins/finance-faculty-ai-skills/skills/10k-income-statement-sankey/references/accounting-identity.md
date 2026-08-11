# Income-statement identity specification

Use the issuer's audited presentation and signs. The canonical identity IDs below are required unless marked conditional.

## Required identities

- `revenue-to-operating-income`: consolidated revenue = all operating cost/expense branches + operating income. If the issuer presents gross profit, the equivalent staged form is revenue − cost of revenue = gross profit, then gross profit − operating expenses = operating income.
- `operating-to-pretax`: operating income + signed nonoperating items = pretax income. Interest expense is negative in the signed equation even if drawn as a positive-width outflow.
- `pretax-to-net-income`: pretax income − tax expense +/− discontinued operations or other below-tax items = consolidated net income.
- `net-income-attribution`: consolidated net income = parent/common attribution + noncontrolling-interest attribution + other filed attribution components.

## Conditional identities

- `revenue-sources-to-consolidated`: mutually exclusive dimensional revenue members + explicit eliminations = consolidated revenue. Required for the default combined view.
- `revenue-to-gross-profit`: revenue − filed cost of revenue = filed gross profit. Do not fabricate gross profit when it is not presented or cleanly derivable.

## Exceptions to diagnose

Check annual duration contexts, dimensions/default members, consolidation eliminations, excise taxes, unusual expense classifications, discontinued operations, noncontrolling interests, and rounding. A material dimensional gap blocks the combined view; use the reconciled consolidated-only Sankey instead.
