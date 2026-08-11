#!/usr/bin/env python3
"""Validate the repository and create a versioned distribution archive."""

from __future__ import annotations

import json
import subprocess
import sys
import zipfile
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
PLUGIN_ROOT = REPO_ROOT / "plugins" / "finance-faculty-ai-skills"
DIST_ROOT = REPO_ROOT / "dist"
EXCLUDED_PARTS = {".git", "dist", "__pycache__", ".pytest_cache"}


def run_check(script_name: str) -> None:
    result = subprocess.run([sys.executable, str(REPO_ROOT / "scripts" / script_name)], check=False)
    if result.returncode:
        raise SystemExit(result.returncode)


def include(path: Path) -> bool:
    relative = path.relative_to(REPO_ROOT)
    return not any(part in EXCLUDED_PARTS for part in relative.parts) and path.suffix not in {".pyc", ".pyo"}


def main() -> int:
    run_check("validate_repository.py")
    run_check("run_self_tests.py")
    manifest = json.loads((PLUGIN_ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
    version = manifest["version"]
    DIST_ROOT.mkdir(parents=True, exist_ok=True)
    archive = DIST_ROOT / f"finance-faculty-ai-skills-v{version}.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
        for path in sorted(REPO_ROOT.rglob("*")):
            if path.is_file() and include(path):
                bundle.write(path, Path(REPO_ROOT.name) / path.relative_to(REPO_ROOT))
    print(f"RELEASE ARCHIVE CREATED: {archive}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
