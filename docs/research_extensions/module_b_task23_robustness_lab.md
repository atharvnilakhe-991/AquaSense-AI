# Module B — Task 23 (G5): Robustness and Generalization Laboratory

## 1. Objective & Scope
Task 23 evaluates the robustness and consistency of **Module A (Tasks 1–13)** and **Module B (Tasks 14–22)** across four structured dimensions:
1. **Regime-wise robustness** (`Temporal_Holdout`, `Repeated_Grouped_Well`, `Spatial_Cluster`)
2. **Prediction-error tail risk & reliability-group robustness**
3. **Conformal calibration robustness & split-level stability (`A0`–`A3`)**
4. **Outcome-blind monitoring-policy weight sensitivity (`25/75`, `50/50`, `75/25`) & selection/rank stability**

No models were retrained, no predictions or residuals were regenerated, and no upstream Module A or Tasks 14–22 artifacts were modified.

## 2. Authoritative Inputs & Preservation
- Source dataset: `groundwater_irregular_observation_features.csv` (`28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20`).
- Upstream manifests verified unchanged (`100%`): Module A final report (`c4142a419af357d5e384ce1d7283b6fe343e7be006452aa6a2e72e7e22c94b46`), Task 21 & Task 22 final scientific reviews, and Tasks `14–22` manifests.

## 3. Regime-Wise Robustness (Parts A & C)
- **Module A (`A0`–`A3`, `SplitConf_Std` 90%)**:
  - `Temporal_Holdout` (`188` rows): `PICP90 >= 0.9681` (`A2` lowest `MPIW90 = 10.45` and lowest interval score `10.91`).
  - `Repeated_Grouped_Well` (`7,788` rows, `10` seeds): `PICP90 = 0.8580–0.8715` (`8/10` seeds `< 0.90`; `A3` achieves `0.8715` at `MPIW90 = 19.27` vs `A0` `16.11`).
  - `Spatial_Cluster` (`3,844` rows, `5` clusters): `PICP90 = 0.7690–0.7927` (`2/5` clusters `< 0.90`, minimum cluster `PICP90 = 0.4532` in `A0` to `0.4783` in `A3`). Pooled averages do not mask substantial geographic undercoverage.
- **Module B (`Tasks 21–22`)**: All `3` regime labels share identical `161/162` eligible-well populations (`6` dates × `3` budgets); therefore they represent descriptive regime-labelled runs rather than independent geographic replications. Two distinct metrics must be separated (`task23_module_b_regime_robustness.csv`):
  1. **Evaluability Rate (`Evaluable_Selected_Wells / K * 100`)**: Across `K = 16 / 32 / 48`, `AquaSense_Priority` (`2.08% / 11.46% / 23.96%`) exceeds `Stalest-First` (`1.04% / 2.60% / 18.75%`), while both trail `Random_Selection` (`66.26% / 66.73% / 66.32%`, `~66.4%` mean evaluability rate — **not** network event capture) due to historical non-random persistence in inactive wells.
  2. **Network Event Capture Fraction (`Unique_Events_Captured / Total_Eligible_Unique_Events * 100`)**: Across `K = 16 / 32 / 48`, `Random_Selection` captures `9.89% / 19.96% / 29.77%` (`12.59 / 25.42 / 37.91` events), `AquaSense_Priority` captures `0.26% / 2.91% / 9.39%` (`0.33 / 3.67 / 11.50` events), and `Stalest-First` captures `0.13% / 0.65% / 7.32%` (`0.17 / 0.83 / 9.00` events).

## 4. Tail-Risk & Reliability-Group Findings (Part B)
| Regime | Cohort | N | Median `\|y - yhat\|` | P90 | P95 | Max (Sample-Dependent) |
|---|---|---:|---:|---:|---:|---:|
| `Temporal_Holdout` | `ALL` | 188 | 1.133 | 3.445 | 4.290 | 7.333 |
| `Temporal_Holdout` | `Cold_Start` *(small sample)* | 8 | 2.294 | 5.938 | 6.431 | 6.924 |
| `Repeated_Grouped_Well` | `ALL` | 7,788 | 1.500 | 9.893 | 15.488 | 87.825 |
| `Repeated_Grouped_Well` | `Cold_Start` | 340 | 7.637 | 28.811 | 49.687 | 87.825 |
| `Spatial_Cluster` | `ALL` | 3,844 | 2.769 | 13.312 | 17.709 | 100.784 |
| `Spatial_Cluster` | `Cold_Start` | 170 | 13.778 | 36.317 | 48.536 | 100.784 |

Heavy right-tail errors are concentrated in `Cold_Start` (`P95 = 48.5–49.7` m in `Spatial` and `Repeated`) and `2/5` weak spatial clusters. The `Temporal_Holdout` `Cold_Start` `P95 = 6.431` m is based on only `N = 8` observations (small-sample descriptive statistic; not reliable subgroup tail-risk evidence). Out of `157` non-empty `A3` calibration cells, `83` fall below the Task 7 minimum (`30` rows, `15` wells), triggering fallback for `15.03%` of evaluation rows.

## 5. Outcome-Blind Policy Weight Sensitivity & Stability (Part D)
Evaluated `W_25_75`, `W_50_50` (exact Task 20 parity verified, `0` rank/score mismatches), and `W_75_25` across `6` dates (`969` rows) and `K = 16, 32, 48`:
- **Feature Independence**: Mean Spearman $\rho(R_{\text{stale}}, R_{\text{hist\_deficit}}) = 0.299$ (`[0.124, 0.453]`), confirming low redundancy between staleness and observation history.
- **Rank & Selection Overlap vs `50/50`**:
  - `W_25_75` vs `W_50_50`: Spearman $\rho = 0.906$ (`[0.885, 0.926]`); mean Jaccard = `0.865` (`K=16`), `0.865` (`K=32`), `0.767` (`K=48`).
  - `W_75_25` vs `W_50_50`: Spearman $\rho = 0.887$ (`[0.798, 0.933]`); mean Jaccard = `0.865` (`K=16`), `0.878` (`K=32`), `0.768` (`K=48`).
- **Exploratory Outcome Evaluation** (strictly after frozen outcome-blind selection): Higher history-deficit weighting (`W_25_75`) yields `3.13% / 15.10% / 31.94%` evaluability (`K=16/32/48`), `W_50_50` yields `2.08% / 11.46% / 23.96%`, and `W_75_25` yields `1.04% / 4.69% / 18.06%`. These exploratory results are **not** used to retune `50/50`.

## 6. Answers to All 20 Research Questions (`RQ01`–`RQ20`)
Documented in full in `cross_analysis/task23_research_question_assessment.csv` (`20` rows):
- **RQ01–RQ07 (Module A)**: `A0–A3` behavior is only partially consistent across regimes (`Temporal` >=96.8% vs `Spatial` 76.9%–79.3%); `A3` improves `Spatial`/`Repeated` coverage at wider widths (`18.94–19.27` m), while `Cold_Start` and `2/5` spatial clusters retain severe right-tail error and undercoverage.
- **RQ08–RQ15 (Module B)**: `AquaSense_Priority_v1.0` consistently beats `Stalest-First` (`+1.04` to `+8.85 pp`) across budgets, while trailing `Random_Selection` due to open-loop non-random persistence in dormant wells; weight sensitivity produces smooth rank/membership shifts ($\rho \approx 0.89–0.91$) with no universally superior weighting.
- **RQ16–RQ20 (Overall)**: Robust conclusions are spatial distribution shift undercoverage, non-random historical persistence bias in open-loop evaluation, and `AquaSense >= Stalest-First` event capture. `Task 19 Widest-Interval` remains blocked (`0/18` feasible).

## 7. Validation, Manifest & Final Verdict
- **Outputs**: `15` CSVs across `7` subdirectories + `cross_analysis/task23_manifest.json` (`T23_MANIFEST_15_OF_15: True`).
- **Validation Tests (`22/22` PASS in `cross_analysis/task23_validation_results.csv`, `0` hard-coded `True` literals)**:
  - **14 Genuine Executable Data/Hash/Math Assertions** (`12` non-overlapping: `V01`/`V03` source SHA-256, `V02`/`V05` upstream manifests & reviews, `V04` Module A SHA-256, `V10` PICP bounds, `V11` tail-risk error <= `1e-12`, `V12` `11,820` residual count, `V14` exact Task 20 `50/50` parity, `V15` weight sum = `1.0`, `V16` pre-`t_d` feature check, `V17` 4-key tie-break sort, `V18` `51`-row Jaccard bounds, `V19` `54`-row frozen outcome check).
  - **8 Structural / Proxy Checks** (`V06` regime set, `V07` approach set, `V08` reliability approach set, `V09` Task 7 label subset, `V13` row-count proxy `3*969`, `V20` shared-pool note check, `V21` `20`-row RQ table count, `V22` Widest-Interval absence). Note: `V13` and `V21` verify structural counts rather than semantic leakage or text claims; semantic leakage and text claims were verified independently by script and report inspection.
- **Final Scientific Verdict**: **`VERIFIED — PASS WITH LIMITATIONS`** (Task 19 Widest-Interval remains blocked/unassessable; shared `161/162` pools in Module B; open-loop non-random historical persistence; dependent well/spatial errors; exploratory weight sensitivity only). Ready for **G6 Final Integration** upon explicit authorization.
