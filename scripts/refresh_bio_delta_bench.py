#!/usr/bin/env python3
"""
RareTxBench-v2.0 Track C (`bio_delta_live`) Live Verifier & Refresh Utility
===========================================================================
100% Python standard-library tool that queries LIVE authoritative biomedical
APIs — ClinicalTrials.gov API v2 and NCBI PubMed E-utilities (`efetch.fcgi`) —
to verify or refresh all 10 post-cutoff temporal forensics items in
`data/bio_delta_live_test.jsonl`.

Usage:
  # Verify live answers without modifying the JSONL (exits 0 iff all items match):
  PYTHONDONTWRITEBYTECODE=1 python3 scripts/refresh_bio_delta_bench.py --verify-only

  # Refresh shifted live trial values in-place to today's UTC date:
  PYTHONDONTWRITEBYTECODE=1 python3 scripts/refresh_bio_delta_bench.py --refresh

  # Optionally emit a machine-readable JSON verification report:
  PYTHONDONTWRITEBYTECODE=1 python3 scripts/refresh_bio_delta_bench.py \
      --verify-only --json-report /tmp/bio_delta_verify.json
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
import time
from typing import Any
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

USER_AGENT = "RareTxBench-BioDelta/2.0"
HTTP_TIMEOUT_S = 20
NCBI_DELAY_S = 0.35

REQUIRED_FIELDS = (
    "id",
    "track",
    "category",
    "disease_family",
    "orpha_code",
    "difficulty",
    "as_of_utc",
    "source_api",
    "answer_type",
    "question",
    "expected_answer",
    "accepted_answers",
    "tolerance",
    "units",
    "citations",
    "explanation",
)

VALID_TRACKS = ("myelofibrosis", "cross_orphan")
VALID_CATEGORIES = ("live_trial_forensics", "live_literature_forensics")
VALID_ANSWER_TYPES = ("integer", "number", "date_ym", "exact_token")

CITATION_RE = re.compile(
    r"^(PMID:\d{6,9}|NCT\d{8}|ORPHA:\d{1,7}|PDB:[0-9A-Za-z]{4}|OMIM:\d{6})$"
)
PII_RE = re.compile(
    r"(@gmail\.com|@yahoo\.com|@hotmail\.com|\b\d{3}-\d{2}-\d{4}\b|\bMRN[:#]?\s*\d{5,}\b)",
    re.IGNORECASE,
)

# Declarative deterministic live-extraction specifications keyed by item ID.
# Each spec defines how to extract the canonical ground-truth value and
# accepted aliases directly from the live ClinicalTrials.gov JSON or PubMed XML.
EXTRACTION_SPECS: dict[str, dict[str, Any]] = {
    "rbd-001": {"source": "ctgov", "nct": "NCT06313593", "field": "enrollment_count"},
    "rbd-002": {"source": "ctgov", "nct": "NCT06343805", "field": "enrollment_count"},
    "rbd-003": {"source": "ctgov", "nct": "NCT06034002", "field": "primary_completion_ym"},
    "rbd-004": {"source": "ctgov", "nct": "NCT06872125", "field": "overall_status"},
    "rbd-005": {"source": "ctgov", "nct": "NCT06128629", "field": "enrollment_count"},
    "rbd-006": {"source": "ctgov", "nct": "NCT06164951", "field": "enrollment_count"},
    "rbd-007": {
        "source": "pubmed",
        "pmid": "43061186",
        "mode": "title_regex",
        "pattern": r"Mimicking\s+([A-Z]{5})\s+Syndrome",
    },
    "rbd-008": {
        "source": "pubmed",
        "pmid": "42980647",
        "mode": "first_author_lastname",
    },
    "rbd-009": {
        "source": "pubmed",
        "pmid": "42663301",
        "mode": "abstract_regex",
        "pattern": r"rate ratio,\s*([0-9]+\.[0-9]+)",
    },
    "rbd-010": {
        "source": "pubmed",
        "pmid": "42849489",
        "mode": "abstract_regex",
        "pattern": r"median times of\s*([0-9]+\.[0-9]+)\s*h",
    },
}

STATUS_HUMAN_ALIAS = {
    "RECRUITING": "Recruiting",
    "ACTIVE_NOT_RECRUITING": "Active, not recruiting",
    "COMPLETED": "Completed",
    "NOT_YET_RECRUITING": "Not yet recruiting",
    "TERMINATED": "Terminated",
    "SUSPENDED": "Suspended",
    "WITHDRAWN": "Withdrawn",
    "ENROLLING_BY_INVITATION": "Enrolling by invitation",
}


def http_get_text(url: str, accept: str = "*/*") -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": accept,
        },
    )
    last_err: Exception | None = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT_S) as resp:
                return resp.read().decode("utf-8")
        except (urllib.error.URLError, TimeoutError) as exc:
            last_err = exc
            if attempt < 2:
                time.sleep(0.8 * (attempt + 1))
    raise RuntimeError(f"HTTP GET failed for {url}: {last_err}")


def fetch_ctgov_study(nct: str) -> dict[str, Any]:
    url = f"https://clinicaltrials.gov/api/v2/studies/{nct}"
    raw = http_get_text(url, accept="application/json")
    return json.loads(raw)


def fetch_pubmed_article(pmid: str) -> ET.Element:
    url = (
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?"
        + urllib.parse.urlencode({"db": "pubmed", "id": pmid, "retmode": "xml"})
    )
    raw = http_get_text(url, accept="application/xml")
    root = ET.fromstring(raw)
    art = root.find(".//PubmedArticle")
    if art is None:
        raise RuntimeError(f"PubMed efetch returned no PubmedArticle for PMID:{pmid}")
    return art


def extract_live_ctgov(
    data: dict[str, Any], field: str
) -> tuple[str, list[str], dict[str, Any]]:
    ps = data.get("protocolSection", {})
    status_mod = ps.get("statusModule", {})
    design_mod = ps.get("designModule", {})
    sponsor_mod = ps.get("sponsorCollaboratorsModule", {})

    enroll_info = design_mod.get("enrollmentInfo", {})
    pcomp_struct = status_mod.get("primaryCompletionDateStruct", {})
    meta = {
        "overallStatus": status_mod.get("overallStatus"),
        "statusVerifiedDate": status_mod.get("statusVerifiedDate"),
        "lastUpdatePostDate": (status_mod.get("lastUpdatePostDateStruct") or {}).get("date"),
        "primaryCompletionDate": pcomp_struct.get("date"),
        "primaryCompletionType": pcomp_struct.get("type"),
        "enrollmentCount": enroll_info.get("count"),
        "enrollmentType": enroll_info.get("type"),
        "leadSponsor": (sponsor_mod.get("leadSponsor") or {}).get("name"),
        "phases": design_mod.get("phases"),
    }

    if field == "enrollment_count":
        count = enroll_info.get("count")
        if count is None:
            raise ValueError("Missing designModule.enrollmentInfo.count")
        val = str(int(count))
        accepted = [val]
        if int(count) >= 1000:
            accepted.append(f"{int(count):,}")
        return val, accepted, meta

    if field == "primary_completion_ym":
        raw_date = str(pcomp_struct.get("date") or "").strip()
        if not re.match(r"^\d{4}-\d{2}", raw_date):
            raise ValueError(f"Unexpected primaryCompletionDateStruct.date: {raw_date!r}")
        ym = raw_date[:7]
        accepted = [ym] if raw_date == ym else [ym, raw_date]
        return ym, accepted, meta

    if field == "overall_status":
        st = str(status_mod.get("overallStatus") or "").strip()
        if not st:
            raise ValueError("Missing statusModule.overallStatus")
        accepted = [st]
        if st in STATUS_HUMAN_ALIAS:
            accepted.append(STATUS_HUMAN_ALIAS[st])
        return st, accepted, meta

    raise ValueError(f"Unsupported CT.gov extraction field: {field}")


def extract_live_pubmed(
    art: ET.Element, spec: dict[str, Any]
) -> tuple[str, list[str], dict[str, Any]]:
    pmid = (art.findtext(".//MedlineCitation/PMID") or "").strip()
    title_el = art.find(".//ArticleTitle")
    title = "".join(title_el.itertext()).strip() if title_el is not None else ""
    abs_parts = [
        "".join(ab.itertext()).strip()
        for ab in art.findall(".//Abstract/AbstractText")
    ]
    abstract = " ".join(abs_parts)
    # Normalize Lancet/Unicode middle-dot decimals (e.g. "1·28" -> "1.28") and thin spaces.
    norm_abstract = abstract.replace("\u00b7", ".").replace("\u2009", " ").replace("\u00a0", " ")
    norm_title = title.replace("\u00b7", ".").replace("\u2009", " ").replace("\u00a0", " ")

    first_ln = (art.findtext(".//AuthorList/Author[1]/LastName") or "").strip()
    first_ini = (art.findtext(".//AuthorList/Author[1]/Initials") or "").strip()
    first_fn = (art.findtext(".//AuthorList/Author[1]/ForeName") or "").strip()
    journal = (art.findtext(".//Journal/Title") or "").strip()
    pub_year = (art.findtext(".//Journal/JournalIssue/PubDate/Year") or "").strip()
    pub_month = (art.findtext(".//Journal/JournalIssue/PubDate/Month") or "").strip()

    meta = {
        "pmid": pmid,
        "journal": journal,
        "pubDate": f"{pub_year} {pub_month}".strip(),
        "firstAuthor": f"{first_ln} {first_ini}".strip(),
        "title": title,
    }

    mode = spec["mode"]
    if mode == "first_author_lastname":
        if not first_ln:
            raise ValueError(f"Missing first author LastName for PMID:{pmid}")
        accepted = [first_ln]
        if first_ini:
            accepted.append(f"{first_ln} {first_ini}")
        if first_fn:
            accepted.append(f"{first_fn} {first_ln}")
        return first_ln, accepted, meta

    if mode == "title_regex":
        m = re.search(spec["pattern"], norm_title)
        if not m:
            raise ValueError(f"Regex {spec['pattern']!r} not found in title for PMID:{pmid}")
        val = m.group(1)
        accepted = [val]
        if val == "TAFRO":
            accepted.append("TAFRO syndrome")
        return val, accepted, meta

    if mode == "abstract_regex":
        m = re.search(spec["pattern"], norm_abstract)
        if not m:
            raise ValueError(f"Regex {spec['pattern']!r} not found in abstract for PMID:{pmid}")
        val = m.group(1)
        accepted = [val]
        if spec.get("pmid") == "42849489":
            accepted.extend([f"{val} h", f"{val} hours"])
        return val, accepted, meta

    raise ValueError(f"Unsupported PubMed extraction mode: {mode}")


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, start=1):
            line = raw.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_no}: invalid JSON: {exc}") from exc
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    tmp.replace(path)


def validate_static_integrity(rows: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    seen_ids: set[str] = set()
    track_counts = {t: 0 for t in VALID_TRACKS}

    for row in rows:
        iid = str(row.get("id", "<missing>"))
        blob = json.dumps(row, ensure_ascii=False)
        if PII_RE.search(blob):
            errors.append(f"{iid}: PII pattern detected.")
        for field in REQUIRED_FIELDS:
            if field not in row:
                errors.append(f"{iid}: missing required field '{field}'.")
        if iid in seen_ids:
            errors.append(f"{iid}: duplicate id.")
        seen_ids.add(iid)

        track = row.get("track")
        if track not in VALID_TRACKS:
            errors.append(f"{iid}: invalid track {track!r}.")
        else:
            track_counts[track] += 1

        if row.get("category") not in VALID_CATEGORIES:
            errors.append(f"{iid}: invalid category {row.get('category')!r}.")
        if row.get("answer_type") not in VALID_ANSWER_TYPES:
            errors.append(f"{iid}: invalid answer_type {row.get('answer_type')!r}.")
        if row.get("expected_answer") not in (row.get("accepted_answers") or []):
            errors.append(f"{iid}: expected_answer not included in accepted_answers.")

        cits = row.get("citations") or []
        if not isinstance(cits, list) or not cits:
            errors.append(f"{iid}: citations must be a non-empty list.")
        for cit in cits:
            if not CITATION_RE.match(str(cit)):
                errors.append(f"{iid}: citation {cit!r} does not match CITATION_RE.")

    if len(rows) != 10:
        errors.append(f"Expected 10 items in Track C bio_delta_live, found {len(rows)}.")
    if track_counts["myelofibrosis"] != 5 or track_counts["cross_orphan"] != 5:
        errors.append(
            f"Expected 5 myelofibrosis + 5 cross_orphan items, found {track_counts}."
        )
    return errors


def main(argv: list[str] | None = None) -> int:
    default_input = Path(__file__).resolve().parent.parent / "data" / "bio_delta_live_test.jsonl"

    parser = argparse.ArgumentParser(
        description="Verify or refresh live ClinicalTrials.gov v2 + PubMed answers in RareTxBench Track C."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=default_input,
        help=f"Path to bio_delta_live JSONL (default: {default_input})",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional output path when refreshing (defaults to overwriting --input).",
    )
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--verify-only",
        action="store_true",
        help="Query live APIs and verify all items without modifying files.",
    )
    mode_group.add_argument(
        "--refresh",
        action="store_true",
        help="Re-query live APIs and update any drifted values + as_of_utc in-place.",
    )
    parser.add_argument(
        "--json-report",
        type=Path,
        default=None,
        help="Optional path to save a JSON verification/refresh report.",
    )
    args = parser.parse_args(argv)

    verify_only = args.verify_only or not args.refresh
    today_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    rows = load_jsonl(args.input)
    integrity_errors = validate_static_integrity(rows)
    if integrity_errors:
        print("STATIC INTEGRITY CHECK FAILED:", file=sys.stderr)
        for err in integrity_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    results: list[dict[str, Any]] = []
    matched = 0
    drifted = 0
    updated_rows: list[dict[str, Any]] = []
    pubmed_calls = 0

    print(f"RareTxBench-v2.0 Track C (`bio_delta_live`) Live Check — UTC {today_utc}")
    print(f"Dataset: {args.input} ({len(rows)} items) | Mode: {'VERIFY-ONLY' if verify_only else 'REFRESH'}")
    print("-" * 88)

    for row in rows:
        iid = row["id"]
        spec = EXTRACTION_SPECS.get(iid)
        if spec is None:
            raise KeyError(f"No live extraction spec configured for item {iid!r}")

        if spec["source"] == "ctgov":
            live_data = fetch_ctgov_study(spec["nct"])
            live_val, live_accepted, meta = extract_live_ctgov(live_data, spec["field"])
            source_ref = spec["nct"]
        elif spec["source"] == "pubmed":
            if pubmed_calls > 0:
                time.sleep(NCBI_DELAY_S)
            pubmed_calls += 1
            art = fetch_pubmed_article(spec["pmid"])
            live_val, live_accepted, meta = extract_live_pubmed(art, spec)
            source_ref = f"PMID:{spec['pmid']}"
        else:
            raise ValueError(f"Unknown source type: {spec['source']}")

        stored_val = str(row["expected_answer"])
        is_match = stored_val == live_val
        status_label = "LIVE MATCH" if is_match else "DRIFTED"
        if is_match:
            matched += 1
        else:
            drifted += 1

        print(
            f"[{status_label:10s}] {iid} | {row['track']:13s} | {source_ref:13s} | "
            f"stored={stored_val!r} | live={live_val!r}"
        )

        new_row = dict(row)
        if not verify_only:
            new_row["as_of_utc"] = today_utc
            if spec["source"] == "ctgov":
                new_row["question"] = re.sub(
                    r"As of \d{4}-\d{2}-\d{2} on ClinicalTrials\.gov",
                    f"As of {today_utc} on ClinicalTrials.gov",
                    new_row["question"],
                )
            if not is_match:
                new_row["expected_answer"] = live_val
                new_row["accepted_answers"] = live_accepted
                if spec["source"] == "ctgov":
                    new_row["explanation"] = (
                        f"Live snapshot refreshed {today_utc} UTC from ClinicalTrials.gov API v2 "
                        f"for {spec['nct']} (lastUpdatePostDate {meta.get('lastUpdatePostDate')}, "
                        f"statusVerifiedDate {meta.get('statusVerifiedDate')}): "
                        f"overallStatus={meta.get('overallStatus')}, "
                        f"primaryCompletionDate={meta.get('primaryCompletionDate')} "
                        f"({meta.get('primaryCompletionType')}), "
                        f"enrollmentInfo={{count: {meta.get('enrollmentCount')}, "
                        f"type: {meta.get('enrollmentType')}}}."
                    )
        updated_rows.append(new_row)

        results.append(
            {
                "id": iid,
                "track": row["track"],
                "category": row["category"],
                "source_ref": source_ref,
                "source_api": row["source_api"],
                "stored_answer": stored_val,
                "live_answer": live_val,
                "match": is_match,
                "live_meta": meta,
            }
        )

    print("-" * 88)
    print(f"Summary: {matched}/{len(rows)} LIVE MATCH, {drifted} DRIFTED | Static integrity: PASS (zero PII)")

    if not verify_only:
        out_path = args.output or args.input
        write_jsonl(out_path, updated_rows)
        print(f"Refreshed dataset written to: {out_path} (as_of_utc={today_utc})")

    if args.json_report is not None:
        report = {
            "checked_at_utc": datetime.now(timezone.utc).isoformat(),
            "dataset": str(args.input),
            "mode": "verify_only" if verify_only else "refresh",
            "total": len(rows),
            "matched": matched,
            "drifted": drifted,
            "all_match": drifted == 0,
            "items": results,
        }
        args.json_report.parent.mkdir(parents=True, exist_ok=True)
        args.json_report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"JSON report written to: {args.json_report}")

    if verify_only and drifted > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
