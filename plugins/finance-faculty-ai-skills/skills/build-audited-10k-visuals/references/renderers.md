# Renderer routing

## Standalone SVG

Prefer `scripts/render_svg.py` for the canonical audit artifact. It is local, deterministic, vendor-neutral, and preserves clickable SEC links plus hover details. Keep it beside `canonical.json` and the checks.

## SankeyArt

Use `canonical/sankeyart.tsv` only after reconciliation passes. Paste the three columns into the SankeyArt data grid and treat layout/color changes as presentation edits.

As of August 2026, SankeyArt advertises unlimited diagram creation/downloads on the free plan, but the free plan includes a watermark, does not save files, and does not export SVG. Business adds no-watermark output, SVG export, file storage, and collaboration. Verify current terms at `https://www.sankeyart.com/pricing/` before teaching or purchasing.

Do not make SankeyArt account creation, payment, or cloud saving a course requirement. Provide the local SVG path as an equitable fallback.

## Excel

Use the spreadsheet workflow to import `nodes.csv`, `flows.csv`, `evidence.csv`, and `checks.csv`. Keep formulas and check status visible. Put source URLs in cells or comments. Excel does not have a native general Sankey chart; embed the reconciled SVG/PNG or use a clearly disclosed add-in.

## PowerPoint

Use the presentation workflow to place the verified SVG and a compact source/method note. Keep a link to the filing and accession on the slide or in speaker notes. Do not redraw flows manually.

## PNG/PDF

Rasterize the reconciled SVG at sufficient resolution. Retain a separate source-map table because raster output cannot preserve clickable fact-level links reliably.

## Accessibility and visual QA

- Use more than color to distinguish expenses, income, and profits.
- Keep labels readable at normal presentation size.
- Avoid crossing links where ordering can prevent them.
- Inspect the final artifact for clipped labels, tiny flows, misleading scale, or obscured footnotes.
- Confirm that rendering did not round a nonzero flow to an invisible width without a label.
