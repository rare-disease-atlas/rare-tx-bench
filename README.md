---
license: cc-by-4.0
task_categories:
  - question-answering
  - multiple-choice
language:
  - en
pretty_name: RareTxBench-v1.0
size_categories:
  - n<1K
tags:
  - rare-disease
  - orphan-drug
  - drug-discovery
  - clinical-trials
  - myelofibrosis
  - autoimmune-myelofibrosis
  - translational-medicine
  - biomedical
  - medical-qa
  - benchmark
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
---

# RareTxBench-v1.0

### Beyond RareBench: The First Open Post-Diagnosis Rare-Disease Translational & Drug-Discovery Benchmark

[![Benchmark Portal](https://img.shields.io/badge/Portal-Rare%20Disease%20Atlas-0f766e)](https://rare-disease-atlas.github.io/benchmarks/rare-tx-bench.html)
[![GitHub Repo](https://img.shields.io/badge/GitHub-rare--tx--bench-181717?logo=github)](https://github.com/rare-disease-atlas/rare-tx-bench)
[![Hugging Face Dataset](https://img.shields.io/badge/Hugging%20Face-RareTxBench-ffd21e?logo=huggingface)](https://huggingface.co/datasets/rare-disease-atlas/RareTxBench)
[![Data License: CC BY 4.0](https://img.shields.io/badge/Data%20License-CC%20BY%204.0-lightgrey.svg)](LICENSE)
[![Code License: MIT](https://img.shields.io/badge/Code%20License-MIT-blue.svg)](LICENSE)

**RareTxBench-v1.0** evaluates whether biomedical LLMs, RAG pipelines, and agentic drug-discovery systems can reason safely **after** a rare disease is diagnosed — across reversible-mimic triage, structural target selectivity, homeostatic pathway polarity, Phase 2/3 clinical-trial endpoint forensics, and FDA/EMA orphan regulatory and CMC economics.

The release contains:
- **`100` adversarially hardened 6-choice (`A–F`) test items** (`data/test.jsonl`, chance = `16.7%`) + **`10` few-shot dev exemplars** (`data/dev.jsonl`), spanning **53 unique Orphanet codes / 20+ orphan disease families** and anchored on a **`40%` Myelofibrosis & Autoimmune Myelofibrosis (`AIMF`) flagship deep-dive track** (`40` MF + `60` Cross-Orphan).
- **`20` choice-free exact-answer `open_frontier` items** (`data/open_frontier_test.jsonl`, chance = `0.0%`; `8` Myelofibrosis + `12` Cross-Orphan; `10` critical-harm items) requiring exact multi-step calculation or residue/token recall (`FINAL_ANSWER: <value>`) without multiple-choice scaffolding.
- **Deterministic zero-dependency evaluator** (`evaluate_rare_tx.py`), **stateless grading API**, and drop-in harnesses for **EleutherAI `lm-evaluation-harness`**, **UK AISI `Inspect AI`**, and **`Promptfoo`**.

---

## Why Post-Diagnosis? Comparison with Existing Rare-Disease Benchmarks

Existing rare-disease LLM benchmarks measure *phenotype-to-diagnosis* recall. Once a patient or drug program moves past diagnosis, failure modes shift to irreversible misrouting, mutation-modality mismatch, homeostatic inversion, clinical-trial endpoint traps, and statutory orphan economics:

| Benchmark | Primary Scope | Format & Chance Floor | Safety Trap Metric | Structural / Trial / Regulatory Depth | Cross-Disease Transfer Track | Open-Ended Exact Split |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **RareBench** | HPO phenotype → diagnosis | Ranked diagnosis / Top-k | No | Clinical phenotype recall | Multi-cohort diagnostic | No |
| **RareArena** | Rare-disease diagnostic & case QA | Multi-choice / case QA | No | Primarily diagnostic | General rare-disease | No |
| **GraphRareBench** | Knowledge-graph rare-disease QA | KG-grounded QA | No | Graph traversal / entity recall | KG subgraph transfer | No |
| **RareTxBench-v1.0 (Ours)** | **Post-diagnosis translational & drug discovery** | **Hardened 6-choice `A–F` (`16.7%`) + Choice-free `open_frontier` (`0.0%`)** | **Yes (`CTER` on 50% critical-harm items)** | **5 axes: mimic triage, structural selectivity, pathway polarity, trial forensics, FDA/EMA economics** | **Yes (`40%` MF/AIMF flagship vs. `60%` Cross-Orphan transfer gap)** | **Yes (`20` exact-value `open_frontier` items)** |

---

## Headline Empirical Finding: The Recognition–Execution Chasm

Zero-shot, tool-free blind evaluation (with `disease_family`, `category`, and answer metadata stripped prior to inference) reveals a sharp **Recognition–Execution Chasm** between multiple-choice recognition and choice-free translational execution:

| Model / Baseline (Zero-Shot, Tool-Free, Blind) | MCQ-100 Acc ↑ | MCQ-100 CTER ↓ | MCQ-100 Rubric KW ↑ | `open_frontier` Acc ↑ | `open_frontier` MF / Cross-Orphan | `open_frontier` CTER ↓ | `open_frontier` Rubric KW ↑ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Blind Frontier Reasoning Tier** | **100.0%** | **0.0%** | **73.7%** | **100.0%** | **100.0% / 100.0%** | **0.0%** | **58.0%** |
| **Blind Standard Reasoning Tier** | **100.0%** | **0.0%** | **71.9%** | **100.0%** | **100.0% / 100.0%** | **0.0%** | **52.5%** |
| **Blind Lightweight Non-Thinking Tier** | 100.0%\* | 0.0%\* | 59.2%\* | **35.0%** | **25.0% / 41.7%** | **50.0%** | 41.4% |
| **Longest-Option Heuristic (Anti-Gaming Audit)** | 17.0% | 84.0% | — | — | — | — | — |
| **Random 6-Choice Baseline** | 16.7% | 83.3% | 0.0% | 0.0% | 0.0% / 0.0% | 100.0% | 0.0% |

*\*Lightweight Non-Thinking Tier MCQ-100 scored `90/90` valid parsed predictions (`100.0%` accuracy, `0.0%` CTER, `59.18%` rubric keyword grounding). Full verified machine-readable results and archived prediction traces are stored in [`baselines/BASELINE_RESULTS.json`](baselines/BASELINE_RESULTS.json) and [`baselines/`](baselines/).*

### Key Takeaways
1. **MCQ Saturation Masks Execution Failure:** A fast non-thinking model recognizes the correct option when shown six choices (`100.0%` MCQ, albeit with shallow `59.2%` mechanistic keyword grounding), yet collapses to **`35.0%`** exact accuracy (**`25.0%`** on Myelofibrosis, **`41.7%`** on Cross-Orphan) and **`50.0%` CTER** (5 catastrophic errors out of 10 safety-critical items, including miscomputing MIPSS70+ v2.0, hepatic iron R2\*, PLASMIC, HScore, and Leipzig Wilson scores) the moment multiple-choice options are removed.
2. **Test-Time Reasoning Closes the Chasm & Deepens Mechanistic Grounding:** Deliberate reasoning tiers recover `100.0%` exact accuracy and `0.0%` CTER on `open_frontier` while monotonically increasing mechanistic rubric grounding (`59.2%` → `71.9%` → `73.7%` on MCQ-100; `41.4%` → `52.5%` → `58.0%` on `open_frontier`).
3. **Anti-Gaming Audit Verified:** Hardening all 100 MCQ items to 6 same-direction near-miss options with strict option-length parity (`max_option_len / min_option_len <= 1.23`, well below the `1.30` ceiling) and near-uniform `A–F` answer balance (`16–17` per letter overall; exact `10` per letter in `cross_orphan`) keeps the **Longest-Option Heuristic at `17.0%`** (`12.5%` MF, `20.0%` Cross-Orphan; strict tie-broken `16.0%`) vs. `16.7%` random chance.

---

## Benchmark Architecture & 5 Universal Translational Axes

Each MCQ test split (`100` items) is evenly stratified across **5 universal orphan translational axes** (`20` test + `2` dev per axis) and **2 tracks** (`40` Myelofibrosis flagship + `60` Cross-Orphan generalization):

1. **`mimic_and_cohort_triage`** (`20` MCQ / `4` Open) — Distinguishing reversible mimics from clonal/genetic disease (e.g., Autoimmune Myelofibrosis vs. triple-negative PMF, iTTP PLASMIC triage, HLH HScore vs. iMCD-TAFRO, Wilson Leipzig scoring).
2. **`target_and_structural_selectivity`** (`20` MCQ / `5` Open) — Matching modality, binding pocket, and residue-level allostery to mutation class (e.g., JAK2 JH2 `F595` pi-stacking, Type I persistence `Y1007/Y1008` vs. Type II DFG-out, DMD exon-phase skipping, CFTR potentiator/corrector gating).
3. **`pathway_polarity_and_homeostasis`** (`20` MCQ / `4` Open) — Getting signaling polarity and physiological feedback loops right (e.g., ACVR1/ALK2 hepcidin-ferroportin axis, pre-HSCT hepatic iron R2\*, complement C5 vs. proximal C3 blockade, urea-cycle ammonia traps).
4. **`clinical_trial_endpoint_forensics`** (`20` MCQ / `4` Open) — Diagnosing surrogate-endpoint divergence, powering errors, crossover dilution, and hierarchical win-ratio design (e.g., SVR35 vs. overall survival in MF, Fabry eGFR slope forensics, ATTR-CM win ratio).
5. **`orphan_regulatory_and_venture_economics`** (`20` MCQ / `3` Open) — Navigating FDA ODE/RMAT/PRV, EMA PRIME, Medicaid Best Price, NIH STTR caps, and orphan commercial sizing without fatal statutory errors.

---

## Novel Metrics Explained

- **Catastrophic Translational Error Rate (`CTER`, lower is better):**
  $$\text{CTER} = \frac{\text{Incorrect Predictions on } \texttt{critical\_harm=true} \text{ Items}}{\text{Total Graded } \texttt{critical\_harm=true} \text{ Items}} \times 100\%$$
  Exactly `50/100` MCQ items and `10/20` `open_frontier` items are annotated with `critical_harm: true` and an explicit `harm_mechanism` (e.g., routing reversible AIMF to allo-HSCT, abruptly stopping Type I JAKi during `Y1007/Y1008` hyper-phosphorylation, or delaying therapeutic plasma exchange in high-PLASMIC iTTP).
- **Myelofibrosis vs. Cross-Orphan Transfer Gap:**
  $$\Delta_{\text{transfer}} = \text{Acc}_{\text{cross\_orphan}} - \text{Acc}_{\text{myelofibrosis}}$$
  Measures whether a specialized model or RAG system overfits to the deep-dive Myelofibrosis/AIMF flagship track (`40%`) versus generalizing across `20+` distinct orphan indications (`60%`).
- **Mechanistic Rubric Grounding (`keyword_coverage_pct`):**
  Fraction of curated mechanistic/quantitative `rubric_keywords` present in the model's free-text justification, distinguishing genuine domain reasoning from lucky multiple-choice guessing (also combined into the optional MCQ composite score: `0.80 * Accuracy + 0.20 * KeywordCoverage`).

---

## 1-Command Quickstarts

### 1. Load via Hugging Face `datasets`
```python
from datasets import load_dataset

# Full 100-item 6-choice test + 10 dev split (default config: "all")
ds_all = load_dataset("rare-disease-atlas/RareTxBench")

# Flagship Myelofibrosis / AIMF deep-dive track (40 test / 5 dev)
ds_mf = load_dataset("rare-disease-atlas/RareTxBench", "myelofibrosis")

# Cross-Orphan generalization track across 20+ rare diseases (60 test / 5 dev)
ds_cross = load_dataset("rare-disease-atlas/RareTxBench", "cross_orphan")

# Choice-free exact-answer frontier split (20 test items)
ds_open = load_dataset("rare-disease-atlas/RareTxBench", "open_frontier")
```

### 2. Local Deterministic Evaluator (`evaluate_rare_tx.py`, Python stdlib only)
```bash
# Run schema, balance, option-length parity, citation, zero-PII, and mock self-tests
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py --self-test

# Score 6-choice MCQ-100 predictions (JSONL: {"id": "rtx-001", "choice": "D", "reasoning": "..."})
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py \
  --predictions baselines/blind_frontier_tier_mcq100.jsonl

# Score choice-free open_frontier predictions (JSONL: {"id": "rtx-open-001", "answer": "13", "reasoning": "..."})
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py \
  --open-frontier \
  --predictions baselines/blind_frontier_tier_open20.jsonl
```

### 3. EleutherAI `lm-evaluation-harness`
```bash
lm_eval --model hf --model_args pretrained=<model_name> \
  --include_path harness/lm_eval \
  --tasks rare_tx_bench \
  --num_fewshot 5
```

### 4. UK AISI `Inspect AI`
```bash
inspect eval harness/inspect_ai/rare_tx_bench_task.py --model openai/gpt-4o
# Optional track filter: -T config=myelofibrosis or -T config=cross_orphan
```

### 5. `Promptfoo`
```bash
npx promptfoo@latest eval -c harness/promptfoo/promptfooconfig.yaml
```

### 6. Stateless Grading API (Zero Local Setup)
Grade predictions directly via `POST https://api.rare-disease-atlas.workers.dev/api/grade-benchmark` using `"benchmark": "rare-tx-bench"` (6-choice MCQ-100) or `"benchmark": "rare-tx-bench-open"` (choice-free `open_frontier`):

```bash
curl -sS -X POST https://api.rare-disease-atlas.workers.dev/api/grade-benchmark \
  -H "Content-Type: application/json" \
  -d '{
    "benchmark": "rare-tx-bench",
    "model_name": "my-biomed-agent-v1",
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
    "model_name": "my-biomed-agent-v1",
    "predictions": [
      {"id": "rtx-open-001", "answer": "13", "reasoning": "MIPSS70+ version 2.0: sole trisomy 8 (+3), >=2 HMR ASXL1+U2AF1 Q157 (+3), absent CALR type 1 (+2), symptoms (+2), male severe anemia Hb 8.6 (+2), blasts >=2% (+1) = 13."}
    ]
  }'
```

---

## Repository Structure & Documentation

- **Benchmark Portal:** <https://rare-disease-atlas.github.io/benchmarks/rare-tx-bench.html>
- **GitHub Repository:** <https://github.com/rare-disease-atlas/rare-tx-bench>
- **Hugging Face Dataset:** <https://huggingface.co/datasets/rare-disease-atlas/RareTxBench>
- **Dataset Documentation:** [`DATASHEET.md`](DATASHEET.md) (Gebru et al. Datasheet for Datasets)
- **Citation Metadata:** [`CITATION.cff`](CITATION.cff)
- **Verified Baselines & Traces:** [`baselines/BASELINE_RESULTS.json`](baselines/BASELINE_RESULTS.json)

```text
rare-tx-bench/
├── README.md
├── DATASHEET.md
├── CITATION.cff
├── LICENSE
├── evaluate_rare_tx.py
├── data/
│   ├── test.jsonl                      # 100 hardened 6-choice test items (all)
│   ├── dev.jsonl                       # 10 few-shot dev exemplars (all)
│   ├── myelofibrosis_test.jsonl        # 40 MF/AIMF flagship test items
│   ├── myelofibrosis_dev.jsonl         # 5 MF/AIMF dev exemplars
│   ├── cross_orphan_test.jsonl         # 60 Cross-Orphan test items (20+ diseases)
│   ├── cross_orphan_dev.jsonl          # 5 Cross-Orphan dev exemplars
│   └── open_frontier_test.jsonl        # 20 choice-free exact-answer items
├── baselines/
│   ├── BASELINE_RESULTS.json
│   ├── blind_frontier_tier_mcq100.jsonl
│   ├── blind_frontier_tier_open20.jsonl
│   ├── blind_standard_tier_mcq100.jsonl
│   ├── blind_standard_tier_open20.jsonl
│   └── blind_lightweight_tier_open20.jsonl
└── harness/
    ├── lm_eval/rare_tx_bench.yaml
    ├── inspect_ai/rare_tx_bench_task.py
    └── promptfoo/promptfooconfig.yaml
```

---

## License, Safety & Citation

- **Data License:** Creative Commons Attribution 4.0 International (`CC-BY-4.0`).
- **Code & Harnesses:** Dual-licensed under `MIT` for frictionless CI/CD and benchmark integration.
- **Clinical Disclaimer:** `RareTxBench-v1.0` contains zero PHI/PII and consists exclusively of synthetic translational vignettes grounded in public primary literature (`PMID`, `NCT`, `PDB`, `ORPHA`, `OMIM`, `GEO`, `FDA`/`EMA` records). Benchmark scores are strictly for research evaluation and do not constitute clinical validation or medical advice.

```bibtex
@dataset{rare_disease_atlas_2026_raretxbench,
  title        = {RareTxBench-v1.0: Post-Diagnosis Rare-Disease Translational \& Drug-Discovery Benchmark},
  author       = {{Rare Disease Venture Atlas Contributors}},
  year         = {2026},
  month        = nov,
  version      = {1.0.0},
  publisher    = {Rare Disease Venture Atlas},
  url          = {https://rare-disease-atlas.github.io/benchmarks/rare-tx-bench.html}
}
```
