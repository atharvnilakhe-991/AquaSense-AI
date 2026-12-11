# Phase 1, Module A, Task 9: Staleness-Conditioned Conformal Calibration (A1)

**Date:** 2026-12-08  
**Author:** `report-author` (synthesizing `pipeline-auditor` execution results `#126` and artifacts under `data/processed/advanced_ml/extensions/module_a_reliability/task09_staleness_conformal/`)  
**Scope:** Strictly **A1 (`A1_Staleness_Coarse`)** conformal calibration on recovered Stage `08.9` residuals/CQR scores and Task 8 A0 intervals. **`XGBRegressor_A3`** is the sole calibrated model (`RF_A3` is disagreement-only). No A2/A3 implementation, no Task 10+, no model retraining, and no Git operations were performed.

---

## 1. Objective and Scope

Task 9 evaluates whether conditioning conformal calibration on observation staleness (`A1_Staleness_Coarse`) improves subgroup calibration or interval efficiency relative to the **A0 Global Conformal Baseline** (Task 8) across `Temporal`, `Repeated`, and `Spatial` regimes.

---

## 2. Authoritative Input Inventory and Hashes

All `9` input CSVs (`6` from `stage08_9_recovery/`: `dcal_residuals_{temporal,repeated,spatial}.csv`, `dcal_cqr_scores_{temporal,repeated,spatial}.csv`; `3` from `task08_global_conformal/`: `task08_a0_intervals_{temporal,repeated,spatial}.csv`) were verified unchanged pre- and post-run (`post_run_unchanged: true`, `Model == XGBRegressor_A3`, zero unexpected `NaN`s).

---

## 3. A1 Grouping Methodology

`A1_Staleness_Coarse` stratifies `Warm_Start` (`Previous_Observation_Count >= 1`) into three staleness bins:
- `<=180d`
- `(180, 730.5]d`
- `>730.5d`

`Cold_Start (NaN)` (`Previous_Observation_Count == 0`) is kept strictly separate from `Warm_Start`.

---

## 4. Staleness Variable Definition and Units

Staleness is measured by `Staleness_Days` (`Days_Since_Previous`) in **days** (`float64`). It is structurally `NaN` on all `Cold_Start` rows (`1` Temporal, `280` Repeated, `138` Spatial calibration rows).

---

## 5. Calibration Group Sizes

Recorded in `task09_a1_fallback_audit.csv` (`128` rows across `16` splits):
- `<=180d`: `51` rows / `39` wells (Temporal); `88–157` rows / `20–25` wells (Repeated); `111–176` rows / `22–25` wells (Spatial).
- `(180, 730.5]d`: `338` rows / `105` wells (Temporal); `385–484` rows / `27–28` wells (Repeated); `436–496` rows / `26–28` wells (Spatial).
- `>730.5d`: `19` rows (Temporal); `11–29` rows (Repeated); `10–24` rows (Spatial).

---

## 6. Reliability Classifications

Per Task 7 policy (`Preferred >= 50 rows & >= 25 wells`, `Acceptable >= 30 rows & >= 15 wells`, `Below_Minimum < 30 rows OR < 15 wells`):
- `<=180d` and `(180, 730.5]d` are `Acceptable` or `Preferred` in `16/16` splits (`0/16` fallbacks).
- `>730.5d` is `Below_Minimum` in `16/16` splits.
- `Cold_Start` is `Cold_Pooled_Fallback` in Temporal (`Cal_N = 1`) and `Cold_Constrained_95_Tie` in Repeated (`Cal_N = 28`) and Spatial (`Cal_N = 27–29`).

---

## 7. Sparse-Group Handling and Fallback Decisions

- **`>730.5d` (`16/16` splits):** `Below_Minimum` -> `Merge_Adjacent` into `>180d` (`357` Temporal; `402–495` Repeated; `447–507` Spatial; all `Preferred`).
- **Temporal `Cold_Start` (`Cal_N = 1`):** `Cold_Pooled_Fallback` (`409` rows) in Historical (`SplitConf_Hist` & `CQR_Hist`), and `None (Standard_No_Fallback)` with $+\infty$ (`k=2 > 1`, `n_inf_90=8`) in Standard (`SplitConf_Std` & `CQR_Std`).

---

## 8. Historical Split-Conformal Methodology

`SplitConf_Hist` computes `q_level = min(1.0, ceil((n + 1)(1 - alpha)) / n)` with `np.quantile(..., method="higher")` and `n_cal_cold < 15` pooled fallback.

---

## 9. Standard Split-Conformal Methodology

`SplitConf_Std` computes $k = \lceil (n + 1)(1 - \alpha) \rceil$, selecting the $k$-th smallest residual when $k \le n$ and returning $+\infty$ when $k > n$ (preserving $+\infty$ bounds/widths explicitly).

---

## 10. Historical CQR Methodology

`CQR_Hist` applies the Historical `08.9` capped quantile rule to `dcal_cqr_scores_*.csv` stratified by `A1_Staleness_Coarse` (with `Cold_Pooled_Fallback` when `n_cal_cold < 15`).

---

## 11. Standard CQR Methodology

`CQR_Std` applies the Standard $+\infty$-aware quantile rule ($k = \lceil (n + 1)(1 - \alpha) \rceil$) to `dcal_cqr_scores_*.csv` stratified by `A1_Staleness_Coarse` (returning $+\infty$ when $k > n$).

---

## 12. Calibration / Evaluation Separation

All `16` splits maintain strict disjointness between calibration residuals (`409` Temporal, `6,247` Repeated, `3,272` Spatial) and evaluation intervals (`188` Temporal, `7,788` Repeated, `3,844` Spatial).

---

## 13. Per-Split Evaluation Results

Recorded in `task09_a1_metrics_by_split.csv` (`384` rows) and `task09_a1_calibration_quantiles.csv` (`512` rows), evaluating `MAE`, `RMSE`, `R2`, `PICP90/95`, `MPIW90/95`, `MedWidth90/95`, `MinWidth`, `MaxWidth`, `n_inf`, `n_finite`, `n_eval`, and `n_wells`.

---

## 14. Per-Cohort and Per-Staleness-Group Results

Recorded in `task09_a1_metrics_by_regime_group.csv` (`72` rows), keeping `Temporal`, `Repeated`, and `Spatial` strictly separate and `Warm_Start` separate from `Cold_Start`.

---

## 15. A0 versus A1 Comparison

Recorded in `task09_a1_vs_a0_comparison_regime.csv` (`72` rows) and `task09_a1_vs_a0_comparison_split.csv` (`384` rows) on exact matched `task08_a0_intervals_*.csv` rows (`PICP_90` / `MPIW_90`):
- **Temporal (`N = 188`):** `<=180d` (`N = 19`) tightens `SplitConf_Hist` `MPIW90` by `-16.79%` (`11.9542 -> 9.9474`, `PICP90 = 1.0000`); `>730.5d` (`N = 32`) rises `0.9688 -> 1.0000`; `Warm_Start` rises `0.9778 -> 0.9833`; Overall `SplitConf_Hist` rises `0.9734 -> 0.9787`.
- **Repeated (`N = 7,788`):** `<=180d` (`N = 1,807`) jumps `+2.99pp` (`0.8290 -> 0.8589` `SplitConf_Hist`, `MPIW +8.73%`) and `+5.15pp` (`0.8390 -> 0.8904` `CQR_Hist`, `MPIW +12.64%`); `Cold_Start` (`N = 340`) `CQR_Hist` jumps `+10.88pp` (`0.8412 -> 0.9500`) and `CQR_Std` `+6.18pp` (`0.8412 -> 0.9029`) via Cold stratification; Overall `CQR_Hist` rises `0.8801 -> 0.8907` (`+1.07pp`), while `SplitConf_Hist` **decreases slightly** `0.8659 -> 0.8631` (`-0.28pp`).
- **Spatial (`N = 3,844`):** `Cold_Start` (`N = 170`) `CQR_Hist` jumps `+11.18pp` (`0.7353 -> 0.8471`) and `CQR_Std` `+8.82pp` (`0.7353 -> 0.8235`); `>730.5d` (`N = 98`) rises `+2.04pp` (`0.8571 -> 0.8776` `SplitConf`); `(180,730.5]d` (`N = 2,740`) `SplitConf_Hist` rises `+1.35pp` (`0.7818 -> 0.7953`); however, **`<=180d` (`N = 836`) drops `-1.08pp` (`0.7141 -> 0.7033` `SplitConf_Hist`)**; Overall `SplitConf_Hist` rises `0.7734 -> 0.7812` (`+0.78pp`), while `CQR_Hist` **drops** `0.7739 -> 0.7651` (`-0.88pp`).

---

## 16. Coverage and Interval-Width Trade-offs

Staleness stratification reallocates interval width toward higher-error regimes (`<=180d` in Repeated widens `+8.73%` to gain `+2.99pp` coverage; `<=180d` in Temporal narrows `-16.79%` while maintaining `1.0000` coverage). In Spatial, geographic domain shift remains dominant and staleness stratification alone does not resolve under-coverage.

---

## 17. Infinite Intervals and Small-Sample Limitations

Temporal `Cold_Start` (`Cal_N = 1`) produces `n_inf_90 = 8` infinite intervals under `SplitConf_Std` and `CQR_Std`. `>730.5d` is too sparse for standalone calibration in all `16/16` splits and requires `Merge_Adjacent` into `>180d`.

---

## 18. Independent Verification

All `9` Task 9 output CSVs and this report are queued for independent read-only Python verification (`1e-12` tolerance) by `verifier-rec` (`#128`).

---

## 19. Integrity Verification

- **Script:** `src/extensions/module_a_reliability/task09_staleness_conformal.py` (`4.563s`, exit `0`, SHA-256 `b813c9e2dc6ce4cb205e6ff8156ef0e7c2e0b0e8755f9a919971c0561790e786`).
- **Master Manifest:** `data/processed/advanced_ml/extensions/module_a_reliability/task09_staleness_conformal/manifest.json` (SHA-256 `d9a00a798de4064d6f90ffb96dd39b36b416afaee89fa9730ca04368d8041264`; `9/9` disk SHA-256 match):
  - `task09_a1_calibration_quantiles.csv` (512 rows): `10c47e9bcc7c087f1eba04331adf7c045e9c1569785a0f1f391732ae2f9fec84`
  - `task09_a1_fallback_audit.csv` (128 rows): `8e66ca40cf4ed5fcd721db7ad1aa2856f811125632ec28980f286b956d1c8389`
  - `task09_a1_intervals_temporal.csv` (188 rows): `5a934fbcd1b2b4012ad1297d58c1a7d4fec2232e5ee1d78ac1acc7dcdfbdfb5a`
  - `task09_a1_intervals_repeated.csv` (7,788 rows): `735fd3bc5e8c421c010b6d8e5f238c6777c6e9587fcf727c6f765dbfecd098f4`
  - `task09_a1_intervals_spatial.csv` (3,844 rows): `6b05b635067b9f18baca6ddbba7e61dd63ca0131637711b2cd50815e129aeed1`
  - `task09_a1_metrics_by_split.csv` (384 rows): `c4f2bb3a370f8f98e5b02255453a8576e8c4c1fa365c425df57ed643c957ed4b`
  - `task09_a1_metrics_by_regime_group.csv` (72 rows): `4513a344288d3d7a966d017dadaa6449b6a8602eceddbe06bb9a4827dadb9f75`
  - `task09_a1_vs_a0_comparison_split.csv` (384 rows): `0fe44e09316468a713c9223b3b166eba9b2cc4bd62bac841e3a5571fe1a570e6`
  - `task09_a1_vs_a0_comparison_regime.csv` (72 rows): `7b8e609a5934a62f434d35e605e23c0229f232db61f6080960da045a9046aae6`

---

## 20. Scientific Limitations and Interpretation

All findings are **observed empirical outcomes** on the recovered Stage `08.9` splits, not causal claims or conditional coverage guarantees. In `Spatial`, geographic domain shift remains dominant (`PICP90 ≈ 0.7812` `SplitConf_Hist`), and in `Repeated`, `SplitConf_Hist` overall coverage is essentially unchanged (`-0.28pp`).
