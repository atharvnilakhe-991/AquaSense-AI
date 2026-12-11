# Module B — Task 20: Final Read-Only Scientific Verification

## 1. Audit Scope & Authoritative References
Strictly read-only independent audit of:
- Script: `src/extensions/module_b_monitoring/task20_aquasense_priority.py` (`9a5ba50869692c73244c9191e37067d8aed2a5d8e7815365f162cc6df2ea92a3`)
- Report: `docs/research_extensions/module_b_task20_aquasense_priority_selection.md` (`9f81d7207c4aa735ebab9ce5ab0568bc13517e5a0df051b7c8f7eb3e5232e73a`)
- Outputs: `data/processed/advanced_ml/extensions/module_b_monitoring/task20_aquasense_priority/` (`9` CSV/JSON deliverables + `task20_manifest.json`)
- Source dataset: `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv` (`28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20`)
- Prior artifacts: Module A final report and Tasks `14–19` manifests.

## 2. Policy Formula & Percentile Method Verification
- **Formula**: `build_priority_outputs` (`task20_aquasense_priority.py` lines `53–84`) implements `0.5 * R_stale + 0.5 * R_hist_deficit` with `weights = {"R_stale": 0.5, "R_hist_deficit": 0.5}` and **0** outcome-based optimization.
- **Percentile Method**: `percentile_norm_0_1` (`lines 42–52`) computes `(average_rank - 1.0) / (n - 1.0)` in `[0.0, 1.0]` independently within each decision date's eligible pool, matching Task 16's normalized rank convention.
- **Tie-Breaking**: `sort_values(["AquaSense_Priority_Score", "Staleness_At_td", "Prior_Obs_Count_At_td", "CSD_ID_str"], ascending=[False, False, True, True])` (`lines 79–82`).

## 3. Independent Feature, Ranking & Selection Verification
- **Features (`969` well-date rows)**: Independently reconstructed `Staleness_At_td` and `Prior_Obs_Count_At_td` (`DateMsr < t_d`, unique `(CSD_ID, DateMsr)` count, `0` missing values) across all `6` dates (`2018–2020`: `161`, `2021–2023`: `162`): `feat_mis = 0`.
- **Full Rankings (`2,907` rows across `3` regimes)**: `score_mis = 0`, `order_mis = 0`, `max_d = 1.110e-16`.
- **Selections (`54` regime/date/budget combinations, `1,728` rows)**: `K = 16, 32, 48`, `K16 ⊂ K32 ⊂ K48`, exact prefix match against full rankings: `sel_mis = 0`.

## 4. Leakage, Regime Compatibility & Test Authenticity
- **Leakage**: `0` occurrences of `Observed_WatLevel`, `Absolute_Error`, `WatLevel`, `task17_random_selections`, or `task18_selected_wells` in `task20_aquasense_priority.py`. References to `task17_random_baseline` (`line 211`) and `task17–19` manifests (`lines 223–225`) occur strictly inside post-execution validation tests `T15` and `T19`.
- **Regimes**: Identical `161/162` eligible-well populations used across `Temporal_Holdout`, `Repeated_Grouped_Well`, and `Spatial_Cluster` per Tasks `15–19` contract; `0` held-out outcomes used; Task 19 (`Widest-Interval`) remains blocked.
- **Tests (`19/19` PASS)**: Every entry in `task20_reproducibility_tests.csv` executes a genuine assertion (`0` hard-coded `True` literals).

## 5. Manifest, Preservation & Command Execution Reconciliation
- `T20_MANIFEST_9_OF_9: True`, `SRC_OK: True`, `SCRIPT_OK: True`, `REPORT_OK: True`, `MA_OK: True`.
- All prior manifests (`task14`..`task19`) verified `True`.
- All Task 20 implementation and independent verification commands exited with code `0`.

## 6. Known Limitations & Final Verdict
1. Shared `161/162` eligible-well populations across all three regime labels (`Temporal_Holdout`, `Repeated_Grouped_Well`, `Spatial_Cluster`).
2. Equal `50/50` weights (`0.5 / 0.5`) are an un-tuned, outcome-free baseline, not an empirically optimal configuration.
3. Task 19 (`Widest-Interval`) remains blocked and excluded.

- **Verdict**: **`VERIFIED — PASS WITH LIMITATIONS`**
