# Module B — Task 17: Random Selection Baseline

## 1. Implementation Summary
- **Script**: `src/extensions/module_b_monitoring/task17_random_baseline.py`
- **Source Dataset**: `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv` (`3,844 × 31`, `170` wells, SHA-256 `28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20`).
- **Configuration**: `6` decision dates (`2018-01-01` .. `2023-01-01`), `3` regimes (`Temporal_Holdout`, `Repeated_Grouped_Well`, `Spatial_Cluster`), `3` budgets (`K = 16, 32, 48`), `30` trials per `(Regime, Decision_Date, K)` (`1,620` total trials).
- **Seed Scheme**: Deterministic `np.random.SeedSequence([42, regime_idx, date_idx, k_val, trial_idx])` via `np.random.default_rng` without replacement.

## 2. Reproducibility & Validation (`14/14` PASS)
All `14` reproducibility and leakage-prevention tests in `task17_reproducibility_tests.csv` passed (`14/14`):
- Same-seed determinism, distinct trial seeds, without-replacement sampling, exact `K` count, strict `< t_d` eligibility, duplicate well-date event counting (`1` per `(CSD_ID, DateMsr)`), unevaluable wells retained in denominator, and source-data preservation.

## 3. Overall Verdict
- **PASS** — Random selection baseline is reproducible, verified (`9/9` manifest files), and ready for **Task 18** upon explicit authorization.
