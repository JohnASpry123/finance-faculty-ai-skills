# Release process

## Prepare

1. Decide the semantic version and update:
   - `plugins/finance-faculty-ai-skills/.codex-plugin/plugin.json`
   - `CHANGELOG.md`
   - `CITATION.cff`
   - `releases/vX.Y.Z.md`
2. Run:

   ```powershell
   python scripts/validate_repository.py
   python scripts/run_self_tests.py
   python scripts/build_release.py
   ```

3. Review the release archive in `dist/` and confirm that it contains no credentials, student information, local paths, `__pycache__` folders, or compiled Python files.

## Tag and publish

```powershell
git add .
git commit -m "Release vX.Y.Z"
git tag -a vX.Y.Z -m "Finance Faculty AI Skills vX.Y.Z"
git push origin main
git push origin vX.Y.Z
```

The tag triggers `.github/workflows/release.yml`, which reruns validation, builds the archive, and creates the GitHub Release using `releases/vX.Y.Z.md`.

## After release

1. Install the tagged marketplace in a clean environment.
2. Start a new conversation.
3. Run at least one direct, indirect, negative, and boundary prompt from `examples/evaluation-prompts.json`.
4. Record any activation, reconciliation, provenance, or rendering defects as GitHub issues.
