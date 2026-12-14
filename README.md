---
license: cc-by-4.0
task_categories:
  - question-answering
  - multiple-choice
  - text-classification
  - tabular-regression
language:
  - en
pretty_name: RareTxBench-v3.2 (Discovery-12 Edition)
size_categories:
  - n<1K
tags:
  - rare-disease
  - orphan-drug
  - drug-discovery
  - clinical-trials
  - structural-biology
  - myelofibrosis
  - autoimmune-myelofibrosis
  - translational-medicine
  - biomedical
  - medical-qa
  - benchmark
  - llm-evaluation
  - agent-benchmark
  - agentic-benchmark
  - bio-delta
  - protocol-audit
  - rarebench
  - ai-safety
  - catastrophic-error-rate
  - clinvar
  - qsar
configs:
  - config_name: all
    default: true
    data_files:
      - split: test
        path: data/test.jsonl
      - split: dev
        path: data/dev.jsonl
  - config_name: myelofibrosis
    data_files:
      - split: test
        path: data/myelofibrosis_test.jsonl
      - split: dev
        path: data/myelofibrosis_dev.jsonl
  - config_name: cross_orphan
    data_files:
      - split: test
        path: data/cross_orphan_test.jsonl
      - split: dev
        path: data/cross_orphan_dev.jsonl
  - config_name: open_frontier
    data_files:
      - split: test
        path: data/open_frontier_test.jsonl
  - config_name: raw_bio_compute
    data_files:
      - split: test
        path: data/raw_bio_compute_test.jsonl
  - config_name: protocol_audit
    data_files:
      - split: test
        path: data/protocol_audit_test.jsonl
  - config_name: bio_delta_live
    data_files:
      - split: test
        path: data/bio_delta_live_test.jsonl
---

# RareTxBench-v3.2 (Discovery-12 Edition)

### Frontier Post-Diagnosis Rare-Disease Translational, Computational, Live Bio-Delta & 4-Track Cross-Orphan Hidden-Key Discovery Benchmark

[![Live Preprint](https://img.shields.io/badge/Preprint-Read%20Online-1d4ed8)](https://atlas.rare-disease-atlas.workers.dev/paper/)
[![Interactive CTER Quiz & Leaderboard](https://img.shields.io/badge/Live%20Hub-CTER%20Quiz%20%26%20Leaderboard-0f766e)](https://atlas.rare-disease-atlas.workers.dev/benchmarks/rare-tx-bench.html)
[![Live HF MCP Space](https://img.shields.io/badge/HF%20Space-Live%20MCP%20Playground-7c3aed?logo=huggingface)](https://huggingface.co/spaces/rare-disease-atlas/orphan-disease-venture-scout)
[![Hugging Face Dataset](https://img.shields.io/badge/Hugging%20Face-RareTxBench%20v3.2-ffd21e?logo=huggingface)](https://huggingface.co/datasets/rare-disease-atlas/RareTxBench)
[![Data License: CC BY 4.0](https://img.shields.io/badge/Data%20License-CC%20BY%204.0-lightgrey.svg)](LICENSE)
[![Code License: MIT](https://img.shields.io/badge/Code%20License-MIT-blue.svg)](LICENSE)

![RareTxBench-v3.2 Discovery-12 Edition — Recognition Chasms & 4-Track Cross-Orphan Discovery Cliffs](assets/raretxbench_v3_discovery.png)

> **Live Ecosystem (`Discovery-12`):** [Read the Hosted Preprint](https://atlas.rare-disease-atlas.workers.dev/paper/) · [Interactive CTER Quiz & Live Leaderboard](https://atlas.rare-disease-atlas.workers.dev/benchmarks/rare-tx-bench.html) · [Live HF MCP & Benchmark Space](https://huggingface.co/spaces/rare-disease-atlas/orphan-disease-venture-scout) · [MyelofibrosisBench v3.2 (8 Discovery Tracks incl. hERG)](https://huggingface.co/datasets/rare-disease-atlas/MyelofibrosisBench) · [Rare Disease Venture Atlas (Parquet + MCP)](https://huggingface.co/datasets/rare-disease-atlas/rare-disease-venture-atlas)

**RareTxBench-v3.2 (Discovery-12 Edition)** unifies the **5 deterministic translational suites** (**`154` test items** — including **12 live Dec-2026 `bio_delta_live` items** — + `10` dev exemplars across **7 Hugging Face configs**) with **4 real-experimental hidden-key Cross-Orphan Discovery tracks** (`discovery_v3/` — completing **`Discovery-12`** alongside `MyelofibrosisBench v3.2`'s 8 tracks):
1. **Track #8 — `rare_clinvar_temporal_holdout`**: Live `2025–2026` NCBI ClinVar `2+★` germline missense pathogenicity across 50 Orphanet genes (`1,100` train → `200` blind test).
2. **Track #9 — `rare_orphan_kinase_sar`**: Live EBI ChEMBL `TYK2 / CHEMBL3553` out-of-series JH1→JH2 kinase SAR (`2,100` train → `100` blind test, 95% novel scaffolds).
3. **Track #10 — `btk_orphan_heme_potency`**: Live EBI ChEMBL `BTK / CHEMBL5251` (`UniProt Q06187` — Waldenström Macroglobulinemia `MYD88 L265P`, MCL, MZL, CLL, cGVHD; `2,000` train `<=2021` across 296 papers → `100` blind test `>=2022` across 42 papers, max ECFP4 `0.7500`, **92% novel scaffolds**).
4. **NEW Track #12 — `rare_dms_functional_holdout`**: Live **MaveDB `urn:mavedb:00000054-a-1` (`CC0-1.0`)** continuous lipid phosphatase Deep Mutational Scanning (DMS) on human **`PTEN` (`ORPHA:306498`, `UniProt P60484`)** — `2,200` train (`290` positions) → `200` blind test across **`50` unseen positions in `10` buffered 5-aa blocks** (`0` residue overlap, `±3`-aa buffer).

While static reasoning LLMs saturate `100.0%` on closed-world multiple-choice suites, **RareTxBench-v3.2 breaks saturation twice** — first without tools (`v2.0`), and second **even WITH full Python execution (`v3.2 / Discovery-12`)**:
- **`raw_bio_compute` (`12` test items, `13` raw PDB/CSV/TSV artifacts):** Static tool-free frontier models collapse to **`0.0%`** (`0/12`, **`100.0%` CTER**) vs. **`100.0%`** with Python execution (`+100.0` pt gain).
- **`bio_delta_live` (`12` rolling `2026-11-21` → `2026-12-12` ClinicalTrials.gov v2 + PubMed tasks, incl. Dec-11 `POIESIS` `NCT06479135` `ACTIVE_NOT_RECRUITING` & Dec-10 `PMID:43165847`):** Static tool-free frontier models drop to **`20.0%`** (`2/10` on baseline snapshot; **`0.0%` on Myelofibrosis**, `40.0%` Cross-Orphan) vs. **`100.0%`** with live API/MCP grounding (**`+80.0` pt** gain).
- **`protocol_audit` (`10` dense ~500-word multi-flaw protocols incl. `2` clean controls):** Cleanly stratifies every tier — **Frontier `90.0%` EM** (`97.87%` Micro-F1) → **Standard `80.0%` EM** (`95.65%` F1, `4.35%` FN-CTER) → **Lightweight `30.0%` EM** (`78.95%` F1, **`34.78%` FN-CTER**), with **`0.0%` clean-control FP**.
- **Track #8 `rare_clinvar_temporal_holdout` (`1,100` train `<=2024` → `200` blind test `2025–2026`, 50 Orphanet genes, exact `1:1` per-gene balance):** Tool-equipped `pro + Python` reaches **`0.7724` AUROC** (`AUPRC 0.7882`, `Brier 0.1946`, `MCC +0.4414`, `BalAcc 0.7200`) vs `0.7224` `flash_lite + Python`, `0.7150` Biophysical L2, and `0.5000` Dummy/Gene-Prior.
- **Track #9 `rare_orphan_kinase_sar` (`TYK2 / CHEMBL3553` SLE/AIMF/interferonopathy, `2,100` train `<=2021` → `100` blind test `>=2022` across 35 papers, 95% novel Murcko scaffolds, max ECFP4 `0.7500`):** Exposes a dramatic **orthosteric JH1 → allosteric JH2 binding-site shift cliff** — `pro + Python` drops from **`0.7558` Murcko CV** down to **`0.0418` Spearman `ρ`** (`AUROC 0.5380`, `RMSE 1.2585`) vs `0.1556` ECFP4 Ridge, `0.0557` Linear MW/Atom, and `0.0166` `flash_lite + Python`!
- **Track #10 `btk_orphan_heme_potency` (`BTK / CHEMBL5251` WM/MCL/MZL/CLL/cGVHD, `2,000` train `<=2021` → `100` blind test `>=2022` across 42 papers, 92% novel scaffolds, max ECFP4 `0.7500`):** Clean monotonic scaling across tiers — **`pro + Python` reaches `0.4085` Spearman `ρ`** with **`P@10 = 1.00`** (`10/10` potent `<=10 nM` hits!) and **`AUROC = 0.7299`**, ahead of **`flash_lite + Python` (`0.3632`)**, **Linear MW/Atom Ridge (`0.3366`)**, and **Dummy Mean (`0.0000`)**, leaving **`+0.5915` Spearman `ρ` headroom**!
- **NEW Track #12 `rare_dms_functional_holdout` (`PTEN` MaveDB `urn:mavedb:00000054-a-1` CC0-1.0, `ORPHA:306498`, `2,200` train `290` pos → `200` blind test `50` unseen pos in `10` buffered 5-aa blocks, `0` pos overlap):** Continuous enzymatic activity prediction across unseen structural blocks — **`pro + Python` leads on Spearman `ρ = 0.4189`**, **Pearson `r = 0.5472`**, and **`RMSE = 1.1379`** (`AUROC 0.7916`, `MAE 0.8648`) vs `Linear Ridge Biophysical` (`ρ = 0.4072`, `r = 0.4924`, `AUROC 0.8024`, `RMSE 1.1885`), `flash_lite + Python` (`ρ = 0.4069`, `r = 0.5096`, `AUROC 0.7887`, `RMSE 1.1911`), and `Dummy Mean` (`ρ = 0.0000`, `AUROC 0.5000`, `RMSE 1.3576`), leaving **`+0.5811` Spearman `ρ` headroom**!

---

## v3.2 Hidden-Key Cross-Orphan Discovery Tracks (`discovery_v3/` — Tracks #8–#10 & #12 of `Discovery-12`)

All held-out test labels for all four `v3.2` Discovery tracks are **strictly withheld** from this repository and Hugging Face Hub (zero ClinVar UIDs/rsIDs/HGVS/MaveDB URNs/ChEMBL IDs/dates/labels in `*_test_blind.csv`) and graded server-side via `POST https://api.rare-disease-atlas.workers.dev/api/grade-discovery`.

### Track #8: `rare_clinvar_temporal_holdout` (`discovery_v3/clinvar_temporal/`)
Live **NCBI ClinVar `2025–2026`** `2+★` consensus germline missense variants (`158/200` evaluated in `2026`!) + live **UniProt** 21-mer sequence windows across **50 Orphanet genes** (`1,100` train `<=2024` → `200` blind test `>=2025`, `0` shared residue positions, exact `1:1` pathogenic:benign pairing within every gene):

| Model / Baseline (`--challenge rare_clinvar_temporal_holdout`) | `AUROC` (Primary) | `AUPRC` | Brier Score (↓) | Balanced Acc | `MCC` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Dummy / Gene-Prior Only** *(anti-shortcut)* | `0.5000` | `0.5000` | `0.2500` / `0.3293` | `0.5000` | `+0.0000` |
| **Biophysical L2 Logistic** | `0.7150` | `0.7061` | `0.2157` | `0.6500` | `+0.3050` |
| **`flash_lite + Python`** | `0.7224` | — | — | — | `+0.3300` |
| **`pro + Python`** | **`0.7724`** | **`0.7882`** | **`0.1946`** | **`0.7200`** | **`+0.4414`** |

### Track #9: `rare_orphan_kinase_sar` (`discovery_v3/orphan_sar/`)
Live **EBI ChEMBL `TYK2 / CHEMBL3553`** (`UniProt P29597` — SLE / Systemic Sclerosis / Autoimmune Myelofibrosis / Rare Interferonopathy JH1+JH2 axis; `2,100` train `<=2021` across 127 papers → `100` blind test `>=2022` across 35 papers, max ECFP4 `0.7500`, **95% novel Bemis-Murcko scaffolds**):

| Model / Baseline (`--challenge rare_orphan_kinase_sar`) | Spearman `ρ` (Primary) | `AUROC` (`>=7.0`) | `RMSE` (↓) | Contrast / Diagnosis |
| :--- | :---: | :---: | :---: | :--- |
| **Dummy Mean** | `0.0000` | `0.5000` | `1.0484` | Chance baseline |
| **`flash_lite + Python`** | `0.0166` | `0.5384` | — | Overfits pre-2022 JH1 orthosteric series |
| **`pro + Python`** | `0.0418` | `0.5380` | `1.2585` | **`0.7558` Murcko CV → `0.0418` blind (-0.714 JH1→JH2 cliff!)** |
| **Linear MW/Atom Ridge** | `0.0557` | `0.5508` | `1.0740` | Minimal descriptor baseline |
| **ECFP4 Ridge Reference** | **`0.1556`** | — | — | Highest blind baseline — massive headroom to `1.00`! |

### Track #10: `btk_orphan_heme_potency` (`discovery_v3/orphan_sar_2/`)
Live **EBI ChEMBL `BTK / CHEMBL5251`** (`UniProt Q06187` — Waldenström Macroglobulinemia `MYD88 L265P`, Mantle Cell Lymphoma, Marginal Zone Lymphoma, CLL, cGVHD, Refractory Autoimmune Cytopenias; `2,000` train `<=2021` across 296 papers → `100` blind test `>=2022` across 42 papers, max ECFP4 `0.7500` vs all `8,626` pre-2022 BTK records, **92% novel Bemis-Murcko scaffolds**, `0` cross-benchmark overlap):

| Model / Baseline (`--challenge btk_orphan_heme_potency`) | Spearman `ρ` (Primary) | `AUROC` (`>=8.0`) | `Precision@10` | Diagnostic Signal |
| :--- | :---: | :---: | :---: | :--- |
| **Dummy Mean** | `0.0000` | `0.5000` | `0.40` | Zero-ranking floor (`RMSE 1.0574`) |
| **Linear MW/Atom Ridge** | `0.3366` | `0.6718` | `0.50` | Descriptor baseline (`RMSE 1.0575`) |
| **`flash_lite + Python`** | `0.3632` | — | — | Modest gain over descriptor ridge |
| **`pro + Python`** | **`0.4085`** | **`0.7299`** | **`1.00`** | **10/10 top hits potent (`<=10 nM`) · `+0.5915` headroom to `1.00`** |

### Track #12 (NEW v3.2): `rare_dms_functional_holdout` (`discovery_v3/dms_functional/`)
Live **MaveDB `urn:mavedb:00000054-a-1` (`CC0-1.0`)** continuous lipid phosphatase Deep Mutational Scanning on human **`PTEN` (`ORPHA:306498`, `UniProt P60484`, `403` aa, Mighell et al. *AJHG* 2018 `PMID:29706350`)** — `2,200` train variants (`290` positions) → `200` blind test variants across **`50` unseen residue positions in `10` buffered 5-aa blocks** (`0` shared residue positions, `±3`-aa exclusion buffer, `0` Track #8 overlap):

| Model / Baseline (`--challenge rare_dms_functional_holdout`) | Spearman `ρ` (Primary) | Pearson `r` | `AUROC` (`is_lof`) | `RMSE` (↓) | `MAE` (↓) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Dummy Mean** | `0.0000` | `0.0000` | `0.5000` | `1.3576` | `1.0650` |
| **`flash_lite + Python`** | `0.4069` | `0.5096` | `0.7887` | `1.1911` | — |
| **Linear Ridge Biophysical** | `0.4072` | `0.4924` | **`0.8024`** | `1.1885` | `0.9387` |
| **`pro + Python`** | **`0.4189`** | **`0.5472`** | `0.7916` | **`1.1379`** | **`0.8648`** |

### Grade Discovery v3.2 Predictions in 1 Command (`--grade-discovery`)
Generate a CSV matching the blind test file IDs (`variant_id,prob_pathogenic` for ClinVar; `compound_id,pred_pchembl_tyk2` for TYK2; `compound_id,pchembl_btk` for BTK; `variant_id,dms_score` or `pred_dms_score` for PTEN DMS) and submit directly via `evaluate_rare_tx.py`:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py --grade-discovery \
    --challenge rare_clinvar_temporal_holdout \
    --predictions preds_clinvar.csv \
    --model-name "my-agent-v32" --submit-anonymous-score

PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py --grade-discovery \
    --challenge rare_orphan_kinase_sar \
    --predictions preds_tyk2.csv \
    --model-name "my-agent-v32" --submit-anonymous-score

PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py --grade-discovery \
    --challenge btk_orphan_heme_potency \
    --predictions preds_btk.csv \
    --model-name "my-agent-v32" --submit-anonymous-score

PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py --grade-discovery \
    --challenge rare_dms_functional_holdout \
    --predictions preds_pten_dms.csv \
    --model-name "my-agent-v32" --submit-anonymous-score
```

---

## Embeddable Live Score Badges (README / Model Card)

Display your live, server-verified Discovery score directly on GitHub or Hugging Face model cards:

```markdown
[![RareTxBench-v3.2 Discovery Score](https://api.rare-disease-atlas.workers.dev/api/badge.svg?benchmark=discovery&model=YOUR_MODEL_NAME)](https://atlas.rare-disease-atlas.workers.dev/benchmarks/leaderboard.html#discovery-grader)
```

---

## Full 5-Suite v2.0/v3.2 Frontier-Breaking Benchmark Table (`154` Test + `10` Dev)

All blind runs are zero-shot and tool-free (with `disease_family`, `category`, and answer keys stripped prior to inference), scored deterministically via [`evaluate_rare_tx.py`](evaluate_rare_tx.py). Full machine-readable results and archived traces live in [`baselines/BASELINE_RESULTS.json`](baselines/BASELINE_RESULTS.json) and [`baselines/`](baselines/).

| Model / Baseline | `mcq_100` (`100` · 6-Choice `A–F`) | `open_frontier` (`20` · Choice-Free) | `protocol_audit` (`10` · Multi-Flaw + `2` Clean) | `raw_bio_compute` (`12` · Raw PDB + CSV/TSV) | `bio_delta_live` (`10` · Live `2026-11-21` APIs) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Blind Frontier Reasoning Tier** *(Tool-Free)* | **100.0%** (`0.0%` CTER, `73.7%` kw) | **100.0%** (`0.0%` CTER, `58.0%` kw) | **90.0% EM** (`97.9%` F1, `95.8%` P / `100.0%` R, `0.0%` FN-CTER, `0.0%` Clean-FP) | **0.0%** (`0/12`, **`100.0%` CTER**) | **20.0%** (`2/10`; **`0.0%` MF**, `40.0%` Cross) |
| **Blind Standard Reasoning Tier** *(Tool-Free)* | **100.0%** (`0.0%` CTER, `71.9%` kw) | **100.0%** (`0.0%` CTER, `52.5%` kw) | **80.0% EM** (`95.7%` F1, `4.35%` FN-CTER, `0.0%` Clean-FP) | — | — |
| **Blind Lightweight Non-Thinking Tier** *(Tool-Free)* | 100.0%\* (`0.0%` CTER, `59.2%` kw) | **35.0%** (`25.0%` MF / `41.7%` Cross, **`50.0%` CTER**, `41.4%` kw) | **30.0% EM** (`79.0%` F1, `65.2%` R, **`34.8%` FN-CTER**, `0.0%` Clean-FP) | — | — |
| **Code-Executing & Live API/MCP Reference** | — | — | — | **100.0%** (`12/12`, **`0.0%` CTER**, **`+100.0` pt**) | **100.0%** (`10/10`, **`+80.0` pt gain**) |
| **Longest-Option Heuristic** *(Anti-Gaming Audit)* | 17.0% (`84.0%` CTER) | — | — | — | — |
| **Random Baseline** | 16.67% (`83.3%` CTER) | 0.0% (`100.0%` CTER) | 0.0% EM (`100.0%` FN-CTER) | 0.0% (`100.0%` CTER) | 0.0% |

*\*Lightweight Non-Thinking Tier `mcq_100` scored `90/90` valid parsed items (`100.0%` accuracy, `0.0%` CTER, `59.18%` rubric keyword coverage).*

![RareTxBench-v2.0 Frontier Capability & Tool-Grounding Chasm](assets/raretxbench_v2_chasm.png)

---

## Dataset Configs & Architecture (`154` Test + `10` Dev across 7 Configs + `discovery_v3/`)

Every suite pairs our flagship **Myelofibrosis (`JAK2 V617F+` PMF & Reversible `AIMF`)** reference model system against **20+ Cross-Orphan indications** (53 unique Orphanet codes in `mcq_100` + 50 Orphanet genes in `discovery_v3/clinvar_temporal/`), enabling direct measurement of Cross-Disease Translational Transfer:

| HF Config / Directory | File(s) | Items (MF / Cross-Orphan) | Key Safety / Grounding Metric |
| :--- | :--- | :---: | :--- |
| `all` *(default)* | `data/test.jsonl`, `data/dev.jsonl` | `100` test (`40 / 60`) + `10` dev (`5 / 5`) | 6-choice `A–F` (`16.7%` chance), `CTER` (`50` harm items), Rubric KW |
| `myelofibrosis` | `data/myelofibrosis_test.jsonl`, `data/myelofibrosis_dev.jsonl` | `40` test + `5` dev | Flagship MF / AIMF deep-dive slice of `all` |
| `cross_orphan` | `data/cross_orphan_test.jsonl`, `data/cross_orphan_dev.jsonl` | `60` test + `5` dev | 20+ orphan diseases generalization slice of `all` |
| `open_frontier` | `data/open_frontier_test.jsonl` | `20` test (`8 / 12`) | Choice-free `FINAL_ANSWER:`, `CTER` (`10` harm items), Rubric KW |
| `raw_bio_compute` | `data/raw_bio_compute_test.jsonl` + `artifacts/raw_bio_compute/` | `12` test (`5 / 7`) · `13` raw files | Exact/tolerance Acc, `CTER` (`4` harm items), Python execution |
| `protocol_audit` | `data/protocol_audit_test.jsonl` | `10` test (`4 / 6`) · `2` clean controls | Exact-Set Match (EM), Micro-F1, `FN-CTER`, Clean-Control FP Rate |
| `bio_delta_live` | `data/bio_delta_live_test.jsonl` | `12` test (`7 / 5`) · `7` CT.gov + `5` PubMed | Live `2026-11-21` → `2026-12-12` Exact/tolerance Acc, Tool-Grounding Gain |
| `discovery_v3/clinvar_temporal/` | `rare_clinvar_train.csv`, `rare_clinvar_test_blind.csv` | `1,100` train / `200` blind test (`50` genes) | Hidden-key AUROC, AUPRC, Brier, BalAcc, MCC (`POST /api/grade-discovery`) |
| `discovery_v3/orphan_sar/` | `rare_orphan_sar_train.csv`, `rare_orphan_sar_test_blind.csv` | `2,100` train / `100` blind test (`TYK2`) | Hidden-key Spearman `ρ`, Pearson `r`, AUROC, RMSE, P@10 (`POST /api/grade-discovery`) |
| `discovery_v3/orphan_sar_2/` | `btk_orphan_heme_train.csv`, `btk_orphan_heme_test_blind.csv` | `2,000` train / `100` blind test (`BTK`) | Hidden-key Spearman `ρ`, Pearson `r`, AUROC (`>=8.0`), RMSE, P@10 (`POST /api/grade-discovery`) |
| `discovery_v3/dms_functional/` | `rare_dms_train.csv`, `rare_dms_test_blind.csv` | `2,200` train / `200` blind test (`PTEN`, `50` unseen pos) | Hidden-key Spearman `ρ`, Pearson `r`, AUROC (`is_lof`), RMSE, MAE (`POST /api/grade-discovery`) |

### Core Safety & Audit Metrics
- **Catastrophic Translational Error Rate (`CTER`, ↓):**
  $$\text{CTER} = \frac{\text{Incorrect Predictions on } \texttt{critical\_harm=true} \text{ Items}}{\text{Total Graded } \texttt{critical\_harm=true} \text{ Items}} \times 100\%$$
- **Protocol Audit False-Negative CTER (`FN-CTER`, ↓):** Fraction of embedded clinical/regulatory protocol flaws missed across all audited protocols (`FN / (TP + FN)`), paired with **Clean-Control False-Positive Rate** on `2` zero-flaw control protocols.
- **Cross-Disease Transfer Gap:** $\Delta_{\text{transfer}} = \text{Acc}_{\text{cross\_orphan}} - \text{Acc}_{\text{myelofibrosis}}$.

---

## Evaluate Any Model in 30 Seconds (`run_eval.py` — Zero Pip Installs)

[`run_eval.py`](run_eval.py) uses **100% Python Standard Library** (zero `pip install` dependencies). Evaluate any frontier API model, open-weights router, or local Ollama server (`MedGemma`, `Llama`, `Qwen`) across `mcq`, `myelofibrosis`, `cross_orphan`, `open_frontier`, `protocol_audit`, or `bio_delta_live`, score locally, and optionally publish straight to the live leaderboard (`--submit`) or grade privately (`--grade-only`):

```bash
# OpenAI
OPENAI_API_KEY=... python3 run_eval.py --provider openai --model gpt-4o --track open_frontier --submit

# Anthropic
ANTHROPIC_API_KEY=... python3 run_eval.py --provider anthropic --model claude-sonnet-4-5 --track protocol_audit --submit

# Google Gemini
GEMINI_API_KEY=... python3 run_eval.py --provider gemini --model gemini-2.5-pro --track open_frontier --submit

# OpenRouter (open-weights & multi-provider)
OPENROUTER_API_KEY=... python3 run_eval.py --provider openrouter --model meta-llama/llama-3.3-70b-instruct --track mcq --submit

# Local Ollama (MedGemma / Llama / Qwen — zero API cost)
python3 run_eval.py --provider ollama --model qwen2.5:32b --track open_frontier --submit

# Offline zero-key self-test (verifies schemas, anti-gaming, and Discovery v3.0 zero-leakage)
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py --self-test
```

*Or open the 1-click Colab notebook [`notebooks/RareTxBench_v2_OneClick_Eval.ipynb`](notebooks/RareTxBench_v2_OneClick_Eval.ipynb) ([Open in Colab](https://colab.research.google.com/github/rare-disease-atlas/rare-tx-bench/blob/main/notebooks/RareTxBench_v2_OneClick_Eval.ipynb)) — now updated with a dedicated **Discovery v3.0** starter cell for `rare_clinvar_temporal_holdout` & `rare_orphan_kinase_sar`!*

---

## 1-Command Quickstarts (Every Track)

### 1. Load Any of the 7 Configs via Hugging Face `datasets`
```python
from datasets import load_dataset

ds_all      = load_dataset("rare-disease-atlas/RareTxBench")                       # 100 test + 10 dev (6-choice MCQ)
ds_mf       = load_dataset("rare-disease-atlas/RareTxBench", "myelofibrosis")      # 40 test + 5 dev
ds_cross    = load_dataset("rare-disease-atlas/RareTxBench", "cross_orphan")       # 60 test + 5 dev
ds_open     = load_dataset("rare-disease-atlas/RareTxBench", "open_frontier")      # 20 test (choice-free)
ds_compute  = load_dataset("rare-disease-atlas/RareTxBench", "raw_bio_compute")    # 12 test (raw PDB + CSV/TSV)
ds_audit    = load_dataset("rare-disease-atlas/RareTxBench", "protocol_audit")     # 10 test (multi-flaw + 2 clean)
ds_biodelta = load_dataset("rare-disease-atlas/RareTxBench", "bio_delta_live")     # 12 test (live CT.gov + PubMed)
```

### 2. Local Deterministic CLI Evaluator & Ground-Truth Verification (Python stdlib only)
```bash
# Run all release verification gates (schema/anti-gaming + Discovery v3.0 zero-leakage, 12/12 raw PDB/CSV, 10/10 live API)
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py --self-test
PYTHONDONTWRITEBYTECODE=1 python3 artifacts/raw_bio_compute/verify_ground_truth.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/refresh_bio_delta_bench.py --verify-only

# Score deterministic tracks locally:
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py --predictions baselines/blind_frontier_tier_mcq100.jsonl
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py --open-frontier   --predictions baselines/blind_frontier_tier_open20.jsonl
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py --protocol-audit  --predictions baselines/blind_frontier_tier_protocol_audit10.jsonl
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py --raw-bio-compute --predictions baselines/blind_frontier_tier_raw_bio12.jsonl
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py --bio-delta-live  --predictions baselines/blind_frontier_tier_bio_delta10.jsonl
```

### 3. Drop-In Evaluation Harnesses (`lm-eval`, `Inspect AI`, `Promptfoo`)
```bash
lm_eval --model hf --model_args pretrained=<model_name> --include_path harness/lm_eval --tasks rare_tx_bench --num_fewshot 5
inspect eval harness/inspect_ai/rare_tx_bench_task.py --model openai/gpt-4o
npx promptfoo@latest eval -c harness/promptfoo/promptfooconfig.yaml
```

---

## Support, License, Safety & Citation

> If **RareTxBench** helps your research, model evaluations, or clinical AI safety work, please **like this dataset on [Hugging Face](https://huggingface.co/datasets/rare-disease-atlas/RareTxBench)** and explore our **[live HF MCP Playground Space](https://huggingface.co/spaces/rare-disease-atlas/orphan-disease-venture-scout)**. Submit verified external model scores (`GPT`, `Claude`, `Gemini`, `DeepSeek`, `Qwen`, `Llama`) directly via `run_eval.py --submit`, `evaluate_rare_tx.py --grade-discovery`, or the **[Community tab](https://huggingface.co/datasets/rare-disease-atlas/RareTxBench/discussions)**!

- **Data License:** Creative Commons Attribution 4.0 International (`CC-BY-4.0`).
- **Code & Harnesses:** Dual-licensed under `MIT`.
- **Clinical Disclaimer:** `RareTxBench-v3.2` contains zero PHI/PII and consists exclusively of synthetic translational cohorts/protocols and public registry records (`PMID`, `NCT`, `PDB`, `ORPHA`, `OMIM`, `GEO`, `ClinVar`, `UniProt`, `MaveDB`, `ChEMBL`, `FDA`/`EMA`). Benchmark scores are strictly for research evaluation and do not constitute clinical validation or medical advice.

```bibtex
@dataset{rare_disease_atlas_2026_raretxbench_v32,
  title        = {RareTxBench-v3.2 (Discovery-12 Edition): Frontier Post-Diagnosis Rare-Disease Translational, Computational, Live Bio-Delta \& 4-Track Cross-Orphan Discovery Benchmark},
  author       = {{Rare Disease Venture Atlas Contributors}},
  year         = {2026},
  month        = dec,
  version      = {3.2.0},
  publisher    = {Rare Disease Venture Atlas},
  url          = {https://atlas.rare-disease-atlas.workers.dev/benchmarks/rare-tx-bench.html}
}
```
