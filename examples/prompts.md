# Example prompts

Attach or identify the relevant public filing before using a filing-based prompt.

## Income statement Sankey

```text
Use $10k-income-statement-sankey to build the default wide combined Sankey for this 10-K: revenue sources on the left, consolidated revenue in the center, and costs, operating income, nonoperating items, tax, and net income on the right. Do not render unless every required identity reconciles. Preserve SEC/XBRL provenance in the canonical dataset.
```

## Quarterly comparison

```text
Using the issuer's 10-Qs, compare the current quarter with the preceding quarter and prior-year quarter. Keep quarter-only and year-to-date facts separate. Create one reconciled Sankey per quarter, calculate FCF using a stated definition, and calculate the course ratios with consistent period conventions.
```

## Cash flow and FCF

```text
Use $10k-cash-flow-waterfall and $fcf-reconciliation to reconcile net income to CFO and CFO to free cash flow. Identify the filed capital-spending concept, explain whether acquisitions are excluded, and label FCF as non-GAAP.
```

## DuPont analysis

```text
Use $dupont-roe-tree to compare two fiscal years. Calculate net margin, asset turnover, and the equity multiplier using average assets and average equity. Reconcile the product to direct ROE and explain the largest driver.
```

## Revenue segment bridge

```text
Use $revenue-segment-bridge to show the change in revenue by reportable segment. Use one mutually exclusive taxonomy, reconcile segment revenue to consolidated revenue, and identify eliminations or unallocated amounts.
```

## Five-year dashboard

```text
Use $five-year-financial-dashboard to build a source-linked five-year view of revenue, operating margin, diluted EPS, CFO, FCF, debt, and ROE. Explain any comparability breaks before calculating trends.
```

## Debt maturity waterfall

```text
Use $debt-maturity-waterfall to reconcile annual principal maturities to total contractual principal and then to the balance-sheet carrying amount. Keep interest, leases, discounts, premiums, and issuance costs separate.
```

## GAAP to non-GAAP

```text
Use $gaap-to-nongaap-bridge to reproduce the company's filed adjusted operating income reconciliation. Do not invent adjustments. Distinguish recurring, nonrecurring, cash, and noncash items without changing the company's definition.
```

## EPS dilution

```text
Use $eps-dilution-bridge to explain the difference between basic and diluted EPS, including numerator adjustments, incremental shares, and anti-dilutive exclusions disclosed in the filing.
```

## FX and currency translation

```text
Use $fx-exposure-map and $currency-translation-waterfall to separate transaction, translation, and economic exposure. Reconcile translation OCI and CTA, and do not equate derivative notional with risk eliminated.
```

## Formula sheet

```text
Use $build-finance-course-formula-sheets to turn these course materials into a formula sheet. For every formula include variable definitions, interpretation, caveats, one worked example, and the correct answer unit. Flag conflicts instead of silently choosing one version.
```
