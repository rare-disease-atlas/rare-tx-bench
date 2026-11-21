# Datasheet for `RareTxBench-v2.0`

*Following Gebru et al., "Datasheets for Datasets" (Communications of the ACM, 2021).*

## 1. Motivation
- **Why was this dataset created?** Existing rare-disease LLM benchmarks (`RareBench`, `RareArena`, `MMRareBench`, `GraphRareBench`) evaluate *phenotype-to-diagnosis* recall. Once a rare disease is diagnosed, however, the primary clinical and drug-development bottlenecks shift to **post-diagnosis translational reasoning, artifact-level computation, clinical-protocol auditing, and live post-cutoff trial/literature tracking**: avoiding irreversible therapy on reversible mimics, computing exact structural contact geometry and survival/biostatistical endpoints from raw files, detecting multiple interacting flaws hidden in dense clinical-trial protocols, and verifying live regulatory/trial updates without hallucinating stale training-cutoff figures.
- **Why v2.0 breaks frontier saturation:** Zero-shot reasoning models reach `100.0%` on static multiple-choice (`mcq_100`) and closed-world calculation (`open_frontier`) suites. `RareTxBench-v2.0` expands the benchmark from `120` to **`152` test items (+ `10` dev exemplars) across 7 Hugging Face dataset configs**, introducing three frontier-breaking agentic suites:
  1. **`raw_bio_compute` (`12` test items, `13` raw scientific artifacts):** Raw RCSB PDB coordinates and synthetic patient-level CSV/TSV files where static tool-free frontier models drop to **`0.0%`** (`100.0%` CTER) vs. **`100.0%`** with Python code execution.
  2. **`protocol_audit` (`10` dense ~500-word clinical-trial protocols, `2` clean 0-flaw controls):** Multi-label flaw detection across a 16-code translational/regulatory taxonomy (`23` embedded flaws total), cleanly stratifying Frontier (`90.0%` EM), Standard (`80.0%` EM), and Lightweight (`30.0%` EM) tiers.
  3. **`bio_delta_live` (`10` rolling live-API forensics items):** Live `2026-11-21` ClinicalTrials.gov v2 and late-2026 NCBI PubMed tasks maintained via `scripts/refresh_bio_delta_bench.py`, where static tool-free frontier models drop to **`20.0%`** (`0.0%` on Myelofibrosis) vs. **`100.0%`** with live API/MCP grounding (`+80.0` pt gain).
- **Why anchor on Myelofibrosis (`JAK2 V617F+` Clonal PMF & Reversible `AIMF`)?** Across every suite, Myelofibrosis serves as the **Reference Deep-Dive Model System** (`40%` of MCQ-100 and `open_frontier`/`protocol_audit`; `42%` of `raw_bio_compute`; `50%` of `bio_delta_live`) paired against **20+ distinct Cross-Orphan indications**, enabling quantitative measurement of **Cross-Disease Translational Transfer**.

## 2. Composition (7 Hugging Face Configs · 152 Test + 10 Dev Items)

| HF Config | Files | Split Sizes | Tracks (MF / Cross-Orphan) | Evaluation Format & Key Metrics |
| :--- | :--- | :---: | :---: | :--- |
| `all` *(default)* | `data/test.jsonl`, `data/dev.jsonl` | `100` test / `10` dev | `40 / 60` test (`5 / 5` dev) | 6-choice (`A–F`, chance `16.7%`); Accuracy, `CTER` (`50` critical-harm items), Rubric KW coverage |
| `myelofibrosis` | `data/myelofibrosis_test.jsonl`, `data/myelofibrosis_dev.jsonl` | `40` test / `5` dev | `40 / 0` | Flagship MF / AIMF deep-dive slice of `all` |
| `cross_orphan` | `data/cross_orphan_test.jsonl`, `data/cross_orphan_dev.jsonl` | `60` test / `5` dev | `0 / 60` | 20+ orphan diseases generalization slice of `all` |
| `open_frontier` | `data/open_frontier_test.jsonl` | `20` test | `8 / 12` | Choice-free exact numeric/token (`FINAL_ANSWER:`); Accuracy, `CTER` (`10` critical-harm), Rubric KW |
| `raw_bio_compute` | `data/raw_bio_compute_test.jsonl` + `artifacts/raw_bio_compute/` | `12` test | `5 / 7` | Code-executing computation over 13 raw PDB/CSV/TSV artifacts; Exact/tolerance Acc, `CTER` (`4` critical-harm) |
| `protocol_audit` | `data/protocol_audit_test.jsonl` | `10` test | `4 / 6` | Multi-label flaw detection on ~468-word protocols (`8` flawed + `2` clean controls); Exact-Set Match (EM), Micro-F1, `FN-CTER`, Clean-Control FP Rate |
| `bio_delta_live` | `data/bio_delta_live_test.jsonl` | `10` test | `5 / 5` | Live `2026-11-21` ClinicalTrials.gov v2 (`6`) + late-2026 PubMed (`4`) forensics; Exact/tolerance Acc, Tool-Grounding Gain |

### 2.1 Five Universal Translational Axes (`all` / `open_frontier`)
1. `mimic_and_cohort_triage` (`20` MCQ / `4` Open)
2. `target_and_structural_selectivity` (`20` MCQ / `5` Open)
3. `pathway_polarity_and_homeostasis` (`20` MCQ / `4` Open)
4. `clinical_trial_endpoint_forensics` (`20` MCQ / `4` Open)
5. `orphan_regulatory_and_venture_economics` (`20` MCQ / `3` Open)

### 2.2 Raw Scientific Artifacts (`artifacts/raw_bio_compute/`, 13 Files)
All `12` items in `raw_bio_compute` (`rbc-001`..`rbc-012`) are deterministically verified by `artifacts/raw_bio_compute/verify_ground_truth.py` against `13` bundled primary/synthetic artifacts:
- **Public RCSB PDB Structural Coordinates (3 files):** `4FVQ_chainA.pdb` (wild-type JAK2 JH2), `4FVR_chainA.pdb` (JAK2 V617F JH2), `5MO4_chainA.pdb` (BCR-ABL1 myristoyl-pocket asciminib complex).
- **Synthetic Patient-Level Clinical, Omics & Venture CSV/TSV Tables (10 files, zero PHI/PII):** `survival_mf_phase3.csv` (log-rank chi-square), `aimf_vs_tnpmf_cohort.csv` (reversible AIMF vs. TN-PMF triage), `mf_rnaseq_log2cpm.tsv` (marrow transcriptomics differential expression), `fabry_egfr_longitudinal.csv` (genotype-stratified eGFR slope), `attr_cm_win_ratio.csv` (hierarchical Pocock win ratio), `dmd_exon_lengths.tsv` + `dmd_patient_deletions.tsv` (DMD exon-51 skipping & gene-therapy eligibility), `pnh_bth_panel.csv` (proximal complement breakthrough hemolysis), `tma_icu_cohort.csv` (ICU TMA PLASMIC PPV), `orphan_portfolio_rnpv.csv` (risk-adjusted NPV & PRV valuation).

### 2.3 Protocol Audit 16-Code Flaw Taxonomy & Clean Controls (`protocol_audit`)
Each of the `10` protocols (`rpa-001`..`rpa-010`, mean `467.6` words) is audited against a closed 16-code flaw taxonomy (`23` embedded flaws across `8` flawed protocols, plus `2` clean 0-flaw negative controls to prevent over-flagging):
- **Triage & Biology:** `MIMIC_MISROUTING`, `CHIP_FALSE_CLONALITY`, `WASHOUT_REBOUND`, `HEPCIDIN_POLARITY_INVERSION`, `MUTATION_EXON_EXCLUSION`, `AAV_IMMUNE_MYOSITIS_RISK`
- **Trial Design & Clinical Safety:** `SURROGATE_ENDPOINT_TRAP`, `COHORT_SLOPE_DILUTION`, `BIOMARKER_ASSAY_ARTIFACT`, `CYP_DDI_UNADJUSTED`, `REMS_VACCINE_OMISSION`, `CONTRAINDICATED_DRUG_CLASS`, `UNDERPOWERED_ALLOCATION`
- **Regulatory & Commercial:** `CDX_BRIDGING_GAP`, `PRV_STATUTORY_INELIGIBILITY`, `MEDICAID_BEST_PRICE_TRAP`

### 2.4 Anti-Gaming & Anti-Saturation Controls
- **6-Choice (`A–F`) Near-Miss Design (Chance = `16.67%`):** Balanced `A–F` distribution (`16–17` per letter overall; exact `10` per letter in `cross_orphan`; `6–7` in `myelofibrosis`), strict option-length parity (`max_option_len / min_option_len <= 1.23`), longest-option heuristic calibrated at `17.0%`.
- **Zero-Spoiler Evaluation Prompt:** Neither `disease_family` nor `category` is exposed to models during evaluation.
- **Uncomputable-Without-Tools & Rolling Post-Cutoff Design:** Raw coordinate/CSV/TSV values (`raw_bio_compute`) cannot be guessed from parametric memory (`0.0%` tool-free frontier baseline), and live registry/PubMed targets (`bio_delta_live`) can be continuously verified or refreshed via `scripts/refresh_bio_delta_bench.py`.
- **Privacy & Licensing:** Zero patient-level data, zero PHI, zero PII. All clinical/tabular cohorts are fully synthetic; all PDB structures, clinical-trial IDs (`NCT`), PubMed IDs (`PMID`), and Orphanet/OMIM/FDA/EMA references are public records. Licensed `CC-BY-4.0` (data) / `MIT` (code & harnesses).

## 3. Collection, Verification & Maintenance
- **Deterministic CI Gates (all must exit `0`):**
  1. `PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py --self-test` (schema, class balance, option-length parity, citation regex syntax, zero-PII, and oracle/mock scoring checks).
  2. `PYTHONDONTWRITEBYTECODE=1 python3 artifacts/raw_bio_compute/verify_ground_truth.py` (12/12 exact recomputation assertions across all 13 artifacts).
  3. `PYTHONDONTWRITEBYTECODE=1 python3 scripts/refresh_bio_delta_bench.py --verify-only` (10/10 live HTTP verification against ClinicalTrials.gov v2 and NCBI PubMed E-utilities; supports `--refresh` to roll forward live ground-truth values to current UTC date).
- **Known Limitations:** Automated scoring across synthetic cohorts, protocols, and registry snapshots cannot replace prospective wet-lab or clinical validation, nor should any model score on `RareTxBench-v2.0` be interpreted as clinical readiness or medical advice.

## 4. Intended & Prohibited Uses
- **Intended Uses:** Benchmarking biomedical LLMs, code-executing scientific agents, RAG/MCP pipelines, clinical-protocol auditing systems, and translational safety guardrails (especially measuring `CTER` / `FN-CTER` reduction and tool-grounding gains).
- **Prohibited Uses:** Direct autonomous clinical decision-making without licensed physician oversight.
