# Contributing

Contributions from finance, accounting, operations, supply chain, analytics, and information-systems faculty are welcome.

## Propose a change

1. Open an issue describing the teaching objective, expected skill trigger, authoritative evidence, accounting identities, and intended artifact.
2. Create a focused branch.
3. Preserve the skill folder name and `SKILL.md` frontmatter name unless the change is intentionally breaking.
4. Add or update a positive self-test and a deliberately corrupted case that must fail.
5. Run `python scripts/validate_repository.py` and `python scripts/run_self_tests.py`.
6. Submit a pull request explaining the classroom use case and any definition choices.

## Accounting controls

- Do not replace filed values with values inferred from a chart or news summary.
- Do not mix quarterly and year-to-date amounts.
- State whether amounts are consolidated, continuing operations, discontinued operations, attributable to the parent, or attributable to noncontrolling interests.
- Label derived and non-GAAP values.
- Stop rendering when a required accounting identity fails.
- Keep public SEC provenance inspectable.

## Skill design

- Keep each `SKILL.md` concise and procedural.
- Put detailed taxonomies in `references/`, deterministic checks in `scripts/`, and output templates in `assets/`.
- Do not add a README inside an individual skill folder.
- Do not add student submissions, copyrighted course packets, credentials, or local absolute paths.

## Versioning

This repository follows semantic versioning:

- Patch: documentation, examples, or backward-compatible fixes.
- Minor: new skills or meaningful backward-compatible capabilities.
- Major: breaking skill names, contracts, canonical schemas, or installation structure.
