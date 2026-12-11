# Phase 1, Module A, Task 8: Global Conformal Baseline (A0)

**Date:** 2026-12-08  
**Author:** `report-author` (synthesizing `pipeline-auditor` execution results `#118` and artifacts under `data/processed/advanced_ml/extensions/module_a_reliability/task08_global_conformal/`)  
**Scope:** Strictly **A0** (Global Conformal Baseline) computed from recovered Stage `08.9` artifacts. No A1/A2/A3 stratification, no Task 9+ work, no model retraining, no new point predictions, and no Git operations were performed.

---

## 1. Objective and Scope

Task 8 establishes the **A0 Global Conformal Baseline** reference against which reliability-stratified conformal methods (**A1** staleness, **A2** history count, **A3** combined) will be evaluated in Tasks 9–11. It evaluates Historical `08.9` capped split conformal, Standard $+\infty$-aware split conformal, and Conformalized Quantile Regression (CQR) across `Temporal`, `Repeated`, and `Spatial` regimes.

---

## 2. A0 Methodology

- **Split Conformal (`SplitConf_Hist`, `SplitConf_Std`):** Calibrated globally within each `(Regime, Split_ID, Cohort)` (`Warm_Start` vs. `Cold_Start` kept strictly separate).
- **CQR (`CQR_Hist`, `CQR_Std`):** Calibrated unstratified per `(Regime, Split_ID)` using exact Stage `08.9` CQR conformity scores (`dcal_cqr_scores_*.csv`).
- **Regime Separation:** `Temporal` (`1` split), `Repeated` (`10` seeds), and `Spatial` (`5` clusters) are evaluated strictly separately.

---

## 3. Authoritative Input Inventory and Hashes

All `9/9` recovered Stage `08.9` input CSVs under `data/processed/advanced_ml/extensions/module_a_reliability/stage08_9_recovery/` (`dcal_residuals_{temporal,repeated,spatial}.csv`, `dcal_cqr_scores_{temporal,repeated,spatial}.csv`, `prediction_intervals_{temporal,repeated,spatial}.csv`) were verified by SHA-256 and row count before and after execution (`0` cohort/residual mismatches).

---

## 4. Model Attribution

**`XGBRegressor_A3`** is the **sole** calibrated prediction model (`Model == XGBRegressor_A3` asserted on all `D_cal` rows). `RandomForestRegressor_A3` (`RF_A3`) is used **only** for `Model_Disagreement` diagnostics and is never attributed as calibrated.

---

## 5. Calibration / Evaluation Separation

Calibration residuals (`409` Temporal, `6,247` Repeated, `3,272` Spatial) and evaluation rows (`188` Temporal, `7,788` Repeated, `3,844` Spatial) are strictly disjoint per split (`0` `Row_Seq` overlap; `0` `CSD_ID` well overlap in Repeated and Spatial).

---

## 6. Calibration Group Sizes

Recorded in `task08_a0_group_sizes.csv` (`48` rows) with Task 7 classifications:
- **Temporal (`N_eval = 188`, `117` wells; Overall `Preferred`):** `Warm_Start` (`N_eval = 180`, `115` wells, `Preferred`); `Cold_Start` (`N_eval = 8`, `8` wells, `Cal_N = 1`, `Below_Minimum` / `Cold_Pooled_Fallback`).
- **Repeated (`N_eval = 7,788`, `149` wells; Overall `Preferred`):** `Warm_Start` (`N_eval = 7,448`, `144` wells, `Preferred`); `Cold_Start` (`N_eval = 340`, `149` wells, pooled `Preferred` / `Cold_Dedicated_Eligible`, per-seed `Cal_N = 28` = `Cold_Constrained_95_Tie`).
- **Spatial (`N_eval = 3,844`, `170` wells; Overall `Preferred`):** `Warm_Start` (`N_eval = 3,674`, `165` wells, `Preferred`); `Cold_Start` (`N_eval = 170`, `170` wells, pooled `Preferred` / `Cold_Dedicated_Eligible`, per-cluster `Cal_N = 27–29` = `Cold_Constrained_95_Tie`).

---

## 7. Historical Quantile Methodology

Recorded in `task08_a0_historical_quantiles.csv` (`32` rows):
$$q_{\text{level}} = \min\!\left(1.0,\; \frac{\lceil (n + 1)(1 - \alpha) \rceil}{n}\right), \quad \text{np.quantile}(\text{scores}, q_{\text{level}}, \text{method}=\text{"higher"})$$
When `n_cal_cold < 15` (Temporal `n_cal_cold = 1`), `Cold_Fallback_Triggered = True` applies the Stage `08.9` pooled fallback.

---

## 8. Standard Split-Conformal Methodology

Recorded in `task08_a0_standard_quantiles.csv` (`32` rows):
$$k = \lceil (n + 1)(1 - \alpha) \rceil$$
If $k \le n$, the $k$-th smallest calibration score is selected; if $k > n$, the quantile is **$+\infty$**, preserving $+\infty$ bounds and widths explicitly in `task08_a0_intervals_*.csv` and `n_inf` counts.

---

## 9. CQR Methodology

Recorded in `task08_a0_cqr_quantiles.csv` (`16` rows): unstratified per `(Regime, Split_ID)` using `dcal_cqr_scores_*.csv` under both Historical capped (`CQR_Hist`) and Standard $+\infty$-aware (`CQR_Std`) quantile rules.

---

## 10. Evaluation Results

Recorded in `task08_a0_metrics_by_regime_cohort.csv` (`36` rows) and `task08_a0_metrics_by_split.csv` (`192` rows). Parity against `stage08_9_recovery/prediction_intervals_*.csv` is exact across all `12` interval columns (`max_abs_diff <= 1.137e-13`, `100%` $+\infty$ sign match).

---

## 11. Temporal, Repeated, and Spatial Comparisons

All three regimes are reported strictly separately (Repeated and Spatial pooled metrics are **descriptive summaries** across `10` seeds / `5` clusters):
- **Temporal (`N = 188`, `MAE = 1.5444`):** `Warm_Start` (`MAE = 1.4822`): `SplitConf_Hist` `PICP90 = 0.9778` (`MPIW90 = 11.9542`), `SplitConf_Std` `PICP90 = 0.9778` (`MPIW90 = 11.8231`), `CQR_Hist`/`CQR_Std` `PICP90 = 0.9889` (`MPIW90 = 42.7598`/`42.7265`).
- **Repeated (`N = 7,788`, `MAE = 4.1423`):** `Warm_Start` (`MAE = 3.7602`): `SplitConf_Hist` `PICP90 = 0.8622` (`MPIW = 14.1115`), `SplitConf_Std` `PICP90 = 0.8609` (`MPIW = 13.9714`), `CQR_Hist` `PICP90 = 0.8818` (`MPIW = 45.4739`), `CQR_Std` `PICP90 = 0.8785` (`MPIW = 45.1840`).
- **Spatial (`N = 3,844`, `MAE = 5.0557`):** `Warm_Start` (`MAE = 4.4522`): `SplitConf_Hist` `PICP90 = 0.7684` (`MPIW = 13.5105`), `SplitConf_Std` `PICP90 = 0.7654` (`MPIW = 13.3846`), `CQR_Hist` `PICP90 = 0.7757` (`MPIW = 45.7226`), `CQR_Std` `PICP90 = 0.7752` (`MPIW = 45.6674`).

---

## 12. `Warm_Start` and `Cold_Start` Comparisons

Recorded in `task08_a0_warm_vs_cold_comparison.csv` (`12` rows):
- **Temporal `Cold_Start` (`N = 8`, `MAE = 2.9448`):** `SplitConf_Hist` `PICP90 = 0.8750` (`MPIW90 = 11.8231`); `SplitConf_Std` `PICP90 = 1.0000` (`MPIW90 = inf`, `n_inf = 8`); `CQR_Hist`/`CQR_Std` `PICP90 = 1.0000` (`MPIW90 = 58.5393`/`58.5059`).
- **Repeated `Cold_Start` (`N = 340`, `MAE = 12.5145`):** `SplitConf_Hist` `PICP90 = 0.9471` (`MPIW = 106.5104`); `SplitConf_Std` `PICP90 = 0.9059` (`MPIW = 62.9204`); `CQR_Hist`/`CQR_Std` `PICP90 = 0.8412` (`MPIW = 81.5785`/`81.3088`).
- **Spatial `Cold_Start` (`N = 170`, `MAE = 18.1005`):** `SplitConf_Hist` `PICP90 = 0.8824` (`MPIW = 108.2881`); `SplitConf_Std` `PICP90 = 0.8471` (`MPIW = 97.9082`); `CQR_Hist`/`CQR_Std` `PICP90 = 0.7353` (`MPIW = 81.7650`/`81.7086`).

---

## 13. Small-Sample Limitations

`Cold_Start` calibration sizes are small (`n_cal_cold = 1` in Temporal; `28` per seed in Repeated; `27–29` per cluster in Spatial), causing `Cold_Constrained_95_Tie` (`Q90 == Q95` when $n \le 28$) in Historical `08.9` and high variance in Standard Split Conformal.

---

## 14. Infinite-Interval Observations

In Temporal `Cold_Start` (`n_cal_cold = 1`, $k = \lceil 2 \times 0.90 \rceil = 2 > 1$), Standard Split Conformal yields `Q90_Cold_Std = inf` and `Q95_Cold_Std = inf`, producing `StdConf_Inf_Count_90 = 8` infinite-width intervals (`PICP90 = 1.0000`, `MPIW90 = inf`).

---

## 15. Coverage Shortfalls and Interpretation

Pooled A0 `SplitConf_Hist` `PICP90` falls below nominal `0.90` in **Repeated (`0.8659`)** and **Spatial (`0.7734`)**. These are **observed empirical results** under non-exchangeable temporal/spatial shifts and repeated-well dependence, not a claim that A0 or any grouping guarantees conditional coverage.

---

## 16. Independent Verification Results

This report and all `11` Task 8 output CSVs are queued for independent read-only Python verification (`1e-12` tolerance) by `verifier-rec` (`#120`).

---

## 17. Integrity Verification

- **Script:** `src/extensions/module_a_reliability/task08_global_conformal.py` (`0.957s`, exit `0`, SHA-256 `a7f9be77f6f515bcab3b089af9f044217e5803d1ed062d3b95b539d6f626fe37`).
- **Master Manifest:** `data/processed/advanced_ml/extensions/module_a_reliability/task08_global_conformal/manifest.json` (SHA-256 `74205cfda4eaac186d6dbc01f5e11e638a5cb3f26f563b1c1bfba8887bcec169`; `11/11` disk SHA-256 match):
  - `task08_a0_group_sizes.csv` (48 rows): `d62043425c0b8eb75f00854ca5b45d141c8db4ad409dd6a724d47e0ac9afaf6a`
  - `task08_a0_historical_quantiles.csv` (32 rows): `dfccf8f5d2ad4c46f200c8144bcbdcba780b5f76e6dfccf8634d875614d27485`
  - `task08_a0_standard_quantiles.csv` (32 rows): `2bbc038eea2ede872a316bdda74feb131a8823fd65be7079c42c56c8886ccacc`
  - `task08_a0_cqr_quantiles.csv` (16 rows): `68d49a969d7fed0cf76fe8dfed282a511e583efdde17264c8613c9ec56f1eda6`
  - `task08_a0_intervals_temporal.csv` (188 rows): `dea00da0eeb741e00aa1535c8a9578b9265b55734f0d2aa9763dcb4ef985f389`
  - `task08_a0_intervals_repeated.csv` (7,788 rows): `8d08de03e40d11b2667776889e9cacd3c586cf603a5bda2f0150ab8a7f938bff`
  - `task08_a0_intervals_spatial.csv` (3,844 rows): `fec0ae8aa5278aef7ce0b6d91bb36c4b5b2c334e363b3fe1a9904a8b2562f92b`
  - `task08_a0_metrics_by_split.csv` (192 rows): `e2d4e9f75f91baf253688bab9cf1df0bba1bf2636819aaa9cad426d29ba6502b`
  - `task08_a0_metrics_by_regime_cohort.csv` (36 rows): `d065368aee25460a925e518ba7d59d3ac72377ea6561e168f7cb7b4c5a22cf95`
  - `task08_a0_warm_vs_cold_comparison.csv` (12 rows): `b4bcbea636d414bee841e7483c0490a1825b5f3a3ac2e43778b034a326d240d7`
  - `task08_a0_quantile_method_comparison.csv` (48 rows): `a296b40a8992160d998955feae914bc9e6db76c218a56ab9a40afd2ce27a81cd`

---

## 18. Limitations and Reproducibility Instructions

- **Limitations:** A0 is a global baseline within `Warm_Start` / `Cold_Start`; it does not address heterogeneity by staleness or prior observation count (deferred to Tasks 9–11).
- **Re-run Command:** `.venv\Scripts\python.exe src/extensions/module_a_reliability/task08_global_conformal.py`
