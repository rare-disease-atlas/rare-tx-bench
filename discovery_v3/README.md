# RareTxBench-v3.2 (Discovery-12 Edition) — Cross-Orphan Hidden-Key Tracks

Four real-experimental, strictly temporal or residue-position-disjoint hidden-key cross-orphan discovery benchmarks (Tracks #8–#10 & #12 of **Discovery-12**) designed to test genuine generalization beyond memorization or shortcut heuristics.

> **Blinding Notice:** Ground-truth test labels are held strictly offline outside this repository. Blind test CSVs contain zero external database identifiers (no ClinVar UIDs/rsIDs/HGVS coordinates, no ChEMBL IDs/DOIs), zero evaluation/publication dates, and zero target labels.

---

## Track 1: `rare_clinvar_temporal_holdout` (`clinvar_temporal/`)

**Task:** Predict germline missense pathogenicity (`is_pathogenic` ∈ `{0, 1}`) on newly evaluated **`2025–2026`** NCBI ClinVar variants across **50 monogenic orphan/Mendelian disease genes** (37 Orphanet disease groups), trained strictly on **`<=2024`** ClinVar consensus variants.

- **Live Sources:**
  - **NCBI ClinVar E-utilities** (`esearch` + `esummary`): strictly **2+ star** consensus germline missense variants (`criteria provided, multiple submitters, no conflicts` or `reviewed by expert panel`; zero VUS, zero conflicting or single-submitter records).
  - **UniProt REST API**: canonical human protein sequences verifying 100% wild-type reference residue alignment (`local_window_21aa[10] == ref_aa`).
- **Temporal & Structural Split:**
  - `clinvar_temporal/rare_clinvar_train.csv`: **`n = 1,100`** (`550` Pathogenic / `550` Benign; `DateLastEvaluated <= 2024-12-31`, spanning 57 curated orphan/Mendelian genes).
  - `clinvar_temporal/rare_clinvar_test_blind.csv`: **`n = 200`** (`DateLastEvaluated >= 2025-01-01`, strictly `2025–2026` evaluations; 50 distinct orphan genes, 37 Orphanet disease groups).
  - **Zero Position Overlap:** `0` shared `(gene_symbol, aa_position)` pairs between train and blind test (strictly stronger than AA-substitution disjointness).
  - **Anti-Shortcut Gene Balance:** Blind test is strictly `1:1` pathogenic:benign within every gene (gene-prior-only AUROC = `0.5000`), forcing models to learn true sequence-context, domain-position, and physicochemical disruption biology.
- **Blind Test Schema (`14` zero-leakage columns):**
  `variant_id`, `gene_symbol`, `orphanet_disease_group`, `protein_length`, `aa_position`, `rel_position`, `ref_aa`, `alt_aa`, `blosum62_score`, `grantham_distance`, `delta_hydrophobicity`, `delta_charge`, `delta_molecular_weight`, `local_window_21aa`.
- **Metrics:** **AUROC** (primary), **AUPRC**, **Brier Score**, **Balanced Accuracy**, **Matthews Correlation Coefficient (MCC)**.

---

## Track 2: `rare_orphan_kinase_sar` (`orphan_sar/`)

**Task:** Predict continuous biochemical `pChEMBL` (`-log10(IC50 M)`) potency against human **TYK2** (`CHEMBL3553`, UniProt `P29597` — Systemic Lupus Erythematosus / Systemic Sclerosis / Autoimmune Myelofibrosis / Rare Interferonopathy axis) on out-of-series **`>=2022`** medicinal chemistry compounds spanning both orthosteric JH1 catalytic and allosteric JH2 pseudokinase chemotypes.

- **Live Source:** **EBI ChEMBL REST API** (`target_chembl_id=CHEMBL3553`, biochemical `assay_type=B`, `standard_type=IC50`, `standard_relation="="`, non-null `pchembl_value`, RDKit salt-stripped canonical SMILES, replicate spread filtered).
- **Temporal & Out-of-Series Split:**
  - `orphan_sar/rare_orphan_sar_train.csv`: **`n = 2,100`** deduplicated compounds (`doc_year <= 2021`, across 127 distinct primary papers).
  - `orphan_sar/rare_orphan_sar_test_blind.csv`: **`n = 100`** deduplicated compounds (`doc_year >= 2022`, across **35 distinct papers**).
  - **Out-of-Series Novelty:** RDKit Morgan ECFP4 (radius=2, 2048-bit) max Tanimoto to **all** pre-2022 ChEMBL TYK2 compounds is strictly **`<= 0.7500`** (median `0.3591`), with **95% novel Bemis-Murcko scaffolds** and `0` direct/stereoisomer train–test overlap.
- **Blind Test Schema (`2` zero-leakage columns):**
  `compound_id` (`ORPH_TEST_001`..`ORPH_TEST_100`), `canonical_smiles`.
- **Metrics:** **Spearman `ρ`** (primary), **Pearson `r`**, **AUROC** (active `pchembl_tyk2 >= 7.0`, i.e. `IC50 <= 100 nM`), **RMSE**, **MAE**, **Precision@10**.

---

## Track 3 (Track #10 of Discovery-10): `btk_orphan_heme_potency` (`orphan_sar_2/`)

**Task:** Predict continuous biochemical `pChEMBL` (`-log10(IC50 M)`) potency against human **BTK** (`CHEMBL5251`, UniProt `Q06187` — Waldenström Macroglobulinemia `MYD88 L265P`, Mantle Cell Lymphoma, Marginal Zone Lymphoma, CLL, cGVHD, Refractory Autoimmune Cytopenias) on out-of-series **`>=2022`** medicinal chemistry compounds (`2,000` train `<=2021` across 296 papers → `100` blind test `>=2022` across 42 papers, max ECFP4 `<=0.7500` vs all `8,626` pre-2022 BTK compounds, **92% novel Bemis-Murcko scaffolds**).

- **Blind Test Schema (`2` zero-leakage columns):** `compound_id` (`BTK_TEST_001`..`BTK_TEST_100`), `canonical_smiles`.
- **Metrics:** **Spearman `ρ`** (primary), **Pearson `r`**, **AUROC** (potent `pchembl_btk >= 8.0`, i.e. `IC50 <= 10 nM`), **RMSE**, **MAE**, **Precision@10**.
- **Empirical Reference Standings (`n = 100`):** `pro + Python` **`ρ = 0.4085`** (`P@10 = 1.00`, `AUROC = 0.7299`) > `flash_lite + Python` `0.3632` > `Linear MW/Atom Ridge` `0.3366` (`AUROC 0.6718`, `P@10 0.50`) > `Dummy Mean` `0.0000`.

---

## Track 4 (Track #12 of Discovery-12, NEW v3.2): `rare_dms_functional_holdout` (`dms_functional/`)

**Task:** Predict continuous experimental lipid phosphatase functional activity (`dms_score`) across completely unseen amino-acid residue positions of human **PTEN** (`ORPHA:306498`, UniProt `P60484`, live **MaveDB `urn:mavedb:00000054-a-1` CC0-1.0**, Mighell et al. *AJHG* 2018 `PMID:29706350`), strictly split into `2,200` train variants (`290` positions) → `200` blind test variants across **`50` unseen positions in `10` buffered 5-aa blocks** (`0` position overlap, `±3`-residue buffer `min gap >= 4`).

- **Blind Test Schema (`14` zero-leakage columns):** `variant_id` (`DMS_TE_001`..`DMS_TE_200`), `gene_symbol`, `orphanet_code`, `protein_length`, `aa_position`, `rel_position`, `ref_aa`, `alt_aa`, `blosum62_score`, `grantham_distance`, `delta_hydrophobicity`, `delta_charge`, `delta_molecular_weight`, `local_window_21aa`.
- **Metrics:** **Spearman `ρ`** (primary), **Pearson `r`**, **AUROC** (`is_lof`: `dms_score <= -1.11`, using `-pred_dms_score`), **RMSE**, **MAE**.
- **Empirical Reference Standings (`n = 200`):** `pro + Python` **`ρ = 0.4189`** (`r = 0.5472`, `AUROC = 0.7916`, **`RMSE = 1.1379`**, `MAE = 0.8648`) > `Linear Ridge Biophysical` `ρ = 0.4072` (`r = 0.4924`, `AUROC = 0.8024`, `RMSE = 1.1885`) ≥ `flash_lite + Python` `ρ = 0.4069` (`r = 0.5096`, `AUROC = 0.7887`, `RMSE = 1.1911`) > `Dummy Mean` `ρ = 0.0000` (`AUROC = 0.5000`, `RMSE = 1.3576`).

---

## Deterministic Reference Baselines

### Track 1: `rare_clinvar_temporal_holdout` (`n = 200`)

| Baseline | AUROC | AUPRC | Brier | BalAcc | MCC |
|---|---:|---:|---:|---:|---:|
| `dummy_prior` | 0.5000 | 0.5000 | 0.2500 | 0.5000 | +0.0000 |
| `gene_prior_only` (anti-shortcut) | 0.5000 | 0.5000 | 0.3293 | 0.5000 | +0.0000 |
| `logistic_biophysical` (L2) | 0.7150 | 0.7061 | 0.2157 | 0.6500 | +0.3050 |

### Track 2: `rare_orphan_kinase_sar` (`TYK2`, `n = 100`)

| Baseline | Spearman `ρ` | Pearson `r` | AUROC (`>=7.0`) | RMSE | MAE | Precision@10 |
|---|---:|---:|---:|---:|---:|---:|
| `dummy_mean` | +0.0000 | +0.0000 | 0.5000 | 1.0484 | 0.8190 | 0.50 |
| `linear_ridge_mw_atom` | +0.0557 | +0.0639 | 0.5508 | 1.0740 | 0.8175 | 0.60 |
