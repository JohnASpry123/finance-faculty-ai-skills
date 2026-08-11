#!/usr/bin/env python3
"""Shared validation and export helpers for audited financial visuals."""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from typing import Any


REQUIRED_STATEMENT_FIELDS = (
    "statement_type",
    "gaap_basis",
    "period_start",
    "period_end",
    "currency",
    "unit_scale",
    "consolidation",
    "operations_scope",
)

SUPPORTED_ARTIFACT_TYPES = {
    "income_statement_sankey",
    "revenue_source_sankey",
    "revenue_to_income_sankey",
}


def load_json(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as stream:
        return json.load(stream)


def write_json(path: str | Path, value: Any) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False)
        stream.write("\n")


def _finite_nonnegative(value: Any) -> bool:
    return isinstance(value, (int, float)) and math.isfinite(value) and value >= 0


def _check(checks: list[dict[str, Any]], check_id: str, label: str, actual: Any,
           expected: Any, tolerance: float, notes: str = "") -> None:
    if isinstance(actual, (int, float)) and isinstance(expected, (int, float)):
        difference = actual - expected
        status = "PASS" if abs(difference) <= tolerance else "FAIL"
    else:
        difference = None
        status = "PASS" if actual == expected else "FAIL"
    checks.append({
        "check_id": check_id,
        "label": label,
        "actual": actual,
        "expected": expected,
        "difference": difference,
        "tolerance": tolerance,
        "status": status,
        "notes": notes,
    })


def _evaluate_terms(evidence: dict[str, dict[str, Any]], terms: list[dict[str, Any]]) -> float:
    total = 0.0
    for term in terms:
        evidence_id = term["evidence_id"]
        source = evidence[evidence_id]
        field = term.get("field", "value")
        value = float(source[field])
        transform = term.get("transform", "identity")
        if transform == "absolute":
            value = abs(value)
        elif transform == "negate":
            value = -value
        elif transform != "identity":
            raise ValueError(f"Unsupported term transform: {transform}")
        total += value * float(term.get("multiplier", 1))
    return total


def validate_canonical(data: dict[str, Any], tolerance: float | None = None) -> dict[str, Any]:
    """Validate provenance, graph structure, derived values, and node identities."""
    if tolerance is None:
        tolerance = float(data.get("reconciliation", {}).get("tolerance", 0.5))
    checks: list[dict[str, Any]] = []

    _check(checks, "schema-version", "Schema version is supported",
           data.get("schema_version"), "1.0", 0)
    artifact_type = data.get("artifact_type")
    _check(checks, "artifact-type", "Artifact type is supported",
           artifact_type in SUPPORTED_ARTIFACT_TYPES, True, 0,
           f"Supported types: {', '.join(sorted(SUPPORTED_ARTIFACT_TYPES))}")

    statement = data.get("statement", {})
    for field in REQUIRED_STATEMENT_FIELDS:
        _check(checks, f"statement-{field}", f"Statement metadata: {field}",
               bool(statement.get(field)), True, 0)
    _check(checks, "period-order", "Statement period start precedes period end",
           str(statement.get("period_start", "")) < str(statement.get("period_end", "")), True, 0)
    _check(checks, "unit-scale", "Statement unit scale is positive",
           isinstance(statement.get("unit_scale"), (int, float)) and statement.get("unit_scale", 0) > 0,
           True, 0)

    evidence_items = data.get("evidence", [])
    evidence: dict[str, dict[str, Any]] = {}
    duplicate_evidence: list[str] = []
    for item in evidence_items:
        evidence_id = item.get("id")
        if evidence_id in evidence:
            duplicate_evidence.append(evidence_id)
        elif evidence_id:
            evidence[evidence_id] = item
    _check(checks, "evidence-ids", "Evidence IDs are present and unique",
           duplicate_evidence, [], 0)

    for evidence_id, item in evidence.items():
        kind = item.get("kind")
        _check(checks, f"evidence-value-{evidence_id}", f"Evidence {evidence_id} has a numeric value",
               isinstance(item.get("value"), (int, float)) and math.isfinite(item["value"]), True, 0)
        _check(checks, f"evidence-period-{evidence_id}", f"Evidence {evidence_id} matches the statement period",
               (item.get("period_start"), item.get("period_end")),
               (statement.get("period_start"), statement.get("period_end")), 0)
        if kind == "reported":
            required = bool(item.get("concept") and item.get("context_ref") and item.get("source_url"))
            _check(checks, f"provenance-{evidence_id}", f"Reported evidence {evidence_id} has XBRL provenance",
                   required, True, 0)
            _check(checks, f"accession-{evidence_id}", f"Reported evidence {evidence_id} has an accession number",
                   bool(item.get("accession")), True, 0)
            _check(checks, f"unit-{evidence_id}", f"Reported evidence {evidence_id} matches the statement currency",
                   str(item.get("unit_ref", "")).lower(), str(statement.get("currency", "")).lower(), 0)
        elif kind == "derived":
            calc = item.get("calculation", {})
            terms = calc.get("terms", [])
            references_exist = bool(terms) and all(term.get("evidence_id") in evidence for term in terms)
            _check(checks, f"derived-sources-{evidence_id}", f"Derived evidence {evidence_id} cites source evidence",
                   references_exist, True, 0)
            if references_exist:
                expected = _evaluate_terms(evidence, terms)
                _check(checks, f"derived-value-{evidence_id}", f"Derived evidence {evidence_id} recomputes",
                       float(item["value"]), expected, tolerance)
        else:
            _check(checks, f"evidence-kind-{evidence_id}", f"Evidence {evidence_id} kind is valid",
                   kind in {"reported", "derived"}, True, 0)

    node_items = data.get("nodes", [])
    nodes: dict[str, dict[str, Any]] = {}
    duplicate_nodes: list[str] = []
    for node in node_items:
        node_id = node.get("id")
        if node_id in nodes:
            duplicate_nodes.append(node_id)
        elif node_id:
            nodes[node_id] = node
    _check(checks, "node-ids", "Node IDs are present and unique", duplicate_nodes, [], 0)

    flows = data.get("flows", [])
    flow_ids: set[str] = set()
    duplicate_flows: list[str] = []
    incoming = {node_id: 0.0 for node_id in nodes}
    outgoing = {node_id: 0.0 for node_id in nodes}
    for flow in flows:
        flow_id = flow.get("id")
        if flow_id in flow_ids:
            duplicate_flows.append(flow_id)
        elif flow_id:
            flow_ids.add(flow_id)
        source = flow.get("source")
        target = flow.get("target")
        valid_endpoints = source in nodes and target in nodes and source != target
        _check(checks, f"flow-endpoints-{flow_id}", f"Flow {flow_id} has valid endpoints",
               valid_endpoints, True, 0)
        _check(checks, f"flow-value-{flow_id}", f"Flow {flow_id} is finite and nonnegative",
               _finite_nonnegative(flow.get("value")), True, 0)
        evidence_ids = flow.get("evidence_ids", [])
        _check(checks, f"flow-provenance-{flow_id}", f"Flow {flow_id} cites evidence",
               bool(evidence_ids) and all(item in evidence for item in evidence_ids), True, 0)
        if valid_endpoints and _finite_nonnegative(flow.get("value")):
            outgoing[source] += float(flow["value"])
            incoming[target] += float(flow["value"])
            _check(checks, f"flow-stage-{flow_id}", f"Flow {flow_id} moves forward across stages",
                   float(nodes[source].get("stage", -1)) < float(nodes[target].get("stage", -1)), True, 0)
    _check(checks, "flow-ids", "Flow IDs are present and unique", duplicate_flows, [], 0)

    for node_id, node in nodes.items():
        value = node.get("value")
        role = node.get("role")
        _check(checks, f"node-value-{node_id}", f"Node {node_id} is finite and nonnegative",
               _finite_nonnegative(value), True, 0)
        evidence_ids = node.get("evidence_ids", [])
        _check(checks, f"node-provenance-{node_id}", f"Node {node_id} cites evidence",
               bool(evidence_ids) and all(item in evidence for item in evidence_ids), True, 0)
        if not _finite_nonnegative(value):
            continue
        value = float(value)
        if role == "source":
            _check(checks, f"node-in-{node_id}", f"Source node {node_id} has no inflow",
                   incoming[node_id], 0.0, tolerance)
            _check(checks, f"node-out-{node_id}", f"Source node {node_id} outflow equals its value",
                   outgoing[node_id], value, tolerance)
        elif role == "sink":
            _check(checks, f"node-in-{node_id}", f"Sink node {node_id} inflow equals its value",
                   incoming[node_id], value, tolerance)
            _check(checks, f"node-out-{node_id}", f"Sink node {node_id} has no outflow",
                   outgoing[node_id], 0.0, tolerance)
        elif role == "junction":
            _check(checks, f"node-in-{node_id}", f"Junction node {node_id} inflow equals its value",
                   incoming[node_id], value, tolerance)
            _check(checks, f"node-out-{node_id}", f"Junction node {node_id} outflow equals its value",
                   outgoing[node_id], value, tolerance)
        else:
            _check(checks, f"node-role-{node_id}", f"Node {node_id} role is valid",
                   role in {"source", "sink", "junction"}, True, 0)

    source_total = sum(float(node["value"]) for node in nodes.values()
                       if node.get("role") == "source" and _finite_nonnegative(node.get("value")))
    sink_total = sum(float(node["value"]) for node in nodes.values()
                     if node.get("role") == "sink" and _finite_nonnegative(node.get("value")))
    _check(checks, "graph-balance", "Total external sources equal total external sinks",
           source_total, sink_total, tolerance)

    if artifact_type == "revenue_source_sankey":
        source_nodes = [node for node in nodes.values() if node.get("role") == "source"]
        sink_nodes = [node for node in nodes.values() if node.get("role") == "sink"]
        junction_nodes = [node for node in nodes.values() if node.get("role") == "junction"]
        _check(checks, "revenue-source-count", "Revenue source diagram has at least two sources",
               len(source_nodes) >= 2, True, 0)
        _check(checks, "revenue-sink-count", "Revenue source diagram has exactly one consolidated sink",
               len(sink_nodes), 1, 0)
        _check(checks, "revenue-no-junctions", "Revenue source diagram has no intermediate junctions",
               len(junction_nodes), 0, 0)
        consolidated_id = sink_nodes[0]["id"] if len(sink_nodes) == 1 else None
        _check(checks, "revenue-direct-flows", "Every revenue source flows directly to the consolidated sink",
               bool(consolidated_id) and len(flows) == len(source_nodes)
               and all(flow.get("source") in {node["id"] for node in source_nodes}
                       and flow.get("target") == consolidated_id for flow in flows),
               True, 0)
        if consolidated_id:
            sink_evidence_ids = sink_nodes[0].get("evidence_ids", [])
            sink_evidence = [evidence[item] for item in sink_evidence_ids if item in evidence]
            _check(checks, "revenue-consolidated-evidence",
                   "Consolidated revenue sink cites one non-dimensional reported fact",
                   len(sink_evidence) == 1
                   and sink_evidence[0].get("kind") == "reported"
                   and not sink_evidence[0].get("dimensions"),
                   True, 0)
        for node in source_nodes:
            cited = [evidence[item] for item in node.get("evidence_ids", []) if item in evidence]
            supported = bool(cited) and all(
                item.get("kind") == "derived" or bool(item.get("dimensions")) for item in cited
            )
            _check(checks, f"revenue-source-taxonomy-{node['id']}",
                   f"Revenue source {node['id']} is dimensioned reported evidence or a disclosed derivation",
                   supported, True, 0)

    if artifact_type == "revenue_to_income_sankey":
        consolidated = nodes.get("consolidated_net_sales")
        _check(checks, "combined-consolidated-node",
               "Combined diagram contains a consolidated-net-sales junction",
               bool(consolidated) and consolidated.get("role") == "junction", True, 0)
        if consolidated:
            consolidated_stage = float(consolidated.get("stage", -1))
            early_sources = [
                node for node in nodes.values()
                if node.get("role") == "source"
                and float(node.get("stage", -1)) < consolidated_stage
            ]
            inbound = [flow for flow in flows if flow.get("target") == consolidated["id"]]
            outbound = [flow for flow in flows if flow.get("source") == consolidated["id"]]
            _check(checks, "combined-revenue-source-count",
                   "Combined diagram has at least two revenue sources before consolidated sales",
                   len(early_sources) >= 2, True, 0)
            _check(checks, "combined-revenue-inflows",
                   "Every early revenue source flows directly to consolidated net sales",
                   len(inbound) == len(early_sources)
                   and {flow.get("source") for flow in inbound}
                   == {node["id"] for node in early_sources},
                   True, 0)
            _check(checks, "combined-income-outflows",
                   "Consolidated net sales branches into deductions and continuing income",
                   len(outbound) >= 2
                   and any(nodes.get(flow.get("target"), {}).get("role") == "sink" for flow in outbound)
                   and any(nodes.get(flow.get("target"), {}).get("role") == "junction" for flow in outbound),
                   True, 0)
            cited = [evidence[item] for item in consolidated.get("evidence_ids", []) if item in evidence]
            _check(checks, "combined-consolidated-evidence",
                   "Consolidated net sales cites non-dimensional reported evidence",
                   any(item.get("kind") == "reported" and not item.get("dimensions") for item in cited),
                   True, 0)
        stages = {float(node.get("stage", -1)) for node in nodes.values()}
        _check(checks, "combined-stage-depth",
               "Combined diagram spans revenue sources through final income attribution",
               len(stages) >= 6, True, 0)

    failures = [item for item in checks if item["status"] == "FAIL"]
    return {
        "status": "PASS" if not failures else "FAIL",
        "tolerance": tolerance,
        "check_count": len(checks),
        "failure_count": len(failures),
        "checks": checks,
    }


def write_check_exports(report: dict[str, Any], output_dir: str | Path) -> None:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    write_json(output / "checks.json", report)
    fields = ["check_id", "label", "actual", "expected", "difference", "tolerance", "status", "notes"]
    with (output / "checks.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(report["checks"])


def write_canonical_exports(data: dict[str, Any], output_dir: str | Path) -> None:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    evidence_fields = [
        "id", "label", "kind", "value", "reported_value", "concept", "taxonomy",
        "context_ref", "unit_ref", "period_start", "period_end", "accession", "form",
        "fact_id", "source_url", "display_value", "notes",
    ]
    with (output / "evidence.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=evidence_fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(data.get("evidence", []))

    node_fields = ["id", "label", "stage", "order", "role", "kind", "value", "source_url", "notes"]
    with (output / "nodes.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=node_fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(data.get("nodes", []))

    flow_fields = ["id", "source", "target", "value", "kind", "source_url", "notes"]
    with (output / "flows.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=flow_fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(data.get("flows", []))

    with (output / "sankeyart.tsv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t")
        writer.writerow(["Source", "Target", "Amount"])
        labels = {node["id"]: node["label"] for node in data.get("nodes", [])}
        for flow in data.get("flows", []):
            writer.writerow([labels[flow["source"]], labels[flow["target"]], flow["value"]])
