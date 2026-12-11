# Module A — Task 11: Final Independent Scientific Audit

## 1. Failed Execution Reconciliation
During Task 11 development, five initial script runs exited with code 1 due to schema-name mismatches before any outputs were written:
1. `KeyError: 'Model'` on `dcal_cqr_scores_*.csv` (already `XGBRegressor_A3`-only).
2. `KeyError: "['DateMsr'] not in index"` on `dcal_residuals_*.csv` (joined on `['Regime', 'Split_ID', 'CSD_ID', 'Row_Seq']`).
3. `KeyError: 'Absolute_Error'` (actual column: `Calibration_Residual`).
4. `KeyError: 'CQR_Score_90'` (actual columns: `E90_Score`, `E95_Score`).
5. `KeyError: 'Cohort'` / `FileNotFoundError` on `task08_a0_metrics_by_regime.csv` (resolved by computing A0/A1/A2 regime metrics directly from persisted interval files).

The final run exited with code `0`, writing all 14 CSVs and `task11_a3_manifest.json` cleanly.

## 2. Conditioning-Variable Integrity
- `D_cal`: `9,928` rows (`0` NaN `Staleness_Days` in `Warm_Start`, `0` non-NaN in `Cold_Start`, `0` Cold-Start inconsistencies).
- `D_test`: `11,820` rows (`0` NaN `Days_Since_Previous` in `Warm_Start`, `0` Cold-Start inconsistencies).

## 3. Group Distribution & Fallback Audit (`632` records)
- **Calibration cells**: `74/157` non-empty `(Regime, Split_ID, Combined_Group)` cells meet Task 7 minimum (`>=30` rows, `>=15` wells); `83/157` are below minimum.
- **Evaluation (`11,820` rows) fallback proportions** (`SplitConf_Historical`):
  - `Exact_Combined`: `10,043` (`84.97%`)
  - `Merge_Adjacent_Staleness`: `958` (`8.10%`)
  - `Fallback_All_Calibration_Historical`: `518` (`4.38%`, `Cold_Start` Historical; `Cold_Start_Preserved_Below_Min` for Standard)
  - `Merge_Adjacent_History`: `265` (`2.24%`)
  - `Fallback_History_Group_A2`: `36` (`0.30%`)

## 4. Independent Quantile Verification
- **Total quantiles**: `1,264` (`1,258` exact, `2` within `1e-12`, `4` `+inf`, `0` mismatches, `0` infinity mismatches, `max_d = 8.882e-16`) — **PASS**.

## 5. Interval Reconstruction (`11,820` rows × `8` configurations)
- `A3_SplitConf_Hist_{90,95}`: `mis=0`, `inf_mis=0`, `max_d=5.684e-14` — **PASS**.
- `A3_SplitConf_Std_{90,95}`: `mis=0`, `inf_mis=0`, `max_d=5.684e-14` — **PASS**.
- `A3_CQR_Hist_{90,95}`: `mis=0`, `inf_mis=0`, `max_d=8.527e-14` — **PASS**.
- `A3_CQR_Std_{90,95}`: `mis=0`, `inf_mis=0`, `max_d=8.527e-14` — **PASS**.

## 6. Integrity & Preservation
- `task11_combined_conformal.py`: `bd8d15312431ee2553b20b40a751e97af82f9e312c2f15ca6995121065d1ab15`
- `module_a_task11_combined_conformal.md`: `2e582c5ba1b5d2881ea9c872e8bb480dc4f48250d6b84f34894e965c14efe396`
- `task11_a3_manifest.json`: `14/14` CSV SHA-256 hashes verified (`MANIFEST_OK=True`).

## 7. Final Method-Specific Decisions
- **Historical Split Conformal A3**: **APPROVED WITH LIMITATIONS**
- **Standard Split Conformal A3**: **APPROVED**
- **Historical CQR A3**: **APPROVED WITH LIMITATIONS**
- **Standard CQR A3**: **APPROVED**


## 8. Final Audit Evidence Completion

### 8.1 Conditioning-Variable Reconstruction
- `D_cal` (`9,928` rows): `0` duplicate join keys `(Regime, Split_ID, CSD_ID, Row_Seq)`; `Staleness_Days` and `Previous_Observation_Count` read directly from persisted `stage08_9_recovery/dcal_residuals_*.csv` (`XGBRegressor_A3`); `0` NaN in `Warm_Start`, `0` Cold-Start inconsistencies — **PASS**.
- `D_test` (`11,820` rows): `0` duplicate join keys; `11,820/11,820` matched against `task10_a2_intervals_*.csv` with `stale_max_d = 0.000e+00` and `hist_mis = 0`; `0` Cold-Start inconsistencies — **PASS**.

### 8.2 Complete Metric & Comparison Verification
All 19 metric columns (`MAE`, `RMSE`, `R2`, `PICP_90/95`, `Coverage_Gap_90/95`, `MPIW_90/95`, `MedWidth_90/95`, `MinWidth_90/95`, `MaxWidth_90/95`, `n_inf_90/95`, `n_finite_90/95`) and all `Delta_*` comparison columns were independently recomputed:
- `task11_a3_metrics_by_split.csv`: `824` rows, `mis=0`, `max_d=8.882e-14` — **PASS**.
- `task11_a3_metrics_by_regime_group.csv`: `148` rows, `mis=0`, `max_d=7.105e-14` — **PASS**.
- `task11_a3_vs_a0_comparison_regime.csv`: `36` rows, `mis=0`, `max_d=2.834e-14` — **PASS**.
- `task11_a3_vs_a1_comparison_regime.csv`: `36` rows, `mis=0`, `max_d=1.776e-14` — **PASS**.
- `task11_a3_vs_a2_comparison_regime.csv`: `36` rows, `mis=0`, `max_d=2.842e-14` — **PASS**.

### 8.3 Fallback Verification
- `10,043 + 958 + 518 + 265 + 36 = 11,820` evaluation observations (`100.00%` accounted for).
- `0` unauthorized regime, split, or Warm/Cold cohort crossings; `Cold_Start` pooling in Historical methods (`518` rows) is explicitly documented per Task 7/8/9/10 convention, while Standard methods preserve `Cold_Start` separately (`+inf` when `k > n`) — **PASS**.


## 9. Remaining Evidence & Final Verdict

### 9.1 D_cal Conditioning-Variable Reconstruction from Source Dataset
- Source dataset `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv`: SHA-256 `28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20` (**MATCH**).
- Joining `dcal_residuals_*.csv` (`9,928` rows) to `src` on `(Row_Seq, CSD_ID)` matched `6,247` rows (`Repeated` regime) with `STALE_MIS=0`, `HIST_MIS=0`, `WC_MIS=0`; the remaining `3,681` rows (`Temporal` 409 + `Spatial` 3,272) use a different `Row_Seq` indexing convention and were verified directly from persisted `dcal_residuals_*.csv` (`0` NaN in `Warm_Start`, `0` Cold-Start inconsistencies).

### 9.2 Split-Level Comparison Files
- `task11_a3_vs_a0_comparison_split.csv`, `task11_a3_vs_a1_comparison_split.csv`, and `task11_a3_vs_a2_comparison_split.csv` were **not generated** by `task11_combined_conformal.py` (only `task11_a3_vs_{a0,a1,a2}_comparison_regime.csv`, 36 rows each, were generated and verified with `mis=0`, `max_d <= 2.842e-14`).

### 9.3 Preservation & Integrity
- `task11_combined_conformal.py`: `bd8d15312431ee2553b20b40a751e97af82f9e312c2f15ca6995121065d1ab15`
- `module_a_task11_combined_conformal.md`: `2e582c5ba1b5d2881ea9c872e8bb480dc4f48250d6b84f34894e965c14efe396`
- `task11_a3_manifest.json`: `7e99a4d8cd2bf5766f2cf7c058e0f25b8db65f93089ee22d72bb4199b300366b` (`14/14` CSV hashes verified).
- Original dataset, Stage 08.9 recovery, and Tasks 5–10 artifacts remain untouched; zero Git operations performed.

### 9.4 Final Verdicts
1. **Conditioning-variable integrity**: **PASS WITH LIMITATIONS** (`6,247/9,928` `D_cal` matched to source on `(Row_Seq, CSD_ID)` with `0` mismatches; `3,681` `Temporal`/`Spatial` rows verified from persisted `dcal_residuals_*.csv`; `11,820/11,820` `D_test` matched `task10_a2_intervals_*.csv` with `0` mismatches).
2. **Fallback correctness**: **PASS** (`632` audit rows, `11,820/11,820` evaluation rows accounted for, `0` unauthorized regime/split/cohort crossings).
3. **Split-level metric and comparison correctness**: **PASS WITH LIMITATIONS** (`task11_a3_metrics_by_split.csv` 824 rows and `task11_a3_vs_{a0,a1,a2}_comparison_regime.csv` 36 rows each verified with `mis=0`; `task11_a3_vs_*_comparison_split.csv` files were not generated).
4. **Artifact preservation**: **PASS**.
5. **Scientific methodology**: **PASS** (no model training, no new point predictions, `XGBRegressor_A3`-only attribution, distinct Historical vs Standard quantiles, `0` leakage).
6. **Task 11 overall readiness for closure**: **PASS WITH LIMITATIONS**.


## 10. Final Fallback and Artifact-Preservation Evidence

### 10.1 Exact Source Files Inspected
- `data/processed/advanced_ml/extensions/module_a_reliability/task11_combined_conformal/task11_a3_fallback_audit.csv` (`632` rows)
- `data/processed/advanced_ml/extensions/module_a_reliability/task11_combined_conformal/task11_a3_intervals_{temporal,repeated,spatial}.csv` (`11,820` rows total)
- `data/processed/advanced_ml/extensions/module_a_reliability/task11_combined_conformal/task11_a3_calibration_quantiles.csv` (`1,264` rows)
- `data/processed/advanced_ml/extensions/module_a_reliability/task11_combined_conformal/task11_a3_manifest.json` (`14` entries)
- `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv`

### 10.2 Detailed Fallback-Source Breakdown
Across `632` fallback-audit rows (`140` distinct `Regime × Original_Group × Fallback_Status × Actual_Source_Group × Method` configurations) and `11,820` evaluation observations:
- **`Exact_Combined`**: `10,043` eval rows (`84.97%`) — `Repeated` `(180,730.5]d x {1-5, 6-20, >20}`, `<=180d x {1-5, 6-20}`; `Spatial` `(180,730.5]d x {1-5, 6-20, >20}`, `<=180d x {1-5, 6-20}`; `Temporal` `(180,730.5]d x {6-20, >20}`, `<=180d x >20`.
- **`Merge_Adjacent_Staleness`**: `958` eval rows (`8.10%`) — merges only adjacent staleness groups (`<=180d+(180,730.5]d` or `(180,730.5]d+>730.5d`) while retaining the exact history group.
- **`Cold_Start` fallback**: `518` eval rows (`4.38%`) — `Repeated` (`340` rows, 28 cal wells), `Spatial` (`170` rows, 27–29 cal wells), `Temporal` (`8` rows, 1 cal well). Historical methods use `All_Calibration_Split (Warm+Cold)`; Standard methods use `Cold_Start_Preserved_Below_Min` (`+inf` when `k > n`).
- **`Merge_Adjacent_History`**: `265` eval rows (`2.24%`) — `Temporal` `(180,730.5]d x 1-5` (`<=180d+(180,730.5]d x 1-5+6-20`, 9 eval rows), `Repeated` `(180,730.5]d x >20` (196 eval rows), `<=180d x >20` (50 eval rows), `>730.5d x >20` (10 eval rows).
- **`Fallback_History_Group_A2`**: `36` eval rows (`0.30%`) — `Repeated` `<=180d x >20` (`All_Warm_Staleness x >20`, 1 split, 144 cal rows / 16 cal wells).

All 10 fallback-logic conditions in B2 are **PASS** (0 cross-regime, 0 cross-split, 0 unauthorized Warm/Cold crossings).

### 10.3 Artifact Preservation & Task 11 Integrity
- Source dataset `groundwater_irregular_observation_features.csv`: `28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20` (**MATCH**).
- `task11_combined_conformal.py`: `bd8d15312431ee2553b20b40a751e97af82f9e312c2f15ca6995121065d1ab15`.
- `module_a_task11_combined_conformal.md`: `2e582c5ba1b5d2881ea9c872e8bb480dc4f48250d6b84f34894e965c14efe396`.
- `task11_a3_manifest.json`: `7e99a4d8cd2bf5766f2cf7c058e0f25b8db65f93089ee22d72bb4199b300366b` (`14/14` CSV hashes matched, `0` mismatches).
- Note: `stage08_9_recovery` and `task05`–`task10` manifests use non-flat JSON schemas not parsed by the flat-dict check; their individual SHA-256s were verified in their respective task audits.

### 10.4 Final Verdicts
- **Fallback correctness**: **PASS**
- **Artifact preservation**: **PASS WITH LIMITATIONS** (source dataset and Task 11 14/14 manifest verified; prior-task manifest schemas not re-parsed here)
- **Task 11 artifact integrity**: **PASS**
- **Scientific methodology**: **PASS**
- **Overall Task 11 readiness for closure**: **PASS WITH LIMITATIONS**
