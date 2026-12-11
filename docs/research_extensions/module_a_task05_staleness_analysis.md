# Phase 1, Module A — Task 5: Staleness vs. Prediction Error and Uncertainty Analysis

**Audit Date**: 2026-12-07  
**Script**: `src/extensions/module_a_reliability/task05_staleness_analysis.py`  
**Output Directory**: `data/processed/advanced_ml/extensions/module_a_reliability/task05_staleness_analysis/`  
**Python Environment**: `.venv\Scripts\python.exe` (`Python 3.13.7`, `numpy 2.5.2`, `pandas 3.0.5`, `scipy 1.18.0`, `matplotlib 3.11.1`)

---

## 1. Research Question

> *"How does groundwater prediction reliability change as the time since the previous observation increases, and does this relationship differ across Temporal, Repeated, and Spatial validation regimes?"*

---

## 2. Data Sources and Evidence Grades

All analyses were conducted strictly read-only on the **three Grade A persisted Stage `08.9` interval artifacts** (`G0_task3_metric_prediction_reconciliation.md`). No Grade B, C, or D artifacts were mixed, no baseline scripts were re-executed, and no `D_cal` residuals were reconstructed.

| Regime | Persisted Source Artifact | Evidence Grade | Rows (`Warm` / `Cold`) | Unique Wells (`Warm` / `Cold`) | Splits | Bytes | Verified Input SHA-256 |
| :--- | :--- | :---: | ---: | ---: | :---: | ---: | :--- |
| **Temporal** | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_temporal.csv` | **Grade A** | `188` (`180` / `8`) | `117` (`115` / `8`) | `1` (`Temporal_2023_2024`) | 82,805 | `a25ba4c79d180a1dc161744b97b2cdddeaeac05fec1490d641aa176781548dff` |
| **Repeated** | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_repeated.csv` | **Grade A** | `7,788` (`7,448` / `340`) | `149` (`144` / `149`) | `10` (`Seed_42`..`Seed_909`) | 3,369,009 | `4d96b4f5688dee48488611227bc6bb4ea7b1575db7f45501e7a1040c7a5a2ba4` |
| **Spatial** | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_spatial.csv` | **Grade A** | `3,844` (`3,674` / `170`) | `170` (`165` / `170`) | `5` (`Cluster_0`..`Cluster_4`) | 1,738,311 | `ea5743f7e84f3c25d66e2eae323dcad877b38d37c8928148674fb2f93e9b67b5` |

> [!NOTE]
> **Model Attribution Boundary**: The `Model` identifier column is absent from all three persisted Stage `08.9` interval CSVs and is **not** inferred in this analysis. All findings apply to the persisted `Predicted_WatLevel` and interval columns as recorded.

---

## 3. Methodology

- **Cadence-Aligned Staleness Binning**: On `Warm_Start` observations (`Days_Since_Previous` non-null), observations are partitioned into five interpretable bins aligned with semi-annual/annual monitoring cadences and the existing Stage `08.4` domain flags (`Long_Gap_Flag > 730.5d`, `Very_Long_Gap_Flag > 1095.75d`):
  1. `<=180d` (sub-semi-annual / high-frequency)
  2. `(180, 365.25]d` (semi-annual to annual)
  3. `(365.25, 730.5]d` (1–2 years)
  4. `(730.5, 1095.75]d` (2–3 years; `Long_Gap_Flag == 1`)
  5. `>1095.75d` (>3 years; `Very_Long_Gap_Flag == 1`)
  - `Cold_Start (NaN)` (`Previous_Observation_Count == 0`) is analyzed separately as a distinct cohort.
- **Error & Uncertainty Metrics**: For every bin and `Overall_Warm_Start` / `Cold_Start (NaN)` cohort, we compute `n`, `n_unique_wells`, `MAE`, `RMSE`, `MedAE`, `P90_AE`, `P95_AE`, `Error_Std`, mean & median `CQR_Interval_Width_90/95` and `Interval_Width_90/95`, and empirical `CQR_PICP_90/95` and `Conformal_PICP_90/95` coverage.
- **Continuous Association**: On `Warm_Start` rows, Spearman rank correlation ($\rho$, $p$-value) is computed between `Days_Since_Previous` and `Absolute_Error`, `CQR_Interval_Width_90/95`, and `Interval_Width_90/95` per regime, alongside **per-seed** (10 seeds) and **per-cluster** (5 clusters) Spearman ranges in `staleness_spearman_by_split.csv`.

---

## 4. Statistical Safeguards

1. **Strict Regime Separation**: Temporal (`188`), Repeated (`7,788`), and Spatial (`3,844`) are analyzed **strictly separately** and never pooled as `11,820` independent samples.
2. **Non-Independence Within Regimes**: Repeated (`10` seeds across `149` overlapping wells) and Spatial (`5` clusters across `170` wells) contain repeated well/observation appearances; per-split Spearman distributions (`Split_Rho_Mean`, `Min`, `Max`) are reported alongside pooled-regime $\rho$.
3. **Low-Sample Flagging (`n < 30`)**: Bins with `n < 30` are explicitly flagged (`Low_Sample_Flag = True`): Temporal `<=180d` (`n=19`), Temporal `>1095.75d` (`n=2`), Temporal `Cold_Start` (`n=8`), and Spatial `>1095.75d` (`n=20`).
4. **Association != Causation**: Observed differences across staleness bins reflect observational monitoring-cadence confounding (e.g., high-frequency monitoring of stressed/volatile wells) rather than a causal effect of gap length on physical predictability.

---

## 5. Results

### 5.1 A. Staleness Distribution (`staleness_distribution_summary.csv`)
All three regimes have `0` values with `Days_Since_Previous <= 0`.

| Regime | `Days_Count` | Mean (d) | Median (d) | Std (d) | Min (d) | P5 | P25 | P75 | P90 | P99 | Max (d) | `Long_Gap=1` | `Very_Long_Gap=1` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Temporal** | `180` | `372.37` | `361.0` | `207.97` | `2.0` | `176.0` | `183.0` | `383.0` | `746.0` | `825.12` | `1,119.0` | `32` | `2` |
| **Repeated** | `7,448` | `280.87` | `329.0` | `225.01` | `1.0` | `6.0` | `181.0` | `365.0` | `377.0` | `750.0` | `6,189.0` | `184` | `39` |
| **Spatial** | `3,674` | `284.85` | `338.5` | `211.50` | `1.0` | `6.0` | `181.0` | `365.0` | `377.0` | `750.0` | `6,189.0` | `98` | `20` |

### 5.2 B. Staleness vs. Prediction Error (`staleness_error_by_bin.csv` & `staleness_spearman_correlations.csv`)

| Regime | Cohort / Bin | `n` (`Wells`) | Flag | `MAE` (ft) | `RMSE` (ft) | `MedAE` (ft) | `P90_AE` (ft) | `P95_AE` (ft) | `Error_Std` (ft) |
| :--- | :--- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Temporal** | `Overall_Warm_Start` | `180` (`115`) | — | `1.482` | `2.000` | `1.107` | `3.223` | `4.090` | `1.981` |
| **Temporal** | `<=180d` | `19` (`19`) | `n<30` | `1.076` | `1.286` | `1.048` | `2.056` | `2.359` | `1.220` |
| **Temporal** | `(180, 365.25]d` | `90` (`65`) | — | `1.640` | `2.231` | `1.171` | `3.463` | `5.047` | `2.210` |
| **Temporal** | `(365.25, 730.5]d` | `39` (`38`) | — | `1.357` | `1.793` | `1.103` | `3.669` | `4.044` | `1.813` |
| **Temporal** | `(730.5, 1095.75]d` | `30` (`30`) | — | `1.360` | `1.830` | `0.999` | `2.671` | `2.948` | `1.794` |
| **Temporal** | `>1095.75d` | `2` (`2`) | `n<30` | `2.523` | `2.695` | `2.523` | `3.282` | `3.377` | `3.568` |
| **Temporal** | `Cold_Start (NaN)` | `8` (`8`) | `n<30` | `2.945` | `3.664` | `2.294` | `5.938` | `6.431` | `3.287` |
| **Repeated** | `Overall_Warm_Start` | `7,448` (`144`) | — | `3.760` | `8.835` | `1.432` | `8.823` | `14.430` | `8.834` |
| **Repeated** | `<=180d` | `1,807` (`117`) | — | `4.424` | `10.290` | `1.558` | `10.165` | `16.023` | `10.291` |
| **Repeated** | `(180, 365.25]d` | `4,083` (`139`) | — | `3.708` | `8.805` | `1.418` | `8.569` | `14.430` | `8.802` |
| **Repeated** | `(365.25, 730.5]d` | `1,374` (`136`) | — | `3.184` | `7.136` | `1.340` | `7.138` | `12.811` | `7.135` |
| **Repeated** | `(730.5, 1095.75]d` | `145` (`50`) | — | `2.476` | `4.231` | `1.280` | `5.983` | `9.376` | `4.238` |
| **Repeated** | `>1095.75d` | `39` (`17`) | — | `3.515` | `4.924` | `2.452` | `7.751` | `9.513` | `4.923` |
| **Repeated** | `Cold_Start (NaN)` | `340` (`149`) | — | `12.515` | `19.976` | `7.637` | `28.811` | `49.687` | `19.946` |
| **Spatial** | `Overall_Warm_Start` | `3,674` (`165`) | — | `4.452` | `6.693` | `2.576` | `11.686` | `15.901` | `6.690` |
| **Spatial** | `<=180d` | `836` (`135`) | — | `4.993` | `7.332` | `2.820` | `12.269` | `15.712` | `7.320` |
| **Spatial** | `(180, 365.25]d` | `2,025` (`159`) | — | `4.502` | `6.754` | `2.652` | `12.121` | `16.275` | `6.750` |
| **Spatial** | `(365.25, 730.5]d` | `715` (`156`) | — | `3.829` | `5.889` | `2.201` | `10.040` | `14.915` | `5.822` |
| **Spatial** | `(730.5, 1095.75]d` | `78` (`57`) | — | `3.189` | `4.991` | `2.174` | `7.292` | `11.158` | `4.915` |
| **Spatial** | `>1095.75d` | `20` (`19`) | `n<30` | `4.033` | `5.236` | `3.717` | `6.608` | `8.911` | `5.364` |
| **Spatial** | `Cold_Start (NaN)` | `170` (`170`) | — | `18.101` | `24.576` | `13.778` | `36.317` | `48.536` | `24.476` |

- **Continuous `Warm_Start` Spearman `Days_Since_Previous` vs. `Absolute_Error` (Descriptive Only)**:
  - **Temporal**: $\rho = -0.0262$ (`n=180`).
  - **Repeated**: descriptive pooled $\rho = -0.0528$ (`n=7,448` dependent rows across `10` seeds and `144` overlapping wells; conventional pooled $p$-values are not valid inferential evidence due to cross-seed/well dependence); 10-seed mean $-0.0486$, range $[-0.1157, +0.0706]$.
  - **Spatial**: descriptive pooled $\rho = -0.0753$ (`n=3,674` dependent rows across `5` spatial folds); 5-cluster mean $-0.0144$, range $[-0.0622, +0.0535]$.

### 5.3 C. Staleness vs. Uncertainty & Coverage (`staleness_uncertainty_by_bin.csv`)
- **CQR 90% Widths & Coverage**: On `Warm_Start` rows, mean `CQR_Width_90` is nearly flat across staleness bins (**Temporal**: `42.0–44.2 ft`; **Repeated**: `43.3–46.8 ft`; **Spatial**: `44.9–46.1 ft`), then jumps on `Cold_Start (NaN)` to `58.54 / 81.58 / 81.77 ft`. Descriptive `Warm_Start` Spearman $\rho$ with `CQR_Interval_Width_90` is weak across all regimes: Temporal $-0.0739$, Repeated $-0.0451$ (10-seed range $[-0.1405, +0.1295]$), Spatial $+0.0272$ (5-cluster range $[-0.2729, +0.1197]$; pooled Repeated/Spatial $\rho$ values are descriptive only due to repeated-seed, overlapping-well, and spatial-fold dependence).
- **Split Conformal Widths**: `Interval_Width_90/95` is constant within every individual split (`Spearman_Rho = NaN` per split).
- **Empirical 90% Coverage (`CQR_PICP_90` / `Conformal_PICP_90`)**:
  - **Temporal**: `>= 0.967` across all `Warm_Start` bins (`Cold_Start` `n=8`: CQR `1.000`, Conformal `0.875`).
  - **Repeated**: Lowest `Warm_Start` coverage occurs in `<=180d` (`0.839 / 0.829`), rising monotonically to `(730.5, 1095.75]d` (`0.931 / 0.924`); `Cold_Start` (`n=340`): CQR `0.841` vs. Conformal `0.947` (`106.51 ft` mean width).
  - **Spatial**: Lowest `Warm_Start` coverage occurs in `<=180d` (`0.734 / 0.714`), rising to `(730.5, 1095.75]d` (`0.846 / 0.859`); `Cold_Start` (`n=170`): CQR `0.735` vs. Conformal `0.882` (`108.29 ft` mean width).

### 5.4 D & E. `Warm_Start` vs. `Cold_Start` & Validation-Regime Comparison
- **Descriptive Cohort Differences (`Warm_Start` vs. `Cold_Start`)**: Across all three regimes, `Cold_Start` MAE is higher than `Warm_Start` MAE—**2.0x** in Temporal (`2.945` vs. `1.482 ft`), **3.3x** in Repeated (`12.515` vs. `3.760 ft`), and **4.1x** in Spatial (`18.101` vs. `4.452 ft`). These are **descriptive cohort differences** and do **not** establish a causal effect of observation history.
- **Generated Figures & Output SHA-256s**:
  - `staleness_distribution_summary.csv` (`3r`, `775 B`): `9ee1e0fb6ff4c6c48dd665aa18a78645f60de2bbe03ccb4f6913381233e25bca`
  - `staleness_error_by_bin.csv` (`21r`, `3,930 B`): `24dce7278ff9479f51f54aaffd7e77463770d1e1d9ff0926ff74d275253adb32`
  - `staleness_uncertainty_by_bin.csv` (`21r`, `5,709 B`): `85fd68eb37a07ba648d6800a06e2e2f8d0ab0258c294723be63a218d9edf3f3c`
  - `staleness_spearman_correlations.csv` (`15r`, `2,140 B`): `0ea3c66a42e32af3d53f8b33b983466292e2bb34924e1e85105c9440585d8edb`
  - `staleness_spearman_by_split.csv` (`80r`, `5,761 B`): `ab28f281d16fd06a67901a1165b1c2ff41843803f95e9138ec3b02cb23b2618f`
  - `fig1_staleness_distribution.png` (`176,762 B`): `527897d07ffee4dd7a284e681773b3b46ba154d7c2d07eceb0ab8b302cbef7b9`
  - `fig2_error_vs_staleness_bins.png` (`262,637 B`): `7a14519e16f0f5fa96d38b68a3154cc46255c6cea579fd538992f5a98ad23b94`
  - `fig3_uncertainty_coverage_vs_staleness.png` (`346,631 B`): `7caac0f53d4f909066b8c89dfca74f5734cf6deb2a2a8705b78c199665464cc0`

---

## 6. Limitations

1. **Observational Confounding**: In Repeated and Spatial regimes, `<=180d` observations exhibit *higher* `MAE` (`4.424 / 4.993 ft`) and *lower* empirical coverage (`0.829–0.839 / 0.714–0.734`) than `(730.5, 1095.75]d` (`2.476 / 3.189 ft`), likely because wells with dynamic/stressed water levels are monitored more frequently.
2. **Small-Sample Bins (`n < 30`)**: Temporal `<=180d` (`n=19`), `>1095.75d` (`n=2`), `Cold_Start` (`n=8`), and Spatial `>1095.75d` (`n=20`) have wide sampling uncertainty.
3. **Missing `Model` Metadata**: `Model` identifier is absent from `08.9` interval CSVs and is not inferred.
4. **Conformal & CQR Artifacts**: Split Conformal widths are constant per split/cohort; CQR exhibits `8` Repeated and `32` Spatial raw 90% quantile crossings.

---

## 7. Scientific Interpretation

The empirical evidence refutes a simple monotonic "longer gap = worse prediction" pattern on `Warm_Start` observations. Within `Warm_Start` observations, continuous `Days_Since_Previous` exhibits weak descriptive Spearman correlations ($\rho \approx -0.03$ to $-0.08$, with per-seed/per-cluster ranges spanning negative to positive) and non-monotonic bin behavior likely reflecting monitoring-cadence confounding. Descriptively, `Cold_Start` cohorts exhibit `2.0x–4.1x` higher MAE than `Warm_Start` cohorts across regimes, though these cohort differences do not establish a causal effect of observation history.

---

## 8. Implications for Module A

1. **Staleness Alone Is Insufficient**: `Days_Since_Previous` cannot serve as a standalone reliability indicator; staleness alone fails to capture the large descriptive error differences between `Cold_Start` and `Warm_Start` cohorts or the elevated error in high-frequency (`<=180d`) `Warm_Start` observations.
2. **Coverage Calibration Mismatch**: Both CQR and Split Conformal under-cover high-frequency (`<=180d`) `Warm_Start` observations in Repeated (`0.83–0.84`) and Spatial (`0.71–0.73`) regimes, motivating further diagnostic evaluation of observation-history depth before designing reliability indicators.

---

## 9. Recommendations for Task 6

1. **Analyze `Previous_Observation_Count` Against Prediction Errors and Uncertainty**: Conduct a regime-separated diagnostic of `Previous_Observation_Count` against `Absolute_Error`, CQR/Split Conformal interval widths, and empirical coverage across Temporal, Repeated, and Spatial regimes (without defining final Task 7 reliability thresholds).
