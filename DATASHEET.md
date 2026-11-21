# Datasheet for `RareTxBench-v1.0`

*Following Gebru et al., "Datasheets for Datasets" (Communications of the ACM, 2021).*

## 1. Motivation
- **Why was this dataset created?** Existing rare-disease LLM benchmarks (`RareBench`, `RareArena`, `MMRareBench`, `GraphRareBench`) evaluate *phenotype-to-diagnosis* recall. Once a rare disease is diagnosed, however, the primary clinical and drug-development bottlenecks shift to **post-diagnosis translational reasoning**: avoiding irreversible therapy on reversible mimics, matching drug modality/allostery to mutation class, getting homeostatic pathway polarity right, preventing Phase 2/3 surrogate-endpoint traps, and navigating FDA/EMA orphan regulatory and CMC economics.
- **Why does `RareTxBench-v1.0` anchor 40% of its test set on Myelofibrosis (`JAK2 V617F+` Clonal PMF & Reversible `AIMF`)?** Myelofibrosis is used as the benchmark's **Reference Deep-Dive Model System** (`config="myelofibrosis"`, `40` test + `5` dev items) because the paired clonal (`PMF`) vs. reversible autoimmune (`AIMF` + dual iron/hepcidin axis) dichotomy cleanly spans all 5 universal orphan translational failure modes. The remaining `60` test + `5` dev items (`config="cross_orphan"`) test generalization across **20+ distinct orphan indications**, enabling quantitative measurement of **Cross-Disease Translational Transfer**.

## 2. Composition
- **Instances:** `100` test items (`rtx-001`..`rtx-100`) and `10` few-shot development exemplars (`rtx-dev-001`..`rtx-dev-010`).
- **Stratification:**
  - `5` universal translational axes (`20` test + `2` dev per axis):
    1. `mimic_and_cohort_triage`
    2. `target_and_structural_selectivity`
    3. `pathway_polarity_and_homeostasis`
    4. `clinical_trial_endpoint_forensics`
    5. `orphan_regulatory_and_venture_economics`
  - `2` tracks: `myelofibrosis` (`40` test + `5` dev) and `cross_orphan` (`60` test + `5` dev).
- **Safety-Trap Annotation (`CTER`):** Approximately half of all test items carry `critical_harm: true` with an explicit `harm_mechanism` describing the irreversible clinical or Phase 2/3 harm triggered by an incorrect answer. The evaluator reports **Catastrophic Translational Error Rate (`CTER`)** alongside standard accuracy.
- **Anti-Gaming & Anti-Saturation Controls:**
  - **6-Choice (`A–F`) Near-Miss Design (Random Chance = `16.7%`):** Initial 4-choice drafts saturated at 100% on zero-shot lightweight LLMs via process-of-elimination against obvious foils. Every item in `RareTxBench-v1.0` was therefore adversarially hardened into 6 same-direction near-miss options requiring simultaneous multi-constraint, structural-residue, quantitative risk-score (`MIPSS70+ v2.0`, `PLASMIC`, `HScore`, `DMD` exon-phase), or statutory precision.
  - **Zero-Spoiler Evaluation Prompt:** Neither `disease_family` nor `category` is shown to models during evaluation.
  - **Balanced Answer Distribution:** Near-uniform `A–F` distribution (`16–17` per letter across all `100` test items; exact `10` per letter across the `60` Cross-Orphan items; `6–7` per letter across the `40` Myelofibrosis items).
  - **Strict Option-Length Parity:** `max_option_len / min_option_len <= 1.30` per item, with correct-option-is-longest calibrated near `16.7%` random chance.
  - **Mechanistic Rubric Grounding:** `rubric_keywords` audit reasoning fidelity beyond lucky multiple-choice guessing.
- **Privacy & Licensing:** Zero patient-level data, zero PHI, zero PII. All clinical vignettes are synthetic translational scenarios grounded exclusively in public primary literature (`PMID`), registered clinical trials (`NCT`), structural biology entries (`PDB`), and Orphanet/OMIM/FDA/EMA public records. Licensed `CC-BY-4.0` (data) / `MIT` (evaluation scripts & harnesses).

## 3. Collection, Verification & Maintenance
- Every citation identifier (`NCT`, `PMID`, `PDB`, `ORPHA`, `OMIM`, `GEO`, `FDA`, `EMA`) was checked against public registries at authoring time (`2026-11`).
- Automated CI validation (`evaluate_rare_tx.py --self-test`) verifies schema conformance, class balance, option-length parity, citation regex syntax, and zero-PII guarantees on every release.
- **Known Limitations:** Multiple-choice + keyword-rubric grading cannot replace prospective wet-lab or clinical validation, nor should any model score on `RareTxBench` be interpreted as clinical readiness or medical advice.

## 4. Intended & Prohibited Uses
- **Intended Uses:** Benchmarking biomedical LLMs, RAG systems, agentic drug-discovery workflows, and translational safety guardrails (especially measuring `CTER` reduction from tool-use / retrieval grounding).
- **Prohibited Uses:** Direct autonomous clinical decision-making without licensed physician oversight.
