# Discovery Track #10: `btk_orphan_heme_potency` (`RareTxBench-v3.1 / Discovery-10`)

A real-experimental, strictly temporal, out-of-series hidden-key medicinal chemistry benchmark completing the **Discovery-10** real-experimental suite across `MyelofibrosisBench` and `RareTxBench`.

> **Blinding Notice:** Ground-truth test labels are held strictly offline outside this repository. `btk_orphan_heme_test_blind.csv` contains zero external database identifiers (no ChEMBL molecule/assay/document IDs or DOIs), zero publication dates, and zero target labels.

---

## Scientific Rationale

**Target:** Human **Bruton's tyrosine kinase (`BTK`)** — ChEMBL `CHEMBL5251`, UniProt `Q06187`.

**Orphan & Rare Hematologic Indication Axis:**
- **Waldenström Macroglobulinemia (WM)** — rare IgM lymphoplasmacytic lymphoma driven by somatic **`MYD88 L265P`** mutations causing constitutive BTK/NF-κB activation.
- **Mantle Cell Lymphoma (MCL)** & **Marginal Zone Lymphoma (MZL)** — orphan B-cell malignancies.
- **Chronic Lymphocytic Leukemia / Small Lymphocytic Lymphoma (CLL/SLL)**, **steroid-refractory Chronic Graft-versus-Host Disease (cGVHD)**, and **refractory Autoimmune Cytopenias / ITP**.

**Why `>=2022` BTK SAR is a Rigorous Generalization Challenge:**
Post-2021 BTK medicinal chemistry spans both next-generation selective **covalent `Cys481`-targeting** electrophiles and **non-covalent reversible (`C481S`-overcoming)** scaffolds (pirtobrutinib / nemtabrutinib era) plus macrocyclic and PROTAC-adjacent hinge chemotypes. Generalizing from `<=2021` SAR to `>=2022` out-of-series scaffolds requires capturing true binding-pocket pharmacophores rather than nearest-neighbor series memorization.

---

## Dataset Construction & Split Protocol

- **Live Data Source:** EBI ChEMBL REST API (`target_chembl_id=CHEMBL5251`, biochemical `assay_type=B`, `standard_type=IC50`, `standard_relation="="`, non-null `pchembl_value`; `16,586` live records: `14,507` in `<=2021` and `2,079` in `>=2022`).
- **Standardization & Quality Control:** RDKit largest organic fragment salt-stripping, canonical SMILES, MW `150–900 Da`, `>=10` heavy atoms, replicate median aggregation with strict replicate spread filter (`range <= 1.5` log units), deduplicated across exact, regex stereoisomer-flattened, and RDKit non-isomeric canonical SMILES.
- **Train Set (`btk_orphan_heme_train.csv`):**
  - **`n = 2,000`** deduplicated compounds (`doc_year <= 2021`, spanning `2003–2021` across **`296` distinct primary papers**).
  - Columns: `compound_id` (`BTK_TRAIN_0001`..`BTK_TRAIN_2000`), `canonical_smiles`, `pchembl_btk`, `doc_year`.
- **Blind Test Set (`btk_orphan_heme_test_blind.csv`):**
  - **`n = 100`** deduplicated compounds (`doc_year >= 2022`, spanning `2022–2025` across **`42` distinct primary papers**).
  - **Out-of-Series Chemical Novelty:** Max RDKit Morgan ECFP4 (`radius=2, 2048-bit`) Tanimoto similarity against **all `8,626` pre-2022 ChEMBL BTK compounds** is strictly **`<= 0.7500`** (median **`0.5432`**), with **`92%` novel Bemis-Murcko scaffolds** and intra-test pairwise Tanimoto **`<= 0.8000`**.
  - **Zero Cross-Benchmark Overlap:** Verified `0` exact, `0` stereoisomer-flattened, and `0` RDKit non-isomeric SMILES overlap against all 6 existing ChEMBL blind test sets (`jak2`, `jak2_jak1`, `acvr1`, `jak2_jak3`, `brd4`, `rare_orphan_sar`) as well as all `8,626` pre-2022 BTK compounds.
  - Columns (`2` zero-leakage columns): `compound_id` (`BTK_TEST_001`..`BTK_TEST_100`), `canonical_smiles`.

---

## Evaluation Metrics & Submission Format

- **Target:** Continuous biochemical potency `pchembl_btk` (`-log10(IC50 M)`).
- **Primary Metric:** **Spearman `ρ`**
- **Secondary Metrics:** **Pearson `r`**, **AUROC** (potent threshold `pchembl_btk >= 8.0`, i.e., `IC50 <= 10 nM`), **RMSE**, **MAE**, **Precision@10**.
- **Prediction File Format (CSV):**
  ```csv
  compound_id,pchembl_btk
  BTK_TEST_001,7.8500
  ...
  BTK_TEST_100,6.4200
  ```

---

## Deterministic Reference Baselines (`n = 100`)

| Baseline | Spearman `ρ` | Pearson `r` | AUROC (`>=8.0`) | RMSE | MAE | Precision@10 |
|---|---:|---:|---:|---:|---:|---:|
| `dummy_mean` | +0.0000 | +0.0000 | 0.5000 | 1.0574 | 0.8933 | 0.40 |
| `linear_ridge_mw_atom` | +0.3366 | +0.2483 | 0.6718 | 1.0575 | 0.8459 | 0.50 |
