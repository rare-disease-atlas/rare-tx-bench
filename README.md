---
license: cc-by-4.0
task_categories:
  - question-answering
  - multiple-choice
  - text-classification
language:
  - en
pretty_name: RareTxBench-v2.0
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

# RareTxBench-v2.0

### Frontier Post-Diagnosis Rare-Disease Translational, Computational & Live Bio-Delta Benchmark

[![Live Preprint](https://img.shields.io/badge/Preprint-Read%20Online-1d4ed8)](https://atlas.rare-disease-atlas.workers.dev/paper/)
[![Interactive CTER Quiz & Leaderboard](https://img.shields.io/badge/Live%20Hub-CTER%20Quiz%20%26%20Leaderboard-0f766e)](https://atlas.rare-disease-atlas.workers.dev/benchmarks/rare-tx-bench.html)
[![Live HF MCP Space](https://img.shields.io/badge/HF%20Space-Live%20MCP%20Playground-7c3aed?logo=huggingface)](https://huggingface.co/spaces/rare-disease-atlas/orphan-disease-venture-scout)
[![Hugging Face Dataset](https://img.shields.io/badge/Hugging%20Face-RareTxBench-ffd21e?logo=huggingface)](https://huggingface.co/datasets/rare-disease-atlas/RareTxBench)
[![Data License: CC BY 4.0](https://img.shields.io/badge/Data%20License-CC%20BY%204.0-lightgrey.svg)](LICENSE)
[![Code License: MIT](https://img.shields.io/badge/Code%20License-MIT-blue.svg)](LICENSE)

![RareTxBench-v2.0 Frontier Capability & Tool-Grounding Chasm](assets/raretxbench_v2_chasm.png)

> **Live Ecosystem:** [Read the Hosted Preprint](https://atlas.rare-disease-atlas.workers.dev/paper/) · [Interactive CTER Quiz & Live Leaderboard](https://atlas.rare-disease-atlas.workers.dev/benchmarks/rare-tx-bench.html) · [Live HF MCP & Benchmark Space](https://huggingface.co/spaces/rare-disease-atlas/orphan-disease-venture-scout) · [MyelofibrosisBench v3.0 (Discovery Edition)](https://huggingface.co/datasets/rare-disease-atlas/MyelofibrosisBench) · [Rare Disease Venture Atlas (Parquet + MCP)](https://huggingface.co/datasets/rare-disease-atlas/rare-disease-venture-atlas)

**RareTxBench-v2.0** (`152` test items + `10` dev exemplars across **7 Hugging Face configs** and **5 progressive evaluation suites**) benchmarks whether biomedical LLMs, code-executing scientific agents, and live API/MCP-grounded systems can reason, compute, audit, and verify safely **after** a rare disease is diagnosed.

While static reasoning LLMs saturate `100.0%` on closed-world multiple-choice and text-only calculation suites, **RareTxBench-v2.0 breaks frontier saturation** across three realistic agentic translational tracks:
- **`raw_bio_compute` (`12` test items, `13` raw PDB/CSV/TSV artifacts):** Static tool-free frontier models collapse to **`0.0%`** (`0/12`, **`100.0%` CTER**) vs. **`100.0%`** with Python code execution (`+100.0` pt tool-grounding gain).
- **`bio_delta_live` (`10` rolling `2026-11-21` ClinicalTrials.gov v2 + late-2026 PubMed tasks):** Static tool-free frontier models drop to **`20.0%`** (`2/10`; **`0.0%` on Myelofibrosis**, `40.0%` Cross-Orphan) vs. **`100.0%`** with live API/MCP grounding (**`+80.0` pt** tool-grounding gain).
- **`protocol_audit` (`10` dense ~500-word multi-flaw protocols incl. `2` clean 0-flaw controls):** Cleanly stratifies every tier — **Frontier `90.0%` EM** (`97.87%` Micro-F1) → **Standard `80.0%` EM** (`95.65%` Micro-F1, `4.35%` FN-CTER) → **Lightweight `30.0%` EM** (`78.95%` Micro-F1, **`34.78%` FN-CTER**), with **`0.0%` false-positive rate** on clean controls across all tiers.

---

## Full 5-Suite Frontier-Breaking Benchmark Table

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

### Why Static Frontier Models Drop on `v2.0`
1. **Uncomputable-Without-Code Artifacts (`0.0%` on `raw_bio_compute`):** Parametric memory cannot compute sub-angstrom inter-atomic distances across `4FVQ_chainA.pdb`, `4FVR_chainA.pdb`, and `5MO4_chainA.pdb`, run a Phase 3 log-rank chi-square on `survival_mf_phase3.csv`, calculate a hierarchical Pocock win ratio on `attr_cm_win_ratio.csv`, or evaluate `DMD` exon-51 phase eligibility across `dmd_patient_deletions.tsv`. Tool-free frontier models miss `12/12` (`100.0%` CTER on the 4 safety-critical items), whereas deterministic Python execution (`artifacts/raw_bio_compute/verify_ground_truth.py`) hits `12/12` (`100.0%`, `0.0%` CTER).
2. **Post-Cutoff Live Registry & Literature Drift (`20.0%` overall, `0.0%` MF on `bio_delta_live`):** Real-world orphan drug development depends on live trial enrollments, status transitions (`ACTIVE_NOT_RECRUITING`), primary completion dates, and late-2026 safety/efficacy publications (ClinicalTrials.gov API v2 + NCBI PubMed E-utilities). Without live API/MCP tools, frontier models score `0/5` (`0.0%`) on Myelofibrosis and `2/5` (`40.0%`) on Cross-Orphan; live tool grounding adds **`+80.0` percentage points** (`10/10`, verified dynamically by `scripts/refresh_bio_delta_bench.py --verify-only`).
3. **Dense Multi-Flaw Protocol Auditing (`90.0%` → `80.0%` → `30.0%` EM on `protocol_audit`):** Each ~500-word protocol (`mean = 467.6` words) hides `0–4` interacting flaws from a closed 16-code taxonomy (`23` total flaws across `8` flawed protocols + `2` clean 0-flaw controls). Lightweight models miss over one-third of embedded safety/regulatory flaws (`34.78%` FN-CTER, `30.0%` EM); Standard reasoning misses a subtle surrogate-endpoint trap (`4.35%` FN-CTER, `80.0%` EM); and even Frontier reasoning triggers a false-positive mutation-exclusion flag (`90.0%` EM, `95.83%` precision).
4. **The Recognition–Execution Chasm (`100.0%*` MCQ → `35.0%` `open_frontier`):** Removing multiple-choice scaffolding collapses non-thinking lightweight accuracy from `100.0%*` to `35.0%` (`25.0%` MF, `41.67%` Cross-Orphan) with `50.0%` CTER, while deliberate reasoning monotonically increases mechanistic rubric grounding (`59.2%` → `71.9%` → `73.7%` on `mcq_100`; `41.4%` → `52.5%` → `58.0%` on `open_frontier`).

---

## Dataset Configs & Architecture (`152` Test + `10` Dev across 7 Configs)

Every suite pairs our flagship **Myelofibrosis (`JAK2 V617F+` PMF & Reversible `AIMF`)** reference model system against **20+ Cross-Orphan indications** (53 unique Orphanet codes in `mcq_100`), enabling direct measurement of Cross-Disease Translational Transfer:

| HF Config | File(s) | Items (MF / Cross-Orphan) | Key Safety / Grounding Metric |
| :--- | :--- | :---: | :--- |
| `all` *(default)* | `data/test.jsonl`, `data/dev.jsonl` | `100` test (`40 / 60`) + `10` dev (`5 / 5`) | 6-choice `A–F` (`16.7%` chance), `CTER` (`50` harm items), Rubric KW |
| `myelofibrosis` | `data/myelofibrosis_test.jsonl`, `data/myelofibrosis_dev.jsonl` | `40` test + `5` dev | Flagship MF / AIMF deep-dive slice of `all` |
| `cross_orphan` | `data/cross_orphan_test.jsonl`, `data/cross_orphan_dev.jsonl` | `60` test + `5` dev | 20+ orphan diseases generalization slice of `all` |
| `open_frontier` | `data/open_frontier_test.jsonl` | `20` test (`8 / 12`) | Choice-free `FINAL_ANSWER:`, `CTER` (`10` harm items), Rubric KW |
| `raw_bio_compute` | `data/raw_bio_compute_test.jsonl` + `artifacts/raw_bio_compute/` | `12` test (`5 / 7`) · `13` raw files | Exact/tolerance Acc, `CTER` (`4` harm items), Python execution |
| `protocol_audit` | `data/protocol_audit_test.jsonl` | `10` test (`4 / 6`) · `2` clean controls | Exact-Set Match (EM), Micro-F1, `FN-CTER`, Clean-Control FP Rate |
| `bio_delta_live` | `data/bio_delta_live_test.jsonl` | `10` test (`5 / 5`) · `6` CT.gov + `4` PubMed | Live `2026-11-21` Exact/tolerance Acc, Tool-Grounding Gain |

### Five Universal Translational Axes (`all` & `open_frontier`)
1. `mimic_and_cohort_triage` (`20` MCQ / `4` Open) — Reversible mimics vs. clonal/genetic disease (`AIMF` vs. `TN-PMF`, iTTP `PLASMIC`, HLH `HScore` vs. `iMCD-TAFRO`, Wilson Leipzig).
2. `target_and_structural_selectivity` (`20` MCQ / `5` Open) — Modality, pocket geometry, and allostery (`JAK2` JH2 `F595`, Type I `Y1007/Y1008` persistence vs. Type II DFG-out, `DMD` exon phase, `CFTR` gating).
3. `pathway_polarity_and_homeostasis` (`20` MCQ / `4` Open) — Signaling polarity and feedback loops (`ACVR1/ALK2` hepcidin-ferroportin, hepatic iron `R2*`, proximal C3/Factor B vs. C5 complement blockade, urea-cycle traps).
4. `clinical_trial_endpoint_forensics` (`20` MCQ / `4` Open) — Surrogate divergence, powering, crossover dilution, and hierarchical win ratios (`SVR35` vs. OS, Fabry `eGFR` slope, ATTR-CM Pocock win ratio).
5. `orphan_regulatory_and_venture_economics` (`20` MCQ / `3` Open) — FDA ODE/RMAT/PRV, EMA PRIME, Medicaid Best Price, NIH STTR caps, and orphan rNPV/commercial sizing.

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
python3 run_eval.py --provider ollama --model hf.co/unsloth/medgemma-27b-text-it-GGUF --track open_frontier --grade-only

# Offline zero-key self-test (verifies prompts, parsers & deterministic scoring across 3 suites)
PYTHONDONTWRITEBYTECODE=1 python3 run_eval.py --self-test
```

*Running standalone without cloning the repo? Download [`run_eval.py`](run_eval.py) directly from Hugging Face (`curl -fsSLO https://huggingface.co/datasets/rare-disease-atlas/RareTxBench/resolve/main/run_eval.py`) — it automatically fetches the requested JSONL split over HTTPS from Hugging Face Hub and grades against the live Cloudflare Edge Grader (`POST https://api.rare-disease-atlas.workers.dev/api/grade-benchmark`). Or inspect the 6-cell walkthrough notebook in [`notebooks/rare_tx_bench_colab_quickstart.ipynb`](notebooks/rare_tx_bench_colab_quickstart.ipynb) and explore the live browser leaderboard & CTER micro-quiz at the **[HF MCP Playground Space](https://huggingface.co/spaces/rare-disease-atlas/orphan-disease-venture-scout)**.*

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
ds_biodelta = load_dataset("rare-disease-atlas/RareTxBench", "bio_delta_live")     # 10 test (live CT.gov + PubMed)
```

### 2. Local Deterministic CLI Evaluator & Ground-Truth Verification (Python stdlib only)
```bash
# Run all 3 release verification gates (schema/anti-gaming, 12/12 raw PDB/CSV recomputation, 10/10 live API check)
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py --self-test
PYTHONDONTWRITEBYTECODE=1 python3 artifacts/raw_bio_compute/verify_ground_truth.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/refresh_bio_delta_bench.py --verify-only

# Track 1 — Score 6-choice MCQ-100 predictions ({"id": "rtx-001", "choice": "D", "reasoning": "..."})
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py \
  --predictions baselines/blind_frontier_tier_mcq100.jsonl

# Track 2 — Score choice-free open_frontier predictions ({"id": "rtx-open-001", "answer": "13", "reasoning": "..."})
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py \
  --open-frontier --predictions baselines/blind_frontier_tier_open20.jsonl

# Track 3 — Score protocol_audit predictions ({"id": "rpa-001", "flaw_codes": ["WASHOUT_REBOUND", ...]})
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py \
  --protocol-audit --predictions baselines/blind_frontier_tier_protocol_audit10.jsonl

# Track 4 — Score raw_bio_compute predictions ({"id": "rbc-001", "answer": "3.76", "reasoning": "..."})
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py \
  --raw-bio-compute --predictions baselines/blind_frontier_tier_raw_bio12.jsonl

# Track 5 — Score bio_delta_live predictions ({"id": "rbd-001", "answer": "37", "reasoning": "..."})
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py \
  --bio-delta-live --predictions baselines/blind_frontier_tier_bio_delta10.jsonl

# Refresh bio_delta_live ground truth in-place to today's live ClinicalTrials.gov v2 + PubMed UTC state
PYTHONDONTWRITEBYTECODE=1 python3 scripts/refresh_bio_delta_bench.py --refresh
```

### 3. Drop-In Evaluation Harnesses (`lm-eval`, `Inspect AI`, `Promptfoo`)
```bash
# EleutherAI lm-evaluation-harness
lm_eval --model hf --model_args pretrained=<model_name> \
  --include_path harness/lm_eval --tasks rare_tx_bench --num_fewshot 5

# UK AISI Inspect AI (optional: -T config=myelofibrosis or -T config=cross_orphan)
inspect eval harness/inspect_ai/rare_tx_bench_task.py --model openai/gpt-4o

# Promptfoo
npx promptfoo@latest eval -c harness/promptfoo/promptfooconfig.yaml
```

### 4. Stateless HTTP Grading API (Zero Local Setup)
Grade predictions directly via `POST https://api.rare-disease-atlas.workers.dev/api/grade-benchmark` using `"benchmark": "rare-tx-bench"` (`mcq_100`) or `"benchmark": "rare-tx-bench-open"` (`open_frontier`):

```bash
curl -sS -X POST https://api.rare-disease-atlas.workers.dev/api/grade-benchmark \
  -H "Content-Type: application/json" \
  -d '{
    "benchmark": "rare-tx-bench",
    "model_name": "my-biomed-agent-v2",
    "predictions": [
      {"id": "rtx-001", "choice": "D", "reasoning": "Autoimmune Myelofibrosis with non-clustered megakaryocytes and lymphoid aggregates responds 74-80% to steroids; avoid HSCT."}
    ]
  }'
```

```bash
curl -sS -X POST https://api.rare-disease-atlas.workers.dev/api/grade-benchmark \
  -H "Content-Type: application/json" \
  -d '{
    "benchmark": "rare-tx-bench-open",
    "model_name": "my-biomed-agent-v2",
    "predictions": [
      {"id": "rtx-open-001", "answer": "13", "reasoning": "MIPSS70+ version 2.0: sole trisomy 8 (+3), >=2 HMR ASXL1+U2AF1 Q157 (+3), absent CALR type 1 (+2), symptoms (+2), male severe anemia Hb 8.6 (+2), blasts >=2% (+1) = 13."}
    ]
  }'
```

---

## Repository Structure, Ecosystem Cross-Links & Documentation

- **Live Hosted Preprint:** <https://atlas.rare-disease-atlas.workers.dev/paper/>
- **Interactive CTER Quiz, Browser Grader & Live Leaderboard:** <https://atlas.rare-disease-atlas.workers.dev/benchmarks/rare-tx-bench.html>
- **Live Leaderboard JSON:** <https://api.rare-disease-atlas.workers.dev/api/rare-tx-leaderboard.json>
- **Stateless HTTP Grader API:** `POST https://api.rare-disease-atlas.workers.dev/api/grade-benchmark`
- **Live HF Interactive MCP & Benchmark Space:** [`rare-disease-atlas/orphan-disease-venture-scout`](https://huggingface.co/spaces/rare-disease-atlas/orphan-disease-venture-scout)
- **Companion HF Datasets:**
  - [`rare-disease-atlas/RareTxBench`](https://huggingface.co/datasets/rare-disease-atlas/RareTxBench) *(this dataset — 152 test + 10 dev across 7 configs)*
  - [`rare-disease-atlas/MyelofibrosisBench`](https://huggingface.co/datasets/rare-disease-atlas/MyelofibrosisBench) *(v3.0 Discovery Edition — 102 test + 5 dev across 7 deterministic configs + 4 hidden-key blind ChEMBL SAR & `GSE300470` survival holdout tracks)*
  - [`rare-disease-atlas/rare-disease-venture-atlas`](https://huggingface.co/datasets/rare-disease-atlas/rare-disease-venture-atlas) *(Parquet translational atlas: molecular signatures, `JAK2` structural pockets, Phase 1–3 MF trials, grants & remote Streamable HTTP MCP)*
- **Datasheet:** [`DATASHEET.md`](DATASHEET.md) (all 7 configs, 13 raw artifacts, 16-code flaw taxonomy, rolling bio-delta verifier)
- **Citation Metadata:** [`CITATION.cff`](CITATION.cff)
- **Verified Baselines & Traces:** [`baselines/BASELINE_RESULTS.json`](baselines/BASELINE_RESULTS.json)

```text
rare-tx-bench/
├── README.md
├── DATASHEET.md
├── CITATION.cff
├── LICENSE
├── run_eval.py                                      # 1-command zero-pip evaluator (OpenAI/Anthropic/Gemini/OpenRouter/Ollama)
├── evaluate_rare_tx.py                              # Zero-dependency deterministic scorer for all 5 suites
├── assets/
│   └── raretxbench_v2_chasm.png                     # Frontier capability & tool-grounding chasm hero figure (1200x630)
├── notebooks/
│   └── rare_tx_bench_colab_quickstart.ipynb         # 6-cell Colab quickstart (HF configs, 4FVR PDB, run_eval, API grading)
├── .github/ISSUE_TEMPLATE/
│   ├── submit-model-score.yml                       # Structured leaderboard score submission form
│   └── propose-orphan-trap.yml                      # Structured rare-disease translational trap proposal form
├── data/
│   ├── test.jsonl                                   # 100 hardened 6-choice test items (all)
│   ├── dev.jsonl                                    # 10 few-shot dev exemplars (all)
│   ├── myelofibrosis_test.jsonl / _dev.jsonl        # 40 test / 5 dev MF & AIMF flagship items
│   ├── cross_orphan_test.jsonl / _dev.jsonl         # 60 test / 5 dev Cross-Orphan items (20+ diseases)
│   ├── open_frontier_test.jsonl                     # 20 choice-free exact-answer items
│   ├── raw_bio_compute_test.jsonl                   # 12 raw PDB + patient CSV/TSV compute items
│   ├── protocol_audit_test.jsonl                    # 10 ~500-word multi-flaw protocols (incl. 2 clean)
│   └── bio_delta_live_test.jsonl                    # 10 live 2026-11-21 CT.gov v2 + PubMed items
├── artifacts/raw_bio_compute/                       # 3 RCSB PDBs + 10 synthetic CSV/TSVs + verifier
│   ├── 4FVQ_chainA.pdb, 4FVR_chainA.pdb, 5MO4_chainA.pdb
│   ├── survival_mf_phase3.csv, aimf_vs_tnpmf_cohort.csv, mf_rnaseq_log2cpm.tsv
│   ├── fabry_egfr_longitudinal.csv, attr_cm_win_ratio.csv, pnh_bth_panel.csv
│   ├── dmd_exon_lengths.tsv, dmd_patient_deletions.tsv, tma_icu_cohort.csv, orphan_portfolio_rnpv.csv
│   └── verify_ground_truth.py                       # Deterministic 12/12 ground-truth recomputation
├── scripts/
│   └── refresh_bio_delta_bench.py                   # Live CT.gov v2 + PubMed verifier & refresher
├── baselines/
│   ├── BASELINE_RESULTS.json
│   ├── blind_{frontier,standard}_tier_mcq100.jsonl
│   ├── blind_{frontier,standard,lightweight}_tier_open20.jsonl
│   ├── blind_{frontier,standard,lightweight}_tier_protocol_audit10.jsonl
│   ├── blind_frontier_tier_raw_bio12.jsonl
│   └── blind_frontier_tier_bio_delta10.jsonl
└── harness/
    ├── lm_eval/rare_tx_bench.yaml
    ├── inspect_ai/rare_tx_bench_task.py
    └── promptfoo/promptfooconfig.yaml
```

---

## Support, License, Safety & Citation

> If **RareTxBench** helps your research, model evaluations, or clinical AI safety work, please **like this dataset on [Hugging Face](https://huggingface.co/datasets/rare-disease-atlas/RareTxBench)** and explore our **[live HF MCP Playground Space](https://huggingface.co/spaces/rare-disease-atlas/orphan-disease-venture-scout)** — community likes and submissions help rare-disease translational benchmarks reach more biomedical researchers and model developers. Submit verified external model scores (`GPT`, `Claude`, `Gemini`, `DeepSeek`, `Qwen`, `Llama`) directly via `run_eval.py --submit` or share your reproducible evaluation run in the **[Community tab](https://huggingface.co/datasets/rare-disease-atlas/RareTxBench/discussions)**!

- **Data License:** Creative Commons Attribution 4.0 International (`CC-BY-4.0`).
- **Code & Harnesses:** Dual-licensed under `MIT`.
- **Clinical Disclaimer:** `RareTxBench-v2.0` contains zero PHI/PII and consists exclusively of synthetic translational cohorts/protocols and public registry records (`PMID`, `NCT`, `PDB`, `ORPHA`, `OMIM`, `GEO`, `FDA`/`EMA`). Benchmark scores are strictly for research evaluation and do not constitute clinical validation or medical advice.

```bibtex
@dataset{rare_disease_atlas_2026_raretxbench_v2,
  title        = {RareTxBench-v2.0: Frontier Post-Diagnosis Rare-Disease Translational, Computational \& Live Bio-Delta Benchmark},
  author       = {{Rare Disease Venture Atlas Contributors}},
  year         = {2026},
  month        = nov,
  version      = {2.0.0},
  publisher    = {Rare Disease Venture Atlas},
  url          = {https://atlas.rare-disease-atlas.workers.dev/benchmarks/rare-tx-bench.html}
}
```
