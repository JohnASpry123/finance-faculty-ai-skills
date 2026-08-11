#!/usr/bin/env python3
"""Resolve filing-scoped XBRL facts into the canonical visual dataset."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from finance_visuals import write_canonical_exports, write_json


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalize_cik(value: Any) -> str:
    return str(value or "").replace("CIK", "").strip().zfill(10)


def select_fact(facts: list[dict[str, Any]], binding: dict[str, Any]) -> dict[str, Any]:
    fact_id = binding.get("fact_id")
    if fact_id:
        matches = [fact for fact in facts if fact.get("fact_id") == fact_id]
    else:
        selector = binding.get("selector", {})
        matches = facts
        for key in ("concept", "context_ref", "period_start", "period_end", "unit_ref"):
            if selector.get(key) is not None:
                matches = [fact for fact in matches if fact.get(key) == selector[key]]
        dimensions = selector.get("dimensions")
        if dimensions is not None:
            matches = [fact for fact in matches if fact.get("dimensions", []) == dimensions]
        display_value = selector.get("display_value")
        if display_value is not None:
            matches = [fact for fact in matches if fact.get("display_value") == display_value]
    if len(matches) != 1:
        preview = [
            {
                "fact_id": fact.get("fact_id"),
                "concept": fact.get("concept"),
                "context_ref": fact.get("context_ref"),
                "period_start": fact.get("period_start"),
                "period_end": fact.get("period_end"),
                "display_value": fact.get("display_value"),
                "value": fact.get("value"),
            }
            for fact in matches[:10]
        ]
        raise ValueError(
            f"Binding {binding.get('id')} resolved to {len(matches)} facts; select exactly one. "
            f"Candidates={json.dumps(preview, ensure_ascii=False)}"
        )
    return matches[0]


def transform_value(value: float, transform: str) -> float:
    if transform == "identity":
        return value
    if transform == "absolute":
        return abs(value)
    if transform == "negate":
        return -value
    raise ValueError(f"Unsupported transform: {transform}")


def resolve_terms(evidence: dict[str, dict[str, Any]], terms: list[dict[str, Any]]) -> float:
    result = 0.0
    for term in terms:
        source = evidence[term["evidence_id"]]
        field = term.get("field", "value")
        value = transform_value(float(source[field]), term.get("transform", "identity"))
        result += value * float(term.get("multiplier", 1))
    return result


def first_source_url(evidence: dict[str, dict[str, Any]], evidence_ids: list[str]) -> str | None:
    for evidence_id in evidence_ids:
        item = evidence[evidence_id]
        if item.get("source_url"):
            return item["source_url"]
        for source_id in item.get("source_evidence_ids", []):
            source = evidence.get(source_id, {})
            if source.get("source_url"):
                return source["source_url"]
    return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--facts", required=True, help="inline_facts.json from sec_acquire.py")
    parser.add_argument("--mapping", required=True, help="Fact bindings and graph mapping JSON")
    parser.add_argument("--manifest", help="manifest.json from sec_acquire.py")
    parser.add_argument("--out", required=True, help="Output directory")
    args = parser.parse_args()

    facts_path = Path(args.facts)
    mapping_path = Path(args.mapping)
    output_dir = Path(args.out)
    facts = json.loads(facts_path.read_text(encoding="utf-8"))
    mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8")) if args.manifest else {}
    if isinstance(facts, dict):
        facts = facts.get("facts", [])

    statement = mapping["statement"]
    unit_scale = float(statement["unit_scale"])
    accession = mapping.get("entity", {}).get("accession") or manifest.get("filing", {}).get("accession")
    form = mapping.get("entity", {}).get("form") or manifest.get("filing", {}).get("form")
    evidence: dict[str, dict[str, Any]] = {}

    for binding in mapping.get("reported_evidence", []):
        fact = select_fact(facts, binding)
        raw_value = fact.get("value")
        if not isinstance(raw_value, (int, float)) or not math.isfinite(raw_value):
            raise ValueError(f"Binding {binding['id']} selected a nonnumeric fact")
        statement_value = raw_value / float(binding.get("unit_divisor", unit_scale))
        normalized = transform_value(statement_value, binding.get("transform", "identity"))
        evidence[binding["id"]] = {
            "id": binding["id"],
            "label": binding["label"],
            "kind": "reported",
            "value": normalized,
            "reported_value": statement_value,
            "concept": fact.get("concept"),
            "taxonomy": str(fact.get("concept", "")).split(":", 1)[0] or None,
            "context_ref": fact.get("context_ref"),
            "unit_ref": fact.get("unit_ref"),
            "period_start": fact.get("period_start"),
            "period_end": fact.get("period_end"),
            "dimensions": fact.get("dimensions", []),
            "decimals": fact.get("decimals"),
            "scale": fact.get("scale"),
            "accession": accession,
            "form": form,
            "fact_id": fact.get("fact_id"),
            "source_url": fact.get("source_url"),
            "display_value": fact.get("display_value"),
            "notes": binding.get("notes", ""),
        }

    pending = list(mapping.get("derived_evidence", []))
    while pending:
        progressed = False
        for binding in pending[:]:
            terms = binding.get("calculation", {}).get("terms", [])
            if not all(term.get("evidence_id") in evidence for term in terms):
                continue
            value = resolve_terms(evidence, terms)
            source_ids = list(dict.fromkeys(term["evidence_id"] for term in terms))
            evidence[binding["id"]] = {
                "id": binding["id"],
                "label": binding["label"],
                "kind": "derived",
                "value": value,
                "reported_value": None,
                "concept": None,
                "taxonomy": None,
                "context_ref": None,
                "unit_ref": statement.get("currency"),
                "period_start": statement.get("period_start"),
                "period_end": statement.get("period_end"),
                "accession": accession,
                "form": form,
                "fact_id": None,
                "source_url": first_source_url(evidence, source_ids),
                "source_evidence_ids": source_ids,
                "calculation": binding["calculation"],
                "display_value": None,
                "notes": binding.get("notes", ""),
            }
            pending.remove(binding)
            progressed = True
        if not progressed:
            unresolved = [item.get("id") for item in pending]
            raise ValueError(f"Unresolved derived-evidence dependencies: {unresolved}")

    def resolve_graph_item(item: dict[str, Any]) -> dict[str, Any]:
        result = dict(item)
        value_ref = result.pop("value_ref")
        evidence_id = value_ref["evidence_id"]
        source = evidence[evidence_id]
        result["value"] = transform_value(float(source[value_ref.get("field", "value")]),
                                            value_ref.get("transform", "identity"))
        result.setdefault("evidence_ids", [evidence_id])
        result["source_url"] = first_source_url(evidence, result["evidence_ids"])
        return result

    entity = dict(manifest.get("entity", {}))
    entity.update(mapping.get("entity", {}))
    if entity.get("cik"):
        entity["cik"] = normalize_cik(entity["cik"])
    filing = manifest.get("filing", {})
    entity.setdefault("accession", filing.get("accession"))
    entity.setdefault("form", filing.get("form"))
    entity.setdefault("filing_date", filing.get("filing_date"))
    entity.setdefault("primary_document_url", filing.get("primary_document_url"))

    canonical = {
        "schema_version": "1.0",
        "artifact_id": mapping["artifact_id"],
        "artifact_type": mapping.get("artifact_type", "income_statement_sankey"),
        "title": mapping.get("title") or f"{entity.get('name', '')} Income Statement",
        "render": mapping.get("render", {}),
        "entity": entity,
        "statement": statement,
        "taxonomy_decisions": mapping.get("taxonomy_decisions", []),
        "presentation_exceptions": mapping.get("presentation_exceptions", []),
        "evidence": list(evidence.values()),
        "nodes": [resolve_graph_item(item) for item in mapping.get("nodes", [])],
        "flows": [resolve_graph_item(item) for item in mapping.get("flows", [])],
        "reconciliation": mapping.get("reconciliation", {"tolerance": 0.5}),
        "build": {
            "created_at": datetime.now(timezone.utc).isoformat(),
            "mapping_file": mapping_path.name,
            "mapping_sha256": sha256_file(mapping_path),
            "facts_file": facts_path.name,
            "facts_sha256": sha256_file(facts_path),
            "builder": "build_canonical.py",
        },
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    write_json(output_dir / "canonical.json", canonical)
    write_canonical_exports(canonical, output_dir)
    print(f"WROTE {output_dir / 'canonical.json'} evidence={len(evidence)} nodes={len(canonical['nodes'])} flows={len(canonical['flows'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
