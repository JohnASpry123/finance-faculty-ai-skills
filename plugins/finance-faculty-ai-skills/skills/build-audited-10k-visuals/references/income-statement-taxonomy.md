# Income-statement taxonomy decisions

## Evidence hierarchy

1. Filed 10-K primary document and inline XBRL.
2. Filing presentation/calculation linkbases and filing summary.
3. SEC company facts for standard-tag cross-checks and history.
4. Audited annual-report PDF or issuer financial workbook for corroboration.
5. Third-party data only as a lead, never as controlling evidence.

## Selection checklist

Confirm before binding a fact:

- accession and form match the target 10-K;
- duration matches the fiscal year, not a quarter or year-to-date stub;
- period end matches the report date;
- unit and scale match the statement header;
- context represents the consolidated entity;
- dimensions are empty unless the visual intentionally uses a segment/product/member;
- concept label and definition match the filed line;
- fact appears on the intended statement or is explicitly sourced from a note;
- continuing/discontinued/total operations scope is correct;
- amendments and restatements are handled explicitly.

## Presentation judgments

- Treat issuer extensions as valid filed concepts. Do not replace an extension merely to obtain a standard tag.
- Prefer the line shown on the audited statement over a similarly named MD&A measure.
- Do not create gross profit, EBITDA, adjusted income, or another subtotal unless reported or explicitly permitted as a labeled calculation.
- Preserve net presentation. Do not split a net other-income line into gross components without note evidence and a stated purpose.
- Distinguish net income from income attributable to the parent and from income available to common shareholders.
- Treat zero and omitted lines differently. A reported zero may remain in evidence but need not create a zero-width flow.

## Nonoperating bridge

Sankey nodes require conservation. When operating income is combined with interest income and other income before deducting interest expense, use a clearly labeled derived pool such as `Pre-tax sources (derived)`:

`Operating income + interest income + other income = pre-tax sources`

`Pre-tax sources = interest expense + earnings before income taxes`

Do not label the derived pool as a GAAP subtotal.

## Rounding

Use the statement's scale. Start with half of one displayed unit as the maximum tolerance only when the source values are rounded. Prefer exact identities. Investigate differences larger than plausible rounding.
