# G6 Step 6.8 — Supplemental Scientific Verification (Module A & Module B)

**Project:** AquaSense AI  
**Phase:** G6 Step 6.8 — Supplemental Evidence Audit (Strictly Read-Only)  
**Git HEAD:** `a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20`

---

## 1. Module A Canonical Artifact Verification

| Artifact | Rows | Verified Condition | Status |
| :--- | ---: | :--- | :--- |
| `task13_regime_reliability_summary.csv` | 96 | `32` rows have `Std_PICP` null (single-split regimes); nulls preserved | **PASS** |
| `task13_warm_cold_reliability_summary.csv` | 192 | `14` rows have `n_finite == 0` with unavailable finite interval metrics preserved as null | **PASS** |
| `task12_metrics_by_conditioning_group.csv` | 416 | `0` rows for `Approach == 'A0'` (A0 conditioning groups remain empty) | **PASS** |
| `task13_limitations_register.csv` | 4 | Limitations register intact (`606` bytes) | **PASS** |

No synthetic values replaced missing scientific results.

---

## 2. Module B Canonical Artifact Verification

| Check | Source Artifact | Observed Result | Status |
| :--- | :--- | :--- | :--- |
| Full rankings row count | `task20_full_rankings.csv` | `2,907` rows | **PASS** |
| Persisted `Rank` ASC order | `task20_full_rankings.csv` | Monotonically increasing within every `(Decision_Date, Regime)` group | **PASS** |
| 50/50 priority formula | `task20_full_rankings.csv` | Max abs diff between `AquaSense_Priority_Score` and `0.5*R_stale + 0.5*R_hist_deficit` = `1.11e-16` | **PASS** |
| Task 19 exclusion | `app/tests/test_dashboard_api_g6.py` | `test_task19_widest_interval_remains_blocked` PASSED | **PASS** |
| Duplicate `(CSD_ID, DateMsr)` preservation | `app/tests/test_database_integration_g6.py` | `test_relational_constraints_and_duplicate_well_date_preservation` PASSED | **PASS** |
