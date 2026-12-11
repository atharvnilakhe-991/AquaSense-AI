# Phase 1, Module A, Task 10: History-Conditioned Conformal Calibration (A2)

**Date:** 2026-12-08  
**Author:** `report-author` (synthesizing `pipeline-auditor` execution results `#133` and artifacts under `data/processed/advanced_ml/extensions/module_a_reliability/task10_history_conformal/`)  
**Scope:** Strictly **A2 (`A2_Count_Coarse_v2`)** conformal calibration on recovered Stage `08.9` residuals/CQR scores, Task 8 A0 intervals, and Task 9 A1 intervals. **`XGBRegressor_A3`** is the sole calibrated model (`RF_A3` is disagreement-only). No A3/Task 11 implementation, no model retraining, and no Git operations were performed.

---

## 1. Objective and Scope

Task 10 evaluates whether conditioning conformal calibration on prior observation count (`A2_Count_Coarse_v2`: `0 (Cold_Start)`, `1-5`, `6-20`, `>20`) improves subgroup calibration or interval efficiency relative to **A0** (Global, Task 8) and **A1** (Staleness, Task 9) across `Temporal`, `Repeated`, and `Spatial` regimes.

---

## 2. Authoritative Input Inventory and Hashes

All `12` inputs (`6` from `stage08_9_recovery/`, `3` from `task08_global_conformal/`, `3` from `task09_staleness_conformal/`) were verified unchanged pre- and post-run (`post_run_unchanged: true`, `Model == XGBRegressor_A3`, 1-to-1 `(Regime, Split_ID, Row_Seq)` CQR score join).

---

## 3. `A2_Count_Coarse_v2` Methodology

- **Groups:** `0 (Cold_Start)`, `1-5`, `6-20`, `>20` on `Previous_Observation_Count`, keeping `Warm_Start` (`>=1`) strictly separate from `Cold_Start (0)`.
- **CQR Conditioning:** Conditioned per `(Regime, Split_ID, History_Group)` using `dcal_cqr_scores_*.csv`.
- **Quantile Formulations:** Both Historical `08.9` capped (`min(1.0, ceil((n+1)(1-alpha))/n)`, `method="higher"`, `n_cal_cold < 15` pooled fallback) and Standard Split-Conformal ($k = \lceil (n+1)(1-\alpha) \rceil$, $+\infty$ when $k > n$) are computed for SplitConformal and CQR.

---

## 4. Group-Size & Fallback Audit (`task10_a2_fallback_audit.csv`, 128 rows)

Applying Task 7 policy (`Preferred >= 50 rows & >= 25 wells`, `Acceptable >= 30 rows & >= 15 wells`):
- **Temporal (`1` split):** `1-5` (`3` rows / `2` wells -> `Below_Minimum`) merges adjacent into `1-20` (`212` rows, both Hist & Std); `6-20` (`209` rows / `56` wells) and `>20` (`196` rows / `77` wells) stay dedicated (`Preferred`); `Cold_Start` (`Cal_N = 1`) uses `Cold_Pooled_Fallback` (`409` rows) in Historical and `None (Standard_No_Fallback)` with $+\infty$ (`k=2 > 1`, `n_inf_90 = 8`) in Standard.
- **Repeated (`10` seeds):** `Seed_707` `>20` has `89` rows but only `12` unique wells (`< 15` -> `Below_Minimum`), triggering `Merge_Adjacent` into `>5` (`384` rows, `>= 22` wells) in `1/10` seeds; all other `9/10` seeds pass `1-5`, `6-20`, `>20` without fallback (`Cold_Start` `Cal_N = 28` dedicated `Cold_Constrained_95_Tie`).
- **Spatial (`5` clusters):** `0/5` Warm fallbacks (`1-5`: `122–133` rows / `26–28` wells; `6-20`: `323–359` / `24–26`; `>20`: `100–193` / `16–19`); `Cold_Start` (`27–29`) dedicated `Cold_Constrained_95_Tie`.

---

## 5. Per-Regime Results & A2 vs A0 / A1 Comparisons

Recorded in `task10_a2_metrics_by_regime_group.csv` (72 rows), `task10_a2_metrics_by_split.csv` (384 rows), `task10_a2_vs_a0_comparison_regime.csv` (72 rows), and `task10_a2_vs_a1_comparison_regime.csv` (72 rows) (`PICP_90` / `MPIW_90`):
- **Temporal (`N = 188`):** `>20` (`N = 145`) tightens `SplitConf_Hist` `MPIW90` `-15.31%` vs A0 (`11.9542 -> 10.1244`, `PICP90 = 0.9724`); `Warm_Start` (`N = 180`) tightens `MPIW90` `-10.24%` vs A0 and `-10.31%` vs A1 (`PICP90 = 0.9722` vs `0.9778` A0 / `0.9833` A1); `6-20` (`N = 26`) rises `+3.85pp` vs A0 (`0.9615 -> 1.0000`).
- **Repeated (`N = 7,788`):** `>20` (`N = 1,846`) rises `+1.95pp` vs A0 (`0.8196 -> 0.8391` `SplitConf_Hist`, `MPIW +8.64%`) and `+3.52pp` (`0.8315 -> 0.8667` `CQR_Hist`, `MPIW +11.95%`), while `6-20` (`N = 4,042`) drops `-0.96pp` (`0.8768 -> 0.8671` `SplitConf_Hist`); Overall `SplitConf_Hist` `0.8659` (`+0.28pp` vs A1 `0.8631`), `CQR_Hist` `0.8876` (`+0.76pp` vs A0 `0.8801`, `-0.31pp` vs A1 `0.8907`); `Cold_Start` matches A1 (`0.9500` `CQR_Hist`).
- **Spatial (`N = 3,844`):** `>20` (`N = 871`) improves `+4.82pp` vs A0 (`0.6762 -> 0.7245` `SplitConf_Hist`), `1-5` (`N = 777`) dips `-0.77pp` (`0.7941 -> 0.7864` `SplitConf_Hist`, rises `+1.42pp` to `0.8095` `CQR_Hist`); Overall `SplitConf_Hist` reaches `0.7825` (`+0.91pp` vs A0, `+0.13pp` vs A1) and `CQR_Hist` reaches `0.7841` (`+1.01pp` vs A0, `+1.90pp` vs A1 `0.7651`), though Spatial under-coverage vs `0.90` remains dominated by geographic shift.

---

## 6. Scientific Assessment per Method

- **`Historical SplitConf`:** `APPROVED WITH LIMITATIONS` (exact parity-preserving baseline; `n_cal_cold < 15` pooled fallback masks finite-sample $+\infty$ in Temporal Cold_Start, and Repeated/Spatial under-coverage persists).
- **`Standard SplitConf`:** `APPROVED WITH LIMITATIONS` (mathematically exact finite-sample $+\infty$ handling; Temporal `Cold_Start` yields `n_inf_90 = 8`; Spatial geographic shift still causes under-coverage).
- **`Historical CQR`:** `APPROVED WITH LIMITATIONS` (strongest `Cold_Start` Repeated/Spatial gains `+10.88pp` / `+11.18pp` vs A0, but `4x` wider Warm intervals and `n_cal_cold < 15` fallback).
- **`Standard CQR`:** `APPROVED WITH LIMITATIONS` (mathematically exact $+\infty$-aware CQR; `n_inf_90 = 8` on Temporal `Cold_Start`, wide Warm intervals).

---

## 7. Independent Verification & Integrity

- **Independent Verification:** Queued for `verifier-rec` (`#135`) read-only Python check (`1e-12` tolerance) across `11,820` rows.
- **Script:** `src/extensions/module_a_reliability/task10_history_conformal.py` (`6.226s`, exit `0`, SHA-256 `f59f86576b391820a6eb9da9e47d5d8d28d61d0ae9b54c57cb817c2f454fc40b`).
- **Master Manifest:** `data/processed/advanced_ml/extensions/module_a_reliability/task10_history_conformal/manifest.json` (SHA-256 `28930718e00a727625c8e655ab72f8824c520085d548765f91458c635a8ad78e`; `11/11` disk SHA-256 match):
  - `task10_a2_calibration_quantiles.csv` (512 rows): `e6af2fc9a8006eb127c6fcca5cc0b46164c1ea40c04f91b03ca6027f01d7746c`
  - `task10_a2_fallback_audit.csv` (128 rows): `744c840b14b0481f34cddeb57cd9128ecf062fdfdc025538780cdaf1e82e2921`
  - `task10_a2_intervals_temporal.csv` (188 rows): `7bf12b991810d2b94e4cbde14cfa0bcc99b3fd52881cc43cf448bd3762040632`
  - `task10_a2_intervals_repeated.csv` (7,788 rows): `13ce005137288af976468446f543bbb191786574bd75af685fa1bf47791c27c2`
  - `task10_a2_intervals_spatial.csv` (3,844 rows): `6b2575fcebed875734e5cbbb7c59fa4b4f7da1c9869dcc1f9aa261b12e54e32e`
  - `task10_a2_metrics_by_split.csv` (384 rows): `0648a6241f51265d9e02a22784bcfba69a0bd5c1381776dfd51ce569de2eac09`
  - `task10_a2_metrics_by_regime_group.csv` (72 rows): `5bf7e6fb040e4eba56db4a663047ea66579ad09880dcd6105b14d58e264dda98`
  - `task10_a2_vs_a0_comparison_split.csv` (384 rows): `161dce0c3f54010a9dc23b657623f811f627c04b5162e07f2b5ae189f113ff30`
  - `task10_a2_vs_a0_comparison_regime.csv` (72 rows): `67673888a47dcdbc1708593f73a1840c41aa54cdcd0f15cb9c004bbb50fbb7fc`
  - `task10_a2_vs_a1_comparison_split.csv` (384 rows): `c2c3ddeb562943f4b3cded541695ff6c13038b077b1d71b58c1316e8c569c5d7`
  - `task10_a2_vs_a1_comparison_regime.csv` (72 rows): `f1325cb9b98a65efde260a6d1354ac30bec784b6235eba34151bfbdc1e9b10a9`
