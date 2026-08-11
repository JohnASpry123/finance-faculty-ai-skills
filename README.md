# Finance Faculty AI Skills

An open, faculty-oriented collection of evidence-first finance workflows for ChatGPT and Codex. The package emphasizes authoritative SEC filing evidence, accounting identities, explicit definitions, reconciliation, exception diagnosis, and source provenance.

This repository is organized as a Codex marketplace containing one skills-only plugin. It does not include an MCP server, private data source, API key, or institution-specific student information.

## Teaching philosophy

The skills follow a common control sequence:

1. Acquire authoritative evidence from SEC filings and XBRL facts.
2. Determine statement taxonomy, periods, units, consolidation scope, and unusual presentation.
3. Construct the economic and accounting relationships.
4. Reconcile every identity before rendering.
5. Diagnose exceptions rather than hiding them in a chart.
6. Preserve filing-level provenance for reported values.
7. Generate a canonical intermediate dataset.
8. Render a Sankey, waterfall, tree, dashboard, spreadsheet, SVG, or presentation.

These are instructional workflows, not substitutes for professional accounting, audit, legal, tax, or investment advice.

## Included skills

| Skill | Primary use |
| --- | --- |
| `build-audited-10k-visuals` | Evidence acquisition, taxonomy, canonical data, reconciliation, and audited visual production. |
| `10k-income-statement-sankey` | Reconciled income-statement Sankeys. The default is a wide revenue-sources-to-net-income view when the filing supports it. |
| `10k-cash-flow-waterfall` | Net-income-to-CFO bridges and complete cash movement waterfalls. |
| `dupont-roe-tree` | Three-step DuPont ROE trees using filed values and average balance-sheet amounts. |
| `revenue-segment-bridge` | Revenue composition and period-change bridges by segment, geography, product, or channel. |
| `five-year-financial-dashboard` | Consistent, source-linked five-year financial trends. |
| `debt-maturity-waterfall` | Contractual debt maturity walls and carrying-value reconciliation. |
| `fcf-reconciliation` | CFO-to-free-cash-flow bridges with an explicit non-GAAP definition. |
| `gaap-to-nongaap-bridge` | Company-disclosed GAAP-to-non-GAAP reconciliations. |
| `eps-dilution-bridge` | Basic-to-diluted share and EPS reconciliation. |
| `fx-exposure-map` | Transaction, translation, economic, and hedge exposure mapping. |
| `currency-translation-waterfall` | Translation OCI and cumulative translation adjustment rollforwards. |
| `build-finance-course-formula-sheets` | Validated formula sheets, ratio guides, definitions, examples, and answer-unit controls. |

## Install from GitHub

For a stable tagged release:

```powershell
codex plugin marketplace add JohnASpry123/finance-faculty-ai-skills --ref v0.1.0
```

For the current development version:

```powershell
codex plugin marketplace add JohnASpry123/finance-faculty-ai-skills --ref main
```

Restart the ChatGPT desktop app, open the Plugins Directory, select the **Finance Faculty** source, and install **Finance Faculty AI Skills**. Start a new conversation before testing updated skills.

Codex CLI users can also install from the configured marketplace:

```powershell
codex plugin add finance-faculty-ai-skills@finance-faculty
```

Marketplace availability can depend on the ChatGPT or Codex surface and workspace policy. See OpenAI's [plugin packaging guide](https://developers.openai.com/plugins/build/plugins) and [skills guide](https://learn.chatgpt.com/docs/build-skills) for the current behavior.

### Install selected standalone skills

Faculty who want only a subset can ask Codex to use `$skill-installer` with paths such as:

```text
plugins/finance-faculty-ai-skills/skills/10k-income-statement-sankey
plugins/finance-faculty-ai-skills/skills/fcf-reconciliation
plugins/finance-faculty-ai-skills/skills/build-finance-course-formula-sheets
```

## Example prompts

```text
Use $10k-income-statement-sankey to build a wide, combined revenue-source-to-net-income Sankey from this 10-K. Reconcile every flow and retain SEC provenance.
```

```text
Use $10k-cash-flow-waterfall and $fcf-reconciliation to compare operating cash flow and free cash flow across these three 10-Q periods. Keep quarterly and year-to-date periods separate.
```

```text
Use $build-finance-course-formula-sheets to turn these course notes into a student-ready ratio sheet with definitions, interpretation, caveats, examples, and answer units.
```

More examples are in [`examples/prompts.md`](examples/prompts.md) and the machine-readable evaluation set is in [`examples/evaluation-prompts.json`](examples/evaluation-prompts.json).

## Validate locally

Python 3.10 or later is sufficient; the repository validation scripts use only the Python standard library.

```powershell
python scripts/validate_repository.py
python scripts/run_self_tests.py
```

Build a release archive after all checks pass:

```powershell
python scripts/build_release.py
```

GitHub Actions runs the same structural checks and skill self-tests on pushes and pull requests. A version tag such as `v0.1.0` runs the release workflow and creates a GitHub Release archive.

## Evidence and privacy rules

- Prefer SEC filing documents, filing-scoped inline XBRL, and issuer-furnished SEC exhibits over secondary summaries.
- Record accession number, filing URL, concept or table location, period, units, scale, and any dimensional context.
- Never upload student records, grades, restricted course materials, credentials, or confidential university information.
- Do not commit downloaded filings when a public source link and a reproducible acquisition step are sufficient.
- Treat company non-GAAP measures as company-defined and label them accordingly.

## Faculty adoption

Start with a small pilot assignment and require students to submit the source filing, canonical dataset, reconciliation report, final visual, and a short exception memo. See [`docs/faculty-adoption-guide.md`](docs/faculty-adoption-guide.md).

This project is an independent teaching resource and does not imply endorsement by the University of St. Thomas or any other institution.

## Contributing and releases

See [`CONTRIBUTING.md`](CONTRIBUTING.md), [`SECURITY.md`](SECURITY.md), and [`RELEASE.md`](RELEASE.md). Changes to accounting identities or validators require a passing positive fixture and a deliberately corrupted fixture that fails.

## License

MIT. See [`LICENSE`](LICENSE).
