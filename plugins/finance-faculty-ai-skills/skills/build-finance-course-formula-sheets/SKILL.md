---
name: build-finance-course-formula-sheets
description: Create validated, student-ready formula sheets, ratio guides, and exam reference sheets from finance course slides, notes, textbooks, assignments, or pasted outlines. Use for corporate finance, financial statement analysis, investments, valuation, capital budgeting, risk/return, or related finance courses when formulas need definitions, interpretation, caveats, examples, and correct answer units.
---

# Build Finance Course Formula Sheets

Turn course materials into a teaching artifact without copying extraction errors, inverted fractions, or unexplained notation.

## Workflow

1. Acquire the course title, chapters/topics, instructor materials, permitted scope, expected notation, and output constraints. Treat instructor-provided materials as authoritative for course conventions, but independently verify mathematical structure.
2. Extract candidate formulas and their surrounding definitions, assumptions, examples, and interpretation. Repair only obvious encoding/layout damage; record substantive corrections in a verification note.
3. Read `references/authoring-standard.md`. For financial ratios, DuPont, and free cash flow, also read `references/finance-310-ratios-example.md` as a model—not as a universal definition.
4. Build `formula-catalog.json` from `assets/catalog-template.json`. Represent every equation in both student-facing notation and a machine-evaluable expression tree. Attach a source locator and at least one numeric test case.
5. Run `scripts/validate_formula_catalog.py` with `assets/known-formulas.json`. Resolve every failed schema, formula, unit, source, or test check. For a course-specific convention that differs from the registry, preserve the course version, use a new course-scoped formula ID, and explain the convention.
6. Organize the sheet around decisions or questions, then present each formula with variable definitions, plain-language meaning, interpretation, common mistake, caveat, and answer label. Keep related formulas together and include a compact notation legend.
7. Render the final artifact. Default to an editable DOCX plus PDF, using the Documents workflow and render-and-inspect quality check. Provide Markdown when a lightweight or LMS-ready output is requested; add an instructor key or worked examples only when requested.

## Teaching and design rules

- Show fraction bars unambiguously; never rely on line wrapping to imply numerator and denominator.
- Distinguish simplified course formulas from professional variants such as average balance-sheet denominators or income attributable to common shareholders.
- State timing conventions, compounding frequency, day count, tax basis, sign convention, and beginning/ending versus average balances when relevant.
- Label outputs as dollars, dollars per share, percentage, decimal, times, days, years, or other defined units.
- Explain what a higher or lower result may mean without declaring it universally good or bad.
- Include one likely student error for fragile formulas, especially inverted ratios, COGS versus sales, accounting income versus cash flow, and percentage scaling.
- Do not introduce formulas outside the assigned scope merely to make the sheet look comprehensive.

## Validation gate

Run:

```text
python scripts/validate_formula_catalog.py formula-catalog.json --registry assets/known-formulas.json --out checks
```

Render only after the validator reports `PASS`. Run `python scripts/self_test.py` after changing the validator, registry, or template.

## Deliverables

- Editable formula sheet and accessible PDF/Markdown equivalent.
- `formula-catalog.json` with source locators, expression trees, variables, test cases, and verification notes.
- `checks.json` and `checks.csv`.
- Optional instructor appendix identifying repaired source errors, alternate conventions, and worked examples.
