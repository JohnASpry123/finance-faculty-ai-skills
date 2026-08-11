# Finance formula-sheet authoring standard

## Source hierarchy

1. Use the instructor's assigned materials for scope, vocabulary, permitted formulas, and simplified course conventions.
2. Use the course textbook or authoritative professional sources to verify mathematical structure and identify alternate conventions.
3. Treat extracted text, OCR, and pasted equations as provisional. Fraction bars, superscripts, minus signs, Greek letters, and multiplication symbols often break during extraction.

When a source appears wrong, do not silently reproduce or silently replace it. Confirm against another course source when possible and add a concise verification note for the instructor.

## Formula record

Every catalog formula must include:

- Stable lowercase hyphenated ID and category.
- Unambiguous student-facing equation.
- Machine-evaluable expression tree.
- Complete variable list with labels, units, and timing/measurement basis.
- Plain-language meaning and interpretation.
- At least one caveat and one common mistake.
- Correct answer label and output unit.
- Source document and durable locator.
- At least one numeric test case.
- Verification method for formulas not in the bundled registry.

## Expression trees

Use `{"var":"sales"}` for variables and `{"constant":365}` for constants. Supported operators are `add`, `subtract`, `multiply`, `divide`, `power`, `average`, and `negate`, each with `args`.

Example:

```json
{
  "op": "divide",
  "args": [
    {"var": "current_assets"},
    {"var": "current_liabilities"}
  ]
}
```

## Default student-facing organization

1. Title, course, chapters/topics, permitted-use note, and notation legend.
2. Three to seven organizing questions or decisions.
3. Formula sections following those questions.
4. For each formula: equation, variable definitions, meaning, interpretation, common mistake, caveat, and answer label.
5. Compact comparison/diagnostic table.
6. Optional worked examples and instructor verification appendix.

For a financial-ratio unit, useful organizing questions are liquidity, asset use, financing risk, profitability, market expectations, and value creation.

## Interpretation rules

- Explain mechanisms, not slogans. Higher liquidity can mean a larger cushion or idle working capital; faster turnover can signal efficiency or shortages.
- Require comparisons with prior periods, peers, industry, budgets, guidance, or contractual benchmarks.
- Separate accounting profitability, cash flow, operating return, financing leverage, and market valuation.
- State when negative denominators, losses, near-zero values, or non-comparable periods make a ratio misleading.
- Distinguish filed/assigned inputs from derived outputs.

## Convention controls

Record the convention when it can change the answer:

- Beginning/end versus average balance-sheet amounts.
- 360 versus 365 days.
- Book debt versus total liabilities.
- Net income versus income available to common shareholders.
- Basic versus diluted weighted-average shares.
- Pretax versus after-tax rates.
- Nominal versus effective rates and compounding frequency.
- Cash-flow timing and sign convention.
- Annualization and fiscal-year length.

## Rendering quality gate

Keep formulas with their variable definitions. Avoid splitting a formula across pages. Use real fraction structures or a single-line equation with parentheses. Render DOCX/PDF and visually inspect every page for clipping, broken symbols, orphan headings, unreadable tables, and ambiguous numerator/denominator placement.
