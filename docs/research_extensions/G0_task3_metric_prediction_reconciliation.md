# G0 Task 3: Baseline Metric and Prediction Reconciliation

**Audit Date**: 2026-12-07  
**Workspace**: `c:/Users/athar/OneDrive/Desktop/EDI Project`  
**Audit Scope**: Strictly read-only reconciliation of persisted row-level predictions, conformal intervals, aggregate metric CSVs, XAI tables, and stage documentation across Stages `08.5`–`08.10` (`Stage 1`, `Stage 2`, `Stage 3`), keeping `WatLevel` (`ft`) vs. `Delta_h` (`ft`) vs. AMDFE strictly separated.

---

## 1. Executive Summary

- **Stages Reconciled**: **8 evaluation/audit stages** (`08.5`, `08.6`, `08.7`, `08.8`, `08.9`, `08.10 Stage 1`, `08.10 Stage 2`, `08.10 Stage 3`), spanning **119 non-PNG baseline artifacts** (plus 19 PNGs in `xai/`) verified against persisted schemas and SHA-256 checksums.
- **Evidence-Grade Tally (`18` metric/artifact groups in Section 7)**: **`6 Grade A`**, **`6 Grade B`**, **`3 Grade C`**, and **`3 Grade D`** (where `Grade B` denotes internally consistent aggregate/snapshot artifacts that are **not** independently reproduced from row-level predictions).
- **Independently Verified from Persisted Row-Level Predictions (`Grade A`)**:
  - **Stage `08.5`**: **54 / 63** metric rows (`18` temporal & unseen-well test CSVs across `Model_A/B/C` x `RF/XGB/LGBM` x Overall/Warm/Cold) recompute with `max |ΔMAE| = 4.82e-07`, `max |ΔRMSE| = 5.90e-07`, `max |ΔR²| = 1.12e-08`.
  - **Stage `08.9`**: All **24 x 22** evaluation metric cells in `uncertainty_metrics_summary.csv` and `cqr_benchmark_comparison.csv` (plus `spatial_uncertainty_analysis.csv`, `warm_vs_cold_uncertainty.csv`, and `N = 11,632` `reliability/*.csv`) recompute from `prediction_intervals_{temporal,repeated,spatial}.csv` (`11,820` total rows) within `max |diff| = 4.94e-05`.
  - **Stage `08.10` Stage 2 Cold-Start RRPI**: All `170` cold-start RRPI scores recompute identically (`max |diff| = 0.0`).
  - **Stage `08.10` Stage 3 Temporal (`N=180` Warm_Start)**: Point metrics (`RF`, `XGB`, `LGBM`) reconcile to `<= 4.9e-05`, and `90%` Conformal PICP/MPIW (verified LightGBM-only, width `9.5677`) reconcile to `<= 4.0e-05`.
- **Aggregate-Only / Unreproducible Without Re-Execution (`Grade B` / `Grade C`)**:
  - **Zero row-level predictions** exist for `08.5` `Temporal_Validation` (`9/63` rows, `Grade C`), `08.6` (`Grade B`), `08.7` (`Grade B`), `08.10` Stage 2 supervised `Delta_h` (`Grade B`), and `08.10` Stage 3 repeated/spatial (`Grade B`, misnamed `*_predictions_*.csv`).
  - **Zero raw calibration residual vectors (`D_cal`)** exist for `08.9` or `08.10` Stage 3, and **zero raw TreeSHAP vectors** exist for `08.8` (`Layer B` `11,632`-row additivity = `Grade C`).
- **Discredited / Contradicted Artifacts (`Grade D`)**:
  - **`stage2_model_summary.csv`** (3 hardcoded rows) and **`stage2/{README,walkthrough}.md` Section 2.A/2.B** directly contradict computed Stage 2 CSVs.
  - **`stage3/{README,walkthrough}.md` L91–94** hardcode `S1`–`S4` scenario means that directly contradict `stage3_scenario_stress_testing.csv`.
  - **`08.6` `single_split_vs_repeated_audit.csv`** misattributes `08.6`'s `783`-row sorted Seed-42 metrics as `Phase_08_5_Seed_42_*` (up to `+5.177 ft` MAE / `+0.1856` R² discrepancy vs. true `08.5` `778`-row unsorted Seed-42).

---

## 2. Audit Scope and Read-Only Constraints

- **Audit Date**: `2026-12-07`
- **Read-Only Preservation**: No existing Python scripts, datasets, predictions, metric CSVs, configurations, or markdown reports were modified, renamed, or deleted. Zero models were trained or re-executed, zero SHAP values were recomputed, zero packages were installed, and no git commits or pushes were made. Only this single report (`docs/research_extensions/G0_task3_metric_prediction_reconciliation.md`) was added for G0 Task 3.
- **Methodology**: Persisted prediction and interval CSVs were loaded read-only into memory in Python to recalculate `MAE`, `RMSE`, `R²`, `Mean_Error`, `MedAE`, `P90_AE`, `P95_AE`, `PICP`, `CovDev`, `MPIW`, `MedWidth`, RRPI scores, and subgroup aggregations, and compared against persisted summary CSVs and documentation. Missing artifacts were **never** fabricated.
- **Target & Framework Separation**: `WatLevel` (`ft`, Stages `08.5`–`08.9`), `Delta_h = Previous_WatLevel - WatLevel` (`ft`, Stage `08.10`), and AMDFE (`ml/amdfe/`) are kept strictly distinct.

---

## 3. Metric-to-Artifact Mapping

| Metric Group | Stage & Experiment | Feature Config | Regime | Model(s) | Seed(s) | Source CSV & Exact Rows | Verification Classification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Temporal Test & Unseen Test (`MAE, RMSE, R², Mean_Err, MedAE, P90, P95`) | `08.5` Observation-Aware | `Model_A` (8), `Model_B` (20), `Model_C` (24) | Temporal Test (`188`), Unseen Test (`778`), Warm/Cold | RF, XGB, LGBM | `42` | `observation_aware_ml/observation_aware_model_results.csv` (`R3–5,7–9,11–13,15–17,19–21,23–25,27–29,31–33,35–64`) vs. `predictions/*.csv` (`54` rows) | **Independently verifiable from row-level predictions** |
| Temporal Validation (`MAE, RMSE, R², ...`) | `08.5` Observation-Aware | `Model_A`, `Model_B`, `Model_C` | Temporal Val (`2020–2022`, `409` rows) | RF, XGB, LGBM | `42` | `observation_aware_ml/observation_aware_model_results.csv` (`R2,6,10,14,18,22,26,30,34`) & `temporal_results.csv` (`9` rows) | **Not verifiable from row-level preds** (aggregate-only; val preds missing) |
| Feature Importance (`Gini / Gain / Splits`) | `08.5` Observation-Aware | `Model_A`, `Model_B`, `Model_C` | Temporal only | RF, XGB, LGBM | `42` | `observation_aware_ml/feature_importance.csv` (`156` rows); `observation_aware_ml/README.md` (`L93`) | **Aggregate-only CSV** (README `L93` contradicts CSV; Unseen FI missing) |
| Repeated Grouped-Well & Spatial Cluster (`R², MAE, RMSE, ...`) | `08.6` Generalization | `Model_A`, `Model_B`, `Model_C` | Repeated (`10` seeds), Spatial (`5` folds), Warm/Cold | RF, XGB, LGBM | `[42..909]` / `42` | `repeated_validation/{repeated_holdout_raw_runs.csv [270r], spatial_cluster_raw_runs.csv [135r], *_summary.csv [27r], paired_*.csv [27r]}` | **Aggregate-only CSV** (no row-level predictions persisted) |
| Seed-42 vs. 10-Seed Audit | `08.6` Generalization | `Model_A`, `Model_B`, `Model_C` | Repeated Seed `42` vs `10`-seed | RF, XGB, LGBM | `42` vs `[42..909]` | `repeated_validation/single_split_vs_repeated_audit.csv` (`27` rows; `R2–28`) | **Documentation/label misattribution** (`08.6` 783r labeled `Phase_08_5`) |
| Nested Feature Ablation (`A0`–`A4`) | `08.7` Ablation | `A0` (2)–`A4` (24) | Repeated (`10` seeds), Spatial (`5` folds) | RF, XGB, LGBM | `[42..909]` / `42` | `ablation/{ablation_raw_runs.csv [450r], spatial_ablation_raw_runs.csv [225r], *_summary.csv [45r], paired_ablation_comparison.csv [36r], phase_08_6_replication_audit.csv [6r]}` | **Aggregate-only CSV** (reconciles internally & vs `08.6`; no row preds) |
| Global, Warm/Cold, Spatial, Local SHAP & Audits | `08.8` XAI | `FEATURES_A3` (20); Seed 42 `RF A3` / `XGB A4` | Repeated (`10` seeds), Spatial (`5` folds) | XGB (primary), RF (Seed 42) | `[42..909]` / `42` | `xai/{global,warm_start,cold_start,comparisons,spatial,local,validation}/*.csv`, `local/xai_local_explanations.json` | **Aggregate-only CSV / JSON** (internal identities hold; raw SHAP tensor missing) |
| `11,632`-Row TreeSHAP Additivity (`Layer B`) | `08.8` XAI | `FEATURES_A3` (20) | Pooled Repeated + Spatial (`11,632`) | XGBoost A3 | `[42..909]` / `42` | `xai/validation/leakage_validation_report.csv` (`Layer B`); `xai/{README,walkthrough}.md` (`L44–60`) | **Not verifiable** (no raw SHAP or prediction vectors saved; `src/08_8` `L1229` drift) |
| Point & Conformal / CQR UQ (`PICP, CovDev, MPIW, MedWidth, MAE, RMSE, MedAE, P90/P95, Mean_Error`) | `08.9` Uncertainty | `FEATURES_A3` (20); `ENV` (8) | Temporal (`188`), Repeated (`7,788`), Spatial (`3,844`), Warm/Cold | XGB A3 + RF A3 (disagree) + CQR XGB (`Model` col absent) | `42` / `[42..909]` | `uncertainty/intervals/prediction_intervals_{temporal,repeated,spatial}.csv` vs `evaluations/*.csv` (`24r/8r/6r`) & `reliability/*.csv` (`18r/10r`) | **Independently verifiable from row-level predictions** (`24x22` + reliability `11,632`) |
| Conformal Calibration Quantiles (`Q90/Q95, Cal_MAE`) | `08.9` Uncertainty | `FEATURES_A3` (20) | Repeated (`10` seeds), Spatial (`5` folds) | XGB A3 + CQR XGB | `[42..909]` / `42` | `uncertainty/calibration/conformal_calibration_summary.csv` (`15` rows; `R2–16`) | **Aggregate-only CSV** (half-widths match intervals; `Temporal_Holdout` omitted; `D_cal` residuals missing) |
| Recharge Dataset & Split Audits | `08.10` Stage 1 | `51` cols (`Stage 08.4` + weather + `Delta_h` + `Spatial_Cluster`) | Temporal, Repeated, Spatial | None | `42`, `[42..909]` | `recharge/stage1/groundwater_recharge_response_stage1.csv` (`3,844r`) vs `stage1_{data_audit,temporal_split_feasibility,spatial_split_feasibility}.csv` | **Independently verifiable from row-level dataset** (`49` vs `51` col typo in `README`) |
| Cold-Start RRPI (`0–100`) | `08.10` Stage 2 | 8 RRPI hydro-climatic features | Cold-Start (`170` rows) vs `2000–2019` ref (`3,247`) | None (uncalibrated diagnostic) | N/A | `recharge/stage2/stage2_rrpi_cold_start.csv` (`170r`) vs `stage2_rrpi_reference_population.csv` (`8r`) & `stage1` | **Independently verifiable from row-level data** (`0.0` diff) |
| Computed Recharge `Delta_h` Ablation & Multi-Regime Metrics | `08.10` Stage 2 | `SET_0`–`SET_5`, `P_*`, `BASE..FULL_INTERVAL` | Temporal (`180`), Repeated (`165` wells), Spatial (`5` folds) | RF (400), XGB (500), LGBM (500) | `42` / `[42..909]` | `recharge/stage2/stage2_{temporal,repeated_grouped,spatial}_results.csv`, `*_ablation.csv`, `stage2_extreme_delta_h_robustness.csv` | **Aggregate-only CSV** (internally consistent; zero supervised row preds saved) |
| Stage 2 Summary & Section 2.A/2.B Tables | `08.10` Stage 2 | `SET_0`–`SET_5`, `BASE..FULL_INTERVAL` | Temporal, Repeated, Spatial | RF, XGB, LGBM | Hardcoded | `recharge/stage2/stage2_model_summary.csv` (`R2–4`); `stage2/{README,walkthrough}.md` (`L46–62`) | **Documentation-or-hardcoded contradiction** (contradicts computed Stage 2 CSVs) |
| Temporal Recharge `Delta_h` & `90%` Conformal UQ | `08.10` Stage 3 | `SET_4` (23) | Temporal Test (`180` Warm_Start only) | RF (200), XGB (200), LGBM (200) | `42` | `recharge/stage3/stage3_response_predictions_temporal.csv` (`180r`) vs `stage3_model_summary.csv` (`R2–4`) & `stage3_uncertainty_test_evaluation.csv` (`R10–13`) | **Independently verifiable from row-level predictions** (`Lower_90/Upper_90` LightGBM-only, unlabeled) |
| Repeated & Spatial Recharge Metrics (`MAE, RMSE, R²`) | `08.10` Stage 3 | `SET_4` (23) | Repeated (`10` seeds, `165` wells), Spatial (`5` folds) | RF (200), XGB (200), LGBM (200) | `[42..909]` / `42` | `recharge/stage3/stage3_response_predictions_{repeated [30r], spatial [15r]}.csv` vs `stage3_model_summary.csv` (`R5–10`) | **Aggregate-only CSV** (misnamed `*_predictions_*`; no row preds) |
| RF/XGB Temporal UQ, Calibration Cutoffs, SHAP & Decision Matrix | `08.10` Stage 3 | `SET_4` (23) | Temporal Cal (`408`) / Test (`180`) / Latest (`170` wells) | RF, XGB, LGBM | `42` | `stage3_uncertainty_calibration.csv` (`3r`), `stage3_uncertainty_test_evaluation.csv` (`R2–9`), `stage3_decision_support_matrix.csv` (`170r`), `stage3_shap_*.csv` | **Aggregate-only / Snapshot CSV** (no `D_cal` residuals, no RF/XGB row bounds) |
| Scenario Stress-Testing Cohort Means (`S1`–`S4`) | `08.10` Stage 3 | `SET_4` (23) | Synthetic `S1`–`S4` x `170` wells (`680` rows) | LGBM (200) | `42` | `stage3_scenario_stress_testing.csv` (`680r`) vs `stage3/{README,walkthrough}.md` (`L91–94`) | **Documentation-or-hardcoded contradiction** (README `L91–94` contradicts `680`-row CSV) |

---

## 4. Stage-Wise Reconciliation

### 4.1 Stage `08.5`: Observation-Aware ML (`data/processed/advanced_ml/observation_aware_ml/`)
- **Row-Level Predictions (`18` CSVs in `predictions/`)**: `9` temporal files (`188` rows across **`117` unique wells total**: **`180` Warm rows across `115` unique warm wells** and **`8` Cold rows across `8` unique cold wells**, with an exact set intersection of **`6` overlapping wells** [`402854099213803`, `403226099345801`, `403248099315201`, `403316099192301`, `403316099202901`, `G-187841Deep`] having both cold-start and subsequent warm-start observations in `2023–2024`, so `115 + 8 - 6 = 117`; `1` legitimate same-date pair `403248099315201` on `2024-04-17`) and `9` unseen-well files (`778` rows across **`34` unique wells**: **`744` Warm rows across `34` warm wells** and **`34` Cold rows across `34` cold wells**, **`34` overlapping wells**; `3` legitimate same-date pairs). Zero missing predictions and zero exact duplicate rows.
- **Reconciled vs. Unreconciled**: **54 / 63** rows in `observation_aware_model_results.csv` match in-memory recalculation (`<= 3.80e-06`). The remaining **9 / 63** rows (`Temporal_Validation`, `N=409`, CSV lines `2, 6, 10, 14, 18, 22, 26, 30, 34`) have **no prediction CSVs** on disk. `temporal_results.csv` (18r), `unseen_well_results.csv` (9r), `warm_start_results.csv` (18r), and `cold_start_results.csv` (18r) are exact subsets of `observation_aware_model_results.csv`; `warm_vs_cold_analysis.csv` and `model_comparison_summary.csv` reconcile within `1e-12`.
- **Doc & Schema Conflicts**: `feature_importance.csv` (`156` rows) covers `Temporal` only; `observation_aware_ml/README.md` `L93` cites `Previous_WatLevel (58.4–65.9%)`, `Rolling_Mean_3 (18.1–19.7%)`, `Historical_Mean (8.9–11.5%)`, which contradicts XGBoost (`Historical_Max` #1 at `38.08%/40.42%`) and LightGBM (raw split counts summing to `15,000`, `LatDD` #1 at `11.61%/11.41%`); `README.md` `L89` attributes Overall (`778`-row) ranges (`R² 0.78–0.81 -> 0.92–0.99`, `MAE 12.75–14.53 -> 2.79–5.39 ft`) to Warm-Start (`744`-row actual ranges: `0.786–0.812 -> 0.930–0.995`, `12.76–14.59 -> 2.38–5.03 ft`).

### 4.2 Stage `08.6`: Repeated Grouped-Well & Spatial Validation (`data/processed/advanced_ml/repeated_validation/`)
- **Aggregate-Only Status**: Zero row-level predictions persisted; Temporal Continuity benchmark printed to console only (no CSV).
- **Internal Arithmetic**: `repeated_holdout_raw_runs.csv` (`270` rows: `10` seeds x `3` configs x `3` models x `3` regimes; test counts `685–867`, Seed `42` = `783` rows = `749` warm + `34` cold) aggregates cleanly to `repeated_holdout_summary.csv` (`27` rows, `max |diff| = 5.00e-05`) and `paired_configuration_comparison.csv` (`27` rows, `max |diff| = 4.89e-04`). `spatial_cluster_raw_runs.csv` (`135` rows: `5` folds x `3` configs x `3` models x `3` regimes; cluster counts `648/759/860/806/771 = 3,844`, cold `33/27/36/37/37 = 170`) aggregates cleanly to `spatial_cluster_summary.csv` (`27` rows, `max |diff| = 5.00e-05`) and equals `spatial_warm_vs_cold_analysis.csv` (`135` rows, `0.0` diff).
- **Discrepancies**: `warm_vs_cold_repeated_analysis.csv` is byte-identical (`fab401cc...`) to `repeated_holdout_summary.csv`; `single_split_vs_repeated_audit.csv` mislabels `08.6` Seed-42 (`783` rows) as `Phase_08_5_Seed_42_*`; `README.md` `L21, L35` cites `9` leakage checks vs `10` rows in `leakage_validation_report.csv`.

### 4.3 Stage `08.7`: Nested Feature Ablation (`data/processed/advanced_ml/ablation/`)
- **Aggregate-Only & Cross-Stage Replication**: Zero row-level predictions persisted. `ablation_raw_runs.csv` (`450` rows = `150` fits x `3` regimes) and `spatial_ablation_raw_runs.csv` (`225` rows = `75` fits x `3` regimes; total `675` raw rows across `225` fits) aggregate cleanly to `ablation_summary.csv` (`45r`), `spatial_ablation_summary.csv` (`45r`, `max |diff| = 5.00e-05`), and `paired_ablation_comparison.csv` (`36r`, `max |diff| = 4.98e-04`). Cross-stage matching of `A2/A3/A4` against `08.6` `Model_A/B/C` across all `270` repeated and `135` spatial rows holds to `max |ΔMAE| = 7.11e-15` and `max |ΔR²| = 6.94e-16`, confirming `phase_08_6_replication_audit.csv`. `ablation/README.md` `L33` cites `10` leakage checks vs `11` rows in `leakage_validation_report.csv`.

### 4.4 Stage `08.8`: Explainable AI / SHAP (`data/processed/advanced_ml/xai/`)
- **Internal Consistency**: `xai_global_feature_importance.csv` (`20` rows, Mean `|SHAP|` sum `63.3864`) sums cleanly into `xai_grouped_feature_importance.csv` (`4` rows: `Observation_History` `52.1867` [`82.33%`], `Geography` `6.6018` [`10.42%`], `Topography` `3.4674` [`5.47%`], `Climate` `1.1305` [`1.79%`]). `(7448*Warm + 340*Cold)/7788 == Global` holds within `5.69e-05`. `xai_prediction_reproduction_audit.csv` (`15` splits, `11,632` rows) matches `08.6` raw XGBoost `Model_B` MAEs within `4.95e-07`, and `xai_spatial_held_out_attribution.csv` (`170` wells, `3,844` rows) matches `08.6` spatial cluster MAEs within `9.9e-05` ft.
- **Unverified & Drifted Items**: Raw SHAP vectors are not saved, so `Layer B` additivity (`0.00036621 ft`, `1,050/11,632 > 1e-4`, `0 > 1e-3`) cannot be independently recalculated. `src/08_8:L1229` still claims `< 1e-4 ft` while `xai/{README,walkthrough}.md` were edited to `< 1e-3 ft`; `xai_prediction_reproduction_audit.csv` has 5 post-run columns absent from `src/08_8`; `model_to_model_attribution_comparison.csv` uses Seed `42` only (`783` rows, omits LightGBM); `xai_dependence_summary.csv` uses a `2,500`-row Warm_Start subsample vs `7,448`/`7,788` rows in `xai_physical_consistency_audit.csv`; and `Layer J` counts `25` top-level `08.5`–`08.7` CSVs (excluding `18` files in `08.5/predictions/`).

### 4.5 Stage `08.9`: Uncertainty Quantification (`data/processed/advanced_ml/uncertainty/`)
- **Row-Level Intervals (`11,820` total rows)**: `prediction_intervals_temporal.csv` (`188` rows, `117` wells, `180` Warm / `8` Cold), `prediction_intervals_repeated.csv` (`7,788` rows, `149` wells, `7,448` Warm / `340` Cold), and `prediction_intervals_spatial.csv` (`3,844` rows, `170` wells, `3,674` Warm / `170` Cold). Zero duplicate rows; `|Absolute_Error - |Observed - Predicted|| <= 5.71e-14`; `|(Upper - Lower) - Interval_Width| <= 8.53e-14`; `0` Split Conformal bound inversions; CQR raw 90% quantile crossings: Temporal=`0`, Repeated=`8`, **Spatial=`32`** (`95%`: `0` everywhere).
- **Calibration & Residual Gaps**: `conformal_calibration_summary.csv` (`15` rows) covers only `Repeated_Grouped_Well` (`10` seeds) and `Spatial_Cluster` (`5` folds), **omitting `Temporal_Holdout`** entirely. The temporal conformal quantiles are **not** persisted as calibration records; the values `Q90_Warm ≈ 5.977103`, `Q95_Warm ≈ 6.928353`, `Q90_Cold ≈ 5.911561`, and `Q95_Cold ≈ 6.928353` (reflecting the `n_cal=409` pooled fallback in `src/08_9_uncertainty_quantification.py:L419–428`) are **inferred estimates** computed from `prediction_intervals_temporal.csv` interval half-widths `(Upper - Lower) / 2` rather than independently verified calibration records. `Q90_Cold == Q95_Cold` occurs in all `10` repeated seeds (`Cal_Cold_Obs=28`) and `4/5` spatial clusters (`Cal_Cold_Obs=27–28`) due to finite-sample `ceil((n+1)*(1-alpha))/n` hitting the sample maximum for `n <= 28`. Calibration-set (`D_cal`) per-row nonconformity residuals are not persisted anywhere and cannot be reconstructed. `final_post_execution_audit.csv` line `29` also has unquoted commas in `Notes` (10 CSV fields instead of 8).

### 4.6 Stage `08.10` (Stages 1, 2, 3: `data/processed/advanced_ml/recharge/`)
- **Stage 1 (`stage1/`)**: `groundwater_recharge_response_stage1.csv` (`3,844` rows x `51` cols, `170` wells, `3,674` Warm across `165` wells, `170` Cold with `Delta_h = NaN`) reconciles 100% with `stage1_data_audit.csv`, `stage1_temporal_split_feasibility.csv`, and `stage1_spatial_split_feasibility.csv` (minor `49` vs `51` col typo in `stage1/README.md:L1208`).
- **Stage 2 (`stage2/`)**: Zero supervised `Delta_h` row-level predictions saved. Computed CSVs (`stage2_temporal_results.csv`, `stage2_repeated_grouped_results.csv`, `stage2_spatial_results.csv`, `stage2_*_ablation.csv`, `stage2_extreme_delta_h_robustness.csv`) are internally consistent, and Cold-Start RRPI (`170` rows) recomputes with `0.0` diff. **CRITICAL**: `stage2_model_summary.csv` (`3` hardcoded rows) and `stage2/{README,walkthrough}.md` Section 2.A/2.B contradict computed Stage 2 CSVs (`Grade D`).
- **Stage 3 (`stage3/`)**: `stage3_response_predictions_temporal.csv` (`180` Warm_Start rows, `115` wells, `8` Cold_Start rows omitted) reconciles point metrics (`RF/XGB/LGBM`) to `<= 4.9e-05` and LightGBM `90%` Conformal coverage/width (`9.5677`) to `<= 4.0e-05` (`Lower_90/Upper_90` lack a `LightGBM` label). `stage3_response_predictions_{repeated,spatial}.csv` (`30r` / `15r`) contain aggregate metrics only and reconcile to `stage3_model_summary.csv` (`Sample_Count` truncated via `int(mean)`: `748` vs `748.20`, `734` vs `734.80`). `stage3_decision_support_matrix.csv` (`170` wells) and `stage3_shap_*.csv` match `stage3/README.md`, **but** `stage3/{README,walkthrough}.md:L91–94` hardcode `S1`–`S4` scenario means contradicting `stage3_scenario_stress_testing.csv` (`Grade D`).

---

## 5. Independently Recalculated Metrics and Tolerances

### 5.1 Stage `08.5` Recalculation (`observation_aware_ml/predictions/*.csv` vs. `observation_aware_model_results.csv`)
| Subset / Coverage | Matched Rows | Unmatched Rows | `max |ΔSample|` | `max |ΔMAE|` | `max |ΔRMSE|` | `max |ΔR²|` | `max |ΔMean_Err|` | `max |ΔMedAE|` | `max |ΔP90|` | `max |ΔP95|` |
| :--- | :---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Temporal Test (`188`), Unseen Test (`778`), Warm/Cold** | `54 / 63` | `0` (in test) | `0` | `4.82e-07` | `5.90e-07` | `1.12e-08` | `4.63e-07` | `1.60e-06` | `2.92e-06` | `3.80e-06` |
| **Temporal Validation (`2020–2022`, `409` rows)** | `0 / 9` | `9 / 63` (`R2,6,10,14,18,22,26,30,34`) | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A |

### 5.2 Stage `08.9` Recalculation (`prediction_intervals_*.csv` vs. `evaluations/*.csv` & `reliability/*.csv`)
- **Evaluation CSVs (`24` rows x `22` metrics across `uncertainty_metrics_summary.csv` & `cqr_benchmark_comparison.csv`)**: Exact agreement across all 528 cells with **`max |diff| = 4.936e-05`** (4-decimal rounding). `Mean_Error = mean(y_pred - y_true)`.
- **Reliability & Applicability (`reliability_evidence_summary.csv` `18r`, `applicability_extrapolation_audit.csv` `10r`)**: Recomputed over **Pooled Repeated + Spatial ONLY (`N = 11,632 = 7,788 + 3,844`; `Days_Since_Previous` `N = 11,122`)**, excluding Temporal (`188`); matches all bin counts, MAE, MedAE, Mean Width, and Coverage to 4 decimals.
- **Recalculated Point `R²` from `08.9` Interval CSVs (Omitted from `uncertainty_metrics_summary.csv`)**:

| Regime / Cohort (`08.9`) | `N` | Recalculated `R²` | Persisted `MAE` (ft) | Persisted `Conformal_PICP_90` | Persisted `Conformal_MPIW_90` (ft) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Temporal (`2023–2024`) Overall / Warm / Cold** | `188 / 180 / 8` | `0.9989 / 0.9990 / 0.9829` | `1.5444 / 1.4822 / 2.9448` | `0.9734 / 0.9778 / 0.8750` | `11.9486 / 11.9542 / 11.8231` |
| **Repeated (`10` Seeds) Overall / Warm / Cold** | `7,788 / 7,448 / 340` | `0.9795 / 0.9827 / 0.8919` *(per-seed `0.8077–0.9973`)* | `4.1423 / 3.7602 / 12.5145` | `0.8659 / 0.8622 / 0.9471` | `18.1454 / 14.1115 / 106.5104` |
| **Spatial (`5` Folds) Overall / Warm / Cold** | `3,844 / 3,674 / 170` | `0.9825 / 0.9888 / 0.8090` *(cluster `0.7823–0.9800`)* | `5.0557 / 4.4522 / 18.1005` | `0.7734 / 0.7684 / 0.8824` | `17.7020 / 13.5105 / 108.2881` |

### 5.3 Stage `08.10` Stage 2 & Stage 3 Recalculations (`Delta_h`, `ft`)
- **Stage 2 Cold-Start RRPI (`170` rows)**: Recomputed from `stage1` cold rows + `stage2_rrpi_reference_population.csv` -> **`max |diff| = 0.0`**.
- **Stage 3 Temporal (`stage3_response_predictions_temporal.csv`, `N = 180` Warm_Start only)**:
  - Residual check `max |(Actual_Delta_h - Pred) - Residual|`: RF `8.88e-16`, XGB `1.67e-07`, LGBM `4.44e-16`.
  - Point metrics vs. `stage3_model_summary.csv` (`R2–4`):
    - **Random Forest**: MAE `1.212573` vs `1.2126` (`2.7e-5`) | RMSE `1.713594` vs `1.7136` (`6e-6`) | R² `0.229149` vs `0.2291` (`4.9e-5`) | MedAE `0.832616` vs `0.8326` (`1.6e-5`).
    - **XGBoost**: MAE `1.211167` vs `1.2112` (`3.3e-5`) | RMSE `1.692196` vs `1.6922` (`4e-6`) | R² `0.248280` vs `0.2483` (`2.0e-5`) | MedAE `0.836143` vs `0.8361` (`4.3e-5`).
    - **LightGBM**: MAE `1.143515` vs `1.1435` (`1.5e-5`) | RMSE `1.585426` vs `1.5854` (`2.6e-5`) | R² `0.340148` vs `0.3401` (`4.8e-5`) | MedAE `0.879272` vs `0.8793` (`2.8e-5`).
  - Conformal `90%` bounds (`Lower_90`, `Upper_90`, `Interval_Width_90 = 9.5677`) midpoint `0.5*(Lower+Upper)` matches **`Pred_Delta_h_LightGBM`** within `5.0e-05` (vs `2.4164` RF / `3.3662` XGB), and `stage3_uncertainty_test_evaluation.csv` (`R10–13`) matches `0.988889` vs `0.9889` (`Overall`, `N=180`), `0.983871` vs `0.9839` (`Short <=200d`, `N=62`), `0.988372` vs `0.9884` (`Annual 201–400d`, `N=86`), and `1.000000` vs `1.0` (`Stale >400d`, `N=32`).

---

## 6. Contradictions and Missing Artifacts

### 6.1 Critical Numerical & Documentation Contradictions
1. **Stage `08.10` Stage 2 Hardcoded Summary & README Tables (`src/08_10_stage2_recharge_modelling.py:L703–708, L1139–1158`)**:
   - `stage2_model_summary.csv` (`R2`: Temporal RF MAE `1.2582` / R² `0.4074`; `R3`: Repeated RF MAE `1.8315` / R² `0.0542` / `N=735`; `R4`: Spatial RF MAE `1.8744` / R² `0.0211` / `N=735`) **contradicts** computed CSVs written by the same script: `stage2_temporal_results.csv` `R5` (`1.2064` / `1.7072` / `0.2349`), `stage2_repeated_grouped_results.csv` `R6` (`1.0079` / `1.8128` / `0.5563`, avg `N=748.2`), and `stage2_spatial_results.csv` (`1.2707` / `1.9831` / `0.4055`, avg `N=734.8`).
   - `stage2/{README,walkthrough}.md` (`L46–62`) hardcodes `SET_0` RF MAE `1.9863` / `SET_4` `1.2582` and `BASE` `1.2878` / `FULL_INTERVAL` `1.2801`, contradicting `stage2_feature_family_ablation.csv` (`SET_0` `1.4465`, `SET_4` `1.2064`) and `stage2_interval_precipitation_ablation.csv` (`BASE` `1.5407`, `FULL_INTERVAL` `1.2551`), while `stage2/README.md:L78–79` prints the true `1.2064`.
2. **Stage `08.10` Stage 3 Hardcoded Scenario Stress-Test Means (`src/08_10_stage3_decision_support.py:L1079–1082`)**:
   - `stage3/{README,walkthrough}.md` (`L91–94`) hardcodes `S1` Shallow `+0.15`/Deep `-0.12`, `S2` `-0.62/-0.48`, `S3` `+0.84/+0.08`, `S4` `+1.42/+0.26`, contradicting `stage3_scenario_stress_testing.csv` (`N=80` Shallow / `52` Interm / `33` Deep): `S1` (`-0.9368 / -1.1859 / -0.6691`), `S2` (`-1.0661 / -0.7188 / +0.1322`), `S3` (`+0.4488 / +0.3517 / +0.4766`), `S4` (`+0.2837 / -0.9029 / -1.4658`).
3. **Stage `08.6` `single_split_vs_repeated_audit.csv` Misattribution & Duplicate CSV (`src/08_6_repeated_generalization_validation.py:L815, L826–867, L902`)**:
   - Loads `08.5` `unseen_well_results.csv` (`L830`) and ignores it, writing `08.6`'s `783`-row sorted Seed-42 metrics into `Phase_08_5_Seed_42_*` (up to `+5.177 ft` MAE on `Warm_Start Model_A XGB`: `17.947` vs `12.7697`; `+0.1856` R² on `Cold_Start Model_B LGBM`: `0.9149` vs `0.7293`).
   - `warm_vs_cold_repeated_analysis.csv` is byte-identical (`fab401cc...`) to `repeated_holdout_summary.csv`.
4. **Stage `08.5` README Feature Importance & Cohort Range Errors (`observation_aware_ml/README.md:L89, L93`)**:
   - `L93` asserts tree importances (`Previous_WatLevel 58.4–65.9%`, `Rolling_Mean_3 18.1–19.7%`, `Historical_Mean 8.9–11.5%`) contradicting `feature_importance.csv` (XGB `Historical_Max` #1 `38.08%/40.42%`; LGBM raw splits `LatDD` #1 `11.61%/11.41%`). `L89` assigns Overall (`778`-row) metrics to Warm-Start (`744` rows).
5. **Stage `08.8` Script-vs-Disk Drift (`src/08_8_explainable_ai_shap.py:L321–328, L1229`)**:
   - Script emits `< 1e-4 ft` additivity and 2-col reproduction audit, whereas on-disk `xai/{README,walkthrough}.md` state `< 1e-3 ft` (`0.00036621 ft`) and `xai_prediction_reproduction_audit.csv` has 5 extra columns.
6. **Stage `08.9` Calibration, Crossing Audit & Schema Gaps (`src/08_9_uncertainty_quantification.py`)**:
   - Omits `Temporal_Holdout` calibration row from `conformal_calibration_summary.csv`; produces `Q90_Cold == Q95_Cold` across all `10` repeated seeds (`Cal_Cold_Obs = 28 <= 28`) and `4/5` spatial folds; `AUDIT-21` in `final_post_execution_audit.csv` notes `8` Repeated CQR 90% crossings while omitting **`32` Spatial CQR 90% crossings**; line `29` has unquoted CSV commas; and all `08.9` interval/evaluation CSVs omit the `Model` column.
7. **Stage `08.10` Stage 3 Misnamed Files, Unlabeled Bounds & Sample Omission**:
   - `stage3_response_predictions_{repeated,spatial}.csv` are metric-only (`30r`/`15r`), NOT row-level predictions; `stage3_response_predictions_temporal.csv` omits `LightGBM` from `Lower_90/Upper_90/Interval_Width_90` and omits the `8` Cold_Start temporal test rows.

### 6.2 Missing Artifacts Blocking Full Reproducibility Without Re-Training
- **Zero serialized estimators** for Stages `08`–`08.10` or AMDFE (`models/` empty; only Stage `07` LR/RF `.joblib` exist).
- **Zero row-level predictions** for `08.5` `Temporal_Validation` (`409` rows), `08.6`, `08.7`, `08.10` Stage 2 supervised `Delta_h`, and `08.10` Stage 3 repeated/spatial.
- **Zero raw calibration residual vectors (`D_cal`)** for `08.9` and `08.10` Stage 3 (`N=408`).
- **Zero raw TreeSHAP matrices** (`11,632` rows) for `08.8` and `08.10` Stage 3.

---

## 7. Evidence Grades

**Tally across `18` evaluated metric/artifact groups below**: **`6 Grade A`**, **`6 Grade B`** *(including `1` redundant duplicate noted in `08.6`)*, **`3 Grade C`**, and **`3 Grade D`**.

**Conservative Grading Rubric**:
- **Grade A (Independently Verified from Row-Level Artifacts)**: Persisted row-level data/predictions and ground-truth values exist on disk, and independent Python recalculation matches reported metrics within rounding tolerance (`<= 5e-5`).
- **Grade B (Internally Consistent Aggregate / Snapshot Only — NOT Independently Reproduced)**: Summary/raw-run CSVs reconcile internally across tables/stages, but **cannot** be independently verified from row-level predictions or calibration residuals because those vectors were not persisted (`Grade B != independently reproduced`).
- **Grade C (Partial / Unverifiable Audit Claim or Schema Drift)**: Aggregate-only metrics lacking row-level backing, missing regimes, or script-vs-disk schema/tolerance drift preventing verification without code re-execution.
- **Grade D (Discredited / Contradicted)**: Hardcoded or misattributed numbers that directly contradict computed CSVs on disk; **must not be used** for baseline comparison.

| Stage | Result / Artifact Group | Grade | Justification |
| :--- | :--- | :---: | :--- |
| **`08.5`** | Temporal Test (`188`) & Unseen Test (`778`) Overall/Warm/Cold (`54` rows) | **A** | All `18` prediction CSVs persisted; `54/54` rows match `<= 3.80e-06`. |
| **`08.5`** | Temporal Validation (`2020–2022`, `409` rows, `9` metric rows) | **C** | Zero validation prediction CSVs on disk; aggregate-only. |
| **`08.5`** | `feature_importance.csv` & `observation_aware_ml/README.md` `L89, L93` | **C** | `Temporal`-only FI; `README.md` `L93` contradicts XGB/LGBM CSVs; `L89` conflates Overall & Warm-Start. |
| **`08.6`** | Repeated (`270r`) & Spatial (`135r`) Raw/Summary/Paired Tables | **B** | Zero row-level predictions; internal means/deltas & `08.7` cross-checks match (`<= 5e-4`). (`warm_vs_cold_repeated_analysis.csv` = **B [Redundant]**, duplicate of `repeated_holdout_summary.csv`). |
| **`08.6`** | `single_split_vs_repeated_audit.csv` (`27` rows) | **D** | Misattributes `08.6` Seed-42 (`783` rows) as `Phase_08_5_Seed_42_*` (up to `+5.18 ft` MAE / `+0.186` R² error). |
| **`08.7`** | Repeated (`450r`) & Spatial (`225r`) Ablation + `08.6` Replication Audit | **B** | Zero row-level predictions; internal aggregation & `08.6` replication (`7.11e-15`) reconcile cleanly; `README` `L33` says `10` vs `11` checks. |
| **`08.8`** | Global/Warm/Cold/Spatial/Local XAI Tables & `08.6` Reproduction Audit | **B** | Weighted sums, `(7448W+340C)/7788`, & `15`-split MAEs match `08.6` (`<= 4.95e-07`); omits LightGBM. |
| **`08.8`** | Raw TreeSHAP & `11,632`-Row Additivity (`Layer B`, `< 1e-3 ft`) | **C** | No raw SHAP/prediction vectors saved; `src/08_8:L1229` still claims `< 1e-4 ft` vs edited docs `< 1e-3 ft`. |
| **`08.9`** | `prediction_intervals_{temporal,repeated,spatial}.csv` (`11,820` rows) | **A** | Row-level predictions, observed `WatLevel`, Conformal & CQR bounds persisted (`Model` col implicit `XGB A3`). |
| **`08.9`** | `evaluations/*.csv` (`24r/8r/6r`) & `reliability/*.csv` (`18r/10r`, `N=11,632`) | **A** | All `24 x 22` evaluation metrics & reliability bins match recalculation (`<= 4.94e-05`). |
| **`08.9`** | `calibration/conformal_calibration_summary.csv` (`15` rows) & `validation/*.csv` | **B** | Half-widths match intervals (`<= 4.7e-5`); omits `Temporal_Holdout` row, `D_cal` residuals, & `32` Spatial CQR crossings in `AUDIT-21`; line 29 CSV quote issue. |
| **`08.10 S1`** | `groundwater_recharge_response_stage1.csv` & `stage1_*.csv` Audits | **A** | `3,844` rows, `51` cols, `165` warm wells reconcile 100% (minor `49` vs `51` col typo in `README`). |
| **`08.10 S2`** | Cold-Start RRPI (`stage2_rrpi_cold_start.csv`, `170` rows) | **A** | Recomputes identically (`0.0` diff) from `stage1` + `stage2_rrpi_reference_population.csv` (uncalibrated diagnostic). |
| **`08.10 S2`** | Computed Stage 2 CSVs (`temporal/repeated/spatial`, `*_ablation`, `robustness`) | **B** | Internally consistent across all computed CSVs, but zero supervised row-level predictions or models saved. |
| **`08.10 S2`** | `stage2_model_summary.csv` & `stage2/{README,walkthrough}.md` Sec 2.A/2.B | **D** | Hardcoded stale numbers directly contradicting computed Stage 2 CSVs. |
| **`08.10 S3`** | `stage3_response_predictions_temporal.csv` (`180` Warm) & LightGBM `90%` UQ | **A** | RF/XGB/LGBM point metrics (`<= 4.9e-5`) & LightGBM PICP/MPIW (`<= 4.0e-5`) verified (`LightGBM` label implicit in bounds). |
| **`08.10 S3`** | `stage3_response_predictions_{repeated,spatial}.csv`, `stage3_uncertainty_calibration.csv`, `RF/XGB` UQ, `decision_support_matrix.csv`, `shap_*.csv` | **B** | Consistent aggregate/snapshot outputs matching `stage3_model_summary.csv`, but misnamed `*_predictions_*` (no row preds), no `D_cal` residuals, divergent `200`-tree hyperparams. |
| **`08.10 S3`** | `stage3/{README,walkthrough}.md` L91–94 (`S1`–`S4` Scenario Means) | **D** | Hardcoded means directly contradict `stage3_scenario_stress_testing.csv` (`680` rows). |

---

## 8. Cross-Stage Comparison

| Dimension | Stages `08.5`–`08.9` (`WatLevel` Core) | Stage `08.10` Stage 2 (`Delta_h`) | Stage `08.10` Stage 3 (`Delta_h`) | AMDFE (`ml/amdfe/`, Separate) |
| :--- | :--- | :--- | :--- | :--- |
| **Target (`ft`)** | `WatLevel` (depth to water) | `Delta_h = Previous_WatLevel - WatLevel` | `Delta_h = Previous_WatLevel - WatLevel` | `WatLevel` (docs mislabel `m`) |
| **Well / Row Scope** | `170` wells (`3,844` rows: `3,674` warm, `170` cold) | `165` warm wells (`3,674` rows); `170` cold RRPI only | `165` warm wells (`3,674` rows); `170` wells in stress/matrix | `170` wells (`3,844` rows) |
| **Temporal Test Count** | `188` (`180` warm + `8` cold, `2023–2024`) | `180` warm-start only (`2023–2024`) | `180` warm-start only (`2023–2024`) | `2021–2024` (`E1` forward split) |
| **Repeated Split Wells** | `08.5`: `136/34` (`778r`, unsorted `42`); `08.6–08.9`: `136/34` (`783r` Seed `42`, sorted, `10` seeds; `08.9` `108/28/34`) | `132/33` warm wells (`10` seeds, sorted) | `132/33` warm wells (`10` seeds, sorted) | `136/34` wells (`5` seeds) |
| **Feature Configs** | `A0`–`A4` / `Model_A`–`C` (`2, 3, 8, 20, 24` cols; `08.9` `A3` only) | `SET_0`–`SET_5` (`3, 16, 21, 22, 23, 31` cols) + `P_*` + RRPI (`8`) | `SET_4` (`23` cols: `G+T+H+P_windows+P_interval`) | `B0–B4`, `A0–A6`, `C0–C2` (`120–128` fused cols) |
| **Models & Trees** | `RF(400, None)`, `XGB(500, d6)`, `LGBM(500, d-1)` (`08.8–08.9` drop LGBM; `08.9` + `CQR XGB(300, d5)`) | `RF(400, None)`, `XGB(500, d6)`, `LGBM(500, d-1)` | **`RF(200, d12)`**, **`XGB(200, d5)`**, **`LGBM(200, d5)`** | `factory.py` (`400/500`), scaled & imputed |
| **Persisted Row Preds** | `08.5` test (`18` CSVs); `08.9` intervals (`3` CSVs, `11,820r`); `08.6–08.8` = None | None (RRPI `170` diagnostic only) | Temporal only (`180` rows); repeated/spatial = metrics only | `prediction_logs_v21.csv` (`70,344` rows) |

---

## 9. Integrity Verification

- **Pre- and Post-Audit `git status --short` (Identical)**:
  ```text
   M node_modules/.vite/deps/_metadata.json
   M node_modules/.vite/deps/package.json
  ?? PROJECT_REPORT.md
  ?? docs/research_extensions/
  ```
  Pre-existing Vite cache modifications and `PROJECT_REPORT.md` remain untouched; `docs/research_extensions/` contains solely `G0_task1_artifact_inventory.md`, `G0_task2_experiment_definition_audit.md`, and `G0_task3_metric_prediction_reconciliation.md`.
- **Documentation-Only Revision Provenance**: Prior to the post-verification documentation-only clarifications (tally synchronization, Stage `08.5` temporal well-set intersection, and explicit labeling of inferred Stage `08.9` temporal quantiles), `docs/research_extensions/G0_task3_metric_prediction_reconciliation.md` had size `44,075` bytes and SHA-256 `11f0276292fa31b0b79ad1e884c25c46c99ee0067bfb66e9e0540bb71028630a`.

### 9.1 Verified SHA-256 Checksums of Key Reconciled Artifacts (`119` non-PNG baseline files inspected across `#23`, `#24`, `#25`)
*(Representative primary inputs, prediction/interval CSVs, summary CSVs, and contradicted artifacts; full `140`-file SHA-256 digest table is recorded in `G0_task1_artifact_inventory.md` Section 8.)*

| Stage | Relative Path | Size (Bytes) | Verified SHA-256 |
| :--- | :--- | ---: | :--- |
| `08.5` | `data/processed/advanced_ml/observation_aware_ml/observation_aware_model_results.csv` | 14,802 | `012eed54467d55dc688fe06dfd932f3a4b7170fe162205cb4950ee5ffcaabe56` |
| `08.5` | `data/processed/advanced_ml/observation_aware_ml/feature_importance.csv` | 18,295 | `b5f6795625a521eb23b02c019b357240c9195c1b380aae0abdab6965b43f8aa1` |
| `08.5` | `data/processed/advanced_ml/observation_aware_ml/README.md` | 8,568 | `f79f06cd5b1a2f615c252b1a236e6502c4ee729f88dbb69d67479cba22266512` |
| `08.6` | `data/processed/advanced_ml/repeated_validation/repeated_holdout_raw_runs.csv` | 65,587 | `53e04b0f89ebb2a1815c631fddbd75db64ee9a8d8d4f3739ec562dddc9621ea9` |
| `08.6` | `data/processed/advanced_ml/repeated_validation/repeated_holdout_summary.csv` *(== `warm_vs_cold_repeated_analysis.csv`)* | 7,892 | `fab401ccbc15a48aca57877bde9730caf5c2fd18ee50795baeeee4ddee2c2ff0` |
| `08.6` | `data/processed/advanced_ml/repeated_validation/spatial_cluster_raw_runs.csv` | 35,880 | `8cb908026db7e0869f9b123dc29e8ed447699303565160509b141213223355fe` |
| `08.6` | `data/processed/advanced_ml/repeated_validation/single_split_vs_repeated_audit.csv` | 2,823 | `89fbf7357ad24466f36739613bfd877cd0afd54f1433a6ba09d81aef0258f073` |
| `08.7` | `data/processed/advanced_ml/ablation/ablation_raw_runs.csv` | 106,179 | `f71f970ba3496654966d9da79114862805c96bbb160764841f69470815502c42` |
| `08.7` | `data/processed/advanced_ml/ablation/spatial_ablation_raw_runs.csv` | 58,088 | `ad3e960d97ae305b94435491d8f691b49de065cadd9bca4728d1b76ed1284af7` |
| `08.7` | `data/processed/advanced_ml/ablation/phase_08_6_replication_audit.csv` | 377 | `93dd479837b87531fd79dd2e840ae55778dbeed8fa028e5a8a872cb2c0cbd531` |
| `08.8` | `data/processed/advanced_ml/xai/global/xai_global_feature_importance.csv` | 1,617 | `959c121566a268692edfff8455ace38c1acfda49d2ce082034c7fa68b05f4cbf` |
| `08.8` | `data/processed/advanced_ml/xai/local/xai_local_explanations.json` | 16,032 | `cd2ea65b9fe29395215a0152694fdfe00466acd55d7d92e2565c312266b23b65` |
| `08.8` | `data/processed/advanced_ml/xai/validation/xai_prediction_reproduction_audit.csv` | 1,256 | `f867c7412e92ffe5fdf927bf121733ae056bf832e1a22d5f1fd7c3958b895654` |
| `08.9` | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_temporal.csv` | 82,805 | `a25ba4c79d180a1dc161744b97b2cdddeaeac05fec1490d641aa176781548dff` |
| `08.9` | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_repeated.csv` | 3,369,009 | `4d96b4f5688dee48488611227bc6bb4ea7b1575db7f45501e7a1040c7a5a2ba4` |
| `08.9` | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_spatial.csv` | 1,738,311 | `ea5743f7e84f3c25d66e2eae323dcad877b38d37c8928148674fb2f93e9b67b5` |
| `08.9` | `data/processed/advanced_ml/uncertainty/calibration/conformal_calibration_summary.csv` | 1,964 | `fce1b08b1bb7948fecb627d34d33bb07291853b59c7288e892566575240b988a` |
| `08.9` | `data/processed/advanced_ml/uncertainty/evaluations/uncertainty_metrics_summary.csv` | 5,412 | `d83e39198285c257383be6f72e3b8ac1c939289744eb1a6058dcccd0e85df998` |
| `08.9` | `data/processed/advanced_ml/uncertainty/validation/final_post_execution_audit.csv` | 6,456 | `28a4ebe77196b2b1249688d44e39ec791609c38f3de0c6a31df6e87339a28f50` |
| `08.10 S1` | `data/processed/advanced_ml/recharge/stage1/groundwater_recharge_response_stage1.csv` | 2,156,543 | `f2da01592a3769b5309a792f0ad0fd3b9b8329b1f1c8c5099b67acc7faddbff0` |
| `08.10 S2` | `data/processed/advanced_ml/recharge/stage2/stage2_temporal_results.csv` | 967 | `d4c57c84a38faec3e0c48184e24438fe6d36ae52fdd3bd99029a1c9dba61a3cd` |
| `08.10 S2` | `data/processed/advanced_ml/recharge/stage2/stage2_repeated_grouped_results.csv` | 850 | `e3eaeb656a361b7d2e84348f45d4cc55e2cee0ea019597743e6378dff4228fe4` |
| `08.10 S2` | `data/processed/advanced_ml/recharge/stage2/stage2_spatial_results.csv` | 3,541 | `bf0bf14ebd9305a156fd13f5a1bb700f37062f65cc9e7eb256e4dc38fb0d7b51` |
| `08.10 S2` | `data/processed/advanced_ml/recharge/stage2/stage2_model_summary.csv` *(Grade D)* | 414 | `e1e55c42d1faa6361c370fa31d542783da8c5b9511e9feab18e1102024afb3b0` |
| `08.10 S2` | `data/processed/advanced_ml/recharge/stage2/stage2_rrpi_cold_start.csv` | 35,916 | `0c90cbab6069c31a1ba20808f145de1dd674b89f6447e9a8de0e07670e56bec0` |
| `08.10 S3` | `data/processed/advanced_ml/recharge/stage3/stage3_response_predictions_temporal.csv` | 39,030 | `2c8662cb36c74e4256b6681f6c2544b59d1b7b46eff7d9a4b8830a9214501d1a` |
| `08.10 S3` | `data/processed/advanced_ml/recharge/stage3/stage3_response_predictions_repeated.csv` *(metrics)* | 1,345 | `9af049c9aa79e0901349ca267ab944324faec656f2b9f9cbb996bf80a72b49ba` |
| `08.10 S3` | `data/processed/advanced_ml/recharge/stage3/stage3_response_predictions_spatial.csv` *(metrics)* | 621 | `f8c3e3196d91ee9ccdf0351fc1450204cf280b121321ae74182d817e92c6a56d` |
| `08.10 S3` | `data/processed/advanced_ml/recharge/stage3/stage3_model_summary.csv` | 898 | `a905acf74249879d45a9d0fcb2239a8d8aa0830dfff9fa14a540fbab65d0b14d` |
| `08.10 S3` | `data/processed/advanced_ml/recharge/stage3/stage3_uncertainty_test_evaluation.csv` | 965 | `0edf757c0978bda3e9b8b0e2c4a72608ea6f90a794150341d2c6f6631be862a3` |
| `08.10 S3` | `data/processed/advanced_ml/recharge/stage3/stage3_scenario_stress_testing.csv` | 118,664 | `de89fc3f029dbf2d5fa5d9af576d3b61da6fb49207bf2831cd862004ed8a012a` |

---

## 10. Unresolved Questions and Recommendations

### 10.1 Safe vs. Blocked Baseline Artifacts for Research Extensions
- **Safe to Use Directly for Baseline Parity (`Grade A`)**:
  - Stage `08.5` Temporal Test (`188`) and Unseen-Well Test (`778`, unsorted Seed `42`) prediction CSVs and `54` reconciled metric rows.
  - Stage `08.9` prediction + conformal/CQR interval CSVs (`11,820` rows across Temporal, Repeated, Spatial) and `uncertainty_metrics_summary.csv` / `cqr_benchmark_comparison.csv` / `reliability/*.csv`.
  - Stage `08.10` Stage 1 (`groundwater_recharge_response_stage1.csv`), Stage 2 Cold-Start RRPI (`170` rows), and Stage 3 Temporal Warm_Start (`180` rows) point predictions + LightGBM `90%` conformal bounds.
- **Usable Only as Unverified Aggregate References (`Grade B` / `Grade C` — Requires Controlled Re-Execution)**:
  - Stage `08.5` `Temporal_Validation` (`9` rows), Stage `08.6` (`repeated_validation/`), Stage `08.7` (`ablation/`), Stage `08.8` (`xai/`), Stage `08.10` Stage 2 computed CSVs, and Stage `08.10` Stage 3 repeated/spatial metrics.
- **Blocked / Disqualified for Comparison (`Grade D` — Do NOT Cite)**:
  - `stage2_model_summary.csv` and `stage2/{README,walkthrough}.md` Section 2.A/2.B hardcoded tables.
  - `stage3/{README,walkthrough}.md:L91–94` hardcoded scenario means.
  - `08.6` `single_split_vs_repeated_audit.csv` `Phase_08_5_Seed_42_*` columns (use true `08.5` CSVs for Seed-42 `778`-row comparisons, or `08.6` `repeated_holdout_raw_runs.csv[Seed==42]` for sorted `783`-row comparisons).

### 10.2 Unresolved Questions & Recommended Next Steps
1. **Live Baseline Parity Run**: Re-execute the frozen `08.5`–`08.10` scripts in an isolated experiment harness (persisting serialized models, `D_cal` residuals, `Temporal_Validation` predictions, and repeated/spatial row predictions) to verify exact parity against `Grade B`/`C` aggregates and `08.8` `11,632`-row `< 1e-3 ft` additivity.
2. **Calibration Sample-Size Floor (`n_cold <= 28`)**: Address why `Q90_Cold == Q95_Cold` across `14/15` repeated/spatial `08.9` calibration splits, and test whether `n_cal_cold = 1` in `Temporal_Holdout` requires an alternative cold-start UQ design for future extensions.
3. **Script-vs-Disk Provenance**: Resolve in future release hygiene why `08.5` `predictions/*.csv` and `08.8` `xai_prediction_reproduction_audit.csv` / `xai/{README,walkthrough}.md` differ slightly from the currently committed Python scripts, and replace the hardcoded Stage 2 / Stage 3 markdown and CSV summaries with dynamically computed exports.
