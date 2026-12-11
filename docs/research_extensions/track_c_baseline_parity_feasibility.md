# Track C Feasibility Audit: Stage 08.9 Baseline Parity & `D_cal` Recovery

**Date:** 2026-12-07  
**Author:** `report-author` (synthesizing read-only audits from `pipeline-auditor` `#97` and `uq-auditor` `#96`)  
**Authorization Boundary:** Strictly **read-only feasibility audit**. Zero models were trained/retrained, zero predictions or residuals were generated, zero `track_c/` directories or scripts were created, zero frozen baseline or Task 5/6/7 files were modified, and zero Git operations were performed.

---

## 1. Executive Summary

- **(a) Directly verified facts:**
  - The frozen Stage `08.9` input dataset (`groundwater_irregular_observation_features.csv`: `3,844` rows × `31` cols, `170` unique `CSD_ID` wells, `2000-04-04` to `2024-05-01`, SHA-256 `28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20`) and all persisted Stage `08.9` output CSVs (`intervals/`, `calibration/`, `evaluations/`, `reliability/`, `validation/`) are intact.
  - All three split structures—**Temporal** (`3,247` train / `409` cal / `188` test), **Repeated** (`10` seeds, `108` train / `28` cal / `34` test wells), and **Spatial** (`5` `KMeans(5, 42, n_init=10)` clusters with pandas `ddof=1` z-score, `80/20` dev/cal)—reconstruct with **`0` mismatches** against the persisted Stage `08.9` test-interval and calibration-summary CSVs.
  - Neither `D_cal` per-row calibration residuals (`cal_resids`, `E90`, `E95`) nor serialized models (`XGB A3`, `RF A3`, `CQR XGB`) are persisted anywhere in the repository (`models/` is empty).
- **(b) Findings inferred from source code (`src/08_9_uncertainty_quantification.py`, 1,355 lines):**
  - Temporal Holdout calibration **was** implemented (`L369–443`) and applied to `prediction_intervals_temporal.csv` (`188` rows); its absence from `conformal_calibration_summary.csv` is purely a persistence omission because `calibration_summary_records = []` was initialized at `L555` inside Experiment 2.
  - All `96` model fits (`16` splits × `6` estimators) use `n_jobs=-1` and unbounded `requirements.txt` (`>=`) dependencies, making bit-exact historical reproduction **not independently provable**.
- **(c) Proposed procedures:**
  - Execute an isolated, 9-stage parity-verification and `D_cal` recovery pipeline (**C1–C9**) under `src/extensions/module_a_reliability/track_c/` and `data/processed/advanced_ml/extensions/module_a_reliability/track_c/`, emitting both Historical `08.9` capped quantiles and Standard Split Conformal ($+\infty$-aware) quantiles.
- **(d) Unresolved uncertainties:**
  - Exact numerical magnitude of any `n_jobs=-1` or `.venv` library-version drift (`xgboost 3.4.1`, `scikit-learn 1.9.0`, `numpy 2.5.2`, `scipy 1.18.0`) relative to the historical `08.9` run.
  - **Critical Conclusion:** Regenerated `D_cal` residuals **cannot** be proven identical to the historical Stage `08.9` residuals and **must be treated as a parity-verified new experimental baseline**.

---

## 2. Stage 08.9 Implementation Audit

**(a) Directly verified facts & (b) Findings inferred from `src/08_9_uncertainty_quantification.py` (1,355 lines):**

| # | Component | Symbol / Lines | Exact Parameters / Logic | Determinism | Reconstructibility |
|---:|---|---|---|---|---|
| 1 | Dataset loading | `L102–112` | `pd.read_csv(INPUT_FILE)`; `DateMsr -> datetime`; `CSD_ID_str = str(CSD_ID)` | Deterministic | **Exact** |
| 2 | Preprocessing | `L104–105, L384–389` | Zero imputation, zero feature scaling, zero target transform | Deterministic | **Exact** |
| 3 | Feature selection | `L120–173` | `FEATURES_A3` (20 cols = `A2` 8 env + 12 `HISTORY_STATE_FEATURES`); `ENV_FEATURES` (8 cols) for applicability | Deterministic | **Exact** |
| 4 | Target | `L118` | `TARGET = "WatLevel"` (`ft`) | Deterministic | **Exact** |
| 5 | Missing values | `L137–150, L346–354` | Genuine `NaN`s preserved for native XGB/RF routing (Gate `UG-06`) | Deterministic | **Exact** |
| 6 | Train/dev/cal/test splitting | `L369–371, L565–585, L836–852` | Disjoint well/time sets checked via `UG-03`, `UG-04`, `UG-05` | Deterministic | **Exact** |
| 7 | Temporal split | `L369–389` | `Temporal_Split == "train"` (`3,247`), `"validation"` (`409`), `"test"` (`188`) | Deterministic | **Exact** (`188/188` verified) |
| 8 | Repeated split | `L551–589` | `SEEDS=[42,101,202,303,404,505,606,707,808,909]`; `sorted_wells = np.sort(unique_wells)`; `train_test_split(..., test_size=0.20, random_state=seed)` -> `136/34`, then `test_size=28, random_state=seed` -> `108/28` | Deterministic | **Exact** (`0` mismatches across 10 seeds) |
| 9 | Spatial split | `L804–852` | Deduplicated `170` wells `(LatDD, LongDD)` standardized via pandas `.std()` (`ddof=1`); `KMeans(n_clusters=5, random_state=42, n_init=10)`; per fold `k=0..4`, `dev` wells sorted & `train_test_split(..., test_size=0.20, random_state=42)` | Deterministic (given `n_init=10, random_state=42`) | **Exact** (`0` mismatches across 5 folds) |
| 10 | Warm/Cold classification | `L410–411, L467, L614–615, L877–878` | `Previous_Observation_Count > 0` (`Warm_Start`) vs `== 0` (`Cold_Start`) | Deterministic | **Exact** |
| 11 | Model selection | `L180–218` | Primary point: `get_xgb_point_model()`; Disagreement ref: `get_rf_reference_model()`; CQR: `get_xgb_quantile_model(alpha)` (`4` quantile models). LightGBM omitted. | Fixed architectures | **Exact** (from source) |
| 12 | Hyperparameters | `L182–218` | `XGB` point: `500, lr=0.05, depth=6, min_child_weight=2, ss=0.8, cs=0.8, reg:squarederror`; `RF`: `400, max_depth=None, min_samples_split=2, min_samples_leaf=1`; `CQR XGB`: `300, lr=0.05, depth=5, ss=0.8, cs=0.8, reg:quantileerror, quantile_alpha in {0.05,0.95,0.025,0.975}` | Fixed | **Exact** (from source) |
| 13 | Random seeds | `L191, L202, L216, L551, L812, L844` | `random_state=42` inside all 3 model factories; `SEEDS=[42..909]` for Repeated; `42` for `KMeans` & Spatial dev/cal | Fixed | **Exact** |
| 14 | Model fitting | `L393–401, L599–606, L862–869` | `16` split iterations (`1` Temp + `10` Rep + `5` Spat) × `6` fits = **96 model fits**; `n_jobs=-1` everywhere | Potentially non-bit-exact (`n_jobs=-1`, library versions) | **Reproducible but not independently provable** (models discarded) |
| 15 | Prediction | `L404–409, L608–613, L871–876` | Point predictions from `XGB A3`, disagreement from `|XGB - RF|`, raw quantiles from `4` `CQR XGB` models | Deterministic given fitted model | **Reproducible but not independently provable** |
| 16 | Calibration residual construction | `L413–443, L617–645, L880–906` | Split-conformal `|y_cal - yhat_cal|`; CQR `max(q_lo - y_cal, y_cal - q_hi)` | Deterministic given predictions | **Missing reference** (`D_cal` never persisted) |
| 17 | Quantile calculation | `compute_conformal_quantile` | `q_level = min(1.0, np.ceil((n + 1) * (1 - alpha)) / n)` with `method="higher"`; `n_cold < 15` pooled fallback | Deterministic | **Exact** (from source) |
| 18 | Interval construction | `L468–485, L666–685, L927–946` | `[yhat - Q, yhat + Q]` (Split Conformal); `[q_lo - adj, q_hi + adj]` (CQR) | Deterministic given quantiles | **Exact** (from source) |
| 19 | Evaluation metrics | `evaluations/*.csv` | `MAE, RMSE, MedAE, P90/P95_AE, Mean_Error=yhat-y, PICP, CovDev, MPIW, MedWidth` (`R²` omitted) | Deterministic | **Exact** (persisted) |
| 20 | Artifact persistence | `L1039–1040` | Saves `intervals/*.csv`, `calibration/conformal_calibration_summary.csv` (`R2–16` only), `evaluations/*.csv`, `reliability/*.csv`, `validation/leakage_validation_report.csv`. Saves **zero** models and **zero** `D_cal` residuals. | Incomplete persistence | **Test intervals present; `D_cal`, Temporal cal row, & models missing** |

---

## 3. Dataset Inventory

**(a) Directly verified facts:**
- **Path:** `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv`
- **Size & Hash:** `1,345,323` bytes | SHA-256: `28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20`
- **Shape & Coverage:** `3,844` rows × `31` columns | `170` unique `CSD_ID` wells | Date range: `2000-04-04` to `2024-05-01`
- **`Temporal_Split` Breakdown:**
  - `train`: `3,247` rows (`161` wells: `3,086` warm, `161` cold; `2000-04-04`..`2019-04-29`)
  - `validation`: `409` rows (`114` wells: `408` warm, `1` cold; `2020-04-13`..`2022-10-31`)
  - `test`: `188` rows (`117` wells: `180` warm, `8` cold; `2023-04-06`..`2024-05-01`)
- **Structural `NaN` Counts (> 0):** `170` in `Previous_WatLevel`, `Days_Since_Previous`, `Years_Since_Previous`, `Rolling_Mean_3`, `Historical_Mean`, `Historical_Min`, `Historical_Max`; `336` in `Previous2_WatLevel`, `Rolling_Std_3`, `Previous_Level_Change`, `Recent_Trend`, `Historical_Std` (exact structural `Cold_Start` + `Single_Prior` NaNs).
- **`.venv\Scripts\python.exe` Exact Package Versions:** `python=3.13.7`, `numpy=2.5.2`, `pandas=3.0.5`, `scikit-learn=1.9.0`, `xgboost=3.4.1`, `lightgbm=4.7.0`, `scipy=1.18.0`.

---

## 4. Split Reconstruction Feasibility

**(a) Directly verified facts (read-only verification against persisted `08.9` CSVs):**
- **Temporal (`2000–2019` / `2020–2022` / `2023–2024`):** **Exact** (`188/188` row/well/date alignment verified against `prediction_intervals_temporal.csv`; `train=3,247`, `cal=409`, `test=188`).
- **Repeated (`SEEDS=[42..909]`, `136/34` -> `108/28/34`):** **Exact** (`0` mismatches across all `10` seeds for `test_sub` row/well/date alignment against `prediction_intervals_repeated.csv` AND `Cal_Warm_Obs`/`Cal_Cold_Obs` against `conformal_calibration_summary.csv`).
- **Spatial (`KMeans(5, 42, n_init=10)`, `ddof=1` z-score, `80/20` dev/cal):** **Exact** (`0` mismatches across all `5` clusters for `test_sub` row/well alignment against `prediction_intervals_spatial.csv` AND `Cal_Warm_Obs`/`Cal_Cold_Obs` against `conformal_calibration_summary.csv`). *Note:* Must use pandas `ddof=1` `.std()`, **not** `sklearn.preprocessing.StandardScaler` (`ddof=0`), to match the `33/27/36/37/37` cluster well counts.

---

## 5. Model Reconstruction Feasibility

**(b) Findings inferred from source code & (d) Unresolved uncertainties:**
- **Scope:** `96` in-memory fits (`16` splits × `6` estimators: `XGBRegressor` A3, `RandomForestRegressor` A3, and `4` `XGBRegressor` CQR quantile models).
- **Status:** **Reproducible but not independently provable** (models were never saved).
- **Four Sources of Potential Numerical Nondeterminism:**
  1. **`n_jobs=-1` multi-threaded execution:** Parallel tree building and floating-point reduction across CPU threads in `XGBRegressor` and `RandomForestRegressor` (`loky` also emits a `wmic` fallback warning on Windows 11).
  2. **Environment/library drift (`requirements.txt` unbounded `>=` vs `.venv`):** Current `.venv` runs `xgboost 3.4.1`, `scikit-learn 1.9.0`, `numpy 2.5.2`, `scipy 1.18.0`; minor/major version changes in `hist` tree splitting and native `NaN` routing can introduce small prediction differences.
  3. **Single-order-statistic amplification (`n_cal_cold <= 28`):** Because `compute_conformal_quantile` returns the sample maximum (`q_level = 1.0`) for `Cold_Start` when `n_cold <= 28`, any small numerical shift on the maximum cold calibration residual propagates 1:1 into `Q90_Cold` / `Q95_Cold`.
  4. **Unconstrained independent CQR fitting:** The `4` CQR quantile models (`0.05, 0.95, 0.025, 0.975`) are fit independently without non-crossing constraints, producing raw `90%` quantile crossings (`8` Repeated, `32` Spatial).

---

## 6. Baseline Parity-Reference Inventory

**(a) Directly verified facts:**

| Reference | Available | Exact Source | Can Be Independently Compared? |
|---|:---:|---|---|
| **Temporal Test Point Preds, Intervals & Diagnostics (`188` rows)** | Yes | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_temporal.csv` (`180W/8C`) | **Yes** (exact row-level `Observed_WatLevel`, `Predicted_WatLevel`, Conformal/CQR 90/95 bounds; `Model` implicit `XGB A3`) |
| **Repeated Test Point Preds, Intervals & Diagnostics (`7,788` rows)** | Yes | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_repeated.csv` (`10` seeds, `7,448W/340C`) | **Yes** (row-level parity per `Seed_*`, `CSD_ID`, `DateMsr`) |
| **Spatial Test Point Preds, Intervals & Diagnostics (`3,844` rows)** | Yes | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_spatial.csv` (`5` clusters, `3,674W/170C`) | **Yes** (row-level parity per `Cluster_*`, `CSD_ID`, `DateMsr`) |
| **Repeated & Spatial Calibration Quantiles & `Cal_MAE` (`15` rows)** | Yes | `data/processed/advanced_ml/uncertainty/calibration/conformal_calibration_summary.csv` (`R2–16`) | **Yes** (`Q90/Q95_Warm/Cold`, `CQR_Q90/Q95_Adj`, `Cal_MAE_Warm/Cold`, `Cal_Warm/Cold_Obs`, `Cold_Fallback_Triggered`) |
| **Temporal Calibration Quantiles & `Cal_MAE`** | **Implicit only** | Omitted from `conformal_calibration_summary.csv`; inferable from `prediction_intervals_temporal.csv` | **Partial/Derived** (`Q90_Warm≈5.977103`, `Q95_Warm≈6.928353`, `Q90_Cold≈5.911561`, `Q95_Cold≈6.928353` via `(Upper-Lower)/2`; `Calibration_Cohort_MAE` = `2.685553` Warm, `4.975092` Cold) |
| **Aggregate Evaluation Metrics (`24r/8r/6r`)** | Yes | `evaluations/{uncertainty_metrics_summary,cqr_benchmark_comparison,spatial_uncertainty_analysis,warm_vs_cold_uncertainty}.csv` | **Yes** (`MAE, RMSE, MedAE, P90/P95_AE, Mean_Error=yhat-y, PICP, CovDev, MPIW, MedWidth`; `R²` omitted) |
| **Reliability & Applicability Bins (`18r/10r`)** | Yes | `reliability/{reliability_evidence_summary,applicability_extrapolation_audit}.csv` (`N=11,632` Repeated+Spatial) | **Yes** (bin counts, MAE, MedAE, Mean Width, Coverage; excludes Temporal `188` rows) |
| **Validation & Audit Reports (`10` gates, `28` checks)** | Yes | `validation/{leakage_validation_report,final_post_execution_audit}.csv` | **Yes** (structural/gate checks; note `AUDIT-21` omits `32` Spatial CQR 90% crossings & L29 has unquoted commas) |
| **`D_cal` Per-Row Calibration Residuals (`cal_resids`, `E90`, `E95`)** | **No** | Never persisted in `src/08_9_uncertainty_quantification.py` | **No** (`Missing reference`) |
| **Serialized Estimators (`XGB A3`, `RF A3`, `CQR XGB`) & Raw `RF A3` / `CQR` Preds** | **No** | `models/` empty; only `Model_Disagreement = \|xgb - rf\|` and post-adj CQR bounds saved | **No** (`Missing reference`; only `\|xgb - rf\|` & CQR bounds comparable) |

### Five-Tier Parity Classification & Justified Tolerances **(c) Proposed procedures**
1. **`Exact equality`:** `|diff| <= 1e-12` or exact integer/boolean/string match.
2. **`Floating-point within tolerance`:** `1e-12 < |diff| <=` metric-specific parity tolerance.
3. **`Numerical mismatch`:** Exceeds parity tolerance on numeric values.
4. **`Structural mismatch`:** Row count, schema, split/well membership, or key mismatch.
5. **`Missing reference`:** No persisted baseline artifact exists (e.g., `D_cal` rows, serialized models).

**Metric-Specific Tolerances:**
- **Point Predictions (`Predicted_WatLevel`):** `<= 1e-6` ft (deterministic) | **Parity-accept:** `<= 1e-3` ft (max `<= 1e-2` ft) under `n_jobs=-1` / `.venv` drift.
- **MAE & RMSE:** `<= 1e-4` ft (4-decimal CSV precision; `<= 1e-2` ft under `n_jobs=-1`/drift).
- **R²:** `<= 1e-4` against `G0_task3` recalculated R² (`<= 5e-4` under `n_jobs=-1`/drift).
- **Calibration Quantiles (`Q90_*`, `Q95_*`, `CQR_Q*_Adj`):** `<= 5e-5` ft (4-decimal CSV precision); flag `<= 1e-2` ft for `Q_Cold` when `n_cold <= 28` due to single-order-statistic sensitivity.
- **Interval Bounds (`Lower_*`, `Upper_*`, `CQR_*`):** `<= 1e-4` ft (`<= 1e-2` ft under `n_jobs=-1`/drift).
- **Coverage (`PICP_90`, `PICP_95`, `CovDev_*`):** `<= 1e-4` (with step-function caveat: 1 flipped boundary row shifts Temporal `N=188` by `0.0053`, Temporal Cold `N=8` by `0.1250`, Repeated `N=7,788` by `0.00013`).
- **Mean / Median Interval Width (`MPIW_*`, `MedWidth_*`):** `<= 1e-4` ft.

### Critical Question: Historical Identity vs. Parity-Verified New Experimental Baseline
**Answer:** Regenerated `D_cal` residuals **must be treated as a parity-verified new experimental baseline**, not proven identical to the frozen Stage `08.9` run. Because `D_cal` and the `96` fitted estimators were never saved, even exact test-set parity cannot mathematically prove bit-for-bit identity of every discarded calibration residual.

---

## 7. `D_cal` Recovery Feasibility

**(c) Proposed procedures:**
- **Output Filenames:** `dcal_residuals_temporal.csv` (`409` rows), `dcal_residuals_repeated.csv`, `dcal_residuals_spatial.csv`.
- **Required Schema (11+ columns):**
  `Regime, Split_ID, Model, CSD_ID, Date, Cohort, Observed_WatLevel, Predicted_WatLevel, Calibration_Residual, Previous_Observation_Count, Staleness_Days` **plus** `Row_Seq` (original dataset row index) to uniquely key the `36` same-date `(CSD_ID, DateMsr)` pairs.
- **Validation Checks:** Zero duplicate `(Regime, Split_ID, CSD_ID, Date, Row_Seq)` keys, exact `D_cal` row counts (`409` Temporal; `10` Repeated seeds; `5` Spatial clusters), zero unexpected `NaN`s in `Predicted_WatLevel` / `Calibration_Residual`, `ft` unit consistency, and SHA-256 `manifest.json`.

---

## 8. Temporal Holdout Investigation

**(a) Directly verified facts & (b) Findings inferred from `src/08_9_uncertainty_quantification.py`:**
- **Implemented in Code?** **YES.** Experiment 1 (`L369–443`) executes full Split Conformal and CQR calibration on `temp_cal` (`Temporal_Split == "validation"`, `N=409`: `408` Warm, `1` Cold -> triggers `n_cal_cold = 1 < 15` pooled fallback at `L419–428`), computes `cal_preds`, `cal_resids`, `q90_warm_temp`, `q95_warm_temp`, `q90_cold_temp`, `q95_cold_temp`, `cal_cohort_mae_warm_temp`, `cal_cohort_mae_cold_temp`, `cqr_q90_adj_temp`, `cqr_q95_adj_temp`, and applies them at `L468–485` to emit `prediction_intervals_temporal.csv` (`188` rows).
- **Persistence Omission vs. Absent Experiment?** **Purely a persistence omission.** `calibration_summary_records = []` is initialized at **`L555`** inside Experiment 2 (Repeated Grouped-Well), *after* Experiment 1 (`L361–540`) finished. Experiment 2 (`L647–664`) and Experiment 3 (`L908–925`) append `10 + 5 = 15` records, which `L1039–1040` exports to `conformal_calibration_summary.csv`.
- **Derived Parity Anchors:** `Calibration_Cohort_MAE = 2.685553` (Warm) / `4.975092` (Cold); inferred half-widths `(Upper - Lower)/2`: `Q90_Warm ≈ 5.977103`, `Q95_Warm ≈ 6.928353`, `Q90_Cold ≈ 5.911561`, `Q95_Cold ≈ 6.928353`.

---

## 9. Quantile Methodology

**(b) Findings inferred from source code & (c) Proposed procedures:**
- **Historical `08.9` Capped Quantile:** `q_level = min(1.0, np.ceil((n + 1) * (1 - alpha)) / n)` with `method="higher"`, which caps at the sample maximum when $k = \lceil (n+1)(1-\alpha) \rceil > n$ (e.g., `n_cold <= 28` for `90%`/`95%`).
- **Standard Split Conformal Quantile:** $k = \lceil (n+1)(1-\alpha) \rceil$ with $+\infty$ when $k = n + 1$.
- **Track C Requirement:** Emit **both** quantile formulations separately in Track C outputs so historical `08.9` parity can be checked without confounding finite-sample $+\infty$ behavior.

---

## 10. Proposed Isolated Execution Architecture

**(c) Proposed procedures:**
- **Code:** `src/extensions/module_a_reliability/track_c/`
- **Data/Outputs:** `data/processed/advanced_ml/extensions/module_a_reliability/track_c/`
- **Documentation:** `docs/research_extensions/`
- **Isolation Guarantee:** **Zero writes** to `src/08_9_uncertainty_quantification.py`, `data/processed/advanced_ml/uncertainty/`, or Task 5/6/7 artifacts.

---

## 11. Staged Execution Plan (C1–C9)

**(c) Proposed procedures:**

| Stage | Inputs | Actions | Expected Outputs | Validation Tests | Failure / Stop Conditions |
|---|---|---|---|---|---|
| **C1** | `groundwater_irregular_observation_features.csv`, `08.9` CSVs | Freeze & SHA-256 hash inputs/references; log `.venv` versions | `c1_environment_manifest.json` | All hashes match disk | Any hash mismatch -> **STOP** |
| **C2** | Input CSV, `08.9` CSVs | Reconstruct Temporal, 10-Seed Repeated, 5-Fold Spatial (`ddof=1`) splits | Split index tables | `0` overlap; exact `3247/409/188`, `108/28/34`, `5` clusters | Any split/well mismatch -> **STOP** |
| **C3** | C2 splits | Implement deterministic model wrapper; benchmark `n_jobs=-1` vs `n_jobs=1` on Temporal | `c3_threading_benchmark.csv` | Compare against `prediction_intervals_temporal.csv` | Unexplained structural mismatch -> **STOP** |
| **C4** | C2 Temporal split, C3 wrapper | Run Temporal Holdout; persist `dcal_residuals_temporal.csv` (`409` rows) + `188` test preds | `dcal_residuals_temporal.csv`, `preds_temporal.csv` | Parity vs `prediction_intervals_temporal.csv` & derived `Cal_MAE`/half-widths | Structural mismatch -> **STOP** |
| **C5** | C2 Repeated splits, C3 wrapper | Run 10-Seed Repeated; persist `dcal_residuals_repeated.csv` + test preds | `dcal_residuals_repeated.csv`, `preds_repeated.csv` | Parity vs `prediction_intervals_repeated.csv` & `R2–11` | Structural mismatch -> **STOP** |
| **C6** | C2 Spatial splits, C3 wrapper | Run 5-Fold Spatial; persist `dcal_residuals_spatial.csv` + test preds | `dcal_residuals_spatial.csv`, `preds_spatial.csv` | Parity vs `prediction_intervals_spatial.csv` & `R12–16` | Structural mismatch -> **STOP** |
| **C7** | C4–C6 outputs | Compute Historical `08.9` capped & Standard $+\infty$-aware quantiles; build full parity report | `track_c_parity_report.csv` | Classify every metric into 5-tier parity taxonomy | Unclassified/missing metrics -> **STOP** |
| **C8** | All Track C artifacts | Persist `manifest.json` with SHA-256s, seeds, threading, library versions | `manifest.json` | Verify `0` frozen-baseline mutations | Any frozen-baseline mutation -> **STOP** |
| **C9** | Track C outputs & `manifest.json` | Independent verifier audit of `D_cal` schemas, parity report, `git status --short` | Verifier `[done]` sign-off | All schemas, hashes, and read-only checks pass | Verifier rejection -> **STOP** |

---

## 12. Risk Register

**(b) Findings inferred & (c) Mitigations:**

| ID | Severity | Risk | Mitigation |
|---:|---|---|---|
| **R1** | **Critical** | `n_jobs=-1` non-determinism in `RF`/`XGB` shifts `Predicted_WatLevel` & `Q_Cold` maxima | Benchmark `n_jobs=-1` vs `n_jobs=1` in C3–C4; document exact tolerance tier |
| **R2** | **Critical** | `.venv` library version drift (`xgboost`/`sklearn`/`numpy`) alters native `NaN` tree splits | Record exact `.venv` versions in C1; report parity tier honestly without tuning |
| **R3** | **Critical** | Treating regenerated `D_cal` as proven identical to historical `08.9` residuals | Explicitly label as **"parity-verified new experimental baseline"** in manifest & docs |
| **R4** | **High** | Missing `Temporal_Holdout` row in `conformal_calibration_summary.csv` hides temporal `D_cal` drift | Validate against derived `Calibration_Cohort_MAE` (`2.685553`/`4.975092`) & `(Upper-Lower)/2` |
| **R5** | **High** | `n_cal_cold = 1` in Temporal (`k > n`) and `n_cal_cold <= 28` in Repeated/Spatial (`Q90_Cold == Q95_Cold`) | Emit both Historical `08.9` capped and Standard $+\infty$-aware conformal quantiles |
| **R6** | **High** | Accidental mutation of frozen `08.9` files or `src/08_9_uncertainty_quantification.py` | Strict `track_c/` isolation + pre/post SHA-256 & `git diff --stat` checks |
| **R7** | **High** | Same-date `(CSD_ID, DateMsr)` pairs (`36` rows) causing duplicate keys or join inflation in `D_cal` | Include `Row_Seq` in unique key and assert exact row counts |
| **R8** | **Medium** | `Mean_Error` sign confusion (`y_pred - y_true` in `08.9` vs `y_true - y_pred`) | Explicitly document sign convention in `track_c_parity_report.csv` |
| **R9** | **Medium** | Unstratified CQR raw 90% quantile crossings (`8` Repeated, `32` Spatial) | Track crossing counts separately; keep CQR parity distinct from Split Conformal |
| **R10** | **Medium** | Step-function PICP sensitivity on small cohorts (e.g., Temporal `Cold_Start` `N=8`: 1 row = `0.125`) | Check `Absolute_Error` & `Predicted_WatLevel` parity directly, not just PICP |
| **R11** | **Low** | `ddof=1` vs `ddof=0` z-score mismatch in `KMeans(5)` spatial clustering | Replicate `08.9` pandas `ddof=1` standardization; verify `33/27/36/37/37` well counts |
| **R12** | **Low** | `final_post_execution_audit.csv` L29 unquoted commas breaking naive CSV parsers | Do not parse L29 `Notes` as a parity target; use `evaluations/*.csv` and `intervals/*.csv` |

---

## 13. Unresolved Blockers

**(d) Unresolved uncertainties:**
1. **No persisted `D_cal` or serialized models** in the frozen Stage `08.9` directory, preventing direct bit-level proof of historical residual identity.
2. **Unquantified `n_jobs=-1` and `.venv` library drift** until C3–C4 executes the Temporal Holdout parity benchmark.

---

## 14. Final Recommendation

**Stop after this feasibility audit and await explicit authorization before executing Stages C1–C9.** All split reconstructions are verified exact (`0` mismatches), all parity references and tolerances are defined, and the isolated `track_c/` architecture ensures zero risk to the frozen Stage `08.9` baseline.
