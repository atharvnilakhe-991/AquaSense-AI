# Module B — Task 20 (G4): Implement AquaSense Priority Selection (`AquaSense_Priority_v1.0`)

## 1. Scientific Objective
Task 20 implements the approved `AquaSense_Priority_v1.0` monitoring-priority strategy strictly from pre-decision observations (`DateMsr < t_d`), matching the exact Task 15 experimental contract (`6` decision dates, `3` regimes, `3` budgets `K = 16, 32, 48`) for fair comparison with Random Selection (Task 17) and Stalest-First (Task 18) in Task 21. Task 20 does not evaluate outcome performance or optimize weights.

## 2. Approved Policy Specification & Version
- **Policy Name**: `AquaSense_Priority_v1.0` (Task 16)
- **Formula**: $\text{Score}(w, t_d) = 0.5 \cdot R_{\text{stale}}(w, t_d) + 0.5 \cdot R_{\text{hist\_deficit}}(w, t_d)$

## 3. Decision-Time Feature Reconstruction
- Filtered observations strictly `DateMsr < t_d` from `groundwater_irregular_observation_features.csv` (`28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20`).
- Computed `Staleness_At_td = (t_d - max(DateMsr < t_d)).days` and `Prior_Obs_Count_At_td = count(unique (CSD_ID, DateMsr) < t_d)`.
- **Zero missing values** across all `969` well-date feature rows.

## 4. Percentile Normalization & 5. Weight Justification
- Normalized independently per decision date via `(average_rank - 1) / (n - 1)` in `[0.0, 1.0]`: `R_stale` ranks `Staleness_At_td` descending (`1.0` = stalest); `R_hist_deficit` ranks `Prior_Obs_Count_At_td` ascending (`1.0` = fewest prior observations).
- The `0.5 / 0.5` weights are the approved Task 16 un-tuned baseline and **have not been empirically optimized** against future outcomes.

## 6. Deterministic Ranking & Tie-Breaking
Sorted deterministically by: (1) `AquaSense_Priority_Score` descending, (2) `Staleness_At_td` descending, (3) `Prior_Obs_Count_At_td` ascending, (4) `CSD_ID` ascending.

## 7. Duplicate Observation Handling
All `18` duplicate `(CSD_ID, DateMsr)` pairs (`36` rows) remain untouched; unique `(CSD_ID, DateMsr)` counting ensures duplicate same-day rows count once in `Prior_Obs_Count_At_td`, with one ranking row per eligible well.

## 8. Regime Handling
All three regime labels (`Temporal_Holdout`, `Repeated_Grouped_Well`, `Spatial_Cluster`) share the identical `161/162` eligible-well pool under Tasks 15–19's approved contract (date-level rankings are identical across regime labels; `0` held-out outcomes used).

## 9. Date-Wise Eligible Population & 10. Ranking / Selection Counts
- Eligible wells: `2018-01-01`: `161`; `2019-01-01`: `161`; `2020-01-01`: `161`; `2021-01-01`: `162`; `2022-01-01`: `162`; `2023-01-01`: `162` (`969` per regime).
- **Full ranking rows**: `3 × 969 = 2,907` rows (`task20_full_rankings.csv`), matching Task 18 (`2,907` rows). *(Note: An earlier prompt note wrote `3 × (6×161 + 6×162) = 8,694`, which double-counted the `6` dates; there are `3` dates of `161` and `3` dates of `162`.)*
- **Selected-well rows**: `3 × 6 × (16 + 32 + 48) = 1,728` rows (`576` per regime × `3` regimes = `1,728`, matching Task 18's `1,728` rows; no rows were duplicated to reach `5,184`).

## 11. Nested Budget Verification & 12. Leakage Controls & 13. Reproducibility
- `K=16 ⊂ K=32 ⊂ K=48` and prefix identity (`s16 == s32[:16]`, `s32 == s48[:32]`) verified across all `18` regime-date pairs.
- Strictly `DateMsr < t_d` cutoff verified (`Max Last_Observation_Date < Decision_Date`).
- **19/19 genuine executable tests PASS** (`task20_reproducibility_tests.csv`, `task20_validation_results.csv`).

## 14. Fair Comparison & 15. Task 19 Exclusion
- Uses identical dates, regimes, eligible pools, and budgets (`K = 16, 32, 48`) as Tasks 17–18. Task 20 does not claim performance superiority over Random or Stalest-First (deferred to Task 21).
- Task 19 (`Widest-Interval`) remains excluded (`BLOCKED — INSUFFICIENT DECISION-TIME INTERVAL DATA`).

## 16. Limitations
1. `0.5 / 0.5` weights are un-tuned and unvalidated against outcomes.
2. Three regime labels share the same `161/162` eligible-well populations.
3. Widest-Interval remains blocked and excluded.

## 17. Artifact Manifest & Hashes
Stored in `data/processed/advanced_ml/extensions/module_b_monitoring/task20_aquasense_priority/task20_manifest.json` (`9/9` non-manifest artifacts verified).

## 18. Final Scientific Verdict
- **Verdict**: **`PASS WITH LIMITATIONS`** (shared regime eligibility pool; un-tuned 50/50 weights; Widest-Interval excluded) — Ready for **Task 21** upon explicit authorization.
