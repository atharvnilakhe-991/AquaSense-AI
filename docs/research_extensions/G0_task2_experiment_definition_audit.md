# G0 Task 2: Baseline Experiment and Split-Definition Audit

**Audit Date**: 2026-12-07  
**Workspace**: `c:/Users/athar/OneDrive/Desktop/EDI Project`  
**Audit Scope**: Strictly read-only code, configuration, split, hyperparameter, and documentation audit across Stages `08.4`–`08.10` (`Stage 1`, `Stage 2`, `Stage 3`), with an explicitly separated AMDFE split/feature boundary.

---

## 1. Audit Scope and Constraints

- **Audit Date**: `2026-12-07`
- **Read-Only Constraints**: Zero existing source code, datasets, configs, or scientific outputs were modified, renamed, or deleted; zero discrepancies were fixed; zero models were trained or re-run; zero metrics were recalculated; zero packages were installed; and no git commits or pushes were performed. Only this single file (`docs/research_extensions/G0_task2_experiment_definition_audit.md`) was created for Task 2.
- **Core Pipeline Stages Audited (9 Stages)**:
  1. `08.4`: Irregular observation feature engineering (`src/08_4_irregular_observation_features.py`)
  2. `08.5`: Observation-aware ML benchmark (`src/08_5_observation_aware_ml.py`)
  3. `08.6`: Repeated grouped-well & spatial cluster generalization (`src/08_6_repeated_generalization_validation.py`)
  4. `08.7`: Nested feature-block ablation (`src/08_7_feature_ablation.py`)
  5. `08.8`: Explainable AI / SHAP attribution (`src/08_8_explainable_ai_shap.py`)
  6. `08.9`: Split-conformal & CQR uncertainty quantification (`src/08_9_uncertainty_quantification.py`)
  7. `08.10 Stage 1`: Recharge response data audit & rolling weather engineering (`src/08_10_stage1_data_audit.py`)
  8. `08.10 Stage 2`: Recharge response modelling & cold-start RRPI (`src/08_10_stage2_recharge_modelling.py`)
  9. `08.10 Stage 3`: Decision-support modelling, conformal UQ & scenario stress testing (`src/08_10_stage3_decision_support.py`)
- **Separate AMDFE Boundary**: `ml/config.py`, `ml/amdfe/`, `ml/experiments/run_amdfe*.py`, `ml/features/engineering.py`, `ml/models/factory.py`, and `docs/amdfe_*` implement an independent multimodal fusion benchmark (`WatLevel`, distinct `<=2017 / 2018–2020 / >=2021` temporal holdout, 5-seed well splits, train-fitted `LeakageSafeImputer` + `StandardScaler`). AMDFE definitions are documented separately and never merged with the core `08.4`–`08.10` baseline.

---

## 2. Stage-Wise Experiment Configuration Matrix

| Stage | Script Path | Primary Input(s) | Target | Feature Configs | Validation Regimes | Model Families | Key Persisted Outputs | Line Refs |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`08.4`** | `src/08_4_irregular_observation_features.py` | `data/processed/ml_validation/groundwater_ml_leakage_safe.csv` | `WatLevel` (engineering only) | 15 base + 16 causal history/quality cols (31 total) | Full dataset audit (24 leakage tests) | None | `irregular_observation/groundwater_irregular_observation_features.csv`, `irregular_feature_summary.csv`, `irregular_observation_validation_report.csv` | `L40–58`, `L101`, `L273–295`, `L614–625` |
| **`08.5`** | `src/08_5_observation_aware_ml.py` | `groundwater_irregular_observation_features.csv`, `unseen_well/unseen_well_split.csv` | `WatLevel` | `Model_A` (8), `Model_B` (20), `Model_C` (24) | Temporal (`train/val/test`), Unseen-Well (Seed 42, 136/34); Overall/Warm/Cold | RF (400), XGB (500), LGBM (500) | 9 summary/audit CSVs + 18 `predictions/{temporal,unseen}_model_*.csv` + `README.md` (no models, no `val` preds) | `L45–61`, `L107–211`, `L257–291`, `L374–451` |
| **`08.6`** | `src/08_6_repeated_generalization_validation.py` | `groundwater_irregular_observation_features.csv` | `WatLevel` | `Model_A` (8), `Model_B` (20), `Model_C` (24) | 10-Seed Repeated Well (136/34), 5-Fold Spatial KMeans, Temporal Continuity (console only) | RF (400), XGB (500), LGBM (500) | 9 CSVs in `repeated_validation/` + `README.md` (no models, no row preds, no temporal CSV) | `L54–61`, `L116–212`, `L347–360`, `L483–497`, `L632–669`, `L880–965` |
| **`08.7`** | `src/08_7_feature_ablation.py` | `groundwater_irregular_observation_features.csv` | `WatLevel` | `A0` (2), `A1` (3), `A2` (8), `A3` (20), `A4` (24) | 10-Seed Repeated Well, 5-Fold Spatial KMeans (no Temporal) | RF (400), XGB (500), LGBM (500) | 7 CSVs in `ablation/` + `README.md` (225 fits -> 675 raw rows; no models, no row preds) | `L49–56`, `L120–242`, `L402–416`, `L557–571` |
| **`08.8`** | `src/08_8_explainable_ai_shap.py` | `groundwater_irregular_observation_features.csv` | `WatLevel` | Primary `FEATURES_A3` (20); Seed-42 comparison `RF A3` (20) & `XGB A4` (24) | 10-Seed Repeated Well, 5-Fold Spatial KMeans (no Temporal) | XGB (500), RF (400, Seed 42 imputed) | 14 CSVs + `xai_local_explanations.json` + 18 PNGs + `{README,walkthrough}.md` (no full SHAP matrix) | `L56–63`, `L123–210`, `L263–283`, `L404–418`, `L857–881` |
| **`08.9`** | `src/08_9_uncertainty_quantification.py` | `groundwater_irregular_observation_features.csv` | `WatLevel` | `FEATURES_A3` (20) only; `ENV_FEATURES` (8) for Mahalanobis | Temporal (`train/cal/test`), 10-Seed Repeated (108/28/34), 5-Fold Spatial | XGB A3 (500), RF A3 (400, disagreement), CQR XGB (300) | 12 CSVs under `uncertainty/` (`intervals/*.csv`, `evaluations/*.csv`, `calibration/`, `reliability/`, `validation/`) | `L53–60`, `L118–218`, `L369–443`, `L551–664`, `L804–925` |
| **`08.10 S1`** | `src/08_10_stage1_data_audit.py` | `Groundwater_{2000_2025,Clean}.csv`, `NASA_POWER_2000_2025.csv`, `groundwater_irregular_observation_features.csv` | `Delta_h` (warm-start construction) | 31 Stage `08.4` cols + `CSD_ID_str`, `Season`, `Delta_h`, `Weather_Cutoff_Date`, 15 weather cols, `Spatial_Cluster` (51 cols) | Temporal, 10-Seed Repeated, 5-Fold Spatial feasibility & audit | None (zero ML) | `recharge/stage1/groundwater_recharge_response_stage1.csv` (3,844x51) + 11 audit CSVs + `{README,walkthrough}.md` | `L56–67`, `L108`, `L406–492`, `L720–738` |
| **`08.10 S2`** | `src/08_10_stage2_recharge_modelling.py` | `recharge/stage1/groundwater_recharge_response_stage1.csv` | `Delta_h` (Warm `N=3,674`, 165 wells) | `SET_0` (3), `SET_1` (16), `SET_2` (21), `SET_3` (22), `SET_4` (23), `SET_5` (31); `P_*`, `BASE..FULL_INTERVAL`; Cold RRPI (8) | Temporal (`3086/408/180`), 10-Seed Repeated (132/33 wells), 5-Fold Spatial; Extreme `Delta_h` robustness | RF (400), XGB (500), LGBM (500) | 12 CSVs in `recharge/stage2/` + `stage2_rrpi_methodology.md` + `{README,walkthrough}.md` (`stage2_model_summary.csv` hardcoded!) | `L48–49`, `L214–343`, `L479–486`, `L584–684`, `L703–709`, `L807–865` |
| **`08.10 S3`** | `src/08_10_stage3_decision_support.py` | `groundwater_recharge_response_stage1.csv`, `stage2_rrpi_{cold_start,reference_population}.csv` | `Delta_h` (Warm `N=3,674`, 165 wells) | `SET_4_FEATURES` (23) | Temporal (`3086/408/180` + Conformal), 10-Seed Repeated (132/33), 5-Fold Spatial | RF (200, depth 12), XGB (200, depth 5), LGBM (200, depth 5) | 11 CSVs in `recharge/stage3/` + `{README,walkthrough}.md` (repeated/spatial `*_predictions_*` are metric-only!) | `L41–69`, `L143–244`, `L259–499`, `L737`, `L937` |
| **AMDFE** *(Separate)* | `ml/experiments/run_amdfe{_v2,_v21}_benchmark.py` | `groundwater_irregular_observation_features.csv` + `annual_weather_features.csv` | `WatLevel` (all `3,844` rows, 170 wells) | `B0`–`B4` (v1), `A0`–`A6` (v2), `C0/C1/C2/A0/A1/A6` (v2.1); Modalities A/B/C | E1 Temporal (`<=2017/18-20/21+`), 5-Seed Repeated Well (80/20 on 170 wells) | RF (400), XGB (500), LGBM (500) via `ml/models/factory.py` | `data/processed/amdfe*/` CSVs (`prediction_logs_v21.csv` 70,344 rows) | `ml/amdfe/ingestion.py:L87`, `v2_pipeline.py:L56–185`, `run_amdfe_v21_benchmark.py:L171–231,L489–495` |

---

## 3. Dataset and Feature Definitions

### 3.1 Core `08.4`–`08.9` Feature Hierarchy (`WatLevel` Target)
- **Canonical Input**: `data/processed/ml_validation/groundwater_ml_leakage_safe.csv` (`3,844` rows, `170` unique `CSD_ID` wells, `2000–2024`; `2025` rows and `1` invalid row excluded upstream in `src/06_dataset_integration.py` and `src/06_5_ml_dataset_validation.py`), transformed by `src/08_4_irregular_observation_features.py:L40–58, L273–295` into `groundwater_irregular_observation_features.csv` (`3,844` rows x `31` columns).
- **Target Variable**: `WatLevel` (depth to water below land surface in feet `ft`; `08_4:L101`, `08_5:L107`, `08_6:L116`, `08_7:L120`, `08_8:L123`, `08_9:L118`). `TIFF_Value` is strictly excluded (`08_4:L120–121`, `08_6:L275–280`).
- **Preprocessing**: **Zero imputation, zero scaling, and zero target transforms** across `08.5`, `08.6`, `08.7`, and `08.9` (`08_5:L320–327, L422–429`); genuine `NaN`s in cold-start and lag-2/std columns are preserved for native tree routing (`scikit-learn >= 1.4`, `XGBoost`, `LightGBM`). **Single exception**: in `08_8:L865–870`, the secondary Seed-42 `Random Forest A3` SHAP comparison imputes `NaN`s with training-column medians because `shap.TreeExplainer` for sklearn RF requires finite inputs.
- **Exact Feature Lists (`08_5:L110–150`, `08_6:L118–153`, `08_7:L123–162`, `08_8:L126–165`, `08_9:L121–173`)**:
  - **`A0` (2 features)**: `LatDD`, `LongDD`.
  - **`A1` (3 features)**: `A0` + `Surf_Elev`.
  - **`Model_A` / `A2` / `ENV_FEATURES` (8 features)**: `A1` + 5 climate vars (`Annual_Temperature_Mean`, `Annual_Precipitation_Total`, `Annual_Humidity_Mean`, `Annual_WindSpeed_Mean`, `Annual_SolarRadiation_Mean`).
  - **`Model_B` / `A3` (20 features)**: `Model_A` + **12 `HISTORY_STATE_FEATURES`** computed strictly from prior unique dates (`DateMsr_prev < DateMsr_t`, date-mean `WatLevel`, `08_4:L140–156`): `Previous_WatLevel`, `Previous2_WatLevel`, `Days_Since_Previous`, `Years_Since_Previous`, `Rolling_Mean_3`, `Rolling_Std_3`, `Previous_Level_Change`, `Recent_Trend`, `Historical_Mean`, `Historical_Std`, `Historical_Min`, `Historical_Max`.
  - **`Model_C` / `A4` (24 features)**: `Model_B` + **4 `QUALITY_PROXIES`**: `Previous_Observation_Count`, `Observation_Density` (prior rows in `[DateMsr - 3yr, DateMsr) / 3.0`, `08_4:L159–160, L242–245`), `Long_Gap_Flag` (`Days_Since_Previous > 730.5`, `0` on cold start, `08_4:L230–239`), `Very_Long_Gap_Flag` (`> 1095.75`, `0` on cold start).

### 3.2 Stage `08.10` Recharge Feature Hierarchy (`Delta_h` Target)
- **Target Variable**: `Delta_h = Previous_WatLevel - WatLevel` (`ft`), defined strictly for warm-start observations (`Previous_Observation_Count > 0`, `N = 3,674` across **165** wells) and forced to `NaN` for all `170` cold-start rows (`08_10_stage1:L406–415`, `08_10_stage2:L277, L342`, `08_10_stage3:L155, L204`).
- **Excluded Wells in `08.10` Stage 2 & Stage 3**: Filtering to `warm_df` excludes **5 single-observation wells** (`402756099270601`, `403327099192302`, `403518099235901`, `403540099260002`, `G-189411Deep`) whose sole observation is cold-start (`Delta_h = NaN`), reducing the population from `170` wells (`3,844` rows) to **`165` warm-start wells (`3,674` rows)**.
- **Feature Groups (`08_10_stage2:L214–230, L479–486`; `08_10_stage3:L182–195`)**:
  - `GROUP_G` (2): `LatDD`, `LongDD` | `GROUP_T` (1): `Surf_Elev`.
  - `GROUP_H` (13): `12` Stage `08.4` history state features + `Previous_Observation_Count` (omits `Observation_Density`, `Long_Gap_Flag`, `Very_Long_Gap_Flag`).
  - `GROUP_P_WINDOWS` (6, strict `DateMsr - 1 day` cutoff, `08_10_stage1:L424–446`): `Precip_7D_Sum`, `Precip_14D_Sum`, `Precip_30D_Sum`, `Precip_60D_Sum`, `Precip_90D_Sum`, `Precip_180D_Sum`.
  - `GROUP_P_EVENTS` (3): `Rain_Days_30D`, `Max_Daily_Precip_30D`, `Dry_Spell_Days`.
  - `GROUP_P_INTERVAL` (1): `Precip_Interval_Sum` (sum over `[Date_prev + 1, DateMsr - 1]`, `0.0` when `Days_Since_Previous == 1`; `08_10_stage1:L460–476`).
  - `GROUP_A` (5): `Temp_Mean_30D`, `Temp_Max_30D`, `Radiation_30D_Sum`, `Humidity_Mean_30D`, `WindSpeed_Mean_30D`.
- **Stage 2 & Stage 3 Feature Configurations**:
  - `SET_0` (3): `G + T` | `SET_1` (16): `G + T + H` | `SET_2` (21): `G + T + H + A` | `SET_3` (22): `G + T + H + P_windows` | **`SET_4` (23, Stage 3 primary)**: `G + T + H + P_windows + P_interval` (`08_10_stage3:L194–195`) | `SET_5` (31): `G + T + H + P_all + A`.
  - **Cold-Start RRPI (`08_10_stage2:L807–858`)**: Uncalibrated 8-feature index (`Precip_30D_Sum`, `Precip_180D_Sum`, `Rain_Days_30D`, `Humidity_Mean_30D` minus `Temp_Mean_30D`, `Radiation_30D_Sum`, `WindSpeed_Mean_30D`, `Dry_Spell_Days`), min-max normalized on `Temporal_Split == "train"` (`2000–2019`, `N = 3,247`) and clipped to `[0, 1]`. Zero imputation/scaling in Stage `08.10` (`08_10_stage2:L259`).

### 3.3 Separate AMDFE Feature Boundary
- `ml/amdfe/config.py:L55–75` defines `MODALITY_A_FEATURES` (16 groundwater/history cols), `MODALITY_B_FEATURES` (5 lagged `YearMsr - 1` weather cols via `ml/amdfe/ingestion.py:L87`), `MODALITY_C_FEATURES` (3 spatial/topographic cols), and `MODALITY_D_FEATURES = []` (`UNAVAILABLE_IN_CURRENT_REPOSITORY`). AMDFE v2/v2.1 fits `LeakageSafeImputer(median)` + `StandardScaler` strictly on `train` (`ml/amdfe/v2_pipeline.py:L56–59, L111–185`), unlike `08.5`–`08.10` which use raw unscaled features with native `NaN` handling.

---

## 4. Temporal Split Verification

### 4.1 Core `08.5`–`08.10` Temporal Partition
Pre-assigned in `src/06_5_ml_dataset_validation.py:L1012–1027` (`Temporal_Split` column) and verified in `stage1_temporal_split_feasibility.csv:L1–4`:

| Partition | Year Bounds | Date Bounds | Total Rows (`08.5`, `08.6`, `08.9`) | Unique Wells (Total) | Warm Rows (`08.10`) | Warm Wells (`08.10`) | Cold Rows |
| :--- | :---: | :---: | ---: | ---: | ---: | ---: | ---: |
| **`train`** | `2000–2019` | `2000-04-04` to `2019-04-29` | `3,247` | `161` | `3,086` | `158` | `161` |
| **`validation`** *(Cal in `08.9`, `08.10 S3`)* | `2020–2022` | `2020-04-13` to `2022-10-31` | `409` | `114` | `408` | `114` | `1` |
| **`test`** | `2023–2024` | `2023-04-06` to `2024-05-01` | `188` | `117` | `180` | `115` | `8` |
| **Total** | `2000–2024` | `2000-04-04` to `2024-05-01` | **`3,844`** | **`170`** | **`3,674`** | **`165`** | **`170`** |

- **Cross-Stage Consistency (`08.5`–`08.10`)**:
  - `08.5` (`L185–191, L347–408`): Trains on `3,247`, evaluates `validation` (`409`) and `test` (`188` overall / `180` warm / `8` cold).
  - `08.6` (`L632–669`): Experiment 3 trains on `3,247`, tests on `188` (`temp_train["DateMsr"].max() < temp_val["DateMsr"].min() < temp_test["DateMsr"].min()`, `L641`), prints to console only.
  - `08.7` & `08.8`: Do **not** run a temporal split experiment.
  - `08.9` (`L369–443`): Trains on `3,247`, calibrates on `validation` (`409`: `408` warm, `1` cold -> triggers `n_cold < 15` pooled calibration fallback at `L419–428`), evaluates on `188` test rows (`180` warm, `8` cold).
  - `08.10` Stage 2 & Stage 3 (`08_10_stage2:L367–369`; `08_10_stage3:L207–223, L424–459`): Filter to `warm_df` first, giving **`3,086` train / `408` cal (val) / `180` test** rows (excluding the `8` cold-start rows in `2023–2024`).

### 4.2 Separate AMDFE Temporal Split
- `ml/data/loader.py:L105–127` defines a generic `cutoff_year=2020`, **but** the actual AMDFE v2 and v2.1 benchmark (`run_amdfe_v2_benchmark.py:L333–335`; `run_amdfe_v21_benchmark.py:L489–495`) runs `E1_Temporal_Forward` on all `3,844` `WatLevel` rows using **`Train <= 2017` (`2000–2017`) / `Validation 2018–2020` (unused) / `Test >= 2021` (`2021–2024`)**. This must never be compared directly against `08.5`/`08.9` `2023–2024` test metrics.

---

## 5. Repeated Grouped-Well Split Verification

| Property | Stage `08.5` (Single Split) | Stages `08.6`, `08.7`, `08.8` | Stage `08.9` (UQ) | Stage `08.10` Stage 2 & Stage 3 | AMDFE v1/v2 vs v2.1 *(Separate)* |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Well Population** | `170` wells (`3,844` rows) | `170` wells (`3,844` rows) | `170` wells (`3,844` rows) | **`165` warm wells (`3,674` rows)** | `170` wells (`3,844` rows) |
| **Grouping Key & Ratio** | `CSD_ID`, `80/20` | `CSD_ID_str`, `test_size=0.20` | `CSD_ID_str`, `test_size=0.20` | `CSD_ID_str`, `test_size=0.20` | `CSD_ID`, `TEST_WELL_RATIO=0.20` |
| **Pre-Split Well Ordering** | **Unsorted** (`drop_duplicates()` in `08_2:L131`) | **Sorted** (`np.sort(unique_wells)`) | **Sorted** (`np.sort(unique_wells)`) | **Sorted** (`np.sort`/`sorted`) | `split_by_unseen_wells` |
| **Seed List** | `[42]` (loaded from `unseen_well_split.csv`) | `[42, 101, 202, 303, 404, 505, 606, 707, 808, 909]` | `[42, 101, 202, 303, 404, 505, 606, 707, 808, 909]` | `[42, 101, 202, 303, 404, 505, 606, 707, 808, 909]` | v1/v2: `[42,101,2024,777,999]`; v2.1: `[42,101,202,303,404]` |
| **Train / Cal / Test Wells** | `136 / — / 34` (`778` test rows) | `136 / — / 34` (Seed 42: `783` test rows; 10-seed sum: `7,788`) | `108 / 28 / 34` (`train_test_split(dev_wells, test_size=28, random_state=seed)`) | **`132 / — / 33`** (`616`–`886` test rows/seed; mean `748.2`) | `136 / — / 34` |
| **Cross-Seed Test Overlap** | N/A (1 seed) | Yes (independent 80/20 draws; 0 overlap within each seed) | Yes (independent draws; 0 overlap within each seed) | Yes (`148` of `165` wells tested across `>=1` seed) | Yes |
| **Calibration & Stratification** | None | None | Warm/Cold stratified (`n_cold >= 15` else pooled; `Cal_Cold_Obs=28` in all 10 seeds -> `Fallback=False`). CQR `E90/E95` **unstratified**! | **None** in Stage 2 or Stage 3 repeated regime | None |
| **Line Refs** | `08_5:L194–216` | `08_6:L347–369`, `08_7:L402–416`, `08_8:L263–283` | `08_9:L551–645` | `08_10_stage2:L584–620`, `08_10_stage3:L298–309` | `run_amdfe_v2:L132`, `run_amdfe_v21:L171,L205` |

---

## 6. Spatial Split Verification

### 6.1 Clustering Specification (`08.6`–`08.10`)
- **Level & Coordinates**: Deduplicated **well-level** `(LatDD, LongDD)` across all **`170` unique wells** (`08_6:L483–497`, `08_7:L557–571`, `08_8:L404–418`, `08_9:L804–817`, `08_10_stage1:L479–488`).
- **Standardization**: Manual z-score `(x - mean) / std` using pandas sample std (`ddof=1`) across the 170 wells (not `sklearn.preprocessing.StandardScaler`, which uses `ddof=0`).
- **Algorithm**: `KMeans(n_clusters=5, random_state=42, n_init=10).fit(coords_scaled)`; cluster IDs (`0`–`4`) are left-joined back to all `3,844` rows by `CSD_ID_str`.
- **Stage `08.9` Calibration Split (`L835–892`)**: Holds out 1 cluster (`test_sub`), sorts the remaining 4 clusters' unique wells (`dev_cluster_wells`), and splits `train_test_split(dev_cluster_wells, test_size=0.20, random_state=42)` into train and calibration wells (`Cal_Cold_Obs` = `27–29 >= 15`, so `Cold_Fallback_Triggered == False` in all 5 folds).
- **Stage `08.10` Stage 2 & Stage 3 (`08_10_stage2:L651–680`, `08_10_stage3:L355–377`)**: Leave-one-cluster-out on `warm_df` (`165` wells, `3,674` rows); **no calibration split** and **no spatial conformal UQ** in Stage 3.

### 6.2 Exact Cluster Well & Observation Counts
Verified against `stage1_spatial_split_feasibility.csv:L1–6`, `spatial_cluster_raw_runs.csv`, and `conformal_calibration_summary.csv:L12–16`:

| Cluster ID | Informal Label | Total Wells (`08.6–08.9`) | `08.9` Dev Split (Train / Cal) | Warm Wells (`08.10 S2/S3`) | Total Obs (`08.6–08.9`) | Warm Obs (`08.6–08.10`) | Cold Obs (`08.6–08.9`) |
| :---: | :--- | ---: | :---: | ---: | ---: | ---: | ---: |
| **0** | Northwest Phelps | `33` | `109 / 28` | `31` | `648` | `615` | `33` |
| **1** | North-Central Phelps | `27` | `114 / 29` | `26` | `759` | `732` | `27` |
| **2** | East Phelps | `36` | `107 / 27` | `36` | `860` | `824` | `36` |
| **3** | South-Central Phelps | `37` | `106 / 27` | `37` | `806` | `769` | `37` |
| **4** | Southwest Phelps | `37` | `106 / 27` | `35` | `771` | `734` | `37` |
| **Total** | **5 Phelps Clusters** | **`170`** | — | **`165`** | **`3,844`** | **`3,674`** | **`170`** |

### 6.3 Meaning of "Warm-Start" Inside a Spatially Held-Out Cluster
Training wells are strictly isolated outside the held-out geographic cluster (`0` well overlap). However, at inference time on the spatially held-out cluster, `Warm_Start` observations (`Previous_Observation_Count > 0`) condition on **prior in-situ `WatLevel` measurements recorded at that same held-out well on earlier dates** (after its initial `Cold_Start` measurement). Thus, spatial warm-start tests **spatial transportability of a temporal autoregressive/delta model** given prior local well state, whereas spatial `Cold_Start` (`Previous_Observation_Count == 0`, `170` rows) tests pure zero-history spatial extrapolation.

---

## 7. Model and Hyperparameter Comparison

| Model Family | Stages `08.5`, `08.6`, `08.7`, `08.10 S2` & `ml/models/factory.py` | Stage `08.8` (XAI) & Stage `08.9` (Point / Disagreement) | Stage `08.9` CQR Quantile (`L206–218`) | Stage `08.10` Stage 3 (`L230–244`) — **DIVERGENT** |
| :--- | :--- | :--- | :--- | :--- |
| **`RandomForestRegressor`** | `n_estimators=400`, `max_depth=None`, `min_samples_split=2`, `min_samples_leaf=1`, `random_state=42` (`08_10_stage2`: `seed` in repeated), native `NaN` | Same as `08.5` (`08_8:L201–210`; `08_9:L195–204`). *Note*: `08_8` Seed-42 RF comparison imputes train medians (`L865–870`). | Not used | **`n_estimators=200`**, **`max_depth=12`**, **`min_samples_split=5`**, **`min_samples_leaf=2`**, `random_state=seed` |
| **`XGBRegressor`** | `n_estimators=500`, `learning_rate=0.05`, `max_depth=6`, `min_child_weight=2`, `subsample=0.8`, `colsample_bytree=0.8`, `objective="reg:squarederror"`, `eval_metric="rmse"`, `random_state=42` (`seed` in `08_10 S2`) | Same as `08.5` (`08_8:L186–199`; `08_9:L180–193`), native `NaN` | **`n_estimators=300`**, `learning_rate=0.05`, **`max_depth=5`**, `subsample=0.8`, `colsample_bytree=0.8`, `objective="reg:quantileerror"`, `quantile_alpha in {0.05, 0.95, 0.025, 0.975}`, `random_state=42` | **`n_estimators=200`**, **`max_depth=5`**, `learning_rate=0.05`, `subsample=0.8`, `colsample_bytree=0.8`, `random_state=seed` (default `min_child_weight`) |
| **`LGBMRegressor`** | `n_estimators=500`, `learning_rate=0.05`, `max_depth=-1`, `num_leaves=31`, `subsample=0.8`, `colsample_bytree=0.8`, `random_state=42` (`seed` in `08_10 S2`), `verbose=-1` | **Omitted** in `08.8` and `08.9` | Not used | **`n_estimators=200`**, **`max_depth=5`**, `learning_rate=0.05`, `num_leaves=31`, `subsample=0.8`, `colsample_bytree=0.8`, `random_state=seed`, `verbose=-1` |
| **Line Refs** | `08_5:L257–291`, `08_6:L178–212`, `08_7:L208–242`, `08_10_stage2:L279–313`, `factory.py:L15–72` | `08_8:L186–210,L865–870`, `08_9:L180–204` | `08_9:L206–218` | `08_10_stage3:L230–244` |

*(Note: In `ml/experiments/run_amdfe_v21_benchmark.py:L225`, `get_benchmark_models()` is called with default `RANDOM_STATE=42` inside the multi-seed loop rather than passing `random_state=seed`.)*

---

## 8. Warm-Start and Cold-Start Population Analysis

- **Population Breakdown (`08_4:L309–343`, `08_10_stage1:L406–415`)**:
  - **Total Dataset**: `3,844` rows across `170` unique wells (`2000–2024`).
  - **Cold-Start (`Previous_Observation_Count == 0`)**: **`170` rows** (strictly the earliest measurement date per well; `12` history state features `NaN`, `Long_Gap_Flag = 0`, `Very_Long_Gap_Flag = 0`, `Observation_Density = 0.0`, `Delta_h = NaN`).
  - **Warm-Start (`Previous_Observation_Count > 0`)**: **`3,674` rows** across **`165` wells**. Warm-start rows with `Previous_Observation_Count == 1` still carry genuine `NaN`s in `Previous2_WatLevel`, `Rolling_Std_3`, `Recent_Trend`, and `Historical_Std`.
  - **Excluded Single-Observation Wells in `08.10` (`stage1_data_audit.csv`, `08_10_stage2:L342`)**: `5` wells (`402756099270601`, `403327099192302`, `403518099235901`, `403540099260002`, `G-189411Deep`) have only 1 observation total (`Delta_h = NaN`) and are excluded from Stage 2/3 supervised `Delta_h` modelling, leaving `165` wells.
  - **Duplicate `(CSD_ID, DateMsr)` Groups (`08_4:L91–94, L419–427`)**: `36` rows across `18` same-date pairs receive identical prior-only history states (`DateMsr_prev < DateMsr_t`, `LC-05` PASS).
- **Regime Coverage**:
  - **Temporal (`08.5`, `08.9`)**: Train `3,086` warm / `161` cold (`3,247`); Val/Cal `408` warm / `1` cold (`409`); Test `180` warm / `8` cold (`188`). Stage `08.10` evaluates **warm-start only** (`3,086 / 408 / 180`).
  - **Repeated (`08.6`–`08.9`)**: 10-seed test sum = `7,788` rows (`7,448` warm, `340` cold; `34` cold rows/seed). Stage `08.10` tests `165` warm wells (`33`/seed, `616`–`886` warm rows/seed, mean `748.2`).
  - **Spatial (`08.6`–`08.9`)**: All `3,844` rows (`3,674` warm, `170` cold across 5 clusters). Stage `08.10` evaluates `3,674` warm rows (`615`–`824`/cluster); cold-start wells in `08.10` receive only the uncalibrated 8-feature RRPI diagnostic (`stage2_rrpi_cold_start.csv`, `170` rows) and cold-start tiers in `stage3_decision_support_matrix.csv`.

---

## 9. Methodological Discrepancies and Documentation Conflicts

| # | Severity | Category | Discrepancy Summary | Exact Citations (`File:Line`) |
| :---: | :---: | :--- | :--- | :--- |
| **1** | **High** | Hardcoded Metric Contradiction | `stage2_model_summary.csv` and `stage2/{README,walkthrough}.md` hardcode stale RF/XGB/LGBM metrics (`Repeated` RF MAE `1.8315`, R2 `0.0542`, N=`735`; `Temporal` RF MAE `1.2582`, R2 `0.4074`; `SET_0` RF MAE `1.9863`) that **directly contradict** the computed CSVs written by the same script (`stage2_repeated_grouped_results.csv:L6` RF MAE `1.0079`, R2 `0.5563`; `stage2_temporal_results.csv:L5` RF MAE `1.2064`, R2 `0.2349`; `stage2_feature_family_ablation.csv:L2,L14` `SET_0` `1.4465`, `SET_4` `1.2064`), while `stage2/README.md:L78–79` cites the true `1.2064`. | `src/08_10_stage2_recharge_modelling.py:L703–708`, `L1139–1158`, `L1173–1174`; `stage2_model_summary.csv:L1–4`; `stage2/README.md:L44–62,L78–79` |
| **2** | **High** | Hardcoded Scenario Contradiction | Stage 3 `README.md` / `walkthrough.md` hardcode synthetic scenario means (`S1` Shallow `+0.15`/Deep `-0.12`, `S2` `-0.62/-0.48`, `S3` `+0.84/+0.08`, `S4` `+1.42/+0.26`) that directly contradict `stage3_scenario_stress_testing.csv` (actual warm means: `S1` `-0.9368/-0.6691`, `S2` `-1.0661/+0.1322`, `S3` `+0.4488/+0.4766`, `S4` `+0.2837/-1.4658`). | `src/08_10_stage3_decision_support.py:L1079–1082`; `stage3/README.md:L91–94`; `stage3_scenario_stress_testing.csv` |
| **3** | **High** | Split Divergence & Misattribution | `08.5` Seed 42 uses unsorted wells (`778` test rows, `744` warm), whereas `08.6`–`08.9` sort `unique_wells` (`783` test rows, `749` warm). `08.6` loads `08.5` `unseen_well_results.csv` (`L830`) and ignores it, writing `08.6`'s 783-row Seed-42 metrics into `single_split_vs_repeated_audit.csv` under `Phase_08_5_Seed_42_*` (e.g., `17.947`/`0.8572` vs actual `08.5` `12.7697`/`0.8058`). | `src/08_2_advanced_ml_unseen_wells.py:L128–145`; `src/08_5_observation_aware_ml.py:L194–204`; `src/08_6_repeated_generalization_validation.py:L348,L360,L826–867`; `single_split_vs_repeated_audit.csv:L22`; `observation_aware_model_results.csv:L42` |
| **4** | **High** | Stage 3 Hyperparameter & Well-Count Drift | `stage3_methodology_plan.md` claims Stage 3 hyperparameters "maintain consistency with Stage 2" while specifying `200` trees & `max_depth=12/5` (vs Stage 2 `400/500`, `None/6/-1`). Stage 1/2/3 docs also state `(136 Train / 34 Test)` for 10-seed splits, whereas Stage 2 & Stage 3 actually split `165` warm wells into `(132 Train / 33 Test)`. | `stage3_methodology_plan.md:L159,L173–176`; `08_10_stage1:L952,L1184`; `08_10_stage2:L281–313,L585,L1209`; `08_10_stage3:L230–244,L299`; `stage3_response_predictions_repeated.csv:L2–31` |
| **5** | **High** | Stage 3 Misnamed Outputs & Unnamed UQ | `stage3_methodology_plan.md` describes `stage3_response_predictions_{repeated,spatial}.csv` as row-level `Delta_h_hat` and `stage3_uncertainty_calibration.csv` as nonconformity scores; on disk they hold only aggregate metrics (`30` / `15` rows) and `3` quantile summary rows. `stage3_response_predictions_temporal.csv` attaches LightGBM-only `Lower_90/Upper_90` (`9.5677`) alongside all 3 models without a LightGBM label. | `stage3_methodology_plan.md:L379–381`; `src/08_10_stage3_decision_support.py:L318–329,L370–380,L439–465`; `stage3_response_predictions_temporal.csv:L1–2` |
| **6** | **High** | Stage `08.9` Calibration & Metadata Gaps | `08.9` omits `Temporal_Holdout` calibration quantiles from `conformal_calibration_summary.csv`; calibrates CQR `E90/E95` **unstratified** (pooled warm+cold, 8 quantile crossings logged in `final_post_execution_audit.csv:L22`); has `Q90_Cold == Q95_Cold` in all 10 repeated seeds (`Cal_Cold_Obs=28`); and omits `Model` column in all `prediction_intervals_*.csv` & `evaluations/*.csv`. | `src/08_9_uncertainty_quantification.py:L403–443,L502–536,L641–664,L903–925`; `conformal_calibration_summary.csv:L1–16`; `uncertainty/README.md:L20` |
| **7** | **Medium** | AMDFE Silent Feature Drop | `ml/amdfe/v2_fusion.py` runs `std_col.replace("Std_", "")` on `"Std_Rolling_Std_3"`, yielding `"Rolling_3"` -> `"Fused_Rolling_3"`, so `get_v2_feature_columns_for_configuration` misses `"Fused_Rolling_Std_3"`, silently dropping 1 feature (`15/20/23` base cols instead of `16/21/24`). | `ml/amdfe/v2_fusion.py:L103,L110,L117,L148`; `ml/amdfe/config.py:L64,L191,L218` |
| **8** | **Medium** | Unit Mismatch (`ft` vs `m`) | `WatLevel` is in feet (`ft`), but AMDFE scripts and docs report RMSE/MAE in meters (`m`). | `run_amdfe_benchmark.py:L151`; `run_amdfe_v2_benchmark.py:L213`; `docs/amdfe_v21_audit.md:L13–34`; `docs/AMDFE_METHOD_FREEZE_v2.2.md:L65–82` |
| **9** | **Medium** | Script-vs-Disk Drift (`08.5`, `08.8`, `08.10 S1`) | `08_5` code adds `Predicted, Error`, whereas saved `predictions/*.csv` contain 3 extra trailing columns (`Split, Configuration, Model`). `08_8` code writes `Absolute_Difference, Status`, whereas `xai_prediction_reproduction_audit.csv` has 6 columns (`MAE_Difference..Row_Level_Status`) and `xai/{README,walkthrough}.md` include extra post-execution sections. `08_10_stage1` says `49` columns vs `51` on disk. | `src/08_5:L374–380,L445–451`; `src/08_8:L321–328,L467–474,L1209–1250`; `xai/README.md:L33–61`; `08_10_stage1:L491,L1208` |
| **10** | **Low** | Audit Count, Duplicate CSV & Legacy Code Drift | `08_6` & `08_7` docs say `9` / `10` leakage checks vs `10` / `11` rows in `leakage_validation_report.csv`; `08_6` writes identical `df_repeated_summary` to `repeated_holdout_summary.csv` and `warm_vs_cold_repeated_analysis.csv`; `08_9` `UG-10` checks 39 top-level CSVs (skipping `08_5/predictions/`); `08_5` labels split `"Temporal Holdout (2020-2024)"` instead of `2023–2024` test; `implementation_plan.md` cites non-existent `08_10_recharge_prediction.py`; `amdfe_v21_audit.md` cites absent `observability/` dir; `ml/features/engineering.py` uses unused `shift(1)`/`>365d` logic. Also, `G0_task1_artifact_inventory.md` did not yet record the Stage 3 hardcoded scenario bug or `Std_Rolling_Std_3` drop (captured here). | `08_6:L19,L815,L902,L947`; `08_7:L24,L995`; `08_9:L93–100,L1333`; `08_5:L716`; `implementation_plan.md:L5,L361–378`; `docs/amdfe_v21_audit.md:L45`; `ml/features/engineering.py:L39–93` |

---

## 10. Reproducibility Implications

1. **Exact Seed, Well-Ordering & Population Matching**:
   - Reproducing `08.5` unseen-well (`778` rows) requires loading `unseen_well/unseen_well_split.csv` (unsorted Seed 42); reproducing `08.6`–`08.9` Seed 42 (`783` rows) requires `np.sort(unique_wells)` over `170` wells.
   - Reproducing `08.10` Stage 2/3 repeated/spatial metrics requires filtering `warm_df` (`165` wells, `3,674` rows) *before* splitting (`132/33` wells) and setting `seed=seed` inside `08_10_stage2:L605` and `08_10_stage3:L310` (vs `random_state=42` fixed inside `08.6`–`08.9`).
2. **Hyperparameter & Imputation Isolation**:
   - Stage 2 & `08.5`–`08.9` require `RF(400, None)`, `XGB(500, depth=6)`, `LGBM(500, depth=-1)` with native `NaN`s (`scikit-learn >= 1.4`); Stage 3 requires `RF(200, depth=12)`, `XGB(200, depth=5)`, `LGBM(200, depth=5)`.
   - `08.8` RF SHAP requires train-median imputation (`08_8:L865–870`), whereas `08.9` RF disagreement uses raw `NaN`s (`08_9:L195–204`).
3. **Conformal UQ Reproduction Conditions (`08.9` & `08.10 S3`)**:
   - `08.9` requires `compute_conformal_quantile(..., method="higher")` (`L235`), stratified warm/cold fallback at `n_cold < 15` (triggered in Temporal `n_cold=1`), and *unstratified* CQR calibration (`E90`, `E95`). `08.10` Stage 3 uses symmetric unstratified split-conformal only on `validation` (`N=408`), attaching LightGBM's bounds (`9.5677`) to `stage3_response_predictions_temporal.csv`.
4. **Separate Harness Required for Persisted Artifacts**: Because no models (`08`–`08.10`), no calibration residuals (`08.9`, `08.10 S3`), and no repeated/spatial row predictions (`08.6`, `08.7`, `08.10 S2/S3`) are saved on disk, reproducing and extending the baseline cleanly requires re-executing the frozen scripts under pinned library versions (`requirements.txt`) while saving serialized estimators, residuals, and metadata-tagged prediction tables (without altering frozen logic until baseline parity is verified).

---

## 11. Final Findings and Unresolved Questions

### 11.1 Verified Facts Summary
- **9 core pipeline stages** (`08.4`–`08.10 Stage 3`) plus the separate AMDFE framework were audited with exact `file:line` provenance.
- Core `08.5`–`08.9` splits are structurally consistent on `170` wells (`3,844` rows), except for the `08.5` unsorted (`778` rows) vs `08.6`–`08.9` sorted (`783` rows) Seed-42 divergence.
- Stage `08.10` Stages 2–3 diverge cleanly from `08.5`–`08.9` in target (`Delta_h`), well population (`165` warm wells vs `170`), temporal test count (`180` vs `188`), and—between Stage 2 and Stage 3—in model hyperparameters (`400/500` vs `200` trees, shallower depths).
- **10 documented discrepancy groups** (6 High, 2 Medium, 2 Low) were verified across scripts, saved CSVs, and markdown reports.

### 11.2 Unresolved Questions (Cannot Be Resolved Without Running Code)
1. **Source of Script-vs-Disk Drift in `08.5` and `08.8`**: Why do saved `08.5` `predictions/*.csv` have `Split, Configuration, Model` columns and saved `xai_prediction_reproduction_audit.csv` / `xai/{README,walkthrough}.md` have extra columns/sections not emitted by the current `src/08_5_observation_aware_ml.py` and `src/08_8_explainable_ai_shap.py` on disk? Were the CSVs generated by an earlier/edited script version or patched post-run?
2. **Exact Bit-for-Bit Parity Under Current `.venv` Versions**: Given `n_jobs=-1` and native `NaN` tree routing in `RandomForestRegressor` / `XGBRegressor` / `LGBMRegressor`, does re-running `08.5`–`08.10` in the current Python environment reproduce the persisted metric CSVs to `1e-4` (or `1e-6`), and does `08.9` Temporal Calibration (`2020–2022`, `N=409`) reproduce the exact `188` intervals in `prediction_intervals_temporal.csv`?
3. **Origin of Hardcoded Stage 2 & Stage 3 Summary Tables**: Which earlier prototype run produced the stale numbers hardcoded in `08_10_stage2_recharge_modelling.py:L703–708, L1139–1158` and `08_10_stage3_decision_support.py:L1079–1082`?
4. **Impact of `Std_Rolling_Std_3` Drop in AMDFE v2/v2.1**: Does fixing `std_col.replace("Std_", "")` (`ml/amdfe/v2_fusion.py:L103`) alter AMDFE `C0/C1/C2` results, or should frozen AMDFE v2.1 parity keep it as-is for baseline comparison?
