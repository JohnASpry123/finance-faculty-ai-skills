#!/usr/bin/env python3
"""Render a reconciled canonical income-statement Sankey as standalone SVG."""

from __future__ import annotations

import argparse
import html
import json
import math
from pathlib import Path
from typing import Any

from finance_visuals import load_json, validate_canonical, write_check_exports


FLOW_COLORS = {
    "expense": "#C94C4C",
    "profit": "#35A853",
    "income": "#6B7280",
    "revenue": "#6B7280",
    "nonoperating": "#5B8DEF",
    "ownership": "#8B5CF6",
    "tax": "#D97706",
    "derived": "#64748B",
    "beauty": "#D946A6",
    "grooming": "#334155",
    "healthcare": "#14B8A6",
    "fabric_home": "#3B82F6",
    "baby_family": "#F59E0B",
    "corporate": "#8B5CF6",
    "rounding": "#94A3B8",
}
NODE_COLORS = {
    "expense": "#B91C1C",
    "profit": "#0F9D58",
    "income": "#4B5563",
    "revenue": "#4B5563",
    "nonoperating": "#2563EB",
    "ownership": "#7C3AED",
    "tax": "#C2410C",
    "derived": "#475569",
    "beauty": "#BE185D",
    "grooming": "#1E293B",
    "healthcare": "#0F766E",
    "fabric_home": "#1D4ED8",
    "baby_family": "#B45309",
    "corporate": "#6D28D9",
    "rounding": "#64748B",
}


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def format_value(value: float, currency: str, suffix: str) -> str:
    currency_prefix = "$" if currency == "USD" else f"{currency} "
    if abs(value - round(value)) < 1e-9:
        number = f"{value:,.0f}"
    else:
        number = f"{value:,.2f}".rstrip("0").rstrip(".")
    return f"{currency_prefix}{number}{suffix}"


def evidence_title(data: dict[str, Any], evidence_ids: list[str]) -> str:
    evidence = {item["id"]: item for item in data.get("evidence", [])}
    lines = []
    for evidence_id in evidence_ids:
        item = evidence.get(evidence_id, {})
        if item.get("kind") == "reported":
            lines.append(
                f"{item.get('label')}: {item.get('concept')} | context {item.get('context_ref')} | "
                f"{item.get('period_start')} to {item.get('period_end')} | accession {item.get('accession')}"
            )
        else:
            lines.append(f"{item.get('label')}: derived; sources {', '.join(item.get('source_evidence_ids', []))}")
    return "\n".join(lines)


def first_url(data: dict[str, Any], item: dict[str, Any]) -> str | None:
    if item.get("source_url"):
        return item["source_url"]
    evidence = {entry["id"]: entry for entry in data.get("evidence", [])}
    for evidence_id in item.get("evidence_ids", []):
        source = evidence.get(evidence_id, {})
        if source.get("source_url"):
            return source["source_url"]
    return data.get("entity", {}).get("primary_document_url")


def compute_layout(data: dict[str, Any], width: int, height: int) -> tuple[dict[str, dict[str, float]], float]:
    nodes = data["nodes"]
    stages: dict[int, list[dict[str, Any]]] = {}
    for node in nodes:
        stages.setdefault(int(node["stage"]), []).append(node)
    for stage_nodes in stages.values():
        stage_nodes.sort(key=lambda node: (float(node.get("order", 0)), node["label"]))

    render_options = data.get("render", {})
    top = float(render_options.get("top_margin", 120.0))
    bottom = float(render_options.get("bottom_margin", 80.0))
    available = height - top - bottom
    gap = 24.0
    max_total = max(sum(float(node["value"]) for node in stage_nodes) for stage_nodes in stages.values())
    max_count = max(len(stage_nodes) for stage_nodes in stages.values())
    scale = (available - gap * max(0, max_count - 1)) / max_total if max_total else 1.0
    scale = max(scale, 0.001)
    for _ in range(5):
        largest = max(
            sum(max(7.0, float(node["value"]) * scale) for node in stage_nodes)
            + gap * max(0, len(stage_nodes) - 1)
            for stage_nodes in stages.values()
        )
        if largest <= available:
            break
        scale *= available / largest

    stage_numbers = sorted(stages)
    left = 130.0
    right = width - 250.0
    step = (right - left) / max(1, len(stage_numbers) - 1)
    layout: dict[str, dict[str, float]] = {}
    for stage_index, stage in enumerate(stage_numbers):
        stage_nodes = stages[stage]
        heights = [max(7.0, float(node["value"]) * scale) for node in stage_nodes]
        used = sum(heights) + gap * max(0, len(stage_nodes) - 1)
        y = top + max(0.0, (available - used) / 2)
        x = left + stage_index * step
        for node, node_height in zip(stage_nodes, heights):
            layout[node["id"]] = {"x": x, "y": y, "height": node_height, "width": 18.0}
            y += node_height + gap
    return layout, scale


def render(data: dict[str, Any], width: int = 1500, height: int = 900) -> str:
    layout, scale = compute_layout(data, width, height)
    nodes = {node["id"]: node for node in data["nodes"]}
    flows = sorted(data["flows"], key=lambda flow: (
        int(nodes[flow["source"]]["stage"]), float(nodes[flow["source"]].get("order", 0)),
        int(nodes[flow["target"]]["stage"]), float(nodes[flow["target"]].get("order", 0)),
    ))
    out_totals = {node_id: sum(float(flow["value"]) for flow in flows if flow["source"] == node_id) for node_id in nodes}
    in_totals = {node_id: sum(float(flow["value"]) for flow in flows if flow["target"] == node_id) for node_id in nodes}
    out_offsets = {node_id: 0.0 for node_id in nodes}
    in_offsets = {node_id: 0.0 for node_id in nodes}

    statement = data["statement"]
    unit_scale = float(statement["unit_scale"])
    suffix = statement.get("display_suffix") or ({1e3: "K", 1e6: "M", 1e9: "B"}.get(unit_scale, ""))
    currency = statement["currency"]
    subtitle = (
        f"{statement['gaap_basis']} | {statement['consolidation']} | "
        f"{statement['period_start']} to {statement['period_end']} | {currency} in {suffix or 'base units'}"
    )
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" '
        f'aria-labelledby="title description">',
        f'<title id="title">{esc(data.get("title", "Audited income statement Sankey"))}</title>',
        f'<desc id="description">Reconciled audited income-statement Sankey. Click a node or flow to inspect its SEC/XBRL provenance.</desc>',
        '<style>text{font-family:Arial,Helvetica,sans-serif}.node-label{font-size:14px;font-weight:700}.node-value{font-size:13px;fill:#334155}.meta{font-size:13px;fill:#475569}.flow{stroke:none;transition:opacity .15s}.flow:hover{opacity:.85!important}.node:hover{filter:brightness(1.12)}a:focus .node{stroke:#111827;stroke-width:3}</style>',
        f'<metadata id="canonical-provenance">{esc(json.dumps({"artifact_id": data.get("artifact_id"), "entity": data.get("entity"), "statement": statement}, ensure_ascii=False))}</metadata>',
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#FFFFFF"/>',
        f'<text x="60" y="48" font-size="27" font-weight="700" fill="#0F172A">{esc(data.get("title"))}</text>',
        f'<text x="60" y="76" class="meta">{esc(subtitle)}</text>',
        '<text x="60" y="99" class="meta">All nodes reconcile. Click any node or flow for the SEC/XBRL source.</text>',
    ]

    for section in data.get("render", {}).get("section_labels", []):
        parts.append(
            f'<text x="{float(section["x"]):.2f}" y="{float(section.get("y", 122)):.2f}" '
            f'font-size="15" font-weight="700" letter-spacing="1.2" fill="#64748B">'
            f'{esc(section["label"])}</text>'
        )

    for flow in flows:
        source_layout = layout[flow["source"]]
        target_layout = layout[flow["target"]]
        width_px = max(1.0, float(flow["value"]) * scale)
        source_available = out_totals[flow["source"]] * scale
        target_available = in_totals[flow["target"]] * scale
        source_base = source_layout["y"] + (source_layout["height"] - source_available) / 2
        target_base = target_layout["y"] + (target_layout["height"] - target_available) / 2
        sy0 = source_base + out_offsets[flow["source"]]
        ty0 = target_base + in_offsets[flow["target"]]
        sy1 = sy0 + width_px
        ty1 = ty0 + width_px
        out_offsets[flow["source"]] += width_px
        in_offsets[flow["target"]] += width_px
        sx = source_layout["x"] + source_layout["width"]
        tx = target_layout["x"]
        curve = max(60.0, (tx - sx) * 0.45)
        path = (
            f"M {sx:.2f} {sy0:.2f} "
            f"C {sx + curve:.2f} {sy0:.2f}, {tx - curve:.2f} {ty0:.2f}, {tx:.2f} {ty0:.2f} "
            f"L {tx:.2f} {ty1:.2f} "
            f"C {tx - curve:.2f} {ty1:.2f}, {sx + curve:.2f} {sy1:.2f}, {sx:.2f} {sy1:.2f} Z"
        )
        color = FLOW_COLORS.get(flow.get("kind"), "#64748B")
        tooltip = (
            f"{nodes[flow['source']]['label']} -> {nodes[flow['target']]['label']}: "
            f"{format_value(float(flow['value']), currency, suffix)}\n"
            f"{evidence_title(data, flow.get('evidence_ids', []))}"
        )
        url = first_url(data, flow)
        anchor_start = f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">' if url else "<g>"
        anchor_end = "</a>" if url else "</g>"
        parts.extend([
            anchor_start,
            f'<path class="flow" d="{path}" fill="{color}" opacity="0.58">',
            f'<title>{esc(tooltip)}</title></path>',
            anchor_end,
        ])

    for node_id, node in nodes.items():
        item = layout[node_id]
        color = NODE_COLORS.get(node.get("kind"), "#475569")
        url = first_url(data, node)
        tooltip = (
            f"{node['label']}: {format_value(float(node['value']), currency, suffix)}\n"
            f"Role: {node['role']}\n{evidence_title(data, node.get('evidence_ids', []))}"
        )
        anchor_start = f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">' if url else "<g>"
        anchor_end = "</a>" if url else "</g>"
        label_x = item["x"] + item["width"] + 8
        label_y = item["y"] + max(13.0, item["height"] / 2 - 2)
        parts.extend([
            anchor_start,
            f'<rect class="node" x="{item["x"]:.2f}" y="{item["y"]:.2f}" width="{item["width"]:.2f}" height="{item["height"]:.2f}" rx="1.5" fill="{color}">',
            f'<title>{esc(tooltip)}</title></rect>',
            f'<text x="{label_x:.2f}" y="{label_y:.2f}" class="node-label" fill="#0F172A">{esc(node["label"])}</text>',
            f'<text x="{label_x:.2f}" y="{label_y + 18:.2f}" class="node-value">{esc(format_value(float(node["value"]), currency, suffix))}</text>',
            anchor_end,
        ])

    filing_url = data.get("entity", {}).get("primary_document_url", "")
    accession = data.get("entity", {}).get("accession", "")
    parts.append(
        f'<text x="60" y="{height - 28}" class="meta">Source: SEC filing {esc(accession)} '
        f'| <a href="{esc(filing_url)}" target="_blank" rel="noopener noreferrer"><tspan fill="#2563EB" text-decoration="underline">open filing</tspan></a></text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("canonical")
    parser.add_argument("--out", required=True, help="Output SVG path")
    parser.add_argument("--checks-out", help="Directory for reconciliation checks")
    parser.add_argument("--width", type=int, help="Override canonical render width")
    parser.add_argument("--height", type=int, help="Override canonical render height")
    args = parser.parse_args()

    data = load_json(args.canonical)
    report = validate_canonical(data)
    if args.checks_out:
        write_check_exports(report, args.checks_out)
    if report["status"] != "PASS":
        print(f"REFUSED_TO_RENDER reconciliation failures={report['failure_count']}")
        for item in report["checks"]:
            if item["status"] == "FAIL":
                print(f"FAIL {item['check_id']}: actual={item['actual']} expected={item['expected']}")
        return 2
    render_options = data.get("render", {})
    width = args.width if args.width is not None else int(render_options.get("width", 1500))
    height = args.height if args.height is not None else int(render_options.get("height", 900))
    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render(data, width, height), encoding="utf-8", newline="\n")
    print(f"RENDERED {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
