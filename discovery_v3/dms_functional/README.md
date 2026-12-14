# Discovery Track #12: `rare_dms_functional_holdout` (`RareTxBench-v3.2 / Discovery-12`)

A real-experimental, strictly **residue-position-disjoint** hidden-key continuous Deep Mutational Scanning (DMS) functional genomics benchmark upgrading rare-disease variant evaluation from binary `ClinVar` clinical labels (Track #8) to **continuous experimental enzymatic activity (`Spearman ρ`) across completely unseen amino-acid residue positions**.

> **Blinding Notice:** Ground-truth test labels are held strictly offline outside this repository. `rare_dms_test_blind.csv` contains zero MaveDB URNs, zero HGVS coordinates, zero assay/replicate standard errors, and zero target labels.

---

## Scientific Rationale

- **Target Protein:** Human **PTEN** (*Phosphatidylinositol 3,4,5-trisphosphate 3-phosphatase and dual-specificity protein phosphatase*, UniProt **`P60484`**, canonical length **`403` aa**).
- **Monogenic Orphan Disease Axis:** **PTEN Hamartoma Tumor Syndrome (PHTS) / Cowden Syndrome (`ORPHA:306498`)**, Bannayan-Riley-Ruvalcaba syndrome, and germline macrocephaly / autism spectrum disorder (ASD).
- **Direct Experimental Assay:** In vivo **lipid phosphatase catalytic activity** measured by massively parallel saturation mutagenesis in a humanized yeast complementation model (**Mighell et al., *Am J Hum Genet* 2018, 102:943–955**, PMID `29706350`, DOI `10.1016/j.ajhg.2018.03.018`, MaveDB **`urn:mavedb:00000054-a-1`**, CC0 Public Domain).
- **Why Residue-Position-Disjoint Continuous DMS Matters:**
  Unlike binary clinical classifications that suffer from ascertainment bias and gene-level priors, continuous saturation mutagenesis resolves graded catalytic impairment across PTEN's structural architecture — N-terminal PIP2-binding motif (`1–15`), dual-specificity phosphatase catalytic domain (`16–185`), C2 membrane-binding domain (`186–351`), and C-terminal regulatory tail (`352–403`). Holding out entire contiguous residue blocks with a `±3`-residue exclusion buffer (`min |p_train - p_test| >= 4`) prevents residue-identity memorization and trivial flanking-neighbor interpolation, testing genuine biophysical, structural, and sequence-context generalization.

---

## Dataset Construction & Split Protocol

- **Live Data Sources:**
  - **MaveDB REST API (`https://api.mavedb.org/api/v1/score-sets/urn:mavedb:00000054-a-1/scores`):** `8,681` raw experimental entries filtered strictly to Mighell et al. high-confidence (`High_conf == 1.0`) clean single missense substitutions (`6,564` unique single amino-acid substitutions; excluding synonymous, nonsense/Ter, multi-mutants, indels, low-confidence, and NaN records).
  - **UniProt REST API (`https://rest.uniprot.org/uniprotkb/P60484.fasta`):** `100%` wild-type reference amino-acid verification (`uniprot_seq[aa_position - 1] == ref_aa`, `local_window_21aa[10] == ref_aa`).
- **Strict Residue-Position-Disjoint Block Holdout:**
  - **Zero Residue Overlap:** `train_positions ∩ test_positions == ∅` (`0` shared residue positions).
  - **Anti-Interpolation Buffer:** `10` contiguous `5`-residue holdout blocks (one representative block per 40-residue protein segment) separated from all training positions by a strict `±3`-residue buffer (`min |p_train - p_test| = 4`).
  - **Zero Track #8 Overlap:** Verified `0` variant-level and `0` residue-position-level overlap against `rare_clinvar_temporal_holdout` blind test (`rare_clinvar_test_blind.csv`).
- **Train Set (`rare_dms_train.csv`):**
  - **`n = 2,200`** single missense variants spanning **`290`** distinct residue positions (`617` Loss-of-Function at `dms_score <= -1.11`, `28.05%`).
  - Columns (`16`): `variant_id` (`DMS_TR_0001`..`DMS_TR_2200`), `gene_symbol`, `orphanet_code`, `protein_length`, `aa_position`, `rel_position`, `ref_aa`, `alt_aa`, `blosum62_score`, `grantham_distance`, `delta_hydrophobicity`, `delta_charge`, `delta_molecular_weight`, `local_window_21aa`, `dms_score`, `is_lof`.
- **Blind Test Set (`rare_dms_test_blind.csv`):**
  - **`n = 200`** single missense variants spanning **`50`** completely unseen residue positions (exact **`4`** quantile-stratified variants per unseen position so no single residue dominates).
  - Columns (`14` zero-leakage columns): `variant_id` (`DMS_TE_001`..`DMS_TE_200`), `gene_symbol`, `orphanet_code`, `protein_length`, `aa_position`, `rel_position`, `ref_aa`, `alt_aa`, `blosum62_score`, `grantham_distance`, `delta_hydrophobicity`, `delta_charge`, `delta_molecular_weight`, `local_window_21aa`.

---

## Evaluation Metrics & Submission Format

- **Primary Target:** Continuous experimental lipid phosphatase functional score `dms_score` (higher = WT-like intact activity around `0.0`; negative = catalytic Loss-of-Function).
- **Published LoF Threshold:** `is_lof = 1` if `dms_score <= -1.11` (Mighell et al. 2018 exact lower 95th percentile of synonymous variants).
- **Primary Metric:** **Spearman `ρ`**
- **Secondary Metrics:** **Pearson `r`**, **AUROC** (evaluated on `is_lof` using `-pred_dms_score`, since lower `dms_score` indicates Loss-of-Function), **RMSE**, **MAE**.
- **Prediction File Format (CSV):**
  ```csv
  variant_id,dms_score
  DMS_TE_001,-0.4125
  ...
  DMS_TE_200,-2.1840
  ```

---

## Deterministic Reference Baselines (`n = 200`, 50 Unseen Residue Positions)

| Baseline | Spearman `ρ` | Pearson `r` | AUROC (`is_lof`) | RMSE | MAE |
|---|---:|---:|---:|---:|---:|
| `dummy_mean` | +0.0000 | +0.0000 | 0.5000 | 1.3576 | 1.0650 |
| `linear_ridge_biophysical` | +0.4072 | +0.4924 | 0.8024 | 1.1885 | 0.9387 |
