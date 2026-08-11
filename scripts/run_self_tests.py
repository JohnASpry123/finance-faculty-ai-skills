#!/usr/bin/env python3
"""Run the deterministic self-test bundled with every finance skill."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = REPO_ROOT / "plugins" / "finance-faculty-ai-skills" / "skills"


def command_for(skill_path: Path) -> list[str]:
    test_path = skill_path / "scripts" / "self_test.py"
    command = [sys.executable, "-B", str(test_path)]
    if skill_path.name == "build-audited-10k-visuals":
        command.append(str(skill_path / "assets" / "pg-2025-revenue-to-income-canonical.json"))
    elif skill_path.name != "build-finance-course-formula-sheets":
        command.extend(["--spec", str(skill_path / "assets" / "artifact-spec.json")])
    return command


def main() -> int:
    failures: list[str] = []
    skills = sorted(path for path in SKILLS_ROOT.iterdir() if path.is_dir())
    for skill_path in skills:
        test_path = skill_path / "scripts" / "self_test.py"
        if not test_path.is_file():
            failures.append(f"{skill_path.name}: missing scripts/self_test.py")
            continue
        result = subprocess.run(
            command_for(skill_path),
            cwd=test_path.parent,
            text=True,
            capture_output=True,
            check=False,
        )
        output = " ".join(part.strip() for part in (result.stdout, result.stderr) if part.strip())
        if result.returncode == 0:
            print(f"PASS {skill_path.name}: {output}")
        else:
            failures.append(f"{skill_path.name}: {output or 'self-test returned a nonzero exit code'}")
    if failures:
        print("SELF-TEST SUITE FAILED")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print(f"SELF-TEST SUITE PASSED: {len(skills)} skills")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
