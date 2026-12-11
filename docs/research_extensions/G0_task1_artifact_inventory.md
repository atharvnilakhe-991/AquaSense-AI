# G0 Task 1: Baseline Artifact and Dataset Inventory

**Audit Date**: 2026-12-07  
**Workspace**: `c:/Users/athar/OneDrive/Desktop/EDI Project`  
**Audit Scope**: Strictly read-only filesystem, schema, pipeline, and integrity audit of the frozen baseline repository (stopping at G0 Task 1; no scripts executed, no existing files modified, no dependencies installed).

---

## 1. Audit Scope and Date

- **Audit Date**: `2026-12-07`
- **Scope Boundary**: G0 Task 1 only — cataloging and verifying all repository artifacts relevant to reproducing and auditing the frozen baseline pipelines across:
  - **Pre-08.4 Data Engineering & Initial Baselines**: `src/01`–`src/08_3`
  - **Core Observation-Aware, Generalization, Ablation, XAI, and Conformal UQ Baselines**: Stages `08.4`–`08.9`
  - **Groundwater Recharge Response & Decision-Support Extension**: Stage `08.10` (`stage1`, `stage2`, `stage3`)
  - **AMDFE Multimodal Fusion Benchmark**: `ml/amdfe/` and `ml/experiments/` (`amdfe`, `amdfe_v2`, `amdfe_v21`)
- **Read-Only Constraints**: Zero existing files were modified, renamed, overwritten, or deleted; zero training, prediction, or SHAP scripts were executed; zero packages were installed; and no git commits or pushes were made. Only this single inventory report (`docs/research_extensions/G0_task1_artifact_inventory.md`) was created.
- **Verification Basis**: Every `Present` file path, byte size, and SHA-256 checksum reported below was verified directly on disk on `2026-12-07`.

---

## 2. Repository Structure Relevant to the Baseline

The repository contains **500 non-ignored files** (excluding `.git/`, `.venv/`, `node_modules/`, `__pycache__/`, `.next/`, `dist/`, `build/`) organized across the following functional groups:

### 2.1 Original Data & Scientific Artifacts (`data/`, `external/`)
- **Raw Groundwater & Weather (`data/raw/`)**:
  - `data/raw/groundwater/`: `Groundwater_2000_2025.csv` (3,944 rows), `Groundwater_Clean.csv` (3,943 rows), and 26 kriged GeoTIFF rasters (`Groundwater_2000.tif`–`Groundwater_2025.tif`, 720,966 bytes each).
  - `data/groundwater/`: Byte-identical copies of `Groundwater_2000_2025.csv` and `Groundwater_Clean.csv`, plus `README.md`.
  - `data/raw/weather/`: `NASA_POWER_2000_2025.csv` (13-line metadata header + 9,132 daily rows covering `2000-01-01` to `2024-12-31`, despite `_2025` in the filename).
  - `data/raw/{elevation/06_SRTM_DEM, satellite/03_Sentinel1, satellite/04_Sentinel2, satellite/05_Landsat, soil/08_SoilGrids}/` and `external/{01_Study_Area, 09_Metadata, 10_Documentation}/`: Contain **only** `README.txt` metadata/GEE placeholder files; no actual GeoTIFFs, shapefiles, or remote-sensing rasters are present on disk.
- **Processed Scientific & ML Outputs (`data/processed/`)**:
  - `data/processed/tiff_analysis/`: 10 CSVs + 24 PNGs (Stage `05`).
  - `data/processed/integrated/`: 5 CSVs (Stage `06`).
  - `data/processed/ml_validation/`: 9 CSVs including `groundwater_ml_leakage_safe.csv` (3,844 rows, Stage `06.5`).
  - `data/processed/ml_baseline/`: 4 CSVs, **2 `.joblib` serialized models** (Stage `07` LR & RF only), 3 PNGs.
  - `data/processed/advanced_ml/`:
    - Root (Stage `08`): 7 CSVs + PNGs.
    - `unseen_well/` (Stage `08.2`): 8 CSVs (including `unseen_well_split.csv`) + PNGs.
    - `generalization_analysis/` (Stage `08.3`): 11 CSVs + 14 PNGs.
    - `irregular_observation/` (Stage `08.4`): 3 CSVs including `groundwater_irregular_observation_features.csv` (3,844 rows, 31 cols).
    - `observation_aware_ml/` (Stage `08.5`): 9 summary/audit CSVs, `README.md`, and `predictions/` (18 test prediction CSVs).
    - `repeated_validation/` (Stage `08.6`): 9 CSVs + `README.md` (no row-level predictions).
    - `ablation/` (Stage `08.7`): 7 CSVs + `README.md` (no row-level predictions).
    - `xai/` (Stage `08.8`): `global/`, `warm_start/`, `cold_start/`, `comparisons/`, `dependence/`, `local/` (1 CSV + 1 JSON), `error_analysis/`, `spatial/`, `validation/` (14 CSVs, 1 JSON, 18 PNGs, `README.md`, `walkthrough.md`).
    - `uncertainty/` (Stage `08.9`): `calibration/` (1 CSV), `intervals/` (3 CSVs), `evaluations/` (4 CSVs), `reliability/` (2 CSVs), `validation/` (2 CSVs), `README.md`, `walkthrough.md`.
    - `recharge/` (Stage `08.10`): `methodology/` (2 `.md` plans), `stage1/` (12 CSVs + 2 `.md`), `stage2/` (12 CSVs + 3 `.md`), `stage3/` (11 CSVs + 2 `.md`).
  - `data/processed/amdfe/`, `data/processed/amdfe_v2/`, `data/processed/amdfe_v21/`: Fused datasets, quality/reliability/missingness tables, experiment matrices, validation logs, and bootstrap statistics. Note: `amdfe_v2/observability/` and `amdfe_v21/observability/` do not exist on disk.

### 2.2 Scripts & Experiment Definitions (`src/01`–`08_10*`, `ml/`, root configs)
- **Numbered Pipeline Scripts (`src/01_*.py` – `src/08_10_*.py`)**: 20 Python scripts implementing data inspection (`01`–`04`), TIFF/weather integration (`05`–`06.5`), initial environmental baselines (`07`–`08_3`), irregular observation feature engineering (`08_4`), observation-aware evaluation (`08_5`), repeated grouped-well & spatial cluster generalization (`08_6`), feature ablation (`08_7`), SHAP explainability (`08_8`), split-conformal & CQR uncertainty (`08_9`), and recharge response modelling (`08_10_stage1`–`stage3`).
- **Modular ML & AMDFE Package (`ml/`)**: `ml/config.py`, `ml/models/factory.py`, `ml/features/engineering.py`, `ml/data/loader.py`, `ml/preprocessing/cleaning.py`, `ml/evaluation/metrics.py`, `ml/training/trainer.py`, `ml/amdfe/` (14 modules for v1/v2 ingestion, quality, observability, reliability, fusion, validation), `ml/experiments/` (7 runner/validation scripts), and `ml/tests/` (3 test suites).
- **Environment & Package Configs**: `requirements.txt`, `package.json`, `package-lock.json`, `vite.config.js`, `vite.config.mjs`.

### 2.3 Documentation (`docs/`, root `*.md`, stage `README.md` / `walkthrough.md`)
- **Root Documentation**: `README.md`, `PROJECT_REPORT.md` (untracked in git), `AI-ML , XAI, Recharge & Risk.md`, `AMDFE & Data Engineering.md`, `Backend, Database & APIs.md`, `Frontend & GIS Dashboard.md`, `ml/README.md`.
- **AMDFE Research & Audit Docs (`docs/`)**: 22 markdown reports/audits (`amdfe_*.md`, `AMDFE_METHOD_FREEZE_v2.2.md`) and 2 CSV audit tables (`amdfe_literature_gap_matrix.csv`, `amdfe_v22_groundwater_feature_audit.csv`).
- **Stage Reports**: `README.md` and `walkthrough.md` inside `observation_aware_ml/`, `repeated_validation/`, `ablation/`, `xai/`, `uncertainty/`, `recharge/{methodology,stage1,stage2,stage3}/`, and `amdfe/quality/quality_methodology.md`.

### 2.4 Application & Frontend Files (`app/`, `src/*.jsx`, `src/data/`, `aquasense_dev.db`)
- **FastAPI Backend (`app/`)**: `app/main.py`, `app/database/database.py`, `app/models/models.py`, `app/routers/*.py` (8 routers), `app/schemas/user.py`, `app/auth/dependencies.py`, `app/utils/{jwt,security}.py`, and `app/services/data_adapter.py`.
- **Database (`aquasense_dev.db`)**: 65,536-byte SQLite file containing 7 tables, all with **0 rows**.
- **React/Vite Frontend**: `src/App.jsx`, `src/services/apiService.js`, `src/data/*.js` (7 static/mock data modules), `index.html`, and root HTML/image assets (`*.html`, `*.jpg`, `*.png`).

### 2.5 Empty Directories on Disk
Five directories exist on disk with **0 files**:
- `models/`
- `processed/`
- `results/`
- `data/external/`
- `src/data/processed/tiff_analysis/`

---

## 3. Artifact Inventory Table

The table below catalogs **125 baseline-relevant artifact entries** (`93` `Present`, `16` `Missing`, `16` `Uncertain`) across Categories **A** (Source datasets), **B** (Feature datasets), **C** (Model artifacts), **D** (Prediction artifacts), **E** (Uncertainty artifacts), **F** (Evaluation artifacts), and **G** (Experiment definitions: scripts, configs, splits, and reports).

| Artifact name | Full relative path | Artifact type | Pipeline stage | Experiment regime | Associated model | Description | Relevance | Availability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `Groundwater_2000_2025.csv` | `data/raw/groundwater/Groundwater_2000_2025.csv` | Dataset (Source) | Pre-08.4 (`01`–`04`, `08.10`) | All regimes | None | Raw groundwater well records (3,944 rows, 9 cols: `CSD_ID`..`WatLevel`). | Primary raw groundwater source | Present |
| `Groundwater_2000_2025.csv` (copy) | `data/groundwater/Groundwater_2000_2025.csv` | Dataset (Source) | Pre-08.4 (Mirror) | All regimes | None | Byte-identical mirror of `data/raw/groundwater/Groundwater_2000_2025.csv`. | Redundant raw copy | Present |
| `Groundwater_Clean.csv` | `data/raw/groundwater/Groundwater_Clean.csv` | Dataset (Source) | Pre-08.4 (`05`–`06`, `08.10`, `app`) | All regimes | None | Cleaned groundwater records (3,943 rows, 9 cols; 1 invalid row dropped). | Primary cleaned groundwater input | Present |
| `Groundwater_Clean.csv` (copy) | `data/groundwater/Groundwater_Clean.csv` | Dataset (Source) | Pre-08.4 (Mirror) | All regimes | None | Byte-identical mirror of `data/raw/groundwater/Groundwater_Clean.csv`. | Redundant cleaned copy | Present |
| `Groundwater_2000.tif`–`Groundwater_2025.tif` | `data/raw/groundwater/Groundwater_2000.tif` (`..2025.tif`) | Dataset (Source Raster) | Pre-08.4 (`04`–`06`) | All regimes | None | 26 annual kriged groundwater GeoTIFFs (720,966 B each); excluded from leakage-safe ML (`TIFF_Value`). | Raster validation & leakage audit | Present |
| `NASA_POWER_2000_2025.csv` | `data/raw/weather/NASA_POWER_2000_2025.csv` | Dataset (Source) | Pre-08.4 (`06`), `08.10` | All regimes | None | Daily weather (9,132 rows after 13-line header). Filename says `_2025`, but data/header ends `2024-12-31`. | Primary daily meteorology input | Uncertain |
| `06_SRTM_DEM/*.tif` | `data/raw/elevation/06_SRTM_DEM/` | Dataset (Source Raster) | Pre-08.4 (`06`), AMDFE | All regimes | None | Expected SRTM elevation GeoTIFFs referenced by `06_dataset_integration.py`; only `README.txt` present (`DEM_Elevation` is all `NaN`). | Missing elevation modality | Missing |
| `03_Sentinel1/`, `04_Sentinel2/`, `05_Landsat/`, `08_SoilGrids/` | `data/raw/satellite/`, `data/raw/soil/` | Dataset (Source Raster) | AMDFE (Modality D) | All regimes | None | Satellite/soil rasters referenced in AMDFE docs & `app/services/data_adapter.py`; only `README.txt` GEE placeholders exist locally. | Missing Modality D remote sensing | Missing |
| `01_Study_Area/`, `09_Metadata/` | `external/01_Study_Area/`, `external/09_Metadata/` | Dataset (Geospatial) | Supporting | Spatial | None | Study area boundary shapefiles and metadata; only `README.txt` placeholders exist on disk. | Missing external GIS polygons | Missing |
| `tiff_well_validation_corrected.csv` | `data/processed/tiff_analysis/tiff_well_validation_corrected.csv` | Dataset (Intermediate) | Pre-08.4 (`05`–`06`) | All regimes | None | Well-to-GeoTIFF extraction check (3,943 rows) with corrected raster orientation. | Intermediate integration input | Present |
| `annual_weather_features.csv` | `data/processed/integrated/annual_weather_features.csv` | Dataset (Feature) | Pre-08.4 (`06`), AMDFE | All regimes | None | Calendar-year aggregated weather (25 rows, 2000–2024; 6 cols). | Annual weather input for `06` & AMDFE | Present |
| `groundwater_integrated_dataset.csv` | `data/processed/integrated/groundwater_integrated_dataset.csv` | Dataset (Feature) | Pre-08.4 (`06`–`06.5`) | All regimes | None | Integrated groundwater + annual weather + `TIFF_Value` + `DEM_Elevation` (3,943 rows, 16 cols). | Input to `06_5` validation | Present |
| `groundwater_ml_ready.csv` | `data/processed/integrated/groundwater_ml_ready.csv` | Dataset (Feature) | Pre-08.4 (`06`) | All regimes | None | 3,844 rows (2000–2024; 2025 dropped), 13 cols; still retains `TIFF_Value`. | Legacy integrated ML table | Present |
| `groundwater_ml_leakage_safe.csv` | `data/processed/ml_validation/groundwater_ml_leakage_safe.csv` | Dataset (Feature) | Pre-08.4 (`06.5`–`08.4`) | Temporal, Unseen-well | LR, RF, XGB, LGBM | Leakage-safe 3,844-row, 170-well dataset (15 cols; `TIFF_Value` excluded, `Temporal_Split` & `Well_Group` added). | Core clean dataset feeding `07`–`08.4` | Present |
| `groundwater_irregular_observation_features.csv` | `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv` | Dataset (Feature) | `08.4` (input to `08.5`–`08.10`, AMDFE) | Temporal, Repeated, Spatial | RF, XGB, LGBM, CQR | 3,844 rows x 31 cols (15 base + 16 causal observation-history/quality features; 3,674 warm-start, 170 cold-start). | Primary feature table for `08.5`–`08.9` | Present |
| `unseen_well_split.csv` | `data/processed/advanced_ml/unseen_well/unseen_well_split.csv` | Configuration / Split | `08.2`, `08.5` | Unseen-well (Seed 42) | RF, XGB, LGBM | 170 rows (`CSD_ID`, `Split` = `TRAIN` [136] / `TEST` [34]) generated with `random_state=42`. | Canonical Seed-42 well split | Present |
| `groundwater_recharge_response_stage1.csv` | `data/processed/advanced_ml/recharge/stage1/groundwater_recharge_response_stage1.csv` | Dataset (Feature) | `08.10` (Stage 1 -> Stage 2/3) | Temporal, Repeated, Spatial (Warm) | RF, XGB, LGBM | 3,844 rows x 51 cols (Stage `08.4` cols + `Delta_h`, `Weather_Cutoff_Date`, 15 antecedent weather cols, `Spatial_Cluster`). | Primary input for Stage `08.10` Stage 2/3 | Present |
| `groundwater_only.csv` (`amdfe`) | `data/processed/amdfe/fused/groundwater_only.csv` | Dataset (Feature) | AMDFE v1 | Repeated well | RF, XGB, LGBM | 3,844 rows x 112 cols (`B0` groundwater-only baseline feature table). | AMDFE v1 feature table | Present |
| `groundwater_weather.csv` (`amdfe`) | `data/processed/amdfe/fused/groundwater_weather.csv` | Dataset (Feature) | AMDFE v1 | Repeated well | RF, XGB, LGBM | 3,844 rows x 117 cols (`B1` groundwater + weather lagged features). | AMDFE v1 feature table | Present |
| `adaptive_amdfe_fusion.csv` (`amdfe`) | `data/processed/amdfe/fused/adaptive_amdfe_fusion.csv` | Dataset (Feature) | AMDFE v1 | Repeated well | RF, XGB, LGBM | 3,844 rows x 120 cols (`B4` adaptive AMDFE fused features). | AMDFE v1 feature table | Present |
| `fixed_weight_fusion.csv`, `reliability_weighted_fusion.csv` | `data/processed/amdfe/fused/fixed_weight_fusion.csv`, `reliability_weighted_fusion.csv` | Dataset (Feature) | AMDFE v1 | Repeated well | RF, XGB, LGBM | 3,844 rows x 120 cols (`B2`, `B3` ablation fused feature tables). | AMDFE v1 ablation tables | Present |
| `amdfe_v2/fused/*.csv` (7 files) | `data/processed/amdfe_v2/fused/groundwater_only_a0.csv` .. `amdfe_robustness_metadata_a6.csv` | Dataset (Feature) | AMDFE v2 | Temporal, Repeated | RF, XGB, LGBM | 7 fused CSVs (3,844 rows x 120–128 cols) for `A0`–`A6` (`a2`/`a3` identical hash; `a5`/`a6` identical hash). | AMDFE v2 feature tables | Present |
| `amdfe_v21/fused/*.csv` (6 files) | `data/processed/amdfe_v21/fused/a0_groundwater_only.csv` .. `a6_amdfe_robustness_extended.csv` | Dataset (Feature) | AMDFE v2.1 | Temporal, Repeated | RF, XGB, LGBM, Ridge, HGBR | 6 fused CSVs (3,844 rows x 120–128 cols) for `A0`, `A1`, `C0`, `C1`, `C2`, `A6` (byte-identical to v2 counterparts). | AMDFE v2.1 feature tables | Present |
| `amdfe_v2/observability/*`, `amdfe_v21/observability/*` | `data/processed/amdfe_v2/observability/`, `data/processed/amdfe_v21/observability/` | Dataset (Feature) | AMDFE v2 / v2.1 | Temporal, Repeated | None | Observability subdirectories documented in `docs/amdfe_v21_audit.md`; directories and files do not exist on disk. | Documented vs. disk gap | Missing |
| `linear_regression_environmental_model.joblib` | `data/processed/ml_baseline/linear_regression_environmental_model.joblib` | Model | Pre-08.4 (`07`) | Temporal, Grouped-well | Linear Regression | Serialized `Pipeline(SimpleImputer, StandardScaler, LinearRegression)` trained in Stage `07`. | Only persisted linear model | Present |
| `random_forest_environmental_model.joblib` | `data/processed/ml_baseline/random_forest_environmental_model.joblib` | Model | Pre-08.4 (`07`) | Temporal, Grouped-well | Random Forest (300) | Serialized `Pipeline(SimpleImputer, RandomForestRegressor(300))` trained in Stage `07` (67.18 MB). | Only persisted RF model | Present |
| `xgboost_environmental_model.joblib`, `lightgbm_environmental_model.joblib` | `data/processed/ml_baseline/xgboost_environmental_model.joblib` (etc.) | Model | Pre-08.4 (`07`) | Temporal, Grouped-well | XGBoost, LightGBM | Optional Stage `07` models skipped at runtime (`XGB`/`LGBM` unavailable during `07` run). | Missing Stage `07` models | Missing |
| Stage `08`–`08.9` serialized models | `models/*`, `data/processed/advanced_ml/**/*.joblib` | Model | `08`–`08.9` | Temporal, Repeated, Spatial | RF, XGB, LGBM, CQR | All Stage `08`–`08.9` scripts train models in memory and discard them; root `models/` is empty (0 files). | Critical blocker for load-only inference | Missing |
| Stage `08.10` serialized recharge models | `models/*`, `data/processed/advanced_ml/recharge/**/*.joblib` | Model | `08.10` (Stage 2, Stage 3) | Temporal, Repeated, Spatial | RF, XGB, LGBM | Stage 2 & Stage 3 recharge models trained in memory only; never saved to disk. | Critical blocker for load-only inference | Missing |
| AMDFE v1/v2/v2.1 serialized models | `models/*`, `data/processed/amdfe*/**/*.joblib` | Model | AMDFE v1/v2/v2.1 | Temporal, Repeated | RF, XGB, LGBM, Ridge, HGBR | All AMDFE experiment runners discard trained estimators after evaluation. | Missing AMDFE model binaries | Missing |
| Standalone model config files (`*.json`/`*.yaml`) | `configs/` (absent) | Configuration | `08.4`–`08.10` | All regimes | RF, XGB, LGBM, CQR | No external JSON/YAML/TOML hyperparameter or split config files exist; all settings are hardcoded in `.py` scripts. | Configs embedded in source only | Missing |
| `best_environmental_model_test_predictions.csv` | `data/processed/ml_baseline/best_environmental_model_test_predictions.csv` | Prediction | Pre-08.4 (`07`) | Temporal (2023–2024) | Random Forest (implicit) | 188 rows (`CSD_ID`, `WatLevel`, `Predicted_WatLevel`, `Absolute_Error`); omits explicit `Model` and `Regime` columns. | Stage `07` test predictions | Uncertain |
| `lightgbm_test_predictions.csv` | `data/processed/advanced_ml/lightgbm_test_predictions.csv` | Prediction | Pre-08.4 (`08`) | Temporal (2023–2024) | LightGBM (500) | 188 rows (`CSD_ID`, `WatLevel`, `Predicted_WatLevel`, `Prediction_Error`); model in filename only, no `Regime` col. | Stage `08` temporal predictions | Present |
| `random_forest_test_predictions.csv` | `data/processed/advanced_ml/random_forest_test_predictions.csv` | Prediction | Pre-08.4 (`08`) | Temporal (2023–2024) | Random Forest (400) | 188 rows (`CSD_ID`, `WatLevel`, `Predicted_WatLevel`, `Prediction_Error`); model in filename only. | Stage `08` temporal predictions | Present |
| `xgboost_test_predictions.csv` | `data/processed/advanced_ml/xgboost_test_predictions.csv` | Prediction | Pre-08.4 (`08`) | Temporal (2023–2024) | XGBoost (500) | 188 rows (`CSD_ID`, `WatLevel`, `Predicted_WatLevel`, `Prediction_Error`); model in filename only. | Stage `08` temporal predictions | Present |
| `lightgbm_unseen_well_predictions.csv` | `data/processed/advanced_ml/unseen_well/lightgbm_unseen_well_predictions.csv` | Prediction | Pre-08.4 (`08.2`) | Unseen-well (Seed 42) | LightGBM (500) | 778 rows (34 test wells); includes `WatLevel`, `Predicted_WatLevel`, `Prediction_Error`, `Absolute_Error`. | Stage `08.2` unseen predictions | Present |
| `random_forest_unseen_well_predictions.csv` | `data/processed/advanced_ml/unseen_well/random_forest_unseen_well_predictions.csv` | Prediction | Pre-08.4 (`08.2`) | Unseen-well (Seed 42) | Random Forest (400) | 778 rows (34 test wells); includes `WatLevel`, `Predicted_WatLevel`, `Prediction_Error`, `Absolute_Error`. | Stage `08.2` unseen predictions | Present |
| `xgboost_unseen_well_predictions.csv` | `data/processed/advanced_ml/unseen_well/xgboost_unseen_well_predictions.csv` | Prediction | Pre-08.4 (`08.2`) | Unseen-well (Seed 42) | XGBoost (500) | 778 rows (34 test wells); includes `WatLevel`, `Predicted_WatLevel`, `Prediction_Error`, `Absolute_Error`. | Stage `08.2` unseen predictions | Present |
| `*_spatial_errors.csv` (3 files) | `data/processed/advanced_ml/generalization_analysis/{lightgbm,random_forest,xgboost}_spatial_errors.csv` | Prediction / Error | Pre-08.4 (`08.3`) | Unseen-well (Seed 42) | LGBM, RF, XGB | 778 rows per model (`CSD_ID`, `Actual`, `Predicted`, `Error`, `Absolute_Error`) derived from `08.2`. | Stage `08.3` error table | Present |
| `temporal_model_{a,b,c}_lightgbm.csv` (3 files) | `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_{a,b,c}_lightgbm.csv` | Prediction | `08.5` | Temporal (2023–2024) | LightGBM (500) | 188 rows x 36 cols (`CSD_ID`, `WatLevel`, `Predicted`, `Error`, `Split`, `Configuration`, `Model`). | Stage `08.5` temporal baseline | Present |
| `temporal_model_{a,b,c}_random_forest.csv` (3 files) | `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_{a,b,c}_random_forest.csv` | Prediction | `08.5` | Temporal (2023–2024) | Random Forest (400) | 188 rows x 36 cols (`CSD_ID`, `WatLevel`, `Predicted`, `Error`, `Split`, `Configuration`, `Model`). | Stage `08.5` temporal baseline | Present |
| `temporal_model_{a,b,c}_xgboost.csv` (3 files) | `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_{a,b,c}_xgboost.csv` | Prediction | `08.5` | Temporal (2023–2024) | XGBoost (500) | 188 rows x 36 cols (`CSD_ID`, `WatLevel`, `Predicted`, `Error`, `Split`, `Configuration`, `Model`). | Stage `08.5` temporal baseline | Present |
| `unseen_model_{a,b,c}_lightgbm.csv` (3 files) | `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_{a,b,c}_lightgbm.csv` | Prediction | `08.5` | Unseen-well (Seed 42) | LightGBM (500) | 778 rows x 37 cols (`CSD_ID`, `WatLevel`, `Predicted`, `Error`, `Split`, `Configuration`, `Model`). | Stage `08.5` unseen baseline | Present |
| `unseen_model_{a,b,c}_random_forest.csv` (3 files) | `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_{a,b,c}_random_forest.csv` | Prediction | `08.5` | Unseen-well (Seed 42) | Random Forest (400) | 778 rows x 37 cols (`CSD_ID`, `WatLevel`, `Predicted`, `Error`, `Split`, `Configuration`, `Model`). | Stage `08.5` unseen baseline | Present |
| `unseen_model_{a,b,c}_xgboost.csv` (3 files) | `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_{a,b,c}_xgboost.csv` | Prediction | `08.5` | Unseen-well (Seed 42) | XGBoost (500) | 778 rows x 37 cols (`CSD_ID`, `WatLevel`, `Predicted`, `Error`, `Split`, `Configuration`, `Model`). | Stage `08.5` unseen baseline | Present |
| Stage `08.5` temporal validation predictions | `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_val_*` (absent) | Prediction | `08.5` | Temporal Validation (2020–2022) | RF, XGB, LGBM | Stage `08.5` evaluates `Temporal_Validation` (409 rows) in `temporal_results.csv` but never saves validation predictions. | Missing validation predictions | Missing |
| Stage `08.6` & `08.7` row-level predictions | `data/processed/advanced_ml/{repeated_validation,ablation}/predictions/` (absent) | Prediction | `08.6`, `08.7` | Repeated (10 seeds), Spatial (5 folds) | RF, XGB, LGBM | Neither `08.6` nor `08.7` persists per-observation predictions (`y_pred`) for repeated or spatial runs. | Missing row-level predictions | Missing |
| `prediction_intervals_temporal.csv` | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_temporal.csv` | Prediction + Interval | `08.9` | Temporal (2023–2024) | XGBoost A3 + CQR (implicit) | 188 rows (`CSD_ID`, `Observed_WatLevel`, `Predicted_WatLevel`, Conformal/CQR 90/95 bounds, `Model_Disagreement`); lacks `Model` column. | Stage `08.9` temporal predictions/UQ | Uncertain |
| `prediction_intervals_repeated.csv` | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_repeated.csv` | Prediction + Interval | `08.9` | Repeated grouped-well (10 seeds) | XGBoost A3 + CQR (implicit) | 7,788 rows (`Seed_42`..`Seed_909`, `CSD_ID`, `Observed_WatLevel`, `Predicted_WatLevel`, Conformal/CQR bounds); lacks `Model` column. | Stage `08.9` repeated predictions/UQ | Uncertain |
| `prediction_intervals_spatial.csv` | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_spatial.csv` | Prediction + Interval | `08.9` | Spatial cluster (5 folds) | XGBoost A3 + CQR (implicit) | 3,844 rows (`Cluster_0`..`Cluster_4`, `Cluster_Name`, `CSD_ID`, `Observed_WatLevel`, `Predicted_WatLevel`, bounds); lacks `Model` col. | Stage `08.9` spatial predictions/UQ | Uncertain |
| `stage3_response_predictions_temporal.csv` | `data/processed/advanced_ml/recharge/stage3/stage3_response_predictions_temporal.csv` | Prediction + Interval | `08.10` (Stage 3) | Temporal (2023–2024, Warm) | RF (200), XGB (200), LGBM (200) | 180 Warm_Start rows (omits 8 Cold_Start rows); has `Pred_Delta_h_*` for 3 models, but `Lower_90`/`Upper_90` omit model name (matches LGBM width `9.5677`). | Stage 3 temporal recharge predictions | Uncertain |
| `stage3_response_predictions_repeated.csv` | `data/processed/advanced_ml/recharge/stage3/stage3_response_predictions_repeated.csv` | Metric (Misnamed) | `08.10` (Stage 3) | Repeated grouped-well (10 seeds, Warm) | RF (200), XGB (200), LGBM (200) | 30 rows (`Seed`, `Model`, `Test_Wells`, `Test_Observations`, `MAE`, `RMSE`, `R2`); contains summary metrics only, NOT row-level predictions. | Misnamed metric-only file | Uncertain |
| `stage3_response_predictions_spatial.csv` | `data/processed/advanced_ml/recharge/stage3/stage3_response_predictions_spatial.csv` | Metric (Misnamed) | `08.10` (Stage 3) | Spatial cluster (5 folds, Warm) | RF (200), XGB (200), LGBM (200) | 15 rows (`Cluster_ID`, `Model`, `Test_Observations`, `MAE`, `RMSE`, `R2`); contains summary metrics only, NOT row-level predictions. | Misnamed metric-only file | Uncertain |
| Stage `08.10` Stage 2 & 3 repeated/spatial predictions | `data/processed/advanced_ml/recharge/stage{2,3}/*_row_predictions_*.csv` (absent) | Prediction | `08.10` (Stage 2, Stage 3) | Repeated (10 seeds), Spatial (5 folds) | RF, XGB, LGBM | No row-level `Delta_h` prediction CSVs exist for Stage 2 (any regime) or Stage 3 (repeated/spatial). | Missing recharge predictions | Missing |
| `prediction_logs_v21.csv` | `data/processed/amdfe_v21/validation/prediction_logs_v21.csv` | Prediction | AMDFE v2.1 | Repeated grouped-well (5 seeds) | RF, XGB, LGBM, Ridge, HGBR | 70,344 rows with `Seed`, `Model`, `Configuration`, `CSD_ID`, `y_true`, `y_pred`, `Start_Type`, cohort tags. | AMDFE v2.1 row-level predictions | Present |
| `conformal_calibration_summary.csv` | `data/processed/advanced_ml/uncertainty/calibration/conformal_calibration_summary.csv` | Interval / Calibration | `08.9` | Repeated (10 seeds), Spatial (5 folds) | XGBoost A3 + CQR (implicit) | 15 rows (`Q90_Warm`, `Q95_Warm`, `Q90_Cold`, `Q95_Cold`, `CQR_Q90_Adj`, `CQR_Q95_Adj`); MISSING `Temporal_Holdout` row and `Model` column. | Missing temporal quantiles on disk | Uncertain |
| Raw calibration residuals (`cal_resids`, `E90`, `E95`) | `data/processed/advanced_ml/{uncertainty,recharge/stage3}/*residuals*` (absent) | Uncertainty (Residuals) | `08.9`, `08.10` (Stage 3) | Temporal, Repeated, Spatial | XGBoost A3, RF/XGB/LGBM | Individual calibration nonconformity score vectors (`abs(y_cal - y_hat)`) are kept in memory only and never persisted. | Blocks conformal verification without refit | Missing |
| `uncertainty_metrics_summary.csv` | `data/processed/advanced_ml/uncertainty/evaluations/uncertainty_metrics_summary.csv` | Metric (UQ) | `08.9` | Temporal, Repeated, Spatial | XGBoost A3 + CQR (implicit) | 24 rows (PICP, MPIW, CovDev, MAE, RMSE, MedAE, P90/P95 AE across regimes & Warm/Cold cohorts); lacks `Model` col. | Stage `08.9` master UQ metrics | Present |
| `cqr_benchmark_comparison.csv` | `data/processed/advanced_ml/uncertainty/evaluations/cqr_benchmark_comparison.csv` | Metric (UQ) | `08.9` | Temporal, Repeated, Spatial | XGBoost A3 vs CQR | 24 rows comparing Split Conformal vs CQR PICP/MPIW/CovDev at 90% and 95%. | Conformal vs CQR benchmark | Present |
| `spatial_uncertainty_analysis.csv` | `data/processed/advanced_ml/uncertainty/evaluations/spatial_uncertainty_analysis.csv` | Metric (UQ) | `08.9` | Spatial cluster (5 folds) | XGBoost A3 + CQR | 8 rows breaking down spatial fold UQ metrics and warm/cold coverage. | Stage `08.9` spatial UQ breakdown | Present |
| `warm_vs_cold_uncertainty.csv` | `data/processed/advanced_ml/uncertainty/evaluations/warm_vs_cold_uncertainty.csv` | Metric (UQ) | `08.9` | Temporal, Repeated, Spatial | XGBoost A3 + CQR | 6 rows comparing Warm_Start vs Cold_Start UQ metrics per regime. | Warm vs cold UQ comparison | Present |
| `applicability_extrapolation_audit.csv` | `data/processed/advanced_ml/uncertainty/reliability/applicability_extrapolation_audit.csv` | Metric (UQ Reliability) | `08.9` | Temporal, Repeated, Spatial | XGBoost A3 | 10 rows evaluating error and coverage across `Mahalanobis_Distance` and `Spatial_Distance` bins. | Applicability-domain audit | Present |
| `reliability_evidence_summary.csv` | `data/processed/advanced_ml/uncertainty/reliability/reliability_evidence_summary.csv` | Metric (UQ Reliability) | `08.9` | Temporal, Repeated, Spatial | XGBoost A3 + RF A3 | 18 rows correlating error/width/coverage against observation density, gap flags, and `Model_Disagreement`. | Reliability signal stratification | Present |
| `stage3_uncertainty_calibration.csv` | `data/processed/advanced_ml/recharge/stage3/stage3_uncertainty_calibration.csv` | Interval / Calibration | `08.10` (Stage 3) | Temporal Cal (`2020–2022`, Warm) | RF (200), XGB (200), LGBM (200) | 3 rows (`Model`, `Calibration_Samples`=408, `Mean_Residual`, `P90_Cutoff_q90`, `P95_Cutoff_q95`, widths); no raw residuals. | Stage 3 temporal conformal cutoffs | Present |
| `stage3_uncertainty_test_evaluation.csv` | `data/processed/advanced_ml/recharge/stage3/stage3_uncertainty_test_evaluation.csv` | Metric (UQ) | `08.10` (Stage 3) | Temporal Test (`2023–2024`, Warm) | RF (200), XGB (200), LGBM (200) | 12 rows (`Model`, `Cohort`, `Empirical_Coverage_90/95`, `Interval_Width_90`, `MAE`). | Stage 3 temporal UQ evaluation | Present |
| `stage3_decision_support_matrix.csv` | `data/processed/advanced_ml/recharge/stage3/stage3_decision_support_matrix.csv` | Interval / Decision | `08.10` (Stage 3) | Latest observation per well (170 wells) | LGBM (200, implicit) + RRPI | 170 rows (`CSD_ID`, `Predicted_Delta_h`, `Conformal_Lower_90`, `Conformal_Upper_90`, `RRPI_Score`, `Candidate_Decision_Tier`). | Operational well decision matrix | Present |
| Stage `08.10` Stage 3 repeated/spatial conformal intervals | `data/processed/advanced_ml/recharge/stage3/*_intervals_{repeated,spatial}.csv` (absent) | Interval | `08.10` (Stage 3) | Repeated, Spatial | RF, XGB, LGBM | Stage 3 conformal UQ is computed only for Temporal (`2020–2022` cal / `2023–2024` test), not repeated or spatial regimes. | Missing Stage 3 regime UQ | Missing |
| `ml_validation/*.csv` (8 diagnostic CSVs) | `data/processed/ml_validation/{duplicate_well_year_combinations,feature_classification,high_predictor_correlation_pairs,ml_feature_target_correlations,ml_validation_missing_values,observations_by_year,observations_per_well,safe_feature_correlation_matrix}.csv` | Evaluation / Audit | Pre-08.4 (`06.5`) | All regimes | None | 8 data-integrity and leakage-safety audit tables (e.g., 170-well counts, 898 duplicate well-year records). | Pre-08.4 data audit provenance | Present |
| `temporal_baseline_results.csv` | `data/processed/ml_baseline/temporal_baseline_results.csv` | Metric | Pre-08.4 (`07`) | Temporal (2020–2022 val / 2023–2024 test) | LR, RF (300) | 4 rows (`Spatial` and `Environmental` feature sets x `LR` and `RF`; XGB/LGBM omitted). | Stage `07` temporal metrics | Present |
| `well_group_baseline_results.csv` | `data/processed/ml_baseline/well_group_baseline_results.csv` | Metric | Pre-08.4 (`07`) | Grouped-well (Seed 42, 1-split) | LR, RF (300) | 4 rows (`Spatial` and `Environmental` feature sets x `LR` and `RF`). | Stage `07` grouped-well metrics | Present |
| `environmental_feature_importance.csv` | `data/processed/ml_baseline/environmental_feature_importance.csv` | Metric | Pre-08.4 (`07`) | Temporal / Grouped-well | RF (300) | 8 rows ranking environmental predictors. | Stage `07` feature importance | Present |
| `advanced_model_comparison.csv` | `data/processed/advanced_ml/advanced_model_comparison.csv` | Metric | Pre-08.4 (`08`) | Temporal (2020–2022 val / 2023–2024 test) | RF (400), XGB (500), LGBM (500) | 3 rows (`Validation_R2/MAE/RMSE`, `Test_R2/MAE/RMSE`) on 8 environmental features. | Stage `08` temporal comparison | Present |
| `*_feature_importance.csv` (Stage `08`, 3 files) | `data/processed/advanced_ml/{lightgbm,random_forest,xgboost}_feature_importance.csv` | Metric | Pre-08.4 (`08`) | Temporal | LGBM, RF, XGB | 8 rows each for environmental feature importances. | Stage `08` feature importances | Present |
| `unseen_well_model_comparison.csv` | `data/processed/advanced_ml/unseen_well/unseen_well_model_comparison.csv` | Metric | Pre-08.4 (`08.2`) | Unseen-well (Seed 42, 136/34 wells) | RF (400), XGB (500), LGBM (500) | 3 rows (`Test_R2`, `Test_MAE`, `Test_RMSE`, `Pearson_r`) for 8 environmental features on 778 test rows. | Stage `08.2` unseen comparison | Present |
| `*_unseen_well_feature_importance.csv` (3 files) | `data/processed/advanced_ml/unseen_well/{lightgbm,random_forest,xgboost}_unseen_well_feature_importance.csv` | Metric | Pre-08.4 (`08.2`) | Unseen-well (Seed 42) | LGBM, RF, XGB | 8 rows each for unseen-well environmental feature importances. | Stage `08.2` feature importances | Present |
| `generalization_analysis/*.csv` (8 summary CSVs) | `data/processed/advanced_ml/generalization_analysis/{error_statistics,generalization_gap,groundwater_level_error_relationship,observation_count_error_relationship,temporal_vs_unseen_comparison,*_error_by_year,*_well_error_summary,*_worst_predictions}.csv` | Evaluation / Audit | Pre-08.4 (`08.3`) | Temporal vs Unseen-well | LGBM, RF, XGB | 14 error-decomposition CSVs (8 summary/by-year/by-well/worst tables + 3 spatial error tables counted above). | Stage `08.3` error diagnostics | Present |
| `irregular_feature_summary.csv` | `data/processed/advanced_ml/irregular_observation/irregular_feature_summary.csv` | Evaluation / Audit | `08.4` | All observations (3,844 rows) | None | 16 rows summarizing missingness, range, and mean/std of the 16 engineered features. | Stage `08.4` feature statistics | Present |
| `irregular_observation_validation_report.csv` | `data/processed/advanced_ml/irregular_observation/irregular_observation_validation_report.csv` | Evaluation / Audit | `08.4` | All observations | None | 24 leakage and temporal-integrity checks (all PASS). | Stage `08.4` leakage audit | Present |
| `observation_aware_model_results.csv` | `data/processed/advanced_ml/observation_aware_ml/observation_aware_model_results.csv` | Metric | `08.5` | Temporal Val/Test, Unseen-well (Warm/Cold) | RF (400), XGB (500), LGBM (500) | 63 rows across all regimes, feature configs (`Model_A`/`B`/`C`), and cohorts. | Stage `08.5` master metrics | Present |
| `temporal_results.csv`, `unseen_well_results.csv`, `warm_start_results.csv`, `cold_start_results.csv`, `warm_vs_cold_analysis.csv`, `model_comparison_summary.csv` | `data/processed/advanced_ml/observation_aware_ml/{temporal_results,unseen_well_results,warm_start_results,cold_start_results,warm_vs_cold_analysis,model_comparison_summary}.csv` | Metric | `08.5` | Temporal, Unseen-well (Warm/Cold) | RF (400), XGB (500), LGBM (500) | 6 disaggregated metric summary tables (9–18 rows each) derived from `08.5`. | Stage `08.5` regime/cohort tables | Present |
| `feature_importance.csv` (`08.5`) | `data/processed/advanced_ml/observation_aware_ml/feature_importance.csv` | Metric | `08.5` | Temporal only (no unseen-well FI) | RF, XGB, LGBM | 156 rows (`Model_A`: 8, `Model_B`: 20, `Model_C`: 24 x 3 models) for temporal training; unseen-well FI not saved. | Stage `08.5` temporal importances | Present |
| `leakage_validation_report.csv` (`08.5`) | `data/processed/advanced_ml/observation_aware_ml/leakage_validation_report.csv` | Evaluation / Audit | `08.5` | Temporal, Unseen-well | None | 11 leakage-audit gates (all PASS). | Stage `08.5` leakage audit | Present |
| `repeated_holdout_raw_runs.csv` | `data/processed/advanced_ml/repeated_validation/repeated_holdout_raw_runs.csv` | Metric | `08.6` | Repeated grouped-well (10 seeds) | RF (400), XGB (500), LGBM (500) | 270 rows (10 seeds x 3 configs `Model_A/B/C` x 3 models x 3 regimes Overall/Warm/Cold). | Stage `08.6` per-seed metrics | Present |
| `repeated_holdout_summary.csv` | `data/processed/advanced_ml/repeated_validation/repeated_holdout_summary.csv` | Metric | `08.6` | Repeated grouped-well (10 seeds) | RF (400), XGB (500), LGBM (500) | 27 rows (mean/std across 10 seeds). Byte-identical SHA-256 to `warm_vs_cold_repeated_analysis.csv`. | Stage `08.6` repeated summary | Present |
| `warm_vs_cold_repeated_analysis.csv` | `data/processed/advanced_ml/repeated_validation/warm_vs_cold_repeated_analysis.csv` | Metric (Duplicate) | `08.6` | Repeated grouped-well (10 seeds) | RF (400), XGB (500), LGBM (500) | 27 rows; exact SHA-256 duplicate (`fab401cc...`) of `repeated_holdout_summary.csv`. | Redundant duplicate artifact | Uncertain |
| `spatial_cluster_raw_runs.csv` | `data/processed/advanced_ml/repeated_validation/spatial_cluster_raw_runs.csv` | Metric | `08.6` | Spatial cluster (5 KMeans folds) | RF (400), XGB (500), LGBM (500) | 135 rows (5 clusters x 3 configs x 3 models x 3 cohorts). | Stage `08.6` per-fold spatial metrics | Present |
| `spatial_cluster_summary.csv`, `spatial_warm_vs_cold_analysis.csv`, `paired_configuration_comparison.csv`, `single_split_vs_repeated_audit.csv`, `leakage_validation_report.csv` | `data/processed/advanced_ml/repeated_validation/{spatial_cluster_summary,spatial_warm_vs_cold_analysis,paired_configuration_comparison,single_split_vs_repeated_audit,leakage_validation_report}.csv` | Metric / Audit | `08.6` | Repeated, Spatial | RF, XGB, LGBM | 5 Stage `08.6` summary, paired-delta, Seed-42 vs 10-seed audit, and 10-gate leakage CSVs. (Note: `08.6` temporal benchmark printed only, no CSV). | Stage `08.6` summaries & audits | Present |
| `ablation_raw_runs.csv`, `ablation_summary.csv` | `data/processed/advanced_ml/ablation/{ablation_raw_runs,ablation_summary}.csv` | Metric | `08.7` | Repeated grouped-well (10 seeds) | RF (400), XGB (500), LGBM (500) | 450 raw rows (10 seeds x `A0`–`A4` x 3 models x 3 cohorts) and 45 summary rows. | Stage `08.7` repeated ablation | Present |
| `spatial_ablation_raw_runs.csv`, `spatial_ablation_summary.csv` | `data/processed/advanced_ml/ablation/{spatial_ablation_raw_runs,spatial_ablation_summary}.csv` | Metric | `08.7` | Spatial cluster (5 KMeans folds) | RF (400), XGB (500), LGBM (500) | 225 raw rows (5 folds x `A0`–`A4` x 3 models x 3 cohorts) and 45 summary rows. | Stage `08.7` spatial ablation | Present |
| `paired_ablation_comparison.csv`, `phase_08_6_replication_audit.csv`, `leakage_validation_report.csv` (`08.7`) | `data/processed/advanced_ml/ablation/{paired_ablation_comparison,phase_08_6_replication_audit,leakage_validation_report}.csv` | Metric / Audit | `08.7` | Repeated, Spatial | RF, XGB, LGBM | Paired `A0`–`A4` tests (36 rows), exact replication audit vs `08.6` (6 rows), and 11-gate leakage audit. | Stage `08.7` comparisons & audits | Present |
| `xai/{global,warm_start,cold_start,comparisons,dependence,error_analysis,spatial,validation}/*.csv` (13 CSVs) | `data/processed/advanced_ml/xai/.../*.csv` | Evaluation (XAI) | `08.8` | Repeated (10 seeds), Spatial (5 folds) | XGBoost A3 (primary), RF A3, XGBoost A4 | 13 SHAP attribution, stability, physical consistency, error-cohort, and Layer A prediction-reproduction audit CSVs. | Stage `08.8` XAI summaries & audits | Present |
| `xai_local_explanations.csv`, `xai_local_explanations.json` | `data/processed/advanced_ml/xai/local/xai_local_explanations.{csv,json}` | Evaluation (XAI) | `08.8` | Repeated (Seed 42) | XGBoost A3 | 6 representative local waterfall explanations (Warm/Cold, low/high error). | Stage `08.8` local SHAP cases | Present |
| Full per-observation SHAP matrix (`11,632` rows) | `data/processed/advanced_ml/xai/*shap_matrix*` (absent) | Evaluation (XAI) | `08.8` | Repeated (10 seeds), Spatial (5 folds) | XGBoost A3 | Full per-observation SHAP value array is computed in memory and aggregated; never persisted to disk. | Missing raw SHAP matrix | Missing |
| `final_post_execution_audit.csv`, `leakage_validation_report.csv` (`08.9`) | `data/processed/advanced_ml/uncertainty/validation/{final_post_execution_audit,leakage_validation_report}.csv` | Evaluation / Audit | `08.9` | Temporal, Repeated, Spatial | XGBoost A3 + CQR | 28 post-execution consistency checks (all PASS) and 10 leakage-gate checks. | Stage `08.9` validation audits | Present |
| `stage1/*.csv` (11 audit CSVs) | `data/processed/advanced_ml/recharge/stage1/stage1_*.csv` | Evaluation / Audit | `08.10` (Stage 1) | Temporal, Repeated, Spatial | None (zero ML) | 11 data/weather/precipitation/gap/split feasibility & leakage audit CSVs (`stage1_data_audit.csv`, `stage1_cold_start_rrpi_audit.csv`, etc.). | Stage 1 recharge data audit | Present |
| `stage2_temporal_results.csv`, `stage2_repeated_grouped_results.csv`, `stage2_spatial_results.csv` | `data/processed/advanced_ml/recharge/stage2/stage2_{temporal,repeated_grouped,spatial}_results.csv` | Metric | `08.10` (Stage 2) | Temporal, Repeated (165 warm wells), Spatial | RF (400), XGB (500), LGBM (500) | Computed Stage 2 `Delta_h` metrics (`SET_1`, `SET_4`, `SET_5`) across Temporal (9r), Repeated (9r), and Spatial (45r). | Ground-truth computed Stage 2 metrics | Present |
| `stage2_feature_family_ablation.csv`, `stage2_precipitation_ablation.csv`, `stage2_interval_precipitation_ablation.csv`, `stage2_extreme_delta_h_robustness.csv` | `data/processed/advanced_ml/recharge/stage2/stage2_{feature_family_ablation,precipitation_ablation,interval_precipitation_ablation,extreme_delta_h_robustness}.csv` | Metric | `08.10` (Stage 2) | Temporal (`2023–2024`, Warm) | RF (400), XGB (500), LGBM (500) | Computed ablation (`SET_0`–`SET_5`, `P_Base`–`P_All`, `BASE`–`FULL_INTERVAL`) and extreme `Delta_h` robustness tables. | Computed Stage 2 ablation tables | Present |
| `stage2_feature_catalog.csv`, `stage2_leakage_audit.csv`, `stage2_rrpi_cold_start.csv`, `stage2_rrpi_reference_population.csv` | `data/processed/advanced_ml/recharge/stage2/stage2_{feature_catalog,leakage_audit,rrpi_cold_start,rrpi_reference_population}.csv` | Evaluation / Audit | `08.10` (Stage 2) | Cold-start (`N=170`) & Reference (`N=3,247`) | None (RRPI heuristic) | Feature catalog (31r), 11-gate leakage audit, uncalibrated 8-feature cold-start RRPI scores (170r), and baseline quantiles (8r). | Stage 2 RRPI & feature metadata | Present |
| `stage2_model_summary.csv` | `data/processed/advanced_ml/recharge/stage2/stage2_model_summary.csv` | Metric (Hardcoded) | `08.10` (Stage 2) | Temporal, Repeated, Spatial | Random Forest (claimed) | 3 rows **hardcoded** in `08_10_stage2_recharge_modelling.py` L703–707 (`Repeated` R2=0.0542, `Temporal` R2=0.4074) that contradict computed Stage 2 CSVs. | Contradicts computed Stage 2 CSVs | Uncertain |
| `stage3_model_summary.csv`, `stage3_leakage_audit.csv`, `stage3_scenario_stress_testing.csv`, `stage3_shap_global_importance.csv`, `stage3_shap_interaction_profiles.csv` | `data/processed/advanced_ml/recharge/stage3/stage3_{model_summary,leakage_audit,scenario_stress_testing,shap_global_importance,shap_interaction_profiles}.csv` | Metric / Audit / XAI | `08.10` (Stage 3) | Temporal, Repeated (165 warm wells), Spatial | RF (200), XGB (200), LGBM (200) | Master metrics (9r), 14-gate audit, precip/temp stress tests (680r), SHAP importance (23r), interactions (3r). Divergent hyperparameters vs Stage 2. | Stage 3 evaluation & stress tests | Present |
| `data/processed/amdfe/` evaluation CSVs (10 files) | `data/processed/amdfe/{experiments,missingness,quality,research,validation}/*.csv` | Metric / Audit | AMDFE v1 | Repeated (5 seeds) | RF, XGB, LGBM | Ablation (`B0`–`B4`), quality, missingness (`imputation_audit.csv` == `missingness_summary.csv` SHA-256), and leakage audit CSVs. | AMDFE v1 evaluations | Present |
| `data/processed/amdfe_v2/` evaluation CSVs (14 files) | `data/processed/amdfe_v2/{experiments,quality,reliability,robustness,validation}/*.csv` | Metric / Audit | AMDFE v2 | Temporal (`<=2017/18-20/21+`), Repeated (5 seeds) | RF, XGB, LGBM | `A0`–`A6` metrics, robustness, sensitivity (`cluster_bootstrap_results.csv` == `paired_effects.csv` SHA-256). | AMDFE v2 evaluations | Present |
| `data/processed/amdfe_v21/` evaluation CSVs (14 files) | `data/processed/amdfe_v21/{experiments,quality,reliability,robustness,statistics,validation}/*.csv` | Metric / Audit | AMDFE v2.1 | Temporal, Repeated (5 seeds) | RF, XGB, LGBM, Ridge, HGBR | `C0/C1/C2/A0/A1/A6` master matrix (120r), run-level results (90r), cluster bootstrap CIs, sensitivity, robustness. | AMDFE v2.1 evaluations | Present |
| `01`–`04` inspection scripts (4 files) | `src/{01_dataset_inspection,02_groundwater_analysis,03_well_temporal_analysis,04_tiff_inspection}.py` | Experiment Def (Script) | Pre-08.4 (`01`–`04`) | Exploratory | None | Console-only inspection of raw groundwater, weather, and GeoTIFFs; write no files. | Exploratory provenance | Present |
| `05_tiff_spatial_analysis.py`, `06_dataset_integration.py`, `06_5_ml_dataset_validation.py` | `src/{05_tiff_spatial_analysis,06_dataset_integration,06_5_ml_dataset_validation}.py` | Experiment Def (Script) | Pre-08.4 (`05`–`06.5`) | All regimes | None | Spatial raster validation, weather integration, and leakage-safe dataset construction (`3,844` rows, `170` wells). | Upstream data-prep pipeline | Present |
| `07_ml_baseline_models.py` | `src/07_ml_baseline_models.py` | Experiment Def (Script) | Pre-08.4 (`07`) | Temporal, Grouped-well (`seed=42`) | LR, RF (300), optional XGB/LGBM | Trains `Spatial` and `Environmental` baselines; saves LR & RF `.joblib` models and temporal predictions. | Initial ML baseline script | Present |
| `08_advanced_ml_models.py`, `08_2_advanced_ml_unseen_wells.py`, `08_3_generalization_error_analysis.py` | `src/{08_advanced_ml_models,08_2_advanced_ml_unseen_wells,08_3_generalization_error_analysis}.py` | Experiment Def (Script) | Pre-08.4 (`08`–`08.3`) | Temporal (`08`), Unseen-well (`08.2`) | RF (400), XGB (500), LGBM (500) | Trains 8-feature environmental baselines in memory; writes predictions & error diagnostics. | Pre-observation-aware baselines | Present |
| `08_4_irregular_observation_features.py` | `src/08_4_irregular_observation_features.py` | Experiment Def (Script) | `08.4` | All regimes | None | Builds 16 causal observation-history & quality features (`DateMsr_prev < DateMsr_t`, `Long_Gap_Flag > 730.5`) + 24 tests. | Stage `08.4` feature generator | Present |
| `08_5_observation_aware_ml.py` | `src/08_5_observation_aware_ml.py` | Experiment Def (Script) | `08.5` | Temporal, Unseen-well (`seed=42`) | RF (400), XGB (500), LGBM (500) | Evaluates `Model_A` (8), `Model_B` (20), `Model_C` (24) across Overall/Warm/Cold cohorts; saves 18 test prediction CSVs. | Stage `08.5` reproduction script | Present |
| `08_6_repeated_generalization_validation.py` | `src/08_6_repeated_generalization_validation.py` | Experiment Def (Script) | `08.6` | Repeated (10 seeds), Spatial (5 folds), Temporal | RF (400), XGB (500), LGBM (500) | Runs 10 repeated well splits (`[42..909]`) & 5 KMeans spatial folds on `Model_A/B/C`; models/preds in memory only. | Stage `08.6` reproduction script | Present |
| `08_7_feature_ablation.py` | `src/08_7_feature_ablation.py` | Experiment Def (Script) | `08.7` | Repeated (10 seeds), Spatial (5 folds) | RF (400), XGB (500), LGBM (500) | Runs 225 fits across `A0` (2), `A1` (3), `A2` (8), `A3` (20), `A4` (24) feature groups; audits replication vs `08.6`. | Stage `08.7` reproduction script | Present |
| `08_8_explainable_ai_shap.py` | `src/08_8_explainable_ai_shap.py` | Experiment Def (Script) | `08.8` | Repeated (10 seeds), Spatial (5 folds) | XGBoost A3 (primary), RF A3, XGBoost A4 | Computes `TreeExplainer` SHAP attributions, checks Layer A reproduction vs `08.6`, writes summary CSVs/JSON/PNGs. | Stage `08.8` XAI reproduction script | Present |
| `08_9_uncertainty_quantification.py` | `src/08_9_uncertainty_quantification.py` | Experiment Def (Script) | `08.9` | Temporal, Repeated (10 seeds), Spatial (5 folds) | XGBoost A3, RF A3 (disagreement), CQR | Runs Split Conformal (warm/cold stratified, `n_cold >= 15` fallback) & CQR; models & `cal_resids` in memory only. | Stage `08.9` UQ reproduction script | Present |
| `08_10_stage1_data_audit.py` | `src/08_10_stage1_data_audit.py` | Experiment Def (Script) | `08.10` (Stage 1) | Temporal, Repeated, Spatial | None (zero ML) | Builds `Delta_h` (3,674 warm rows), 15 `DateMsr - 1 day` rolling weather cols, `Spatial_Cluster` (k=5, seed 42). | Stage `08.10` Stage 1 data builder | Present |
| `08_10_stage2_recharge_modelling.py` | `src/08_10_stage2_recharge_modelling.py` | Experiment Def (Script) | `08.10` (Stage 2) | Temporal, Repeated (165 warm wells), Spatial | RF (400), XGB (500), LGBM (500) | Trains `Delta_h` models (`SET_0`–`SET_5`) & cold-start RRPI; **hardcodes contradictory values** into `stage2_model_summary.csv` & markdown. | Stage `08.10` Stage 2 script (has doc bug) | Uncertain |
| `08_10_stage3_decision_support.py` | `src/08_10_stage3_decision_support.py` | Experiment Def (Script) | `08.10` (Stage 3) | Temporal, Repeated (165 warm wells), Spatial | RF (200), XGB (200), LGBM (200) | Trains Stage 3 `SET_4` (23 cols) with shallower depth/fewer trees; writes temporal conformal bounds & decision matrix. | Stage `08.10` Stage 3 script | Present |
| `08_10_recharge_prediction.py` & flat `recharge_*.csv` | `src/08_10_recharge_prediction.py`, `data/processed/advanced_ml/recharge/recharge_*.csv` | Experiment Def (Planned) | `08.10` | All regimes | RF, XGB, LGBM | Referenced in `recharge/methodology/implementation_plan.md` as planned script/outputs; superseded by `stage{1,2,3}`. | Planned artifact absent on disk | Missing |
| `ml/config.py`, `ml/models/factory.py`, `ml/features/engineering.py` | `ml/{config,models/factory,features/engineering}.py` | Configuration / Code | Pre-08.4 (`08.2`), `ml/` | Unseen-well (`seed=42`) | RF (400), XGB (500), LGBM (500) | `PRIMARY_FEATURES` (8), `model_factory`, and older `shift(1)`/`>365d` temporal helper unused by `08.4` and `ml/amdfe/`. | Shared `ml/` package definitions | Present |
| `ml/amdfe/*.py` (14 modules) & `ml/experiments/*.py` (7 scripts) | `ml/amdfe/*.py`, `ml/experiments/*.py` | Experiment Def (Code) | AMDFE v1/v2/v2.1 | Temporal, Repeated (5 seeds) | RF, XGB, LGBM, Ridge, HGBR | Implements AMDFE ingestion (`YearMsr - 1` weather lag), quality/reliability, fusion, and benchmarks. (`run_amdfe_benchmark.py` mislabels `ft` as `m`). | AMDFE benchmark code | Uncertain |
| `ml/tests/test_amdfe*.py` (3 files) & `requirements.txt` | `ml/tests/{test_amdfe,test_amdfe_v2,test_amdfe_v21}.py`, `requirements.txt` | Configuration / Tests | AMDFE, Env | Unit tests | RF, XGB, LGBM | Unit tests for AMDFE v1/v2/v2.1 and Python dependency pins (`scikit-learn>=1.4.0`, `xgboost>=2.0.0`, `lightgbm>=4.0.0`). | Environment & test definitions | Present |
| Stage `08.5`–`08.9` reports (`README.md`, `walkthrough.md`) | `data/processed/advanced_ml/{observation_aware_ml,repeated_validation,ablation,xai,uncertainty}/{README,walkthrough}.md` | Report | `08.5`–`08.9` | Temporal, Repeated, Spatial | RF, XGB, LGBM, CQR | 7 stage methodology and result markdown reports (note: `observation_aware_ml`, `repeated_validation`, `ablation` have `README.md` only). | Stage documentation | Present |
| Stage `08.10` methodology & stage reports | `data/processed/advanced_ml/recharge/{methodology,stage1,stage2,stage3}/*.md` | Report | `08.10` | Temporal, Repeated, Spatial | RF, XGB, LGBM | 9 markdown docs (`implementation_plan.md`, `stage3_methodology_plan.md`, `stage2_rrpi_methodology.md`, `stage{1,2,3}/{README,walkthrough}.md`). `stage2/{README,walkthrough}.md` contain hardcoded tables contradicting Stage 2 CSVs. | Stage `08.10` docs (with Stage 2 discrepancies) | Uncertain |
| `docs/*` (22 `.md` + 2 `.csv`) | `docs/*.md`, `docs/*.csv` | Report / Audit | AMDFE v1–v2.2 | Temporal, Repeated | RF, XGB, LGBM, Ridge, HGBR | 24 methodology, freeze, claim-audit, and literature docs. `amdfe_v21_audit.md` references missing `observability/` dirs and reports RMSE in `m` instead of `ft`. | AMDFE reports (with unit/dir discrepancies) | Uncertain |
| Root `*.md` & `ml/README.md` | `README.md`, `PROJECT_REPORT.md`, `AI-ML , XAI, Recharge & Risk.md`, `AMDFE & Data Engineering.md`, `Backend, Database & APIs.md`, `Frontend & GIS Dashboard.md`, `ml/README.md` | Report | All stages | All regimes | LR, RF, XGB, LGBM, CQR | 7 high-level project and architecture reports. | Top-level project documentation | Present |
| `app/services/data_adapter.py` & `aquasense_dev.db` | `app/services/data_adapter.py`, `aquasense_dev.db` | Application / DB | Serving (`app`) | Mixed (08.2, 08.9, 08.10) | RF, XGB (hardcoded) | FastAPI adapter mixes 3,943-row clean CSV with 3,844-row ML files, hardcodes `08.2` (`R2=0.8107`), `08.9` (`0.9734`), and unavailable Sentinel-2/SRTM/SoilGrids weights; `aquasense_dev.db` has 7 empty tables (0 rows). | Backend serving context (non-canonical) | Uncertain |

---

## 4. Missing and Uncertain Artifact List

### 4.1 Required Baseline Artifacts Missing from Disk
1. **Serialized Baseline Models (`models/` and Stage `08`–`08.10` / AMDFE)**:
   - Root `models/`, `processed/`, `results/`, and `data/external/` contain **0 files**.
   - Only Stage `07` persisted two `.joblib` models (`linear_regression_environmental_model.joblib` and `random_forest_environmental_model.joblib`); Stage `07` XGBoost and LightGBM models were skipped at runtime and are absent.
   - Stages `08`, `08.2`, `08.5`, `08.6`, `08.7`, `08.8`, `08.9` (including point XGBoost A3, reference RF A3, and all 4 CQR quantile models), `08.10` (`stage2` and `stage3` RF/XGB/LGBM), and `ml/experiments/*` (AMDFE v1/v2/v2.1) **do not save any trained model binaries** (`.joblib`, `.pkl`, `.ubj`, `.json`, `.txt`, `.pt`).
2. **Standalone Model/Experiment Config Files**:
   - Zero `.json`, `.yaml`, or `.toml` hyperparameter/split configuration files exist; all hyperparameters, seeds, and split definitions are embedded directly inside Python scripts.
3. **Raw Calibration Residuals / Nonconformity Score Vectors (`08.9`, `08.10` Stage 3)**:
   - Individual calibration residuals (`cal_resids`, `E90`, `E95`, `|y_cal - y_hat_cal|`) are computed in memory in `src/08_9_uncertainty_quantification.py` and `src/08_10_stage3_decision_support.py` and discarded without saving.
   - `data/processed/advanced_ml/uncertainty/calibration/conformal_calibration_summary.csv` records **15 rows** (10 repeated seeds + 5 spatial folds) and **omits the `Temporal_Holdout` calibration quantiles** (`q90_warm_temp`, `q95_warm_temp`, `q90_cold_temp`, `q95_cold_temp`, `Cal_MAE_Warm`, `Cal_MAE_Cold`).
4. **Row-Level Predictions & Feature Importances**:
   - **Stage `08.5`**: `Temporal_Validation` (`2020–2022`, 409 rows) predictions and `Unseen_Well` feature importances are NOT saved to disk (only `Temporal_Test` and `Unseen_Well_Test` predictions and temporal feature importances are persisted).
   - **Stage `08.6` & `08.7`**: Zero row-level test prediction CSVs are persisted for any of the 10 repeated seeds or 5 spatial KMeans folds; Stage `08.6`'s Temporal Continuity Benchmark is printed to console only (no CSV written).
   - **Stage `08.8`**: Full per-observation SHAP matrix (`11,632` rows across repeated/spatial held-out folds) is aggregated in memory and not saved.
   - **Stage `08.10` Stage 2 & Stage 3**: Zero row-level repeated or spatial `Delta_h` predictions exist, and zero repeated or spatial conformal intervals exist for `Delta_h`.
5. **External Remote-Sensing, Elevation, Soil, and GIS Files**:
   - `data/raw/elevation/06_SRTM_DEM/`, `data/raw/satellite/{03_Sentinel1,04_Sentinel2,05_Landsat}/`, `data/raw/soil/08_SoilGrids/`, and `external/{01_Study_Area,09_Metadata}/` contain only `README.txt` placeholder instructions. Consequently, `DEM_Elevation` in `groundwater_integrated_dataset.csv` and `groundwater_ml_ready.csv` is 100% `NaN`, and AMDFE Modality D (`MODALITY_D_FEATURES = []`) is `UNAVAILABLE_IN_CURRENT_REPOSITORY`.

### 4.2 Artifacts Mentioned in Reports/Plans/Scripts but Missing on Disk
- **`src/08_10_recharge_prediction.py` & flat `recharge_*.csv` files**: Referenced in `data/processed/advanced_ml/recharge/methodology/implementation_plan.md`, but never created (superseded by `08_10_stage{1,2,3}_*.py` writing into `stage1/`, `stage2/`, `stage3/`).
- **`data/processed/amdfe_v2/observability/` & `data/processed/amdfe_v21/observability/`**: Documented in `docs/amdfe_v21_audit.md` (Section 2) as containing per-sample point-in-time observability factors, but neither directory exists on disk.
- **`stage3_response_predictions_{repeated,spatial}.csv` as row-level $\hat{\Delta h}$ files & `stage3_uncertainty_calibration.csv` as nonconformity scores**: Described as such in `data/processed/advanced_ml/recharge/methodology/stage3_methodology_plan.md`, whereas on disk they hold only aggregate metrics and summary quantiles.
- **Database Persistence (`aquasense_dev.db`)**: Contains 7 schema tables, all empty (`0` rows).

### 4.3 Uncertain Artifacts (Unclear Experiment/Model/Regime Linkage, Duplicate Files, or Doc-vs-Disk Discrepancies)
1. **Prediction/Interval Outputs Missing Explicit `Model`, `Regime`, or Split Metadata**:
   - `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_{temporal,repeated,spatial}.csv` and `conformal_calibration_summary.csv` contain `Observed_WatLevel`, `Predicted_WatLevel`, `CSD_ID`, `Split_ID`, and `Warm_Cold_Status`, **but have NO `Model` column**. Only by inspecting `src/08_9_uncertainty_quantification.py` and `uncertainty/README.md` can one determine that `Predicted_WatLevel` is `XGBoost A3`, `Model_Disagreement` uses `RF A3`, and `CQR_*` uses quantile `XGBRegressor`.
   - `data/processed/advanced_ml/recharge/stage3/stage3_response_predictions_temporal.csv` contains predictions for all 3 models (`Pred_Delta_h_Random Forest`, `Pred_Delta_h_XGBoost`, `Pred_Delta_h_LightGBM`), **but only a single unnamed set of `Lower_90`, `Upper_90`, `Interval_Width_90`, `Covered_90` columns** (comparing `Interval_Width_90 = 9.5677` against `stage3_uncertainty_calibration.csv` reveals it corresponds to `LightGBM`, which is not stated in the CSV schema). It also contains **180 Warm_Start rows** and omits the 8 Cold_Start rows present in Stage `08.9`'s 188-row temporal test set.
   - `data/processed/ml_baseline/best_environmental_model_test_predictions.csv` omits `Model` and `Regime` columns (only `CSD_ID`, `YearMsr`, `LatDD`, `LongDD`, `WatLevel`, `Predicted_WatLevel`, `Absolute_Error`).
   - `data/processed/advanced_ml/{lightgbm,random_forest,xgboost}_test_predictions.csv` and `unseen_well/*_unseen_well_predictions.csv` identify the model and regime only via filename/directory, not via columns inside the CSV.
2. **Misnamed Summary Files Appearing as Predictions**:
   - `data/processed/advanced_ml/recharge/stage3/stage3_response_predictions_repeated.csv` (30 rows: `Seed,Model,Test_Wells,Test_Observations,MAE,RMSE,R2`) and `stage3_response_predictions_spatial.csv` (15 rows: `Cluster_ID,Model,Test_Observations,MAE,RMSE,R2`) are named `*_predictions_*` but contain **zero predictions or ground-truth columns**—only per-seed/per-cluster summary metrics.
3. **Stage 2 Hardcoded Summary & Report Contradictions (`src/08_10_stage2_recharge_modelling.py`)**:
   - Lines 703–707 hardcode `stage2_model_summary.csv` with stale numbers (`Repeated`: RF MAE=1.8315, R²=0.0542, N=735; `Spatial`: RF MAE=1.8744, R²=0.0211, N=735; `Temporal`: RF MAE=1.2582, R²=0.4074) that **directly contradict** the computed outputs written by the same script to `stage2_repeated_grouped_results.csv` (RF `SET_4_Precip` MAE_Mean=1.0079, R²_Mean=0.5563), `stage2_temporal_results.csv` (RF `SET_4_Precip` Test_MAE=1.2064, Test_R²=0.2349), and `stage2_spatial_results.csv` (RF `SET_4_Precip` MAE=1.07–1.44, R²=0.31–0.52).
   - Lines 1139–1158 of the same script hardcode markdown tables in `recharge/stage2/README.md` and `walkthrough.md` (`SET_0` RF MAE=1.9863, `SET_4` RF MAE=1.2582) that **contradict** `stage2_feature_family_ablation.csv` (`SET_0` RF Test_MAE=1.4465, `SET_4` RF Test_MAE=1.2064).
4. **Unit Mismatch (`ft` vs `m`)**:
   - Groundwater `WatLevel` is measured in feet (`ft`), as used in Stages `07`–`08.10`. However, `ml/experiments/run_amdfe_benchmark.py` and `docs/amdfe_v21_audit.md` report `WatLevel` MAE/RMSE in meters (`m`), creating a unit inconsistency across documentation.
5. **Filename vs. Temporal Coverage Mismatch (`NASA_POWER_2000_2025.csv`)**:
   - Filename contains `2000_2025`, but the file header (`01/01/2000 through 12/31/2024`) and 9,132 daily rows end on `2024-12-31`, causing all 2025 groundwater rows (`3,943 - 3,844 = 99` rows) to be dropped in `06_5_ml_dataset_validation.py`.
6. **Byte-Identical Duplicate CSVs with Different Names**:
   - `data/processed/advanced_ml/repeated_validation/repeated_holdout_summary.csv` and `warm_vs_cold_repeated_analysis.csv` share the exact same SHA-256 (`fab401cc...`).
   - `data/processed/amdfe/missingness/imputation_audit.csv` and `missingness_summary.csv` share SHA-256 (`74d30c28...`).
   - `data/processed/amdfe_v2/experiments/cluster_bootstrap_results.csv` and `paired_effects.csv` share SHA-256 (`f9e98779...`).
   - `data/raw/groundwater/*.csv` and `data/groundwater/*.csv` are byte-identical mirrors, as are `amdfe_v2/fused/*` and `amdfe_v21/fused/*` pairs.
7. **Stage 3 Hyperparameter & Feature Divergence vs. Stage 2 / `08.5`–`08.9`**:
   - Stage 3 uses `n_estimators=200` and shallower depths (`RF max_depth=12`, `XGB/LGBM max_depth=5`), whereas Stage 2 and `08.5`–`08.9` use `RF(400, max_depth=None)`, `XGB(500, max_depth=6)`, and `LGBM(500, max_depth=-1)`.
   - `ml/features/engineering.py` implements an older `shift(1)` / `Long_Gap_Flag > 365` logic that differs from Stage `08.4` (`DateMsr_prev < DateMsr_t`, `Long_Gap_Flag > 730.5`) and is unused by `08.4`–`08.10` and `ml/amdfe/`.
8. **Application Adapter (`app/services/data_adapter.py`) Hardcoding**:
   - Mixes `3,943`-row raw clean data (`2000–2025`) with `3,844`-row ML artifacts (`2000–2024`), hardcodes Phase `08.2` (`R2=0.8107, RMSE=21.55 ft`) and Phase `08.9` (`0.9734, 11.95`) summary numbers, and assigns quality/weight scores to `SRTM`, `SoilGrids`, and `Sentinel-2` despite those datasets being absent on disk.

---

## 5. Candidate Files for Temporal Baseline Reproduction

### 5.1 Split, Feature Groups, Models, and Seeds
- **Canonical Temporal Partition (`08` / `08.5` / `08.9` / `08.10`)**:
  - **Train**: `YearMsr <= 2019` (`2000–2019`, `N = 3,247` total; `3,086` warm-start in `08.10`).
  - **Validation / Conformal Calibration**: `2020 <= YearMsr <= 2022` (`N = 409`: `408` warm-start, `1` cold-start -> `n_cold < 15` triggers pooled calibration fallback in `08.9`).
  - **Test**: `YearMsr >= 2023` (`2023–2024`, `N = 188`: `180` warm-start, `8` cold-start; Stage `08.10` evaluates only the `180` warm-start rows).
  - *(Note: AMDFE v2/v2.1 `E1` forward holdout uses a distinct split: `<= 2017` train / `2018–2020` val / `>= 2021` test.)*
- **Feature Groups**:
  - `07` / `08`: `Spatial` (3), `Environmental` / `Model_A` (8).
  - `08.5`: `Model_A` (8), `Model_B` (20: +12 history), `Model_C` (24: +4 quality proxies).
  - `08.9`: `FEATURES_A3` (20 cols = `Model_B`).
  - `08.10` Stage 2/3: `SET_0` (3) through `SET_5` (31), with `SET_4` (23 cols) as primary recharge feature set.
- **Seeds & Models**: `random_state = 42` across `RF(400)`, `XGB(500)`, `LGBM(500)` (`08.5`, `08.9`, `08.10_stage2`), `CQR XGB(300, max_depth=5)` (`08.9`), and `RF/XGB/LGBM(200)` (`08.10_stage3`).

### 5.2 Exact Inputs, Scripts, and Persisted Outputs
- **Inputs (Present)**:
  - `data/processed/ml_validation/groundwater_ml_leakage_safe.csv` (for `07`, `08`, `08.4`).
  - `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv` (for `08.5`, `08.9`, `08.10_stage1`).
  - `data/raw/weather/NASA_POWER_2000_2025.csv` (for `08.10_stage1`).
  - `data/processed/advanced_ml/recharge/stage1/groundwater_recharge_response_stage1.csv` (for `08.10_stage2`, `08.10_stage3`).
- **Scripts (Present)**:
  - `src/07_ml_baseline_models.py`, `src/08_advanced_ml_models.py`, `src/08_4_irregular_observation_features.py`, `src/08_5_observation_aware_ml.py`, `src/08_6_repeated_generalization_validation.py`, `src/08_9_uncertainty_quantification.py`, `src/08_10_stage1_data_audit.py`, `src/08_10_stage2_recharge_modelling.py`, `src/08_10_stage3_decision_support.py`.
- **Persisted Outputs (Can Be Loaded Directly for Metric/Prediction Verification)**:
  - Stage `07`: `linear_regression_environmental_model.joblib`, `random_forest_environmental_model.joblib`, `temporal_baseline_results.csv`, `best_environmental_model_test_predictions.csv`.
  - Stage `08`: `advanced_model_comparison.csv`, `{lightgbm,random_forest,xgboost}_test_predictions.csv`.
  - Stage `08.5`: `observation_aware_model_results.csv`, `temporal_results.csv`, `feature_importance.csv`, and 9 `predictions/temporal_model_{a,b,c}_{lightgbm,random_forest,xgboost}.csv` files (188 test rows each).
  - Stage `08.9`: `intervals/prediction_intervals_temporal.csv` (188 rows), `evaluations/{uncertainty_metrics_summary,cqr_benchmark_comparison,warm_vs_cold_uncertainty}.csv`.
  - Stage `08.10`: `stage2/stage2_{temporal_results,feature_family_ablation,precipitation_ablation,interval_precipitation_ablation,extreme_delta_h_robustness}.csv`, `stage3/stage3_{model_summary,uncertainty_calibration,uncertainty_test_evaluation}.csv`, `stage3/stage3_response_predictions_temporal.csv` (180 warm rows).

### 5.3 What Can Be Loaded vs. What Must Be Re-Executed
- **Can Be Loaded Directly**: Stage `07` LR/RF `.joblib` models; Stage `08`, `08.5`, `08.9`, and `08.10` Stage 3 temporal test predictions and metric tables.
- **Must Be Re-Executed**: All Stage `08`–`08.10` model fitting (no saved estimators), Stage `08.5` `Temporal_Validation` (2020–2022) predictions, Stage `08.6` temporal benchmark CSV export, Stage `08.9` temporal calibration quantiles (`q90`, `q95`, missing from `conformal_calibration_summary.csv`) and raw `cal_resids`, and Stage `08.10` Stage 2 temporal predictions + corrected Stage 2 summary metrics.

---

## 6. Candidate Files for Repeated Grouped-Well Baseline Reproduction

### 6.1 Split & Population Differences (`170` Wells vs. `165` Warm-Start Wells)
- **Stage `08.2` / `08.5` (Single Seed-42 Grouped-Well Split)**:
  - Splits all **170 unique `CSD_ID` wells** 80/20 with `random_state=42` -> **136 train wells / 34 test wells** (`778` test rows), persisted in `data/processed/advanced_ml/unseen_well/unseen_well_split.csv`.
- **Stages `08.6` / `08.7` / `08.8` / `08.9` (10-Seed Repeated Grouped-Well, All `170` Wells)**:
  - `SEEDS = [42, 101, 202, 303, 404, 505, 606, 707, 808, 909]` on sorted 170 wells -> **136 train / 34 test wells** per seed (`7,788` total test rows across 10 seeds in `08.9`; disaggregated into Overall, Warm-Start, and Cold-Start).
  - In `08.9`, the 136 development wells per seed are further split via `train_test_split(..., test_size=28, random_state=seed)` into **108 train wells / 28 calibration wells** for stratified warm/cold conformal calibration.
- **Stage `08.10` Stage 2 & Stage 3 (`165` Warm-Start Wells Only — Key Population Difference)**:
  - Because `Delta_h` is defined only for warm-start observations (`N = 3,674`), **5 single-observation wells are excluded**, leaving **165 unique wells**.
  - The 10-seed 80/20 `GroupShuffleSplit`/`train_test_split` on `165` wells yields **132 train wells / 33 test wells** per seed (versus `136 / 34` in `08.5`–`08.9`). Note: Stage 2 uses `seed=seed` inside the loop, and Stage 3 uses shallower `RF(200, max_depth=12)` / `XGB(200, max_depth=5)` / `LGBM(200, max_depth=5)`.
- *(AMDFE v1/v2 use 5 seeds `[42, 101, 2024, 777, 999]`; AMDFE v2.1 uses 5 seeds `[42, 101, 202, 303, 404]`.)*

### 6.2 Inputs, Scripts, and Persisted Outputs
- **Inputs (Present)**:
  - `data/processed/ml_validation/groundwater_ml_leakage_safe.csv` (`08.2`), `data/processed/advanced_ml/unseen_well/unseen_well_split.csv` (`08.5`), `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv` (`08.5`–`08.9`), `data/processed/advanced_ml/recharge/stage1/groundwater_recharge_response_stage1.csv` (`08.10`).
- **Scripts (Present)**:
  - `src/08_2_advanced_ml_unseen_wells.py`, `src/08_5_observation_aware_ml.py`, `src/08_6_repeated_generalization_validation.py`, `src/08_7_feature_ablation.py`, `src/08_8_explainable_ai_shap.py`, `src/08_9_uncertainty_quantification.py`, `src/08_10_stage2_recharge_modelling.py`, `src/08_10_stage3_decision_support.py`.
- **Persisted Outputs (Present)**:
  - Stage `08.2`: `unseen_well_model_comparison.csv`, `unseen_well_split.csv`, `{lightgbm,random_forest,xgboost}_unseen_well_predictions.csv` (778 rows each).
  - Stage `08.5`: `unseen_well_results.csv`, `warm_start_results.csv`, `cold_start_results.csv`, `warm_vs_cold_analysis.csv`, and 9 `predictions/unseen_model_{a,b,c}_{lightgbm,random_forest,xgboost}.csv` files (778 rows each).
  - Stage `08.6`: `repeated_holdout_raw_runs.csv` (270 rows), `repeated_holdout_summary.csv` (27 rows), `paired_configuration_comparison.csv`, `single_split_vs_repeated_audit.csv`.
  - Stage `08.7`: `ablation_raw_runs.csv` (450 rows), `ablation_summary.csv` (45 rows), `paired_ablation_comparison.csv`, `phase_08_6_replication_audit.csv`.
  - Stage `08.8`: `xai/` summary CSVs & `xai_prediction_reproduction_audit.csv`.
  - Stage `08.9`: `calibration/conformal_calibration_summary.csv` (10 repeated rows), `intervals/prediction_intervals_repeated.csv` (7,788 rows), `evaluations/uncertainty_metrics_summary.csv`.
  - Stage `08.10`: `stage2/stage2_repeated_grouped_results.csv` (9 rows), `stage3/stage3_response_predictions_repeated.csv` (30 metric rows, no row-level predictions), `stage3/stage3_model_summary.csv`.
- **Must Be Re-Executed**: All model training (no `.joblib` saved), Stage `08.6`/`08.7`/`08.10` row-level repeated predictions, Stage `08.8` full SHAP matrix, and Stage `08.9` raw calibration residuals (`cal_resids`).

---

## 7. Candidate Files for Spatial Baseline Reproduction

### 7.1 Spatial Fold Definition & Warm/Cold Nuances
- **Clustering Method (`08.6`–`08.10`)**:
  - `KMeans(n_clusters=5, random_state=42, n_init=10)` fitted on `StandardScaler()`-transformed `(LatDD, LongDD)` of the **170 unique wells** (`Cluster_0`..`Cluster_4`: `Northwest Phelps` [33 wells], `North-Central Phelps` [27], `East Phelps` [36], `South-Central Phelps` [37], `Southwest Phelps` [37]).
  - In `08.10` Stage 1 (`groundwater_recharge_response_stage1.csv`), `Spatial_Cluster` is pre-computed with the same 5-cluster KMeans (`seed=42`) on the 170 wells; Stage 2 & Stage 3 then filter to the 3,674 warm-start rows (`165` wells) before holding out each `Spatial_Cluster`.
- **Warm/Cold Nuances**:
  - In `08.6`–`08.9`, every held-out spatial cluster tests on **all** observations in that cluster (`3,844` total rows across the 5 folds), disaggregated into **Overall**, **Warm-Start** (`3,674` rows; uses prior water-level history from *within* the held-out cluster's own earlier dates, i.e., temporal-history-present but spatially unseen!), and **Cold-Start** (`170` rows; true zero-history spatial extrapolation).
  - In `08.9`, the 4 development clusters per fold are split 80/20 by well (`random_state=42`) into training wells (`106`–`114`) and calibration wells (`27`–`29`) before evaluating the held-out cluster.
  - In `08.10` Stage 2 & Stage 3, only Warm-Start rows (`Delta_h` defined) are modeled (`615`–`824` test observations per cluster).

### 7.2 Inputs, Scripts, and Persisted Outputs
- **Inputs (Present)**:
  - `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv` (`08.6`–`08.9`).
  - `data/processed/advanced_ml/recharge/stage1/groundwater_recharge_response_stage1.csv` (`08.10`).
- **Scripts (Present)**:
  - `src/08_6_repeated_generalization_validation.py`, `src/08_7_feature_ablation.py`, `src/08_8_explainable_ai_shap.py`, `src/08_9_uncertainty_quantification.py`, `src/08_10_stage1_data_audit.py`, `src/08_10_stage2_recharge_modelling.py`, `src/08_10_stage3_decision_support.py`.
- **Persisted Outputs (Present)**:
  - Stage `08.6`: `spatial_cluster_raw_runs.csv` (135 rows), `spatial_cluster_summary.csv` (27 rows), `spatial_warm_vs_cold_analysis.csv` (135 rows).
  - Stage `08.7`: `spatial_ablation_raw_runs.csv` (225 rows), `spatial_ablation_summary.csv` (45 rows).
  - Stage `08.8`: `xai/spatial/xai_spatial_held_out_attribution.csv` (170 rows), `xai/validation/xai_prediction_reproduction_audit.csv`.
  - Stage `08.9`: `calibration/conformal_calibration_summary.csv` (5 spatial rows), `intervals/prediction_intervals_spatial.csv` (3,844 rows), `evaluations/spatial_uncertainty_analysis.csv` (8 rows).
  - Stage `08.10`: `stage1/stage1_spatial_split_feasibility.csv` (5 rows), `stage2/stage2_spatial_results.csv` (45 rows), `stage3/stage3_response_predictions_spatial.csv` (15 metric rows, no row-level predictions).
- **Must Be Re-Executed**: All spatial model training (no `.joblib` saved), Stage `08.6`/`08.7`/`08.10` row-level spatial predictions, Stage `08.9` raw spatial calibration residuals, and Stage `08.10` Stage 3 spatial conformal UQ (not implemented in Stage 3).

---

## 8. Integrity Information (Byte Sizes and SHA-256 Hashes)

All byte sizes and SHA-256 digests below were computed directly from disk on `2026-12-07`.

### 8.1 Original Data & Scientific Artifacts (`data/`)

#### A. Source Datasets
| Relative Path | Size (Bytes) | SHA-256 |
| :--- | ---: | :--- |
| `data/raw/groundwater/Groundwater_2000_2025.csv` | 351,382 | `73adaa86198dbb5a1e827161b79ec61f041a1e292deb53fa245659bd1aa0d494` |
| `data/groundwater/Groundwater_2000_2025.csv` | 351,382 | `73adaa86198dbb5a1e827161b79ec61f041a1e292deb53fa245659bd1aa0d494` |
| `data/raw/groundwater/Groundwater_Clean.csv` | 351,298 | `5f92b762446cfb4baf457168c16019a3534c376da6a1baa21365ad60aa40f85b` |
| `data/groundwater/Groundwater_Clean.csv` | 351,298 | `5f92b762446cfb4baf457168c16019a3534c376da6a1baa21365ad60aa40f85b` |
| `data/raw/weather/NASA_POWER_2000_2025.csv` | 332,618 | `db6e2cddb94d14c87ab67ddf05cfffa54151f6568d72b595babf75a1bcd6a294` |
| `data/raw/groundwater/Groundwater_2000.tif`–`2025.tif` (26 files) | 720,966 each (18,745,116 total) | *(Binary GeoTIFF rasters; hash omitted)* |

#### B. Integrated & Feature Datasets
| Relative Path | Size (Bytes) | SHA-256 |
| :--- | ---: | :--- |
| `data/processed/tiff_analysis/tiff_well_validation_corrected.csv` | 572,065 | `3fb149ddc0da257317e59eacc35ee250a4b3138675aefd5d1cd1225df17341de` |
| `data/processed/integrated/annual_weather_features.csv` | 2,307 | `8cdb027e7df4ba5987826074a541f160ed6e1a5e4dc43ddab5fee83649844f6b` |
| `data/processed/integrated/groundwater_integrated_dataset.csv` | 739,054 | `7b7c47b80834861075bc48f32bc8601a7dca21071602ce88cad232a120cb30b2` |
| `data/processed/integrated/groundwater_ml_ready.csv` | 636,238 | `01940524278df11cc88e4d3a63c31bdc5754297c40f0ab5be0b509a0f28f4090` |
| `data/processed/ml_validation/groundwater_ml_leakage_safe.csv` | 716,009 | `3a176b30a3c916d984312f9b981eba045b08ec9ef7628b85f3753437c21dadb4` |
| `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv` | 1,345,323 | `28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20` |
| `data/processed/advanced_ml/unseen_well/unseen_well_split.csv` | 3,883 | `308426e29e8b9a573036af297203e0765e0b88aa69141dce9d1acc5c8c38197b` |
| `data/processed/advanced_ml/recharge/stage1/groundwater_recharge_response_stage1.csv` | 2,156,543 | `f2da01592a3769b5309a792f0ad0fd3b9b8329b1f1c8c5099b67acc7faddbff0` |
| `data/processed/amdfe/fused/groundwater_only.csv` | 5,090,504 | `3de587518568a98b8bbf2351fad6602c9aab106609a9f1d9bacb721f6d9ef48b` |
| `data/processed/amdfe/fused/groundwater_weather.csv` | 5,582,355 | `c599a0c91afd5d31d540d082871b08638f4e6787111abf610e903d6b574a17cb` |
| `data/processed/amdfe/fused/adaptive_amdfe_fusion.csv` | 5,908,525 | `a06ad7bf52d805785621da0a70d39cdce36db6acf7ed629c09ebb99cb9fec603` |
| `data/processed/amdfe/fused/fixed_weight_fusion.csv` | 5,911,532 | `acfa6d61d63af4a225971ce68a22dbb126a73f741db3ff9b96e291ad524afa49` |
| `data/processed/amdfe/fused/reliability_weighted_fusion.csv` | 5,922,622 | `c54ad9e43cfc348469355684cd4c88243b79636f487d4d36672d510e354bffd8` |
| `data/processed/amdfe_v2/fused/groundwater_only_a0.csv` *(== `v21/a0_groundwater_only.csv`)* | 5,404,121 | `0f13ac3bfdc4cf5d43668ac0a68cfdbcbc55cfd9d9b1d9c50794a9fb95014c27` |
| `data/processed/amdfe_v2/fused/groundwater_weather_a1.csv` *(== `v21/a1_groundwater_weather.csv`)* | 6,016,254 | `6b94382797a85887914f35646c86d1ce224fa24d89257e0d96f694c3b888e133` |
| `data/processed/amdfe_v2/fused/unweighted_multimodal_a2.csv` *(== `a3`, `v21/c0`, `v21/c1`)* | 6,302,097 | `8c3a126e0a2f0630d363b84cb2af764e0638bdda4a8b0d2968fbcdb777d5fb86` |
| `data/processed/amdfe_v2/fused/global_reliability_scaled_a4.csv` | 6,350,410 | `02093bee309f63fa22e257a6381a9729a10b4ec862dc14e178460b37f0f8a70e` |
| `data/processed/amdfe_v2/fused/context_adaptive_amdfe_a5.csv` *(== `a6`, `v21/c2`, `v21/a6`)* | 6,354,963 | `74ddda1e99eb842fb9ad18fb8e694f0528b6d99aedcf728b5376b70673c49b53` |

#### C. Model Artifacts
| Relative Path | Size (Bytes) | SHA-256 |
| :--- | ---: | :--- |
| `data/processed/ml_baseline/linear_regression_environmental_model.joblib` | 2,129 | `c676800db79be78eb15beee6d095c1142cdb715470f0ee7dde2e90086e89870e` |
| `data/processed/ml_baseline/random_forest_environmental_model.joblib` | 67,177,306 | `3bf866e8810123c50399267b324d872aa07cfd50562b4659a411a6525bcf039d` |

#### D & E. Prediction & Uncertainty Artifacts
| Relative Path | Size (Bytes) | SHA-256 |
| :--- | ---: | :--- |
| `data/processed/ml_baseline/best_environmental_model_test_predictions.csv` | 18,181 | `f03763ba951e9e2f9014a2628f63919706aaeeff9dff4ddafc0b699a56a1d231` |
| `data/processed/advanced_ml/lightgbm_test_predictions.csv` | 21,636 | `76ccd134b9428a0e7206feaf995a400571ec134efd058d5326bf93305f74bee6` |
| `data/processed/advanced_ml/random_forest_test_predictions.csv` | 21,672 | `b3dc29c1c7298918ff0a6ce3288d8d9fa5b13c7f97417e4e0f8e8e60ee365d23` |
| `data/processed/advanced_ml/xgboost_test_predictions.csv` | 20,002 | `d716da98904ea9f5dd69909427c2f2dd25319a338aae966f69111aea61a49d10` |
| `data/processed/advanced_ml/unseen_well/lightgbm_unseen_well_predictions.csv` | 102,153 | `0a64428d63f95c0fd9f3c7c122d58509208491ce0b21c3254bb00a4e602f05d0` |
| `data/processed/advanced_ml/unseen_well/random_forest_unseen_well_predictions.csv` | 101,970 | `28f2cf87837b9368a2f7c91f2276429b74483ada416a1a750361aa789552bf63` |
| `data/processed/advanced_ml/unseen_well/xgboost_unseen_well_predictions.csv` | 95,559 | `fa8f14ca1ed288a3cc8f20b982a18ec21a924a62f0b5e21cab6cca362d882acd` |
| `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_a_lightgbm.csv` | 80,506 | `191a71e8cac20d205d9b5ac2ce9ffd6535cb01b4f2246b2d26cdf5adb40690ac` |
| `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_a_random_forest.csv` | 81,481 | `415b34bb994e2cee61f06a521ce0fa82da92c5aafadc33e7d1cc4ae8bfee1fe7` |
| `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_a_xgboost.csv` | 78,707 | `3d21c5215f16943b3bf601da7660bd9836ca8fb80edb0028131fd3c97dccc9d0` |
| `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_b_lightgbm.csv` | 80,545 | `0d30211d7d8addb1b705ea8387fc4329cc23ee233249d77834889165f375d0fe` |
| `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_b_random_forest.csv` | 81,352 | `dbe34d636dafa008dada509ffb90e4d7226328da3ec251c5a040c5414c67d1bd` |
| `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_b_xgboost.csv` | 78,734 | `eb0299e4a282da30eaa4ccbe63cab4e450494e19baae5c98f0801bbf4080c960` |
| `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_c_lightgbm.csv` | 80,541 | `0249e5eeed60405d6d735b8ec8ab53914ed0f9901263deb70df5a18003f6753d` |
| `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_c_random_forest.csv` | 81,291 | `ce4995ccfdc214306b86c13a9079151eec49c93f1ea1eaa08377e64048d9e5be` |
| `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_c_xgboost.csv` | 78,730 | `83a21a8db15fed2974ad1fe3755f965a3d0988907630498ac23015370076ca83` |
| `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_a_lightgbm.csv` | 337,538 | `61a89fb666586593ab3ab6186cf8577e1a0245eabdc3c6928684e4807dfb87ac` |
| `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_a_random_forest.csv` | 341,496 | `d1dcfea88d7e804d8358ccd41fe3fabae09f6e21c88c247646d6b5819fd89d8a` |
| `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_a_xgboost.csv` | 330,169 | `d96628f65c16185f361fb0a6f980ab81d155497157bc02d8e2cdf199003dc5f4` |
| `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_b_lightgbm.csv` | 337,716 | `85ce3231637b9c71e32d70c1a49de591f90b4dfddd16f1b4d09ffbe639dfd1c2` |
| `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_b_random_forest.csv` | 341,342 | `abb2a97e5da08c48623c416b5c5144ddd5944bc4eb118870bc07300d0957cb2f` |
| `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_b_xgboost.csv` | 330,209 | `d5d29a0fb7287e1ba70bdaf8b2c7258490f2e2c7b594bcae805e29c0dda3bebc` |
| `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_c_lightgbm.csv` | 337,738 | `ef0c4c0950f1a348bba132d135995b158af01f27020f7b7b97b8c1aaf228be34` |
| `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_c_random_forest.csv` | 341,175 | `6080a2bca570f1c0c3916ba708a8686b2d37e452f8b44b89226d6fbc5087b271` |
| `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_c_xgboost.csv` | 330,220 | `f365edfb8993c329c6c56659bc9914e3a879c22b490df1bb6fcb6fc29e96666a` |
| `data/processed/advanced_ml/uncertainty/calibration/conformal_calibration_summary.csv` | 1,964 | `fce1b08b1bb7948fecb627d34d33bb07291853b59c7288e892566575240b988a` |
| `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_temporal.csv` | 82,805 | `a25ba4c79d180a1dc161744b97b2cdddeaeac05fec1490d641aa176781548dff` |
| `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_repeated.csv` | 3,369,009 | `4d96b4f5688dee48488611227bc6bb4ea7b1575db7f45501e7a1040c7a5a2ba4` |
| `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_spatial.csv` | 1,738,311 | `ea5743f7e84f3c25d66e2eae323dcad877b38d37c8928148674fb2f93e9b67b5` |
| `data/processed/advanced_ml/uncertainty/evaluations/uncertainty_metrics_summary.csv` | 5,412 | `d83e39198285c257383be6f72e3b8ac1c939289744eb1a6058dcccd0e85df998` |
| `data/processed/advanced_ml/uncertainty/evaluations/cqr_benchmark_comparison.csv` | 3,500 | `46ed35500d8440089dd1d7094c1d25c19c9254e625e4f29e6e9af560af2e466d` |
| `data/processed/advanced_ml/uncertainty/evaluations/spatial_uncertainty_analysis.csv` | 2,083 | `d83777415872a4da0cbb36268a7de6cf52067b8fd87dd9ad76820cdd518750aa` |
| `data/processed/advanced_ml/uncertainty/evaluations/warm_vs_cold_uncertainty.csv` | 1,601 | `f8c977f6712cc67becf9e802540ae01e7fb30b0d0c59f68416de5a9116856bab` |
| `data/processed/advanced_ml/uncertainty/reliability/applicability_extrapolation_audit.csv` | 854 | `fd97f58b151b2cac4c5f14eab07c0861fb96caa7a6fe4dbac8bbb0b11b735903` |
| `data/processed/advanced_ml/uncertainty/reliability/reliability_evidence_summary.csv` | 1,245 | `4ea927534667d2d41b15fe11e78326cd84f02211d72e13a83c24737ef42c89c4` |
| `data/processed/advanced_ml/recharge/stage3/stage3_response_predictions_temporal.csv` | 39,030 | `2c8662cb36c74e4256b6681f6c2544b59d1b7b46eff7d9a4b8830a9214501d1a` |
| `data/processed/advanced_ml/recharge/stage3/stage3_uncertainty_calibration.csv` | 291 | `08d2fd24bd77cd03ed68c48896ae2051e226db95b03328a659e5c2d6138fad91` |
| `data/processed/advanced_ml/recharge/stage3/stage3_uncertainty_test_evaluation.csv` | 965 | `0edf757c0978bda3e9b8b0e2c4a72608ea6f90a794150341d2c6f6631be862a3` |
| `data/processed/advanced_ml/recharge/stage3/stage3_decision_support_matrix.csv` | 40,204 | `7b3d16e9b56302e948886626b0db5072867a5e6dec44e0c5bb0d2b50f5a09c5f` |
| `data/processed/amdfe_v21/validation/prediction_logs_v21.csv` | 8,614,507 | `d15be895348817f5a9f2509c85584a547f605599d5a298bf05b548d14395b3d5` |

#### F. Key Evaluation & Metric Summaries
| Relative Path | Size (Bytes) | SHA-256 |
| :--- | ---: | :--- |
| `data/processed/ml_baseline/temporal_baseline_results.csv` | 744 | `db2b09a51b55952e71e51a0d8cc82e89a954cf46d41af8a72f8487ff3ebbe62b` |
| `data/processed/ml_baseline/well_group_baseline_results.csv` | 462 | `467640e20ab2858756783d19bedf09d162f14efd16bcb5f989af1895a4a8bb8f` |
| `data/processed/advanced_ml/advanced_model_comparison.csv` | 449 | `017848f685f835fc3abb37210a93af4a4d1ff6bd3c4753b17f5f8be0af29af36` |
| `data/processed/advanced_ml/unseen_well/unseen_well_model_comparison.csv` | 408 | `bfc8358b8e512570d0287a4eb498fd8e210c9277d3c5228982528349db8dca03` |
| `data/processed/advanced_ml/irregular_observation/irregular_feature_summary.csv` | 1,032 | `79f66de3386040f561a47dc54875c182e6c41e668b3f61f8322c28a165b82ada` |
| `data/processed/advanced_ml/irregular_observation/irregular_observation_validation_report.csv` | 2,162 | `d29e2b5ab9e51cd43027e99b3d927acba101d3ff2ab6a37040ef6d57945cffcb` |
| `data/processed/advanced_ml/observation_aware_ml/observation_aware_model_results.csv` | 14,802 | `012eed54467d55dc688fe06dfd932f3a4b7170fe162205cb4950ee5ffcaabe56` |
| `data/processed/advanced_ml/observation_aware_ml/temporal_results.csv` | 4,221 | `c4f887bd5c2406e34bf03f9df358e9c01ba1745eeb0724fabee0421c5216453c` |
| `data/processed/advanced_ml/observation_aware_ml/unseen_well_results.csv` | 2,223 | `4d418e75fd9c4dc47e94b234365fb373ff6dba373086ea506ab0cdaa8198e401` |
| `data/processed/advanced_ml/observation_aware_ml/warm_start_results.csv` | 4,413 | `e459d8cbf727b5971c778b10c348e44fdce05f90730aff251085e40586ee2a25` |
| `data/processed/advanced_ml/observation_aware_ml/cold_start_results.csv` | 4,380 | `df8c869b202b7e7300f31fe58e12f6111fabb8e5a668d8213baf003b71397ddf` |
| `data/processed/advanced_ml/observation_aware_ml/feature_importance.csv` | 18,295 | `b5f6795625a521eb23b02c019b357240c9195c1b380aae0abdab6965b43f8aa1` |
| `data/processed/advanced_ml/repeated_validation/repeated_holdout_raw_runs.csv` | 65,587 | `53e04b0f89ebb2a1815c631fddbd75db64ee9a8d8d4f3739ec562dddc9621ea9` |
| `data/processed/advanced_ml/repeated_validation/repeated_holdout_summary.csv` *(== `warm_vs_cold_repeated_analysis.csv`)* | 7,892 | `fab401ccbc15a48aca57877bde9730caf5c2fd18ee50795baeeee4ddee2c2ff0` |
| `data/processed/advanced_ml/repeated_validation/spatial_cluster_raw_runs.csv` | 35,880 | `8cb908026db7e0869f9b123dc29e8ed447699303565160509b141213223355fe` |
| `data/processed/advanced_ml/repeated_validation/spatial_cluster_summary.csv` | 8,268 | `3ee7e705eaee9b858c53fc281d086a44bed8bd2c3351d42038d71b847eb3d065` |
| `data/processed/advanced_ml/repeated_validation/spatial_warm_vs_cold_analysis.csv` | 21,074 | `955d03a7ca607eda240d2e0b4665fbddd41107cd9ad80b830c562039e73dc814` |
| `data/processed/advanced_ml/ablation/ablation_raw_runs.csv` | 106,179 | `f71f970ba3496654966d9da79114862805c96bbb160764841f69470815502c42` |
| `data/processed/advanced_ml/ablation/ablation_summary.csv` | 12,707 | `d662253a91fd210cb00abcedb510210bcffc8ba3a3ce93b6df45d800989babb6` |
| `data/processed/advanced_ml/ablation/spatial_ablation_raw_runs.csv` | 58,088 | `ad3e960d97ae305b94435491d8f691b49de065cadd9bca4728d1b76ed1284af7` |
| `data/processed/advanced_ml/ablation/spatial_ablation_summary.csv` | 13,349 | `07e4aae9a2201a11c5244cc5619491c42ad692828a5caf15ca6d2150040a8d5a` |
| `data/processed/advanced_ml/ablation/phase_08_6_replication_audit.csv` | 377 | `93dd479837b87531fd79dd2e840ae55778dbeed8fa028e5a8a872cb2c0cbd531` |
| `data/processed/advanced_ml/xai/global/xai_global_feature_importance.csv` | 1,617 | `959c121566a268692edfff8455ace38c1acfda49d2ce082034c7fa68b05f4cbf` |
| `data/processed/advanced_ml/xai/local/xai_local_explanations.json` | 16,032 | `cd2ea65b9fe29395215a0152694fdfe00466acd55d7d92e2565c312266b23b65` |
| `data/processed/advanced_ml/xai/validation/xai_prediction_reproduction_audit.csv` | 1,256 | `f867c7412e92ffe5fdf927bf121733ae056bf832e1a22d5f1fd7c3958b895654` |
| `data/processed/advanced_ml/uncertainty/validation/final_post_execution_audit.csv` | 6,456 | `28a4ebe77196b2b1249688d44e39ec791609c38f3de0c6a31df6e87339a28f50` |
| `data/processed/advanced_ml/recharge/stage2/stage2_temporal_results.csv` | 967 | `d4c57c84a38faec3e0c48184e24438fe6d36ae52fdd3bd99029a1c9dba61a3cd` |
| `data/processed/advanced_ml/recharge/stage2/stage2_repeated_grouped_results.csv` | 850 | `e3eaeb656a361b7d2e84348f45d4cc55e2cee0ea019597743e6378dff4228fe4` |
| `data/processed/advanced_ml/recharge/stage2/stage2_spatial_results.csv` | 3,541 | `bf0bf14ebd9305a156fd13f5a1bb700f37062f65cc9e7eb256e4dc38fb0d7b51` |
| `data/processed/advanced_ml/recharge/stage2/stage2_feature_family_ablation.csv` | 2,341 | `54ebd6731ffe5f10c431a05e1cfc522b97486d8ee522a4dc456b53d2c6c68d1f` |
| `data/processed/advanced_ml/recharge/stage2/stage2_model_summary.csv` *(hardcoded)* | 414 | `e1e55c42d1faa6361c370fa31d542783da8c5b9511e9feab18e1102024afb3b0` |
| `data/processed/advanced_ml/recharge/stage3/stage3_model_summary.csv` | 898 | `a905acf74249879d45a9d0fcb2239a8d8aa0830dfff9fa14a540fbab65d0b14d` |
| `data/processed/advanced_ml/recharge/stage3/stage3_response_predictions_repeated.csv` *(metrics)* | 1,345 | `9af049c9aa79e0901349ca267ab944324faec656f2b9f9cbb996bf80a72b49ba` |
| `data/processed/advanced_ml/recharge/stage3/stage3_response_predictions_spatial.csv` *(metrics)* | 621 | `f8c3e3196d91ee9ccdf0351fc1450204cf280b121321ae74182d817e92c6a56d` |
| `data/processed/amdfe_v21/experiments/master_experiment_matrix.csv` | 32,769 | `d61c9b14a4eae0e79f609e8b4c16a6b63f49e05b26aab92b824e8e21badb77e8` |

### 8.2 Scripts, Configs, Documentation & Application Files (`src/`, `ml/`, `docs/`, `app/`)

#### Scripts & Configs
| Relative Path | Size (Bytes) | SHA-256 |
| :--- | ---: | :--- |
| `src/05_tiff_spatial_analysis.py` | 33,787 | `cc6675db17aed84e8e68315b290afba3ec47c6064612c6a9a0c10bf7077d4ea9` |
| `src/06_dataset_integration.py` | 28,227 | `cf944de5e5e68f28916f9fef18dfaaa44ed76fea4cb1c10dd850a0394eed9d56` |
| `src/06_5_ml_dataset_validation.py` | 26,234 | `17738f1a2994578edece5adf080416f53b0973919c64043f0401c42a9fb1fa83` |
| `src/07_ml_baseline_models.py` | 29,335 | `b6c1be066f0d09a4452cd5f43c3c9343ed5ab241aa7b5e86d3af45ba96d78a5c` |
| `src/08_advanced_ml_models.py` | 10,611 | `c1ae7a21d6687881be91b05cdafc880e75288b33531f5673ee175761fcf6d31d` |
| `src/08_2_advanced_ml_unseen_wells.py` | 12,236 | `de609b2e1633e6067c42c3a0eb4cc3fb07de04b406f3d70c09928e46a1f885e8` |
| `src/08_3_generalization_error_analysis.py` | 23,873 | `12e89876d71b0721b1f931148369ec19309adbbfd74f5043127f93a639556edc` |
| `src/08_4_irregular_observation_features.py` | 28,109 | `744ad8bcdc983aa5b825bf50362fc1f5eab586250b0ec1cf263b91b746208fc7` |
| `src/08_5_observation_aware_ml.py` | 35,145 | `34cebe338658f542b6ea0e0b74e1b939ddbcd148fc6e67587b8f0517bdbc1fa0` |
| `src/08_6_repeated_generalization_validation.py` | 43,868 | `899b44654f1908eb1bad41ac46181ce59e36ecf13da9521b160ac3ac1b0133d0` |
| `src/08_7_feature_ablation.py` | 45,634 | `e5ee3cbec3eba59b423158d305a0a64963b45e406930029c1a0a5a9243944959` |
| `src/08_8_explainable_ai_shap.py` | 55,431 | `1eea1aaf78728d114f8b34c2a8f49b319d84bd49276e40c656edb7b3770ae95e` |
| `src/08_9_uncertainty_quantification.py` | 55,217 | `d8dc9f843d9f6acee901f1e4595cf5a06e828625fc704b13146d5bc2a2d97ba2` |
| `src/08_10_stage1_data_audit.py` | 71,817 | `a4e3f0d40ef473564ee4bfb059bcfb16d51971d140f0c26412a0a59025d6a198` |
| `src/08_10_stage2_recharge_modelling.py` | 60,937 | `5fceb1c53ce26d1861f759ebc7052ef28dfab618528b9c78c17ac4ae07207804` |
| `src/08_10_stage3_decision_support.py` | 62,328 | `e11da47845478203c2d9e12beb72149c95d8080daa6c572afe2de04a97f9a5ed` |
| `ml/config.py` | 1,199 | `2f7290645c5ea34f16623c79ae693b3b833b2bab270a2b92b243f983f8c3524d` |
| `ml/amdfe/config.py` | 10,467 | `280a3af02ebdaf809d943bbfae6e00fd286a5d914b213cfdcd447cb05b7d6bf1` |
| `ml/models/factory.py` | 2,496 | `4045ff1850cd1bf5d022444e26e592abc3bf3a46901aacd7427946629a7cf692` |
| `ml/features/engineering.py` | 2,890 | `e104304c8ca289fbc808ba5ecd484c756ab006ee8cc7fd601d647713cde20b05` |
| `ml/experiments/run_benchmark.py` | 3,920 | `6d73a5bb0312507fcee91816d137a1054a713fd0ab46c38837aa468a9bb6c614` |
| `ml/experiments/run_amdfe_benchmark.py` | 13,980 | `a0bea8b6a3a649d2722cb458a755446f2d4410a10be3d2703363c00e8219e2b1` |
| `ml/experiments/run_amdfe_v2_benchmark.py` | 30,077 | `6f774d18f5bfa7d083cdb639c6ff722763986c963de9a38fcc876c51061b17e6` |
| `ml/experiments/run_amdfe_v21_benchmark.py` | 43,804 | `46387b80a31315b1b22f8097209918636357d6c806a486c84d0b7bee5ec19749` |
| `requirements.txt` | 714 | `654ec54baccd433b5875a720fb189ffd229aa5193be895a30ba56df5b82b9505` |

#### Documentation & Application Context
| Relative Path | Size (Bytes) | SHA-256 |
| :--- | ---: | :--- |
| `README.md` | 10,332 | `967c67f90f9bf7d27155156159ac2fbfeea2b83b106b3da319c17df56c4f68dc` |
| `PROJECT_REPORT.md` | 103,390 | `4bcce6b09cbdbe65bffc9468c27a029db6db3c976b5cb5bc6072bc9711651547` |
| `ml/README.md` | 11,305 | `ad9c1f44a12d6166f3042afeaee0c9de594ec3e5b205d2a09e46f7583a35104c` |
| `data/processed/advanced_ml/observation_aware_ml/README.md` | 8,568 | `f79f06cd5b1a2f615c252b1a236e6502c4ee729f88dbb69d67479cba22266512` |
| `data/processed/advanced_ml/repeated_validation/README.md` | 2,896 | `37b993fc288e7266d8592f32647dbfe11aec1ffbf2e8ca6300341500126a0f06` |
| `data/processed/advanced_ml/ablation/README.md` | 2,670 | `847f751e424dc44d5e13de0c71d00f8905d7028182da21126ead093e26554de9` |
| `data/processed/advanced_ml/xai/README.md` | 7,592 | `21c75f7387c2ce281658dbb1b34148b03ded48a1e4802e74a19178b81174e60c` |
| `data/processed/advanced_ml/uncertainty/README.md` | 14,287 | `035db6fb782753cdfd6a9257889a36b81d3fc0253e12d9aead15c5dc102249db` |
| `data/processed/advanced_ml/recharge/methodology/implementation_plan.md` | 26,734 | `f80b1baf2ebc7150abf4abe08fcedf814b4e3b3bcb7c767d33a1f245f14e251a` |
| `data/processed/advanced_ml/recharge/methodology/stage3_methodology_plan.md` | 34,318 | `bea06f43ca1ddecb6fafef0121939d858c9687ced7657befabfb187cf5888b66` |
| `data/processed/advanced_ml/recharge/stage2/README.md` | 12,014 | `e2ff057f7422980e8d72c080877e59326ff678ec2e3fbb95541f813b643df8b9` |
| `data/processed/advanced_ml/recharge/stage3/README.md` | 13,633 | `fe03505bfff7988733c30d7ce24173110f1dc7cbdc2340624b20ab7781825210` |
| `docs/amdfe_v21_audit.md` | 3,856 | `d9482a89c1a41fca3639080f16b7f86109e1c5ae4c68d17bcc56219122caefcf` |
| `app/services/data_adapter.py` | 39,682 | `0c8210ee81cb991bda384891e2cd4b35cad89e4aaa7d608335d7b15ee02e78ef` |
| `aquasense_dev.db` | 65,536 | `2c93bb292171c4b4ec64c74fcf9eac75a922ea9df196701ee2b1334ad83899aa` |

---

## 9. Conclusion on Baseline Reproducibility Readiness

- **Re-Execution From Raw/Feature Data (Sufficient with Caveats)**: **Yes.** The repository contains the deterministic source/feature tables (`Groundwater_Clean.csv`, `NASA_POWER_2000_2025.csv`, `groundwater_ml_leakage_safe.csv`, `groundwater_irregular_observation_features.csv`, `groundwater_recharge_response_stage1.csv`) and the full numbered Python scripts (`src/05`–`src/08_10_stage3`) with explicit random seeds (`42` and `[42..909]`) and split/KMeans logic needed to re-train and re-run the baseline experiments, assuming matching Python library versions (`scikit-learn>=1.4`, `xgboost`, `lightgbm`, `shap`) and deterministic thread behavior.
- **Exact Prediction/Metric Verification Without Re-Training (Partial Only)**:
  - **Supported**: Stage `08` and `08.5` temporal/unseen test predictions (`188` and `778` rows), Stage `08.9` prediction+interval tables across Temporal (`188`), Repeated (`7,788`), and Spatial (`3,844`), Stage `08.10` Stage 3 temporal warm-start predictions (`180`), AMDFE v2.1 `prediction_logs_v21.csv` (`70,344`), and comprehensive aggregate metric CSVs.
  - **Blocked / Missing**:
    1. **No saved baseline models** for Stages `08`–`08.10` or AMDFE (`models/` is empty; only Stage `07` LR/RF `.joblib` files exist).
    2. **No raw calibration residual vectors** (`cal_resids`) in `08.9` or `08.10` Stage 3, and **missing `Temporal_Holdout` calibration quantiles** in `conformal_calibration_summary.csv`.
    3. **No row-level repeated/spatial predictions** for Stages `08.6`, `08.7`, `08.10` Stage 2, or `08.10` Stage 3 (`stage3_response_predictions_{repeated,spatial}.csv` contain metrics only), and no Stage `08.5` `Temporal_Validation` predictions.
    4. **Schema/doc ambiguities**: missing `Model` columns in Stage `08.9` interval CSVs and Stage 3 temporal bounds; Stage 2 hardcoded `stage2_model_summary.csv` and `stage2/{README,walkthrough}.md` tables contradicting computed Stage 2 CSVs; missing local RS/DEM/Soil datasets (`Modality D`, `DEM_Elevation = NaN`); and `ft` vs `m` unit mismatch in AMDFE docs/scripts.
- **Recommended Next Action (Beyond G0 Task 1)**: Re-run the frozen `08.4`–`08.10` pipeline in a controlled experiment harness that persists serialized models, calibration residual vectors, missing temporal calibration quantiles, explicit `Model`/`Regime` metadata columns, and row-level repeated/spatial predictions before proceeding to extension baselines.
