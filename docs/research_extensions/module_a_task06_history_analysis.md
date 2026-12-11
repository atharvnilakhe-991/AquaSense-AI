# Phase 1, Module A — Task 6: Observation-History Depth (`Previous_Observation_Count`) vs. Prediction Error and Uncertainty

**Audit Date**: 2026-12-07  
**Script**: `src/extensions/module_a_reliability/task06_history_analysis.py`  
**Output Directory**: `data/processed/advanced_ml/extensions/module_a_reliability/task06_history_analysis/`  
**Python Environment**: `.venv\Scripts\python.exe` (`Python 3.13.7`, `numpy 2.5.2`, `pandas 3.0.5`, `scipy 1.18.0`, `matplotlib 3.11.1`)

---

## 1. Research Objective

Evaluate how groundwater prediction error, conformal/CQR interval widths, and empirical coverage vary as a function of **`Previous_Observation_Count`** (the primary explanatory variable) across **Temporal**, **Repeated**, and **Spatial** validation regimes, keeping regimes strictly separated and reporting all multi-seed/multi-cluster associations as **descriptive only**.

---

## 2. Input Datasets and Integrity Verification

All analyses were executed strictly read-only on the **three Grade A persisted Stage `08.9` interval artifacts** (`manifest.json` verified `sha256_match: true`, `0` input modifications, `warm_cold_mapping_mismatches = 0`):

| Regime | Relative Path | Evidence Grade | Rows (`Warm` / `Cold`) | Unique Wells (`Warm` / `Cold`) | Bytes | Verified Input SHA-256 |
| :--- | :--- | :---: | ---: | ---: | ---: | :--- |
| **Temporal** | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_temporal.csv` | **Grade A** | `188` (`180` / `8`) | `117` (`115` / `8`) | 82,805 | `a25ba4c79d180a1dc161744b97b2cdddeaeac05fec1490d641aa176781548dff` |
| **Repeated** | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_repeated.csv` | **Grade A** | `7,788` (`7,448` / `340`) | `149` (`144` / `149`) | 3,369,009 | `4d96b4f5688dee48488611227bc6bb4ea7b1575db7f45501e7a1040c7a5a2ba4` |
| **Spatial** | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_spatial.csv` | **Grade A** | `3,844` (`3,674` / `170`) | `170` (`165` / `170`) | 1,738,311 | `ea5743f7e84f3c25d66e2eae323dcad877b38d37c8928148674fb2f93e9b67b5` |

- **Strict Cohort Mapping**: Across all `11,820` rows, `Cold_Start` corresponds **strictly** to `Previous_Observation_Count == 0` and `Warm_Start` to `Previous_Observation_Count > 0` (`0` mismatches).
- **Model Attribution Boundary**: The `Model` identifier column is absent from all three persisted `08.9` CSVs and is **not** inferred.

---

## 3. Methodology

- **Distribution-Driven Grouping Rule**: Observations are grouped into `0 (Cold_Start)`, `1 (Single_Prior)` (where lag-2/rolling-std features are still `NaN`), `2-5`, `6-10`, `11-15`, `16-20`, `21-30`, and `>30`, alongside `Overall`, `Warm_Start`, and `Cold_Start (0)` summaries. Exact per-count metrics are also exported in `history_metrics_exact_counts.csv` (`123` rows).
- **Low-Sample Flag**: Groups with `n < 30` are flagged (`Low_Sample_Flag = True`).
- **Inclusive Bound Coverage Verification**: Empirical 90%/95% CQR and Split Conformal coverage are computed directly from `Observed_WatLevel` and inclusive `[Lower, Upper]` bounds (`0` mismatches against persisted `Covered_90/95` and `CQR_Covered_90/95` booleans; `max |width - (Upper - Lower)| <= 8.53e-14`).

---

## 4. Observation-Count Distribution (`history_distribution_summary.csv`)

All regimes have `0` missing values for `Previous_Observation_Count` (`min=0`, `max=45`).

| Regime | Cohort | `rows` | `unique_wells` | `min` | `max` | `mean` | `median` | `std` | `P25` | `P75` | `P90` | `P95` | `zero_history_count` |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Temporal** | `Overall` | `188` | `117` | `0` | `45` | `24.85` | `23.0` | `11.21` | `21.0` | `31.0` | `42.0` | `43.0` | `8` |
| **Temporal** | `Warm_Start` | `180` | `115` | `1` | `45` | `25.95` | `23.0` | `10.12` | `21.0` | `31.0` | `42.0` | `43.0` | `0` |
| **Repeated** | `Overall` | `7,788` | `149` | `0` | `45` | `13.94` | `12.0` | `10.23` | `6.0` | `20.0` | `29.0` | `35.0` | `340` |
| **Repeated** | `Warm_Start` | `7,448` | `144` | `1` | `45` | `14.58` | `13.0` | `10.01` | `6.0` | `20.0` | `29.0` | `35.0` | `0` |
| **Spatial** | `Overall` | `3,844` | `170` | `0` | `45` | `13.64` | `12.0` | `9.89` | `6.0` | `20.0` | `27.0` | `33.0` | `170` |
| **Spatial** | `Warm_Start` | `3,674` | `165` | `1` | `45` | `14.27` | `13.0` | `9.67` | `6.0` | `20.0` | `28.0` | `33.0` | `0` |

---

## 5. Prediction-Error Analysis (`history_error_by_count_group.csv`)

| Regime | Count Group | `n` (`Wells`) | Flag | `MAE` (ft) | `RMSE` (ft) | `MedAE` (ft) | `P90_AE` (ft) | `P95_AE` (ft) | `Error_Std` (ft) |
| :--- | :--- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Temporal** | `0 (Cold_Start)` | `8` (`8`) | `n<30` | `2.945` | `3.664` | `2.294` | `5.938` | `6.431` | `3.287` |
| **Temporal** | `1 (Single_Prior)` | `7` (`6`) | `n<30` | `2.185` | `3.072` | `1.209` | `4.268` | `5.800` | `3.103` |
| **Temporal** | `2-5` / `6-10` / `11-15` | `2` / `1` / `1` | `n<30` | `2.502 / 2.840 / 0.585` | `2.874 / 2.840 / 0.585` | `2.502 / 2.840 / 0.585` | `3.633 / 2.840 / 0.585` | `3.774 / 2.840 / 0.585` | `1.998 / — / —` |
| **Temporal** | `16-20` | `24` (`21`) | `n<30` | `1.207` | `1.753` | `0.995` | `2.316` | `2.801` | `1.716` |
| **Temporal** | `21-30` | `92` (`62`) | — | `1.288` | `1.614` | `1.084` | `2.672` | `3.329` | `1.623` |
| **Temporal** | `>30` | `53` (`36`) | — | `1.804` | `2.439` | `1.450` | `4.045` | `5.296` | `2.267` |
| **Repeated** | `0 (Cold_Start)` | `340` (`149`) | — | `12.515` | `19.976` | `7.637` | `28.811` | `49.687` | `19.946` |
| **Repeated** | `1 (Single_Prior)` | `331` (`144`) | — | `3.512` | `7.560` | `1.611` | `7.618` | `11.606` | `7.568` |
| **Repeated** | `2-5` | `1,229` (`136`) | — | `3.383` | `7.758` | `1.426` | `7.245` | `12.253` | `7.753` |
| **Repeated** | `6-10` | `1,458` (`131`) | — | `3.421` | `8.412` | `1.220` | `7.608` | `14.057` | `8.406` |
| **Repeated** | `11-15` | `1,376` (`122`) | — | `3.516` | `8.237` | `1.274` | `8.254` | `15.016` | `8.240` |
| **Repeated** | `16-20` | `1,208` (`115`) | — | `3.686` | `8.779` | `1.394` | `8.760` | `13.678` | `8.776` |
| **Repeated** | `21-30` | `1,216` (`92`) | — | `4.399` | `9.817` | `1.668` | `10.732` | `15.722` | `9.819` |
| **Repeated** | `>30` | `630` (`33`) | — | `4.852` | `11.384` | `1.968` | `11.128` | `14.110` | `11.372` |
| **Spatial** | `0 (Cold_Start)` | `170` (`170`) | — | `18.101` | `24.576` | `13.778` | `36.317` | `48.536` | `24.476` |
| **Spatial** | `1 (Single_Prior)` | `166` (`165`) | — | `4.677` | `7.167` | `2.590` | `12.621` | `18.383` | `7.144` |
| **Spatial** | `2-5` | `611` (`155`) | — | `4.138` | `6.412` | `2.295` | `11.321` | `15.913` | `6.387` |
| **Spatial** | `6-10` | `726` (`149`) | — | `4.065` | `6.328` | `2.380` | `10.966` | `15.450` | `6.323` |
| **Spatial** | `11-15` | `685` (`140`) | — | `4.123` | `6.401` | `2.295` | `10.682` | `16.857` | `6.403` |
| **Spatial** | `16-20` | `615` (`132`) | — | `4.249` | `6.315` | `2.583` | `11.080` | `14.864` | `6.314` |
| **Spatial** | `21-30` | `610` (`107`) | — | `4.798` | `7.037` | `2.894` | `12.631` | `15.913` | `7.037` |
| **Spatial** | `>30` | `261` (`37`) | — | `6.658` | `8.552` | `5.799` | `13.439` | `17.035` | `8.452` |

---

## 6. Uncertainty Analysis (`history_uncertainty_by_count_group.csv`)

- **CQR Widths**: Across `Warm_Start` groups (`1` to `>30`), mean `CQR_Width_90` remains nearly flat (**Temporal**: `41.07–44.37 ft`; **Repeated**: `44.55–47.97 ft`; **Spatial**: `44.45–46.30 ft`), whereas `0 (Cold_Start)` jumps to `58.54 / 81.58 / 81.77 ft` (95% CQR: `108.77 / 120.55 / 118.88 ft`).
- **Split Conformal Widths**: `Conformal_Width_90` is constant per split/cohort (`11.954 ft` Temporal Warm, `11.823 ft` Temporal Cold; `14.03–14.15 ft` Repeated Warm vs `106.51 ft` Cold; `12.46–13.64 ft` Spatial Warm vs `108.29 ft` Cold).

---

## 7. Coverage Analysis (`history_uncertainty_by_count_group.csv`)

| Regime | `0 (Cold_Start)` CQR90 / Conf90 | `1 (Single_Prior)` CQR90 / Conf90 | `2-5` CQR90 / Conf90 | `6-10` CQR90 / Conf90 | `11-15` CQR90 / Conf90 | `16-20` CQR90 / Conf90 | `21-30` CQR90 / Conf90 | `>30` CQR90 / Conf90 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Temporal** | `1.000 / 0.875`* | `1.000 / 0.857`* | `1.000 / 1.000`* | `1.000 / 1.000`* | `1.000 / 1.000`* | `1.000 / 0.958`* | `1.000 / 1.000` | `0.962 / 0.962` |
| **Repeated** | `0.841 / 0.947` | `0.891 / 0.858` | `0.889 / 0.880` | `0.906 / 0.881` | `0.904 / 0.875` | `0.894 / 0.874` | `0.866 / 0.822` | **`0.765 / 0.816`** |
| **Spatial** | `0.735 / 0.882` | `0.789 / 0.777` | `0.797 / 0.799` | `0.800 / 0.822` | `0.803 / 0.794` | `0.774 / 0.774` | `0.769 / 0.749` | **`0.598 / 0.506`** |

*\*Flagged `n < 30` in Temporal (`<=20` groups).*

---

## 8. Correlation Analysis (`history_spearman_correlations.csv`, Descriptive Only)

All Repeated (`10` seeds) and Spatial (`5` folds) pooled correlations are **descriptive only** (no pooled $p$-values used as inferential evidence).

| Regime (`Warm_Start`) | `n` (`Wells`) | $\rho$ (`Absolute_Error`) | $\rho$ (`CQR_Interval_Width_90`) | $\rho$ (`CQR_Interval_Width_95`) |
| :--- | ---: | ---: | ---: | ---: |
| **Temporal** | `180` (`115`) | `+0.0570` | `+0.1743` | `+0.1590` |
| **Repeated** *(descriptive)* | `7,448` (`144`) | `+0.0741` | `+0.0588` | `+0.0986` |
| **Spatial** *(descriptive)* | `3,674` (`165`) | `+0.1001` | `-0.0071` | `+0.0554` |

---

## 9. Per-Seed and Per-Cluster Results (`history_spearman_by_split.csv`)

- **Repeated (10 Seeds, `n=651–833` Warm)**: `Absolute_Error` $\rho$ mean `+0.0680` (std `0.0533`, range `[-0.0531, +0.1328]`); `CQR_Interval_Width_90` $\rho$ mean `+0.0579` (range `[-0.0741, +0.1638]`).
- **Spatial (5 Clusters, `n=615–824` Warm)**: `Absolute_Error` $\rho$ mean `+0.0247` (std `0.0910`, range `[-0.0538, +0.1402]`); `CQR_Interval_Width_90` $\rho$ mean `+0.0636` (range `[-0.0183, +0.2490]`).

---

## 10. Well-Level Sensitivity Analysis (`history_well_level_sensitivity.csv`)

Aggregating to unique `CSD_ID` wells (`115` Temporal / `144` Repeated / `165` Spatial `Warm_Start` wells) confirms the same descriptive direction:
- **Well-Level $\rho$ (`Absolute_Error`)**: Temporal `+0.0544`, Repeated `+0.0080`, Spatial `+0.1601`.
- **Well-Level $\rho$ (`CQR_PICP_90`)**: Temporal `-0.1858`, Repeated `-0.1846`, Spatial `-0.1461`.
- **Top-5 Wells Row Share (`Warm_Start`)**: Temporal `6.11%`, Repeated `11.18%`, Spatial `5.96%` (no single-well dominance).

---

## 11. Warm/Cold Comparison

Across all regimes, `Cold_Start (0)` exhibits higher descriptive MAE than `Warm_Start` (`2.945` vs `1.482 ft` Temporal; `12.515` vs `3.760 ft` Repeated; `18.101` vs `4.452 ft` Spatial). These are **descriptive cohort differences** and do **not** establish a causal effect of observation history.

---

## 12. Visualizations

Four publication-ready figures were generated under `data/processed/advanced_ml/extensions/module_a_reliability/task06_history_analysis/`:
- `fig1_obs_count_distribution.png`: `Previous_Observation_Count` histograms across Temporal, Repeated, and Spatial regimes.
- `fig2_error_vs_obs_count.png`: MAE and P90_AE across `0`..`>30` count groups (with `*` for `n < 30`).
- `fig3_uncertainty_coverage_vs_obs_count.png`: CQR/Conformal 90% widths and empirical coverage across count groups.
- `fig4_warm_vs_cold_comparison.png`: Descriptive `Warm_Start` vs. `Cold_Start` MAE, P90_AE, and coverage comparison.

---

## 13. Findings and Interpretation

1. **Sharpest Transition at `0 -> 1`**: Moving from `0 (Cold_Start)` to `1 (Single_Prior)` produces the largest descriptive error drop (`12.515 -> 3.512 ft` Repeated; `18.101 -> 4.677 ft` Spatial), even though lag-2 and rolling-std features remain `NaN` at count `1`.
2. **Non-Monotonic `Warm_Start` Pattern & `>30` Degradation**: Within `Warm_Start`, error does **not** decrease monotonically with count; `21-30` and `>30` show *higher* MAE (`4.85 ft` Repeated; `6.66 ft` Spatial) than `2-15` (`3.38–3.52 ft` Repeated; `4.06–4.14 ft` Spatial).
3. **Coverage Drop at `>30`**: Because CQR widths remain flat (`~44–48 ft`) and Split Conformal widths are fixed per split, empirical 90% coverage drops sharply at `>30` in Repeated (`0.765 / 0.816`) and Spatial (`0.598 / 0.506`).

---

## 14. Limitations

1. **Observational Confounding**: Wells with `>30` prior observations are likely intensively monitored, dynamic/stressed wells rather than "easier" wells.
2. **Temporal Small-Sample Groups**: Temporal groups `0` through `16-20` all have `n < 30`.
3. **Non-Independence & Missing `Model` ID**: Repeated/Spatial rows are non-independent; `Model` ID is absent and not inferred.
4. **Flat Interval Widths**: Split Conformal is constant per split/cohort, and CQR widths barely adapt to `>30` high-error wells.

---

## 15. Reproducibility and Validation

- Executed under `.venv\Scripts\python.exe` (`Python 3.13.7`, `numpy 2.5.2`, `pandas 3.0.5`, `scipy 1.18.0`, `matplotlib 3.11.1`).
- `0` input SHA-256 changes, `0` `Warm_Cold` mapping mismatches, `0` bound-vs-boolean coverage mismatches, `max |width - (Upper - Lower)| <= 8.53e-14`.

---

## 16. SHA-256 Manifest Details

| Output File | Rows | Cols | Bytes | SHA-256 |
| :--- | ---: | ---: | ---: | :--- |
| `history_distribution_summary.csv` | 9 | 15 | 880 | `e9611c139b763047cb92ecf4246314e70dd2f999325239d2a669a1abf7299e76` |
| `history_error_by_count_group.csv` | 33 | 13 | 5,762 | `ae0e7dd7a45ace7cb02993e60606e31c27dc32c16916fd6cd10a98e601d09186` |
| `history_uncertainty_by_count_group.csv` | 33 | 18 | 8,609 | `eaabdf25e6a4f797f489471ca0a565533b0d1653449041978e144e9314bd5439` |
| `history_metrics_exact_counts.csv` | 123 | 25 | 45,062 | `590bd8e3ea54cc2edfb2e07b47d130ed41cc4fbb963f3354400ead566cc8935a` |
| `history_spearman_correlations.csv` | 30 | 14 | 5,132 | `0db206d55fb3ec8ee52cfd9c327ca2d99f2e9f4c86c1181907180e5bfe72d53d` |
| `history_spearman_by_split.csv` | 160 | 7 | 11,532 | `e39d637d5560c36801039670ff2ebb95cd0d3af0a8bdf99d4710ce794cd0b5aa` |
| `history_well_level_sensitivity.csv` | 9 | 16 | 2,074 | `d797b2f51cb26e2ec6c07e05f08716655a9b3ee4c78a1083f825c1a46e26c387` |
| `fig1_obs_count_distribution.png` | — | — | 193,287 | `e51c909638e4efe3db4ae99fc8bc175412ecc9c50915e82c21a36b2195082205` |
| `fig2_error_vs_obs_count.png` | — | — | 277,967 | `e23fc8ff598a7a8e602b3fed80f494d25141ec342bca514e3bbc250bae865491` |
| `fig3_uncertainty_coverage_vs_obs_count.png` | — | — | 364,830 | `a4e98b8a630d42d29d1e8915e0acaabb22add61f5f197bed719bc9598fadc742` |
| `fig4_warm_vs_cold_comparison.png` | — | — | 257,023 | `5cf05552a6dbc6248ae45ea73f7b4145d5da0e868e80948141507ba7e1334f44` |
| `manifest.json` | — | — | — | *(Created alongside outputs)* |
