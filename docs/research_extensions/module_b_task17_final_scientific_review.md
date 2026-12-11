# Module B — Task 17: Final Scientific Verification (Read-Only)

## 1. Experiment Dimensions & Row-Count Reconciliation
- **Regimes**: `3` (`Temporal_Holdout`, `Repeated_Grouped_Well`, `Spatial_Cluster`)
- **Decision Dates**: `6` (`2018-01-01` .. `2023-01-01`)
- **Budgets**: `3` (`K = 16, 32, 48`)
- **Trials**: `30` per `(Regime, Decision_Date, K)` $\rightarrow$ `3 × 6 × 3 × 30 = 1,620` trials.
- **CSV Reconciliation**:
  - `task17_seed_registry.csv`: `1,620` rows (`1,620` unique seeds)
  - `task17_trial_summary.csv`: `1,620` rows
  - `task17_random_selections.csv`: `51,840` rows (`3 × 6 × (16+32+48) × 30`)
  - `task17_eligible_population.csv`: `969` rows (`161×3 + 162×3`)
  - `task17_outcome_evaluation.csv`: `54` rows (`3 × 6 × 3`)

## 2. Regime-Specific Population & Seed Verification
- **Regime-Specific Populations**: In `task17_random_baseline.py`, `elig_pools[td_str]` is constructed from `df[df["dt"] < td]` (overall source population: `161` wells for `2018–2020`, `162` wells for `2021–2023`) and applied identically across all three regime labels (`Temporal_Holdout`, `Repeated_Grouped_Well`, `Spatial_Cluster`). **Limitation**: No held-out spatial-cluster or grouped-well sub-filtering is applied to the eligible pool, so the three regimes share identical eligible-well sets and differ only in their `SeedSequence` (`r_idx`) draws.
- **Seed & Sampling**: `np.random.SeedSequence([42, r_idx, d_idx, k_val, trial_idx])` produces `1,620` unique seeds; `np.random.default_rng(seed).choice(pool, size=k_val, replace=False)` guarantees without-replacement sampling and zero global mutable RNG state.

## 3. Selection/Evaluation Separation, Duplicate & Denominator Handling
- `outcome_lookup` is populated in `task17_random_baseline.py` using `(t_d, t_d + 365d]`, but `rng.choice(pool, size=k_val, replace=False)` accesses only `pool` (`DateMsr < t_d`).
- Duplicate `(CSD_ID, DateMsr)` events are counted once (`sub["DateMsr"].nunique()`); conflicting `WatLevel` values are never averaged.
- Unevaluable selected wells remain in the denominator (`Evaluable_Wells + Unevaluable_Wells == K`).

## 4. Reproducibility Tests (`14/14` PASS) & Manifest Reconciliation
- All `14` tests in `task17_reproducibility_tests.csv` passed (`14/14`).
- Initial `verify Task 17 manifest and SHA-256 hashes` exited with code `1` due to a shell f-string quote typo (`SyntaxError: unterminated string literal`); immediately re-run with exit code `0` (`MANIFEST_OK=True, COUNT=9`).
- `T17_MANIFEST_9_OF_9: True`, `task14_simulation_design_PRESERVED: True`, `task15_simulation_configuration_PRESERVED: True`, `task16_priority_policy_PRESERVED: True`.

## 5. Final Verdict
- **VERIFIED — PASS WITH LIMITATIONS** (regime labels share identical overall `161/162` eligible-well pools rather than regime-filtered subsets; `Widest-Interval` remains excluded).
