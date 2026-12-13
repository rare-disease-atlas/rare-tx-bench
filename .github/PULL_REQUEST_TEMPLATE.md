## Summary

<!-- Briefly describe what this PR changes (e.g., harness integration, evaluator fix, bio-delta refresh, orphan trap, baseline log, or documentation update). -->

- **Related Issue(s):** <!-- e.g., Closes #... -->
- **Affected Files / Tracks:** <!-- e.g., evaluate_rare_tx.py, harness/, data/bio_delta_live_test.jsonl -->

## Verification Output

```bash
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py --self-test
PYTHONDONTWRITEBYTECODE=1 python3 run_eval.py --self-test
```

<!-- Paste the passing `--self-test` output (and any ground-truth verifier output if artifacts/data changed). -->

## Pre-Merge Checklist (Required)

- [ ] **Zero PHI / PII:** All scenarios, logs, and fixtures are 100% synthetic or derived strictly from public registries (`PMID`, `NCT`, `PDB`, `ORPHA`, `OMIM`, `ClinVar`, `UniProt`, `ChEMBL`, `FDA`/`EMA`) with zero real patient-identifiable data.
- [ ] **Zero Hidden-Key Leakage:** No held-out labels, ClinVar UIDs/rsIDs/HGVS labels, or ChEMBL IDs/activities for the hidden-key Discovery v3.0 tracks (`discovery_v3/`) are committed or exposed.
- [ ] **Zero Secrets & Zero Bytecode:** No API keys, tokens, `.env` files, or `__pycache__` / `*.pyc` files are included (`PYTHONDONTWRITEBYTECODE=1`).
- [ ] **Self-Tests Pass:** `PYTHONDONTWRITEBYTECODE=1 python3 evaluate_rare_tx.py --self-test` and `PYTHONDONTWRITEBYTECODE=1 python3 run_eval.py --self-test` pass cleanly with zero new third-party runtime dependencies for core evaluators.
- [ ] **Ground-Truth Verifiers (if touching data/artifacts):** Re-verified relevant scripts (`artifacts/raw_bio_compute/verify_ground_truth.py` or `scripts/refresh_bio_delta_bench.py --verify-only`).
