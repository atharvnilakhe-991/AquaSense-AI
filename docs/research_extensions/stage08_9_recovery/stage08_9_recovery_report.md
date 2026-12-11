# Stage 08.9 Recovery and Complete Regeneration Report (Track C)

**Date:** 2026-12-08  
**Author:** `report-author` (synthesizing `pipeline-auditor` execution results `#108` and artifacts under `data/processed/advanced_ml/extensions/module_a_reliability/stage08_9_recovery/`)  
**Scope:** Strictly isolated Track C execution (`recover_stage08_9.py`). Zero frozen baseline files (`src/08_9_uncertainty_quantification.py`, `data/processed/advanced_ml/uncertainty/`, root `models/`), Task 5/6/7 files, or Git state were modified.

---

## 1. Recovery Methodology & Original Source References

The recovery script `src/extensions/module_a_reliability/stage08_9_recovery/recover_stage08_9.py` (SHA-256 `4151659a24e9db05d5a2fdbfb7a8e3e7e97deafc7f256eeaf2937855a5bd457b`) reproduces the exact workflow of `src/08_9_uncertainty_quantification.py` (1,355 lines):
- **Features & Target:** `FEATURES_A3` (20 columns = 8 environmental + 12 `HISTORY_STATE_FEATURES`), target `WatLevel` (`ft`), zero imputation, zero feature scaling, zero target transformation, preserving structural `NaN`s for native XGBoost/RandomForest routing.
- **Models & Hyperparameters:** `XGBRegressor` A3 (`500`, `lr=0.05`, `max_depth=6`, `min_child_weight=2`, `subsample=0.8`, `colsample_bytree=0.8`, `reg:squarederror`, `random_state=42`, `n_jobs=-1`), `RandomForestRegressor` A3 (`400`, `max_depth=None`, `min_samples_split=2`, `min_samples_leaf=1`, `random_state=42`, `n_jobs=-1`), and `4` `CQR XGBRegressor` quantile models (`300`, `lr=0.05`, `max_depth=5`, `subsample=0.8`, `colsample_bytree=0.8`, `reg:quantileerror`, `quantile_alpha` in `{0.05, 0.95, 0.025, 0.975}`, `random_state=42`, `n_jobs=-1`).
- **Isolation:** All models are persisted under `models/extensions/stage08_9_recovery/` and all outputs under `data/processed/advanced_ml/extensions/module_a_reliability/stage08_9_recovery/`.

---

## 2. Dataset Hashes

- **Input Dataset:** `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv`
- **Shape & Coverage:** `3,844` rows × `31` columns, `170` unique `CSD_ID` wells (`2000-04-04` to `2024-05-01`).
- **Verified SHA-256 (unchanged pre- and post-run):** `28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20`.

---

## 3. Split Reconstruction

All three evaluation regimes were reconstructed and verified against the frozen Stage `08.9` CSVs **before training**, with **`0` mismatches**:
- **Temporal Holdout (`1` split):** `train = 3,247` (`2000–2019`), `cal = 409` (`2020–2022`), `test = 188` (`2023–2024`).
- **Repeated Grouped-Well (`10` seeds, `SEEDS=[42, 101, 202, 303, 404, 505, 606, 707, 808, 909]`):** `108` train / `28` cal / `34` test wells per seed (`38,440` split-membership rows).
- **Spatial Cluster (`5` folds):** `KMeans(n_clusters=5, random_state=42, n_init=10)` on `(LatDD, LongDD)` standardized with pandas `ddof=1`, plus `80/20` (`random_state=42`) dev/cal well split (`19,220` split-membership rows).

---

## 4. Model Configurations

All **`96/96` fitted estimators** (`16` splits × `6` estimators) were persisted under `models/extensions/stage08_9_recovery/`:
- **`80` `.ubj` files:** `16` `XGBRegressor` A3 point models + `64` `CQR XGBRegressor` quantile models (`4` per split).
- **`16` `.joblib` files:** `16` `RandomForestRegressor` A3 reference models.
- Full hyperparameter metadata is recorded in `model_config_snapshot.json`.

---

## 5. Training Execution Details

- **Runtime:** `164.44s` (exit code `0`) using `.venv\Scripts\python.exe`.
- **Environment:** `Python 3.13.7`, `numpy 2.5.2`, `pandas 3.0.5`, `scikit-learn 1.9.0`, `xgboost 3.4.1`, `lightgbm 4.7.0`, `scipy 1.18.0` (recorded in `environment_manifest.json` and `execution_log.txt`).

---

## 6. `D_cal` Generation

Per-row calibration residuals (`dcal_residuals_{temporal,repeated,spatial}.csv`) and CQR calibration scores (`dcal_cqr_scores_{temporal,repeated,spatial}.csv`) were persisted with **`0` duplicate keys** (`dup_keys=0`):
- **Temporal:** `409` rows (`408` Warm, `1` Cold).
- **Repeated (`10` seeds):** `6,247` rows (`280` Cold).
- **Spatial (`5` folds):** `3,272` rows (`138` Cold).
- **Schema:** `Regime, Split_ID, Model, CSD_ID, Date, Cohort, Observed_WatLevel, Predicted_WatLevel, Calibration_Residual, Previous_Observation_Count, Staleness_Days, Row_Seq` (`Row_Seq` preserves the `36` same-date `(CSD_ID, DateMsr)` pairs). The only `NaN`s in `dcal_residuals_*.csv` are `Staleness_Days` on the `1 / 280 / 138` `Cold_Start` calibration rows; `dcal_cqr_scores_*.csv` has `na=0`.

---

## 7. Temporal Holdout Recovery

The omitted Temporal Holdout calibration summary (`Temporal_2023_2024`, `408` Warm / `1` Cold calibration rows; `188` evaluation rows) was recovered in `calibration_summary_historical08_9.csv`:
- `Cold_Fallback_Triggered = True` (`n_cal_cold = 1 < 15` triggers Stage `08.9` pooled fallback).
- `Q90_Warm = 5.977103` ft, `Q90_Cold = 5.911561` ft, `CQR_Q90_Adj = 0.256284` ft.

---

## 8. Quantile Methodology

Both quantile formulations were computed and persisted separately:
- **Historical `08.9` Capped Quantile (`calibration_summary_historical08_9.csv`):** `min(1.0, ceil((n + 1)(1 - alpha)) / n)` with `method="higher"` and `n_cal_cold < 15` pooled fallback.
- **Standard Split-Conformal Reference (`calibration_summary_standard_conformal.csv`):** $k = \lceil (n+1)(1-\alpha) \rceil$ with $+\infty$ when $k = n+1$ (never capping at $n$ and never excluding $+\infty$ from coverage/width). On Temporal `Cold_Start` (`n_cold = 1`, `k = 2`), `Q90_Cold_Std = inf` and `Q95_Cold_Std = inf` (`StdConf_Inf_Count_90 = 8` on Cold_Start eval rows, yielding `StdConf_PICP_90 = 1.000000` vs. Historical `0.875000`).

---

## 9. Evaluation Results

Persisted in `evaluation_metrics_summary.csv` (24 rows) and `warm_vs_cold_comparison.csv` (6 rows):
- **Temporal (`N = 188`):** `MAE = 1.544436` ft, `R2 = 0.998851`, `Conformal_PICP_90 = 0.973404`, `CQR_PICP_90 = 0.989362`.
- **Repeated (`10` seeds, `N = 7,788`):** `MAE = 4.142346` ft, `R2 = 0.979492`, `Conformal_PICP_90 = 0.865948` (`StdConf = 0.862866`), `CQR_PICP_90 = 0.880072`.
- **Spatial (`5` folds, `N = 3,844`):** `MAE = 5.055746` ft, `R2 = 0.982452`, `Conformal_PICP_90 = 0.773413` (`StdConf = 0.768991`), `CQR_PICP_90 = 0.773933`.

---

## 10. Baseline Parity Grades

Across **`676` parity checks** in `baseline_parity_report.csv` (SHA-256 `35cebdd75ba3dc0a197e90f687b20816221e71ec85fd5885f5c4e2985af7e5d1`) and `baseline_parity_summary.json` (`7c0f74f8b0968e0868c39206b3aa2ba661dbc6d53e36c471d9f20f1a6cadef2d8`):
- **Grade Counts:** `199 Grade A`, `473 Grade B`, **`0 Grade C`**, **`0 Grade D`**, `4 Grade E` (the 4 missing historical references: `conformal_calibration_summary` omitted Temporal row, `D_cal_Per_Row_Residuals`, `Fitted_Models_96_Estimators`, and `Raw_RF_And_CQR_Predictions`).
- **Row-Level Max Absolute Differences (`<= 8.55e-14` ft):** `Predicted_WatLevel <= 5.68e-14`, `Model_Disagreement <= 8.55e-14`, `Lower_90 / Upper_90 <= 5.68e-14`, `CQR_Lower_90 / CQR_Upper_90 <= 5.68e-14`, `Absolute_Error <= 1.42e-14`.
- **Aggregate Eval CSV Diffs (4-decimal rounding in frozen `08.9`):** `MAE <= 4.93e-05` ft, `PICP90 <= 4.91e-05`.

---

## 11. Limitations

1. **Parity-Verified New Experimental Baseline:** Because the original `D_cal` residuals and `96` fitted estimators were never persisted in Stage `08.9`, this recovery is a **parity-verified new experimental baseline** (machine-precision parity on all persisted test/calibration outputs), not a mathematically provable bit-for-bit identity of discarded historical `D_cal` objects.
2. **Environment & Threading:** Executed under `n_jobs=-1` and current `.venv` package versions (`xgboost 3.4.1`, `scikit-learn 1.9.0`).

---

## 12. Reproducibility Instructions & SHA-256 Manifest

- **Re-run Command:** `.venv\Scripts\python.exe src/extensions/module_a_reliability/stage08_9_recovery/recover_stage08_9.py`
- **Master Manifest:** `data/processed/advanced_ml/extensions/module_a_reliability/stage08_9_recovery/manifest.json` (SHA-256 `58f10f43b2e1006fc9153efef8c1efec4f6127e93534bc6d670f08c8027de0a5`) covering all `21` output artifacts:
  - `calibration_summary_historical08_9.csv`: `92ebf41de9f52a09138490bdcd7a9876c77c254f8da6a401d9a2c44b3eaa2cfa`
  - `calibration_summary_standard_conformal.csv`: `0ee6465b29739b3053651b675ff55285b9e3022bdc359b60af83230c0a19baf3`
  - `evaluation_metrics_summary.csv`: `a54146ce7706f3923628201d0b3cd1b7cb446136e7264a203639e84a862e6b21`
  - `baseline_parity_report.csv`: `35cebdd75ba3dc0a197e90f687b20816221e71ec85fd5885f5c4e2985af7e5d1`
  - `baseline_parity_summary.json`: `7c0f74f8b0968e0868c39206b3aa2ba661dbc6d53e36c471d9f20f1a6cadef2d8`
