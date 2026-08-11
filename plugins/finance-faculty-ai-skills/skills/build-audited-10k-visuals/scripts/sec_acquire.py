#!/usr/bin/env python3
"""Acquire a filing-scoped SEC/XBRL evidence bundle with clickable fact provenance."""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import os
import re
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from html.parser import HTMLParser
from pathlib import Path
from typing import Any


SEC_DATA = "https://data.sec.gov"
SEC_ARCHIVES = "https://www.sec.gov/Archives/edgar/data"
INCOME_RE = re.compile(
    r"revenue|sales|cost|expense|income|earnings|profit|loss|tax|impairment|interest",
    re.IGNORECASE,
)


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False)
        stream.write("\n")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def normalize_cik(value: str) -> tuple[str, str]:
    digits = re.sub(r"\D", "", value)
    if not digits:
        raise ValueError("CIK must contain digits")
    return digits.zfill(10), str(int(digits))


class SecClient:
    def __init__(self, user_agent: str, refresh: bool = False) -> None:
        if not user_agent or "@" not in user_agent:
            raise ValueError("Provide a descriptive SEC user agent containing a contact email")
        self.user_agent = user_agent
        self.refresh = refresh
        self.last_request = 0.0

    def get(self, url: str, cache_path: Path) -> bytes:
        if cache_path.exists() and not self.refresh:
            return cache_path.read_bytes()
        elapsed = time.monotonic() - self.last_request
        if elapsed < 0.12:
            time.sleep(0.12 - elapsed)
        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": self.user_agent,
                "Accept": "application/json,text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            },
        )
        last_error: Exception | None = None
        for attempt in range(3):
            try:
                with urllib.request.urlopen(request, timeout=45) as response:
                    content = response.read()
                self.last_request = time.monotonic()
                cache_path.parent.mkdir(parents=True, exist_ok=True)
                cache_path.write_bytes(content)
                return content
            except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as error:
                last_error = error
                if attempt < 2:
                    time.sleep(1 + attempt)
        raise RuntimeError(f"Failed to fetch {url}: {last_error}")

    def get_json(self, url: str, cache_path: Path) -> dict[str, Any]:
        return json.loads(self.get(url, cache_path).decode("utf-8-sig"))


def filing_rows(submissions: dict[str, Any]) -> list[dict[str, Any]]:
    recent = submissions["filings"]["recent"]
    keys = list(recent)
    count = len(recent[keys[0]])
    return [{key: recent[key][index] for key in keys} for index in range(count)]


def choose_filing(rows: list[dict[str, Any]], form: str, accession: str | None) -> dict[str, Any]:
    normalized = re.sub(r"\D", "", accession or "")
    candidates = []
    for row in rows:
        if row.get("form") != form:
            continue
        if normalized and re.sub(r"\D", "", row.get("accessionNumber", "")) != normalized:
            continue
        candidates.append(row)
    if not candidates:
        raise ValueError(f"No {form} filing matched accession={accession or 'latest'}")
    return candidates[0]


def strip_tags(value: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", value)).strip()


def parse_contexts(document: str) -> dict[str, dict[str, Any]]:
    contexts: dict[str, dict[str, Any]] = {}
    pattern = re.compile(r"<xbrli:context\b([^>]*)>(.*?)</xbrli:context>", re.I | re.S)
    for attrs_text, body in pattern.findall(document):
        id_match = re.search(r"\bid\s*=\s*['\"]([^'\"]+)", attrs_text, re.I)
        if not id_match:
            continue
        context: dict[str, Any] = {"id": html.unescape(id_match.group(1)), "dimensions": []}
        for field, tag in (("start", "startDate"), ("end", "endDate"), ("instant", "instant")):
            match = re.search(rf"<xbrli:{tag}\b[^>]*>(.*?)</xbrli:{tag}>", body, re.I | re.S)
            context[field] = strip_tags(match.group(1)) if match else None
        identifier = re.search(r"<xbrli:identifier\b([^>]*)>(.*?)</xbrli:identifier>", body, re.I | re.S)
        if identifier:
            scheme = re.search(r"\bscheme\s*=\s*['\"]([^'\"]+)", identifier.group(1), re.I)
            context["entity_identifier"] = strip_tags(identifier.group(2))
            context["entity_scheme"] = html.unescape(scheme.group(1)) if scheme else None
        member_pattern = re.compile(r"<xbrldi:(explicitMember|typedMember)\b([^>]*)>(.*?)</xbrldi:\1>", re.I | re.S)
        for member_type, member_attrs, member_body in member_pattern.findall(body):
            dimension = re.search(r"\bdimension\s*=\s*['\"]([^'\"]+)", member_attrs, re.I)
            context["dimensions"].append({
                "type": member_type,
                "dimension": html.unescape(dimension.group(1)) if dimension else None,
                "member": strip_tags(member_body),
            })
        contexts[context["id"]] = context
    return contexts


def parse_units(document: str) -> dict[str, list[str]]:
    units: dict[str, list[str]] = {}
    pattern = re.compile(r"<xbrli:unit\b([^>]*)>(.*?)</xbrli:unit>", re.I | re.S)
    for attrs_text, body in pattern.findall(document):
        id_match = re.search(r"\bid\s*=\s*['\"]([^'\"]+)", attrs_text, re.I)
        if not id_match:
            continue
        measures = [strip_tags(value) for value in re.findall(
            r"<xbrli:measure\b[^>]*>(.*?)</xbrli:measure>", body, re.I | re.S
        )]
        units[html.unescape(id_match.group(1))] = measures
    return units


def parse_numeric(display_value: str, attrs: dict[str, str]) -> float | int | None:
    if attrs.get("xsi:nil", "").lower() == "true" or attrs.get("nil", "").lower() == "true":
        return None
    value = display_value.replace("\u00a0", " ").strip()
    value = re.sub(r"\s+", "", value)
    format_name = attrs.get("format", "").lower()
    if not value or ("zerodash" in format_name and re.fullmatch(r"[-—–]", value)):
        number = Decimal(0)
    else:
        negative = attrs.get("sign") == "-" or (value.startswith("(") and value.endswith(")"))
        value = value.strip("()").replace(",", "").replace("$", "").replace("%", "")
        value = value.replace("−", "-").replace("—", "0").replace("–", "0")
        value = re.sub(r"[^0-9eE+\-.]", "", value)
        if not value:
            return None
        try:
            number = Decimal(value)
        except InvalidOperation:
            return None
        if negative:
            number = -abs(number)
    try:
        scale = int(attrs.get("scale", "0") or 0)
    except ValueError:
        scale = 0
    number *= Decimal(10) ** scale
    if number == number.to_integral_value():
        return int(number)
    return float(number)


class InlineFactParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.fact_stack: list[dict[str, Any]] = []
        self.facts: list[dict[str, Any]] = []
        self.exclude_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag_lower = tag.lower()
        if tag_lower == "ix:exclude":
            self.exclude_depth += 1
        if tag_lower in {"ix:nonfraction", "ix:nonnumeric"}:
            attr_map = {key.lower(): value or "" for key, value in attrs}
            self.fact_stack.append({"ix_tag": tag_lower, "attributes": attr_map, "text": []})

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_data(self, data: str) -> None:
        if self.exclude_depth == 0:
            for fact in self.fact_stack:
                fact["text"].append(data)

    def handle_endtag(self, tag: str) -> None:
        tag_lower = tag.lower()
        if tag_lower == "ix:exclude" and self.exclude_depth:
            self.exclude_depth -= 1
        if tag_lower in {"ix:nonfraction", "ix:nonnumeric"} and self.fact_stack:
            fact = self.fact_stack.pop()
            fact["display_value"] = " ".join("".join(fact.pop("text")).split())
            self.facts.append(fact)


def parse_inline_facts(document: str, source_url: str, accession: str,
                       contexts: dict[str, dict[str, Any]], units: dict[str, list[str]],
                       labels: dict[str, dict[str, str]]) -> list[dict[str, Any]]:
    parser = InlineFactParser()
    parser.feed(document)
    facts: list[dict[str, Any]] = []
    seen_ids: dict[str, int] = {}
    for index, parsed in enumerate(parser.facts, start=1):
        attrs = parsed["attributes"]
        concept = attrs.get("name")
        context_ref = attrs.get("contextref")
        if not concept or not context_ref:
            continue
        fact_id = attrs.get("id") or f"generated-{index}"
        if fact_id in seen_ids:
            seen_ids[fact_id] += 1
            fact_id = f"{fact_id}-{seen_ids[fact_id]}"
        else:
            seen_ids[fact_id] = 1
        context = contexts.get(context_ref, {})
        unit_ref = attrs.get("unitref")
        concept_info = labels.get(concept.lower(), {})
        numeric_value = parse_numeric(parsed["display_value"], attrs) if parsed["ix_tag"] == "ix:nonfraction" else None
        facts.append({
            "fact_id": fact_id,
            "ix_tag": parsed["ix_tag"],
            "concept": concept,
            "label": concept_info.get("label"),
            "description": concept_info.get("description"),
            "context_ref": context_ref,
            "period_start": context.get("start"),
            "period_end": context.get("end") or context.get("instant"),
            "instant": context.get("instant"),
            "entity_identifier": context.get("entity_identifier"),
            "dimensions": context.get("dimensions", []),
            "unit_ref": unit_ref,
            "unit_measures": units.get(unit_ref, []),
            "decimals": attrs.get("decimals"),
            "scale": int(attrs.get("scale", "0") or 0) if str(attrs.get("scale", "0") or "0").lstrip("-").isdigit() else None,
            "sign": attrs.get("sign"),
            "format": attrs.get("format"),
            "display_value": parsed["display_value"],
            "value": numeric_value,
            "accession": accession,
            "source_url": f"{source_url}#{attrs['id']}" if attrs.get("id") else source_url,
            "attributes": attrs,
        })
    return facts


def companyfact_labels(companyfacts: dict[str, Any]) -> dict[str, dict[str, str]]:
    labels: dict[str, dict[str, str]] = {}
    for taxonomy, concepts in companyfacts.get("facts", {}).items():
        for concept, item in concepts.items():
            labels[f"{taxonomy}:{concept}".lower()] = {
                "label": item.get("label"),
                "description": item.get("description"),
            }
    return labels


def download_taxonomy_files(client: SecClient, index: dict[str, Any], base_url: str,
                            output_dir: Path) -> list[dict[str, Any]]:
    selected: list[dict[str, Any]] = []
    items = index.get("directory", {}).get("item", [])
    for item in items:
        name = item.get("name", "")
        lower = name.lower()
        if not (
            lower == "filingsummary.xml"
            or lower == "metalinks.json"
            or lower.endswith(("_pre.xml", "_cal.xml", "_def.xml", "_lab.xml", ".xsd"))
        ):
            continue
        safe_name = Path(name).name
        content = client.get(f"{base_url}/{name}", output_dir / safe_name)
        selected.append({"name": safe_name, "url": f"{base_url}/{name}", "sha256": sha256_bytes(content)})
    return selected


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cik", required=True, help="Company CIK")
    parser.add_argument("--form", default="10-K")
    parser.add_argument("--accession", help="Accession number; default is latest matching form")
    parser.add_argument("--user-agent", default=os.environ.get("SEC_USER_AGENT"))
    parser.add_argument("--out", required=True, help="Evidence bundle directory")
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()

    cik10, cik_plain = normalize_cik(args.cik)
    output = Path(args.out)
    raw = output / "raw"
    client = SecClient(args.user_agent or "", args.refresh)

    submissions_url = f"{SEC_DATA}/submissions/CIK{cik10}.json"
    submissions = client.get_json(submissions_url, raw / "submissions.json")
    filing = choose_filing(filing_rows(submissions), args.form, args.accession)
    accession = filing["accessionNumber"]
    accession_plain = accession.replace("-", "")
    base_url = f"{SEC_ARCHIVES}/{cik_plain}/{accession_plain}"
    primary_document = filing["primaryDocument"]
    primary_url = f"{base_url}/{primary_document}"

    companyfacts_url = f"{SEC_DATA}/api/xbrl/companyfacts/CIK{cik10}.json"
    companyfacts = client.get_json(companyfacts_url, raw / "companyfacts.json")
    index = client.get_json(f"{base_url}/index.json", raw / "filing-index.json")
    primary_bytes = client.get(primary_url, raw / primary_document)
    primary_text = primary_bytes.decode("utf-8", errors="replace")

    contexts = parse_contexts(primary_text)
    units = parse_units(primary_text)
    facts = parse_inline_facts(
        primary_text,
        primary_url,
        accession,
        contexts,
        units,
        companyfact_labels(companyfacts),
    )
    taxonomy_files = download_taxonomy_files(client, index, base_url, raw / "taxonomy")

    entity = {
        "name": submissions.get("name"),
        "cik": cik10,
        "tickers": submissions.get("tickers", []),
        "exchanges": submissions.get("exchanges", []),
        "sic": submissions.get("sic"),
        "sic_description": submissions.get("sicDescription"),
    }
    filing_manifest = {
        "accession": accession,
        "form": filing.get("form"),
        "filing_date": filing.get("filingDate"),
        "report_date": filing.get("reportDate"),
        "primary_document": primary_document,
        "primary_document_url": primary_url,
        "filing_directory_url": base_url,
        "submissions_url": submissions_url,
        "companyfacts_url": companyfacts_url,
    }
    manifest = {
        "schema_version": "1.0",
        "acquired_at": datetime.now(timezone.utc).isoformat(),
        "entity": entity,
        "filing": filing_manifest,
        "sources": {
            "primary_document_sha256": sha256_bytes(primary_bytes),
            "taxonomy_files": taxonomy_files,
        },
        "counts": {"contexts": len(contexts), "units": len(units), "inline_facts": len(facts)},
    }
    output.mkdir(parents=True, exist_ok=True)
    write_json(output / "manifest.json", manifest)
    write_json(output / "inline_facts.json", {"schema_version": "1.0", "facts": facts})

    report_end = filing.get("reportDate")
    candidates = []
    for fact in facts:
        if fact.get("ix_tag") != "ix:nonfraction" or fact.get("period_end") != report_end:
            continue
        if not INCOME_RE.search(f"{fact.get('concept', '')} {fact.get('label', '')}"):
            continue
        candidates.append(fact)
    candidates.sort(key=lambda item: (len(item.get("dimensions", [])), item.get("concept", ""), item.get("fact_id", "")))
    fields = [
        "fact_id", "concept", "label", "display_value", "value", "period_start", "period_end",
        "context_ref", "unit_ref", "decimals", "scale", "source_url", "dimensions",
    ]
    with (output / "income_statement_candidates.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for fact in candidates:
            row = dict(fact)
            row["dimensions"] = json.dumps(row.get("dimensions", []), ensure_ascii=False)
            writer.writerow(row)

    print(
        f"ACQUIRED entity={entity['name']} accession={accession} report_date={report_end} "
        f"inline_facts={len(facts)} candidates={len(candidates)}"
    )
    print(f"PRIMARY_DOCUMENT {primary_url}")
    print(f"WROTE {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
