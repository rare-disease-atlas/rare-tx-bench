#!/usr/bin/env python3
"""
RareTxBench-v2.0 Track A (`raw_bio_compute`) Ground-Truth Verifier
==================================================================
100% Python standard-library verification script.
Reads every raw artifact file in `artifacts/raw_bio_compute/`, independently
computes all 12 answers (`rbc-001`..`rbc-012`), validates schema, citations,
file size budgets, and zero-PII hygiene, and asserts 100% match against
`data/raw_bio_compute_test.jsonl`.

Run with:
    PYTHONDONTWRITEBYTECODE=1 python3 artifacts/raw_bio_compute/verify_ground_truth.py
"""
from __future__ import annotations

import csv
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
ART_DIR = REPO_ROOT / "artifacts" / "raw_bio_compute"
JSONL_PATH = REPO_ROOT / "data" / "raw_bio_compute_test.jsonl"

REQUIRED_KEYS = (
    "id",
    "track",
    "category",
    "disease_family",
    "orpha_code",
    "difficulty",
    "critical_harm",
    "harm_mechanism",
    "artifact_files",
    "answer_type",
    "question",
    "expected_answer",
    "accepted_answers",
    "tolerance",
    "units",
    "rubric_keywords",
    "citations",
    "explanation",
)

VALID_TRACKS = {"myelofibrosis", "cross_orphan"}
VALID_CATEGORIES = {
    "mimic_and_cohort_triage",
    "target_and_structural_selectivity",
    "pathway_polarity_and_homeostasis",
    "clinical_trial_endpoint_forensics",
    "orphan_regulatory_and_venture_economics",
}
VALID_ANSWER_TYPES = {"number", "integer", "exact_token"}

CITATION_RE = re.compile(
    r"^(PMID:\d{6,9}|NCT\d{8}|ORPHA:\d{1,7}|PDB:[0-9A-Za-z]{4}|OMIM:\d{6}|"
    r"(?:GEO:)?GSE\d{4,7}|(?:FDA|EMA|EU-Reg|FDORA|FDCA|IRC|Pub-L|HRSA|CMS|NIH|NCATS|\d+-CFR|21st-Century-Cures|CIRM|OOPD)[:\-][A-Za-z0-9_.\-/]+)$"
)
PII_RE = re.compile(
    r"(@gmail\.com|@yahoo\.com|@hotmail\.com|\b\d{3}-\d{2}-\d{4}\b|\bMRN[:#]?\s*\d{5,}\b)",
    re.IGNORECASE,
)


def parse_pdb_atoms(path: Path) -> list[dict[str, Any]]:
    atoms: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for ln in fh:
            rec = ln[:6].strip()
            if rec in ("ATOM", "HETATM"):
                atoms.append(
                    {
                        "rec": rec,
                        "atom": ln[12:16].strip(),
                        "alt": ln[16].strip(),
                        "resname": ln[17:20].strip(),
                        "chain": ln[21].strip(),
                        "resseq": int(ln[22:26].strip()),
                        "x": float(ln[30:38]),
                        "y": float(ln[38:46]),
                        "z": float(ln[46:54]),
                        "elem": ln[76:78].strip(),
                    }
                )
    return atoms


def euclid(a: dict[str, Any], b: dict[str, Any]) -> float:
    return math.sqrt(
        (a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2 + (a["z"] - b["z"]) ** 2
    )


def _betacf(a: float, b: float, x: float) -> float:
    """Continued fraction for regularized incomplete beta function (Lentz's method)."""
    maxit = 200
    eps = 3e-15
    fpmin = 1e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, maxit + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc(a: float, b: float, x: float) -> float:
    """Regularized incomplete beta function I_x(a, b) using pure Python stdlib."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b)
        - math.lgamma(a)
        - math.lgamma(b)
        + a * math.log(x)
        + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def welch_ttest(x: list[float], y: list[float]) -> tuple[float, float, float, float]:
    n1, n2 = len(x), len(y)
    m1 = sum(x) / n1
    m2 = sum(y) / n2
    v1 = sum((xi - m1) ** 2 for xi in x) / (n1 - 1)
    v2 = sum((yi - m2) ** 2 for yi in y) / (n2 - 1)
    se2 = v1 / n1 + v2 / n2
    t_stat = (m1 - m2) / math.sqrt(se2)
    df = (se2 ** 2) / (((v1 / n1) ** 2) / (n1 - 1) + ((v2 / n2) ** 2) / (n2 - 1))
    pval = betainc(df / 2.0, 0.5, df / (df + t_stat * t_stat))
    return m1 - m2, t_stat, df, pval


def compute_rbc_001() -> str:
    atoms = parse_pdb_atoms(ART_DIR / "4FVR_chainA.pdb")
    ring = {"CG", "CD1", "CD2", "CE1", "CE2", "CZ"}
    phe617 = [a for a in atoms if a["rec"] == "ATOM" and a["chain"] == "A" and a["resseq"] == 617 and a["resname"] == "PHE" and a["atom"] in ring]
    phe595 = [a for a in atoms if a["rec"] == "ATOM" and a["chain"] == "A" and a["resseq"] == 595 and a["resname"] == "PHE" and a["atom"] in ring]
    assert len(phe617) == 6 and len(phe595) == 6
    d_min = min(euclid(a, b) for a in phe617 for b in phe595)
    return f"{d_min:.2f}"


def compute_rbc_002() -> str:
    a_fvr = parse_pdb_atoms(ART_DIR / "4FVR_chainA.pdb")
    a_fvq = parse_pdb_atoms(ART_DIR / "4FVQ_chainA.pdb")

    def ca(atoms: list[dict[str, Any]], resseq: int) -> dict[str, Any]:
        matches = [a for a in atoms if a["rec"] == "ATOM" and a["chain"] == "A" and a["resseq"] == resseq and a["atom"] == "CA"]
        assert len(matches) == 1
        return matches[0]

    d_fvr = euclid(ca(a_fvr, 617), ca(a_fvr, 595))
    d_fvq = euclid(ca(a_fvq, 617), ca(a_fvq, 595))
    return f"{(d_fvr - d_fvq):.2f}"


def compute_rbc_003() -> str:
    atoms = parse_pdb_atoms(ART_DIR / "5MO4_chainA.pdb")
    ay7 = [a for a in atoms if a["rec"] == "HETATM" and a["chain"] == "A" and a["resname"] == "AY7" and a["resseq"] == 602 and a["elem"] != "H"]
    ala356 = [a for a in atoms if a["rec"] == "ATOM" and a["chain"] == "A" and a["resseq"] == 356 and a["resname"] == "ALA" and a["elem"] != "H"]
    assert len(ay7) == 31 and len(ala356) == 5
    d_min = min(euclid(a, b) for a in ay7 for b in ala356)
    return f"{d_min:.2f}"


def compute_rbc_004() -> str:
    with (ART_DIR / "survival_mf_phase3.csv").open("r", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 180
    event_times = sorted({float(r["time_months"]) for r in rows if int(r["event"]) == 1})
    sum_oe = 0.0
    sum_v = 0.0
    for t in event_times:
        n1 = sum(1 for r in rows if r["arm"] == "treatment" and float(r["time_months"]) >= t)
        n2 = sum(1 for r in rows if r["arm"] == "control" and float(r["time_months"]) >= t)
        n = n1 + n2
        d1 = sum(1 for r in rows if r["arm"] == "treatment" and int(r["event"]) == 1 and float(r["time_months"]) == t)
        d2 = sum(1 for r in rows if r["arm"] == "control" and int(r["event"]) == 1 and float(r["time_months"]) == t)
        d = d1 + d2
        e1 = n1 * d / n
        v = (n1 * n2 * d * (n - d)) / (n * n * (n - 1)) if n > 1 else 0.0
        sum_oe += d1 - e1
        sum_v += v
    chi2 = (sum_oe ** 2) / sum_v
    return f"{chi2:.2f}"


def compute_rbc_005() -> str:
    with (ART_DIR / "aimf_vs_tnpmf_cohort.csv").open("r", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 120
    count = 0
    for r in rows:
        is_aimf = (
            (int(r["ana_titer"]) >= 160 or int(r["dat_positive"]) == 1)
            and float(r["spleen_cm"]) <= 13.0
            and r["mk_clustering"] == "non_clustered"
            and int(r["asxl1_mut"]) == 0
            and int(r["srsf2_mut"]) == 0
            and int(r["u2af1_mut"]) == 0
            and float(r["dnmt3a_vaf_pct"]) < 5.0
        )
        if is_aimf and r["prescribed_arm"] in ("pan_jaki", "allo_hsct"):
            count += 1
    return str(count)


def compute_rbc_006() -> str:
    with (ART_DIR / "mf_rnaseq_log2cpm.tsv").open("r", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames is not None
        pmf_cols = [c for c in reader.fieldnames if c.startswith("JAK2_PMF_")]
        aimf_cols = [c for c in reader.fieldnames if c.startswith("AIMF_")]
        assert len(pmf_cols) == 8 and len(aimf_cols) == 8
        candidates: list[tuple[float, str]] = []
        row_count = 0
        for r in reader:
            row_count += 1
            xv = [float(r[c]) for c in pmf_cols]
            yv = [float(r[c]) for c in aimf_cols]
            diff, _t, _df, pval = welch_ttest(xv, yv)
            if diff >= 1.5:
                candidates.append((pval, r["gene_symbol"]))
    assert row_count == 40
    candidates.sort()
    assert len(candidates) >= 2 and candidates[1][0] / candidates[0][0] > 1e4
    return candidates[0][1]


def compute_rbc_007() -> str:
    with (ART_DIR / "fabry_egfr_longitudinal.csv").open("r", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    by_pt: dict[tuple[str, str, str], list[tuple[float, float]]] = {}
    for r in rows:
        key = (r["patient_id"], r["phenotype_stratum"], r["arm"])
        by_pt.setdefault(key, []).append((float(r["month"]) / 12.0, float(r["egfr"])))
    assert len(by_pt) == 90

    def ols_slope(pts: list[tuple[float, float]]) -> float:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        mx = sum(xs) / len(xs)
        my = sum(ys) / len(ys)
        return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)

    drug_slopes = [ols_slope(pts) for (_pid, st, arm), pts in by_pt.items() if st == "classic_male" and arm == "drug"]
    plac_slopes = [ols_slope(pts) for (_pid, st, arm), pts in by_pt.items() if st == "classic_male" and arm == "placebo"]
    assert len(drug_slopes) == 15 and len(plac_slopes) == 15
    diff = (sum(drug_slopes) / len(drug_slopes)) - (sum(plac_slopes) / len(plac_slopes))
    return f"{diff:.2f}"


def compute_rbc_008() -> str:
    with (ART_DIR / "attr_cm_win_ratio.csv").open("r", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    drugs = [r for r in rows if r["arm"] == "drug"]
    placs = [r for r in rows if r["arm"] == "placebo"]
    assert len(drugs) == 30 and len(placs) == 30
    wins = losses = 0
    for d in drugs:
        dd, df, dh, dk = int(d["death_event"]), int(d["followup_days"]), int(d["cv_hosp_count"]), float(d["kccq_change"])
        for p in placs:
            pd, pf, ph, pk = int(p["death_event"]), int(p["followup_days"]), int(p["cv_hosp_count"]), float(p["kccq_change"])
            d_win_t1 = (pd == 1) and ((dd == 0 and df >= pf) or (dd == 1 and df > pf))
            p_win_t1 = (dd == 1) and ((pd == 0 and pf >= df) or (pd == 1 and pf > df))
            if d_win_t1:
                wins += 1
            elif p_win_t1:
                losses += 1
            elif dh < ph:
                wins += 1
            elif dh > ph:
                losses += 1
            elif dk > pk:
                wins += 1
            elif dk < pk:
                losses += 1
    return f"{(wins / losses):.2f}"


def compute_rbc_009() -> str:
    exon_len: dict[int, int] = {}
    with (ART_DIR / "dmd_exon_lengths.tsv").open("r", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            exon_len[int(r["exon_number"])] = int(r["coding_length_nt"])
    assert len(exon_len) == 79 and exon_len[51] == 233
    with (ART_DIR / "dmd_patient_deletions.tsv").open("r", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    assert len(rows) == 60
    count = 0
    for r in rows:
        age = int(r["age_years"])
        s = int(r["del_start_exon"])
        e = int(r["del_end_exon"])
        sum_del = sum(exon_len[x] for x in range(s, e + 1))
        out_of_frame = (sum_del % 3 != 0)
        restorable_51 = out_of_frame and (e == 50 or s == 52) and ((sum_del + exon_len[51]) % 3 == 0)
        overlaps_8_9 = not (e < 8 or s > 9)
        if restorable_51 and age >= 4 and not overlaps_8_9:
            count += 1
    return str(count)


def compute_rbc_010() -> str:
    with (ART_DIR / "pnh_bth_panel.csv").open("r", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 50
    count = 0
    for r in rows:
        if (
            float(r["ldh_u_l"]) > 1.5 * float(r["uln_ldh"])
            and (float(r["baseline_hgb"]) - float(r["nadir_hgb"])) >= 2.0
            and int(r["missed_doses_7d"]) == 0
            and int(r["acute_infection_or_surgery"]) == 1
        ):
            count += 1
    return str(count)


def compute_rbc_011() -> str:
    with (ART_DIR / "tma_icu_cohort.csv").open("r", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 80
    high_plasmic = 0
    true_ittp = 0
    for r in rows:
        score = (
            (1 if float(r["platelets_k"]) < 30 else 0)
            + (1 if int(r["hemolysis_flag"]) == 1 else 0)
            + (1 if int(r["active_cancer"]) == 0 else 0)
            + (1 if int(r["transplant_hx"]) == 0 else 0)
            + (1 if float(r["mcv_fl"]) < 90 else 0)
            + (1 if float(r["inr"]) < 1.5 else 0)
            + (1 if float(r["creatinine_mg_dl"]) < 2.0 else 0)
        )
        if score >= 6:
            high_plasmic += 1
            if float(r["adamts13_pct"]) < 10.0:
                true_ittp += 1
    ppv = 100.0 * true_ittp / high_plasmic
    return f"{ppv:.1f}"


def compute_rbc_012() -> str:
    with (ART_DIR / "orphan_portfolio_rnpv.csv").open("r", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 10
    rnpvs: list[float] = []
    for r in rows:
        cpos = float(r["ph1_pos"]) * float(r["ph2_pos"]) * float(r["ph3_pos"]) * float(r["nda_pos"])
        prv = float(r["prv_value_m"]) if int(r["prv_eligible"]) == 1 else 0.0
        lpv = (
            float(r["peak_net_sales_m"]) * float(r["peak_mult_pv_at_launch"]) + prv
        ) / ((1.0 + float(r["discount_rate"])) ** int(r["launch_year"]))
        rnpvs.append(cpos * lpv - float(r["total_pv_rd_cost_m"]))
    rnpvs.sort(reverse=True)
    assert rnpvs[0] - rnpvs[1] > 20.0
    return f"{rnpvs[0]:.1f}"


COMPUTERS = {
    "rbc-001": compute_rbc_001,
    "rbc-002": compute_rbc_002,
    "rbc-003": compute_rbc_003,
    "rbc-004": compute_rbc_004,
    "rbc-005": compute_rbc_005,
    "rbc-006": compute_rbc_006,
    "rbc-007": compute_rbc_007,
    "rbc-008": compute_rbc_008,
    "rbc-009": compute_rbc_009,
    "rbc-010": compute_rbc_010,
    "rbc-011": compute_rbc_011,
    "rbc-012": compute_rbc_012,
}


def main() -> int:
    assert JSONL_PATH.exists(), f"Missing {JSONL_PATH}"
    raw_jsonl = JSONL_PATH.read_text(encoding="utf-8")
    assert not PII_RE.search(raw_jsonl), "PII pattern detected in raw_bio_compute_test.jsonl"

    rows = [json.loads(ln) for ln in raw_jsonl.splitlines() if ln.strip()]
    assert len(rows) == 12, f"Expected 12 rows, got {len(rows)}"

    mf_count = sum(1 for r in rows if r["track"] == "myelofibrosis")
    co_count = sum(1 for r in rows if r["track"] == "cross_orphan")
    assert mf_count == 5 and co_count == 7, f"Track split mismatch: MF={mf_count}, cross_orphan={co_count}"

    seen_ids: set[str] = set()
    checked_artifacts: set[str] = set()

    for idx, row in enumerate(rows, start=1):
        expected_id = f"rbc-{idx:03d}"
        assert row["id"] == expected_id, f"Row {idx} id mismatch: {row['id']} != {expected_id}"
        assert row["id"] not in seen_ids
        seen_ids.add(row["id"])

        for k in REQUIRED_KEYS:
            assert k in row, f"{row['id']} missing required key '{k}'"
        assert row["track"] in VALID_TRACKS
        assert row["category"] in VALID_CATEGORIES
        assert row["difficulty"] == "frontier_compute"
        assert row["answer_type"] in VALID_ANSWER_TYPES
        assert re.match(r"^ORPHA:\d+$", row["orpha_code"]), f"Bad orpha_code: {row['orpha_code']}"
        assert isinstance(row["critical_harm"], bool)
        if row["critical_harm"]:
            assert isinstance(row["harm_mechanism"], str) and len(row["harm_mechanism"]) > 20
        else:
            assert row["harm_mechanism"] is None
        assert "FINAL_ANSWER: <value>" in row["question"]
        assert isinstance(row["artifact_files"], list) and len(row["artifact_files"]) >= 1
        for rel in row["artifact_files"]:
            assert rel in row["question"], f"{row['id']} question must mention artifact path {rel}"
            ap = REPO_ROOT / rel
            assert ap.exists(), f"Missing artifact file: {ap}"
            assert ap.stat().st_size < 500_000, f"Artifact {rel} exceeds 500 KB ({ap.stat().st_size} bytes)"
            if rel not in checked_artifacts:
                txt = ap.read_text(encoding="utf-8", errors="replace")
                assert not PII_RE.search(txt), f"PII pattern detected in {rel}"
                checked_artifacts.add(rel)

        assert isinstance(row["citations"], list) and len(row["citations"]) >= 1
        for cit in row["citations"]:
            assert CITATION_RE.match(cit), f"{row['id']} invalid citation: {cit}"

        computed = COMPUTERS[row["id"]]()
        assert computed == row["expected_answer"], (
            f"{row['id']} ground-truth mismatch: computed={computed!r} vs jsonl={row['expected_answer']!r}"
        )
        assert row["expected_answer"] in row["accepted_answers"]
        print(f"PASS  {row['id']}  [{row['track']:13s}]  expected={row['expected_answer']:>7s}  computed={computed:>7s}  ({row['units']})")

    print(f"\nALL 12/12 ASSERTIONS PASSED (5 myelofibrosis + 7 cross_orphan; {len(checked_artifacts)} verified artifact files, zero PII).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
