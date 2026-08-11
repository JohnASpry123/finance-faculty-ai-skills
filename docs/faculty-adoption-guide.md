# Faculty adoption guide

## Recommended pilot

Use one public-company filing and one narrowly scoped deliverable before assigning the full collection. A good first exercise is the wide combined income-statement Sankey because students must connect disaggregated revenue, consolidated revenue, expenses, taxes, and net income while preserving provenance.

Require five submitted components:

1. Filing identification and statement-taxonomy memo.
2. Canonical intermediate dataset.
3. Machine-readable reconciliation report.
4. Final visual artifact.
5. Exception and judgment memo.

## Suggested grading dimensions

| Dimension | Suggested weight |
| --- | ---: |
| Authoritative evidence and provenance | 25% |
| Period, unit, scope, and taxonomy accuracy | 20% |
| Accounting identities and reconciliation | 25% |
| Exception diagnosis and judgment | 15% |
| Visual clarity and communication | 15% |

Do not award visual-design points for an artifact whose required accounting identities fail.

## Operations and supply-chain applications

- Use the cash-flow waterfall to isolate inventory, receivables, payables, and other working-capital effects.
- Use the revenue-segment bridge to discuss geographic, product, or channel concentration.
- Use the FX exposure map to separate transaction exposure from translation and economic exposure.
- Use debt maturities to discuss refinancing capacity and resilience.
- Use a five-year dashboard to connect margins, asset turnover, working capital, capital spending, and returns.

## Socratic use

Ask the tutor to reveal assumptions through questions before it renders an artifact:

- Which period is quarterly and which is year to date?
- Are these facts consolidated and comparable?
- Which values are reported and which are derived?
- What accounting identity should close this node?
- What evidence would make this exception acceptable?

## Evaluation

Use the prompts in `examples/evaluation-prompts.json` to test direct activation, indirect activation, unsupported requests, and boundary cases. Re-run the set whenever a skill description, identity, canonical schema, or default visualization changes.
