#!/usr/bin/env python3
"""Validate the GitHub marketplace, plugin, skills, and release metadata."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
MARKETPLACE_PATH = REPO_ROOT / ".agents" / "plugins" / "marketplace.json"
EXPECTED_PLUGIN = "finance-faculty-ai-skills"
EXPECTED_MARKETPLACE = "finance-faculty"
EXPECTED_SKILLS = {
    "build-audited-10k-visuals",
    "10k-income-statement-sankey",
    "10k-cash-flow-waterfall",
    "dupont-roe-tree",
    "revenue-segment-bridge",
    "five-year-financial-dashboard",
    "debt-maturity-waterfall",
    "fcf-reconciliation",
    "gaap-to-nongaap-bridge",
    "eps-dilution-bridge",
    "fx-exposure-map",
    "currency-translation-waterfall",
    "build-finance-course-formula-sheets",
}
SEMVER = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$"
)
SKILL_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
TEXT_SUFFIXES = {".md", ".py", ".json", ".yaml", ".yml", ".ps1", ".txt", ".cff"}
BANNED_TEXT_PATTERNS = {
    "local Windows user path": re.compile(r"C:\\Users\\", re.IGNORECASE),
    "recipient email": re.compile("grog" + "3233@", re.IGNORECASE),
    "recipient phone": re.compile(r"952[. -]?457[. -]?6990"),
    "obvious assigned credential": re.compile(
        r"(?i)(api[_-]?key|secret|password|access[_-]?token)\s*[:=]\s*['\"][^'\"]+"
    ),
}


def load_json(path: Path, errors: list[str]) -> dict | list | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"Invalid JSON at {path.relative_to(REPO_ROOT)}: {exc}")
        return None


def frontmatter(path: Path, errors: list[str]) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---(?:\n|$)", text, re.DOTALL)
    if not match:
        errors.append(f"Missing or malformed YAML frontmatter: {path.relative_to(REPO_ROOT)}")
        return {}
    values: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if line.startswith((" ", "\t")) or ":" not in line:
            continue
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip().strip("'\"")
    return values


def ensure_inside_repo(path: Path, errors: list[str]) -> bool:
    try:
        path.resolve().relative_to(REPO_ROOT.resolve())
        return True
    except ValueError:
        errors.append(f"Path escapes repository root: {path}")
        return False


def validate_marketplace(errors: list[str]) -> Path | None:
    marketplace = load_json(MARKETPLACE_PATH, errors)
    if not isinstance(marketplace, dict):
        return None
    if marketplace.get("name") != EXPECTED_MARKETPLACE:
        errors.append(f"Marketplace name must be {EXPECTED_MARKETPLACE!r}")
    interface = marketplace.get("interface")
    if not isinstance(interface, dict) or not interface.get("displayName"):
        errors.append("Marketplace requires interface.displayName")
    entries = marketplace.get("plugins")
    if not isinstance(entries, list) or len(entries) != 1:
        errors.append("Marketplace must contain exactly one plugin entry")
        return None
    entry = entries[0]
    if not isinstance(entry, dict) or entry.get("name") != EXPECTED_PLUGIN:
        errors.append(f"Marketplace plugin name must be {EXPECTED_PLUGIN!r}")
        return None
    source = entry.get("source")
    if not isinstance(source, dict) or source.get("source") != "local":
        errors.append("Marketplace plugin source must be a local relative path")
        return None
    relative = source.get("path")
    if not isinstance(relative, str) or not relative.startswith("./"):
        errors.append("Marketplace source.path must start with './'")
        return None
    plugin_path = REPO_ROOT / relative[2:]
    if ensure_inside_repo(plugin_path, errors) and not plugin_path.is_dir():
        errors.append(f"Marketplace plugin path does not exist: {relative}")
    policy = entry.get("policy")
    if not isinstance(policy, dict):
        errors.append("Marketplace entry requires policy")
    else:
        if policy.get("installation") not in {"AVAILABLE", "INSTALLED_BY_DEFAULT", "NOT_AVAILABLE"}:
            errors.append("Invalid marketplace installation policy")
        if policy.get("authentication") not in {"ON_INSTALL", "ON_USE"}:
            errors.append("Invalid marketplace authentication policy")
    if not entry.get("category"):
        errors.append("Marketplace entry requires category")
    return plugin_path


def validate_plugin(plugin_path: Path, errors: list[str]) -> str | None:
    manifest_path = plugin_path / ".codex-plugin" / "plugin.json"
    manifest = load_json(manifest_path, errors)
    if not isinstance(manifest, dict):
        return None
    if manifest.get("name") != EXPECTED_PLUGIN or plugin_path.name != EXPECTED_PLUGIN:
        errors.append("Plugin folder and manifest name must match the expected plugin name")
    version = manifest.get("version")
    if not isinstance(version, str) or not SEMVER.fullmatch(version):
        errors.append("Plugin version must use semantic versioning")
        version = None
    if not isinstance(manifest.get("description"), str) or not manifest["description"].strip():
        errors.append("Plugin description is required")
    author = manifest.get("author")
    if not isinstance(author, dict) or not author.get("name"):
        errors.append("Plugin author.name is required")
    if manifest.get("license") != "MIT":
        errors.append("Plugin license must match the repository MIT license")
    if manifest.get("skills") != "./skills/":
        errors.append("Plugin skills path must be './skills/'")
    for unsupported in ("hooks", "apps", "mcpServers"):
        if unsupported in manifest:
            errors.append(f"Skills-only plugin must not declare {unsupported}")
    interface = manifest.get("interface")
    if not isinstance(interface, dict):
        errors.append("Plugin interface metadata is required")
    else:
        for field in ("displayName", "shortDescription", "longDescription", "developerName", "category"):
            if not isinstance(interface.get(field), str) or not interface[field].strip():
                errors.append(f"Plugin interface.{field} is required")
        capabilities = interface.get("capabilities")
        if not isinstance(capabilities, list) or not all(isinstance(item, str) and item for item in capabilities):
            errors.append("Plugin interface.capabilities must be an array of strings")
        prompts = interface.get("defaultPrompt")
        if not isinstance(prompts, list) or not (1 <= len(prompts) <= 3):
            errors.append("Plugin interface.defaultPrompt must contain one to three prompts")
        elif any(not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 128 for prompt in prompts):
            errors.append("Each default prompt must be a non-empty string of at most 128 characters")
    return version


def validate_skills(plugin_path: Path, errors: list[str]) -> None:
    skills_root = plugin_path / "skills"
    actual = {path.name for path in skills_root.iterdir() if path.is_dir()} if skills_root.is_dir() else set()
    if actual != EXPECTED_SKILLS:
        errors.append(
            "Skill inventory mismatch: "
            f"missing={sorted(EXPECTED_SKILLS - actual)}, unexpected={sorted(actual - EXPECTED_SKILLS)}"
        )
    for skill_name in sorted(actual):
        skill_path = skills_root / skill_name
        skill_md = skill_path / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"Missing SKILL.md in {skill_name}")
            continue
        metadata = frontmatter(skill_md, errors)
        if metadata.get("name") != skill_name:
            errors.append(f"SKILL.md name does not match folder: {skill_name}")
        if not SKILL_NAME.fullmatch(skill_name) or len(skill_name) > 64:
            errors.append(f"Invalid skill folder name: {skill_name}")
        description = metadata.get("description", "")
        if not description or len(description) > 1024 or "<" in description or ">" in description:
            errors.append(f"Invalid skill description: {skill_name}")
        if not (skill_path / "agents" / "openai.yaml").is_file():
            errors.append(f"Missing agents/openai.yaml: {skill_name}")
        else:
            agent_text = (skill_path / "agents" / "openai.yaml").read_text(encoding="utf-8")
            if f"${skill_name}" not in agent_text:
                errors.append(f"agents/openai.yaml default prompt must mention ${skill_name}")
        if "[TODO:" in skill_md.read_text(encoding="utf-8"):
            errors.append(f"Unresolved TODO marker in {skill_name}/SKILL.md")
        if (skill_path / "README.md").exists():
            errors.append(f"Individual skill contains an unnecessary README.md: {skill_name}")


def validate_files(version: str | None, errors: list[str]) -> None:
    required = {
        "README.md",
        "LICENSE",
        "CONTRIBUTING.md",
        "SECURITY.md",
        "RELEASE.md",
        "CHANGELOG.md",
        "CITATION.cff",
        "examples/evaluation-prompts.json",
        ".github/workflows/validate.yml",
        ".github/workflows/release.yml",
    }
    for relative in sorted(required):
        if not (REPO_ROOT / relative).is_file():
            errors.append(f"Missing required repository file: {relative}")
    for path in REPO_ROOT.rglob("*"):
        if path.is_dir() and path.name == "__pycache__":
            errors.append(f"Compiled cache directory is not allowed: {path.relative_to(REPO_ROOT)}")
        if path.is_file() and path.suffix in {".pyc", ".pyo"}:
            errors.append(f"Compiled Python file is not allowed: {path.relative_to(REPO_ROOT)}")
        if path.is_file() and path.suffix.lower() == ".json":
            load_json(path, errors)
        if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES:
            try:
                content = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                errors.append(f"Text file is not UTF-8: {path.relative_to(REPO_ROOT)}")
                continue
            for label, pattern in BANNED_TEXT_PATTERNS.items():
                if pattern.search(content):
                    errors.append(f"Found {label} in {path.relative_to(REPO_ROOT)}")
    if version:
        release_note = REPO_ROOT / "releases" / f"v{version}.md"
        if not release_note.is_file():
            errors.append(f"Missing release notes: releases/v{version}.md")
        if f"## [{version}]" not in (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8"):
            errors.append(f"CHANGELOG.md does not contain version {version}")
        citation = (REPO_ROOT / "CITATION.cff").read_text(encoding="utf-8")
        if f"version: {version}" not in citation:
            errors.append(f"CITATION.cff does not contain version {version}")


def main() -> int:
    errors: list[str] = []
    plugin_path = validate_marketplace(errors)
    version = None
    if plugin_path is not None and plugin_path.is_dir():
        version = validate_plugin(plugin_path, errors)
        validate_skills(plugin_path, errors)
    validate_files(version, errors)
    if errors:
        print("REPOSITORY VALIDATION FAILED")
        for error in errors:
            print(f"- {error}")
        return 1
    print(
        "REPOSITORY VALIDATION PASSED: "
        f"plugin={EXPECTED_PLUGIN}, version={version}, skills={len(EXPECTED_SKILLS)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
