# G0 Task 4: Reproducibility Gap Register and Research Extension Readiness

**Audit Date**: 2026-12-07  
**Workspace**: `c:/Users/athar/OneDrive/Desktop/EDI Project`  
**Audit Scope**: Strictly read-only synthesis of G0 Tasks 1–3 (`G0_task1_artifact_inventory.md`, `G0_task2_experiment_definition_audit.md`, `G0_task3_metric_prediction_reconciliation.md`) into a 10-category Reproducibility Gap Register, Module A/B/C readiness assessments, cross-module dependency analysis, and additive-only reproducibility strategy.

> [!NOTE]
> **Blueprint Availability**: `AquaSense_AI_Research_Extension_Methodology_Blueprint.docx` was **not found** anywhere in the workspace (`*.docx` search returned 0 files). All Module A, B, and C readiness assessments below are grounded strictly in verified repository artifacts and G0 Tasks 1–3.

---

## 1. Executive Summary

- **Frozen Baseline Status**: The repository's core `08.4`–`08.10` pipelines contain **Grade A** row-level evidence for `08.5` Temporal/Unseen Test (`188`/`778` rows, `54/63` metric rows), `08.9` Uncertainty Intervals (`11,820` rows across Temporal, Repeated, Spatial), `08.10` Stage 1 (`3,844` rows), Stage 2 Cold-Start RRPI (`170` rows), and Stage 3 Temporal Warm_Start (`180` rows). However, **32 reproducibility gaps** (`5 Critical`, `9 High`, `13 Medium`, `5 Low`) across **10 categories** block direct inference-only reuse, conditional conformal recalibration, closed-loop monitoring simulation, and multi-model repeated/spatial row-level robustness without a controlled additive re-execution harness.
- **Explicit Readiness Decisions**:
  - **Module A (Reliability-Aware Prediction & Uncertainty)**: **`Ready with prerequisites`** for retrospective reliability/staleness/tail-risk diagnostics on Grade A `08.9` (`11,820` rows; noting `Model` attribution is not independently recoverable from the persisted interval artifact because the `Model` identifier is absent); **`Blocked pending controlled experiments`** for conditional conformal calibration and cold-start/temporal recalibration.
  - **Module B (Intelligent Monitoring Optimization)**: **`Ready with prerequisites`** for **Retrospective Open-Loop Monitoring Triage Analysis** on Grade A `08.9` (`11,820` rows, analyzed per regime separately) under explicit static-history and pre-outcome-only constraints; **`Blocked pending controlled experiments`** for true closed-loop sequential monitoring simulation.
  - **Module C (Robustness & Generalization Laboratory)**: **`Ready with prerequisites`** for retrospective cross-regime & tail-risk robustness on Grade A `08.9` (`11,820` rows; `Model` identifier absent from persisted CSVs) and `08.5` Seed-42 (`188`/`778` rows); **`Blocked pending controlled experiments`** for multi-model (`RF/XGB/LGBM`) repeated/spatial row-level robustness, calibration robustness, and sensitivity/perturbation studies.
- **Additive-Only & Approved Directory Convention**: All future work **must** remain strictly additive without modifying `src/01`–`08_10*`, `ml/`, or `data/processed/advanced_ml/`. The previously approved methodology blueprint specified `src/extensions/module_a_reliability/`, `src/extensions/module_b_monitoring/`, `src/extensions/module_c_robustness/`, outputs under `data/processed/advanced_ml/extensions/`, and docs under `docs/research_extensions/` (retained as the current planning reference; any shared infrastructure layer is a **proposed architecture decision requiring review before implementation**). Controlled baseline parity re-execution requires **separate explicit authorization** and is **not** a prerequisite for retrospective Track B analyses.

---

## 2. Consolidated Reproducibility Gap Register (10 Categories, 32 Gaps: 5 Critical, 9 High, 13 Medium, 5 Low)

*(Legend: `Impl` = prevents Module A/B/C implementation; `Comp` = prevents valid baseline comparison; `Repro` = prevents independent reproduction without re-execution/fixes; `Add` = addressable additively without altering frozen baseline.)*

### 2.1 Category 1: Missing Source Code / Implementation
| ID | Gap | Affected Stage / Module | Evidence & Exact Paths | Sev | Impl | Comp | Repro | Add |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **G1.1** | Planned `08_10_recharge_prediction.py` absent (superseded) | `08.10` | `recharge/methodology/implementation_plan.md:L5,L361–378` cites `src/08_10_recharge_prediction.py` & flat `recharge_*.csv` (superseded by `src/08_10_stage{1,2,3}_*.py`). | Low | No | No | No | Yes |
| **G1.2** | Stage `08.10` Stage 3 omits Repeated/Spatial conformal UQ | `08.10` S3, Mod A/C | `src/08_10_stage3_decision_support.py:L259–499` runs conformal UQ only on Temporal (`N=408/180`), not Repeated (`10` seeds) or Spatial (`5` folds). | Med | No | Partial | Yes | Yes |
| **G1.3** | No standalone `configs/` or shared extension runner | `08.4`–`08.10`, Mod A/B/C | All hyperparams/splits embedded in `src/08_*.py`; `configs/` absent. | Med | No | No | Partial | Yes |

### 2.2 Category 2: Missing Datasets / External Inputs
| ID | Gap | Affected Stage / Module | Evidence & Exact Paths | Sev | Impl | Comp | Repro | Add |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **G2.1** | Missing SRTM DEM `.tif` -> `DEM_Elevation` 100% `NaN` | `06`, `06.5`, AMDFE | `data/raw/elevation/06_SRTM_DEM/` contains only `README.txt`; `src/06_dataset_integration.py` sets `DEM_Elevation=NaN` (core uses `Surf_Elev`). | Med | No | No | Partial | Yes |
| **G2.2** | Missing Sentinel-1/2, Landsat, SoilGrids & external GIS (`Modality D` unavailable) | AMDFE, `app/services/data_adapter.py` | `data/raw/satellite/*`, `data/raw/soil/08_SoilGrids/`, `external/*` hold only `README.txt`; `ml/amdfe/config.py` `MODALITY_D_STATUS="UNAVAILABLE_IN_CURRENT_REPOSITORY"`. | Med | Modality D only | No | Yes (Mod D) | Yes |
| **G2.3** | `NASA_POWER_2000_2025.csv` stops at `2024-12-31` | `06`, `06.5`, `08.10` S1 | 9,132 daily rows (`2000-01-01`..`2024-12-31`); causes `06_5` to drop all 99 rows of `2025` groundwater (`3,943 -> 3,844`). | Low | No | No | No | Yes |

### 2.3 Category 3: Missing Serialized Models
| ID | Gap | Affected Stage / Module | Evidence & Exact Paths | Sev | Impl | Comp | Repro | Add |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **G3.1** | Zero persisted estimators for Stages `08`–`08.10` & AMDFE | `08`–`08.10`, AMDFE, Mod A/B/C | Root `models/` empty (`0` files); only Stage `07` LR & RF `.joblib` exist (`data/processed/ml_baseline/`). Zero `.joblib`/`.pkl`/`.ubj`/`.json` models exist for `08.5`–`08.9` or `08.10` S2/S3. | **Critical** | Blocks inference reuse | No (Grade A preds) | **Yes** | Yes |
| **G3.2** | Stage `07` XGB & LGBM `.joblib` skipped | `07` | `data/processed/ml_baseline/temporal_baseline_results.csv` (`4` rows: LR/RF only). | Low | No | No | Yes (`07` XGB/LGBM) | Yes |

### 2.4 Category 4: Missing Row-Level Predictions *(Aggregate CSVs != Row-Level Predictions)*
| ID | Gap | Affected Stage / Module | Evidence & Exact Paths | Sev | Impl | Comp | Repro | Add |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **G4.1** | Stage `08.5` `Temporal_Validation` (`2020–2022`, `N=409`) predictions missing | `08.5`, Mod A/C | `observation_aware_model_results.csv` (`R2,6,10,14,18,22,26,30,34`) has metrics for 409 rows, but `predictions/` holds only 18 test files (`188` & `778` rows). | High | Partial | Yes | **Yes** (`Grade C`) | Yes |
| **G4.2** | Stages `08.6` & `08.7` have ZERO row-level predictions | `08.6`, `08.7`, Mod A/B/C | `repeated_validation/` & `ablation/` store per-seed/fold aggregates only (`270+135+450+225` raw metric rows); `08.6` temporal continuity printed to console only. | **Critical** | Partial | Yes | **Yes** | Yes |
| **G4.3** | Stage `08.10` Stage 2 (`Delta_h`) has ZERO supervised row-level predictions | `08.10` S2, Mod A/C | `recharge/stage2/` has only aggregate metric CSVs (plus `stage2_rrpi_cold_start.csv` 170 uncalibrated RRPI scores). | High | Partial | Yes | **Yes** | Yes |
| **G4.4** | Stage `08.10` Stage 3 Repeated & Spatial `*_predictions_*` are metric-only (`30r`/`15r`), & Temporal omits 8 Cold rows | `08.10` S3, Mod A/C | `stage3_response_predictions_{repeated,spatial}.csv` contain only `MAE,RMSE,R2`; `stage3_response_predictions_temporal.csv` has 180 Warm rows only. | High | Partial | Yes | **Yes** | Yes |

### 2.5 Category 5: Missing Calibration Residuals / Uncertainty Artifacts
| ID | Gap | Affected Stage / Module | Evidence & Exact Paths | Sev | Impl | Comp | Repro | Add |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **G5.1** | Zero raw `D_cal` nonconformity residual vectors (`cal_resids`, `E90`, `E95`) persisted | `08.9`, `08.10` S3, Mod A | `src/08_9_uncertainty_quantification.py` & `src/08_10_stage3_decision_support.py` discard `D_cal` residuals after computing quantiles. | **Critical** | Blocks recalibration | Partial | **Yes** | Yes |
| **G5.2** | `Temporal_Holdout` row missing from `conformal_calibration_summary.csv` | `08.9`, Mod A/C | `conformal_calibration_summary.csv` has `15` rows (10 Repeated + 5 Spatial) only; temporal quantiles (`~5.977/6.928/5.912/6.928`) are inferred estimates only. | High | Partial | Yes | **Yes** | Yes |
| **G5.3** | Small-sample cold calibration collapse (`n_cal_cold <= 28` -> `Q90_Cold == Q95_Cold`; Temporal `n_cal_cold=1` pooled fallback) & unstratified CQR | `08.9`, Mod A | `conformal_calibration_summary.csv` (`Cal_Cold_Obs=28` in all 10 seeds & `27–28` in 4/5 spatial folds); CQR yields `8` Repeated + `32` Spatial 90% quantile crossings. | High | Impacts Mod A | No | No | Yes |
| **G5.4** | Missing `Model` identifier columns in `08.9` intervals/evals & `08.10` S3 temporal bounds; RF/XGB temporal UQ bounds absent in S3 | `08.9`, `08.10` S3, Mod A/B/C | `uncertainty/{intervals,evaluations}/*.csv` omit `Model` col; `stage3_response_predictions_temporal.csv` attaches LightGBM-only `Lower_90/Upper_90` (`9.5677`) without labeling LightGBM. | Med | No | Partial | Partial | Yes |

### 2.6 Category 6: Missing Raw XAI Artifacts
| ID | Gap | Affected Stage / Module | Evidence & Exact Paths | Sev | Impl | Comp | Repro | Add |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **G6.1** | Zero raw per-observation SHAP tensor (`11,632 x 20`) or reproduced predictions saved | `08.8`, `08.10` S3 | `xai/` & `recharge/stage3/` persist only aggregated CSVs + 6 top-5-truncated local cases (`xai_local_explanations.json`). | High | No | Partial | **Yes** (`Layer B` `Grade C`) | Yes |
| **G6.2** | Stage `08.5` `feature_importance.csv` lacks `Unseen_Well` regime | `08.5` | `observation_aware_ml/feature_importance.csv` (`156` rows) contains `Regime == "Temporal"` only. | Low | No | Partial | Yes | Yes |

### 2.7 Category 7: Script-vs-Disk Drift
| ID | Gap | Affected Stage / Module | Evidence & Exact Paths | Sev | Impl | Comp | Repro | Add |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **G7.1** | `08.5` Seed-42 unsorted (`778r`) vs `08.6–08.9` sorted (`783r`) split drift + `single_split_vs_repeated_audit.csv` misattribution | `08.5`, `08.6`–`08.9`, Mod C | `08_5` loads unsorted `unseen_well_split.csv` (`778r`); `08_6:L348–360` sorts `unique_wells` (`783r`) and writes `08.6` Seed-42 metrics under `Phase_08_5_Seed_42_*` (`Grade D`). | **Critical** | No | **Yes** | Yes | Yes |
| **G7.2** | Stage `08.10` Stage 2 hardcoded `stage2_model_summary.csv` & README tables contradict computed Stage 2 CSVs | `08.10` S2, Mod C | `08_10_stage2:L703–708,L1139–1158` hardcodes stale metrics contradicting `stage2_repeated_grouped_results.csv` & `stage2_feature_family_ablation.csv` (`Grade D`). | **Critical** | No | **Yes** | Yes | Yes |
| **G7.3** | Stage `08.10` Stage 3 hardcoded scenario means contradict `680`-row CSV | `08.10` S3, Mod C | `08_10_stage3:L1079–1082` (`stage3/{README,walkthrough}.md:L91–94`) hardcodes `+0.15/-0.12` etc. vs `stage3_scenario_stress_testing.csv` (`Grade D`). | High | No | **Yes** | Yes | Yes |
| **G7.4** | `08.5` predictions & `08.8` XAI audit CSV/docs differ from committed `src/08_5` & `src/08_8` code | `08.5`, `08.8` | Saved `08.5/predictions/*.csv` have 3 extra cols (`Split,Configuration,Model`); `xai_prediction_reproduction_audit.csv` has 5 extra cols & `xai/README.md:L44` uses `<1e-3 ft` vs `src/08_8:L1229` `<1e-4 ft`. | Med | No | No | **Yes** | Yes |
| **G7.5** | Stage 3 hyperparameters diverge from Stage 2 & `08.5`–`08.9`; `08.10` uses `random_state=seed` vs `42` | `08.10` S2 vs S3 | `08_10_stage3:L230–244` uses `200` trees & `max_depth=12/5` (vs `400/500`, `None/6/-1`); `stage3_methodology_plan.md:L173–176` falsely claims consistency. | Med | No | Yes | No | Yes |
| **G7.6** | AMDFE `v2_fusion.py` silent `Rolling_Std_3` drop & missing `observability/` dirs | AMDFE v2/v2.1 | `ml/amdfe/v2_fusion.py:L103` (`Std_Rolling_Std_3 -> Fused_Rolling_3`); `data/processed/amdfe_v{2,21}/observability/` absent vs `docs/amdfe_v21_audit.md:L45`. | Med | No | Partial | Yes | Yes |

### 2.8 Category 8: Documentation / Metadata Inconsistencies
| ID | Gap | Affected Stage / Module | Evidence & Exact Paths | Sev | Impl | Comp | Repro | Add |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **G8.1** | `08.5` README feature importance & Warm-Start range errors | `08.5` | `observation_aware_ml/README.md:L93` contradicts `feature_importance.csv`; `L89` assigns Overall `778`-row ranges to Warm-Start (`744` rows). | Med | No | Yes | No | Yes |
| **G8.2** | Byte-identical duplicate CSVs & stale leakage/column counts | `08.6`, `08.7`, `08.9`, `08.10` S1 | `repeated_holdout_summary.csv == warm_vs_cold_repeated_analysis.csv`; `08.6`/`08.7` READMEs say `9`/`10` checks vs `10`/`11` rows; `AUDIT-21` omits `32` Spatial crossings; `final_post_execution_audit.csv:L29` unquoted commas; `stage1/README.md:L1208` says `49` cols vs `51`. | Med | No | Partial | No | Yes |
| **G8.3** | AMDFE `ft` vs `m` unit mislabeling & `app/services/data_adapter.py` hardcoding | AMDFE, `app/` | `WatLevel` is `ft`, yet AMDFE docs/runners print `m`; `data_adapter.py` hardcodes `08.2`/`08.9` stats and unavailable RS weights. | Med | No | Yes | No | Yes |

### 2.9 Category 9: Environment & Dependency Reproducibility
| ID | Gap | Affected Stage / Module | Evidence & Exact Paths | Sev | Impl | Comp | Repro | Add |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **G9.1** | Unbounded `>=` ML pins in `requirements.txt` & zero lockfile | All ML stages, Mod A/B/C | `requirements.txt:L2–11` uses `>=` (`numpy>=1.26.0`, `scikit-learn>=1.4.0`, `xgboost>=2.0.0`, `lightgbm>=4.0.0`, `shap>=0.44.0`). No lockfile exists. | High | No | Partial | **Yes** | Yes |
| **G9.2** | Active `.venv` vs System Python version divergence & missing `shap` | All stages | `.venv` (`Python 3.13.7`): `numpy 2.5.2`, `pandas 3.0.5`, `sklearn 1.9.0`, `xgboost 3.4.1`, `lightgbm 4.7.0`, `shap 0.52.0`. System Python: `numpy 2.4.0`, `pandas 3.0.3`, **`shap` NOT INSTALLED**. | High | If wrong Python | No | **Yes** | Yes |
| **G9.3** | `n_jobs=-1` parallel execution as a reproducibility consideration | `07`–`08.10`, `ml/models/factory.py` | `n_jobs=-1` in `07`–`08_10_stage3` & `factory.py` is a potential source of execution variability and a reproducibility consideration (not proof of nondeterminism); `run_amdfe_v21_benchmark.py:L225` fixes `random_state=42` inside multi-seed loop. | Med | No | No | Partial | Yes |

### 2.10 Category 10: Data Provenance & External-Data Availability
| ID | Gap | Affected Stage / Module | Evidence & Exact Paths | Sev | Impl | Comp | Repro | Add |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **G10.1** | GEE-referenced external rasters/shapefiles not bundled; `aquasense_dev.db` empty | Raw/External, DB | `06_SRTM_DEM`, `03_Sentinel1`, `04_Sentinel2`, `05_Landsat`, `08_SoilGrids`, `external/*` contain only `README.txt`; `aquasense_dev.db` (`65,536 B`) has 7 empty tables (`0` rows). | Med | No | No | Partial | Yes |
| **G10.2** | Redundant raw mirrors & 26 leakage-prone kriged `Groundwater_*.tif` rasters | `data/raw/`, `data/groundwater/` | `Groundwater_{2000_2025,Clean}.csv` mirrored identically in `data/groundwater/`; 26 GeoTIFFs must remain excluded (`TIFF_Value` target leakage). | Low | No | No | No | Yes |

---

## 3. Module A Readiness Assessment (Reliability-Aware Prediction & Uncertainty)

- **Reusable Persisted Artifacts (`Grade A`)**:
  - `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_{temporal,repeated,spatial}.csv` (**11,820 total rows**: `188` temporal [`180W/8C`], `7,788` repeated [`7,448W/340C`], `3,844` spatial [`3,674W/170C`]) with `Observed_WatLevel`, `Predicted_WatLevel`, `Absolute_Error`, Split Conformal & CQR 90/95 bounds/widths/coverage, `Warm_Cold_Status`, `Previous_Observation_Count`, `Observation_Density`, `Days_Since_Previous`, `Long_Gap_Flag`, `Very_Long_Gap_Flag`, `Model_Disagreement`, `Calibration_Cohort_MAE`, `Mahalanobis_Distance`, `Spatial_Distance_To_Train_Well_KM`, and `Environmental_Out_Of_Range_Count`.
  - `uncertainty/reliability/{reliability_evidence_summary.csv [18r], applicability_extrapolation_audit.csv [10r]}` (pooled Repeated+Spatial `N=11,632`).
  - `irregular_observation/groundwater_irregular_observation_features.csv` (`3,844` rows x `31` cols) and `recharge/stage3/stage3_response_predictions_temporal.csv` (`180` Warm_Start `Delta_h` rows).
- **Missing Prerequisites & Limitations**:
  - Zero `D_cal` calibration residual vectors (`cal_resids`, `E90`, `E95`) persisted (`G5.1`); missing `Temporal_Holdout` row in `conformal_calibration_summary.csv` (`G5.2`, temporal quantiles only inferred estimates); missing `08.5` `Temporal_Validation` (`409` rows) predictions (`G4.1`); zero serialized models (`G3.1`); `Cal_Cold_Obs <= 28` forcing `Q90_Cold == Q95_Cold` and `n_cal_cold = 1` temporal pooled fallback (`G5.3`); unstratified CQR with `8` Repeated + `32` Spatial raw 90% crossings; missing `Model` metadata columns (`G5.4` — **model attribution is not independently recoverable from the persisted interval artifact because the `Model` identifier is absent**, preserving the distinction between verified row-level predictions and verified model/configuration metadata).
- **Retrospective vs. Controlled New Experiment Boundary**:
  - **Retrospective (Executable Now on Grade A Data)**: History/staleness-conditioned error & coverage profiling, `Model_Disagreement` & spatial-distance reliability stratification, Warm vs. Cold decomposition, and tail-risk (`P90/P95/P99 AE`, spatial fold under-coverage) across `11,820` `08.9` rows.
  - **Controlled New Experiment Required**: Conditional conformal calibration (disagreement-normalized, staleness-conditioned, or Mondrian conformal), cold-start/temporal recalibration, and crossing-free stratified CQR (blocked by missing `D_cal` residuals and serialized models).
- **Readiness Decision**: **`Ready with prerequisites`** (retrospective reliability/staleness/tail-risk diagnostics); **`Blocked pending controlled experiments`** (conditional conformal calibration & recalibration).

---

## 4. Module B Readiness Assessment (Intelligent Monitoring Optimization)

- **Available Signals & Protocol Inputs**:
  - `groundwater_irregular_observation_features.csv` (`3,844` rows, `170` `CSD_ID` wells, `321` `DateMsr` dates `2000-04-04` to `2024-05-01`, `1–46` obs/well, median `23`; `18` same-date duplicate pairs = `36` rows).
  - `Temporal_Split == "test"` (`2023–2024`): `188` rows, `117` wells, `18` dates (`53/170` wells have `0` obs in `2023–2024`). `Temporal_Split == "validation"` (`2020–2022`): `409` rows, `114` wells, `0` persisted predictions/uncertainty.
  - `prediction_intervals_{temporal,repeated,spatial}.csv` (`11,820` rows) provide `Absolute_Error`, `CQR_Interval_Width_90`/`95`, `Model_Disagreement` (exact column name; **`Model_Disagreement_Std` does NOT exist**), `Days_Since_Previous`, `Previous_Observation_Count`, `Observation_Density`.
- **Critical Signal Degeneracy**: Split Conformal `Interval_Width_90` is **degenerate** within any regime/split/cohort (`11.954206` across all `180` Temporal Warm_Start rows; constant per `Warm_Cold_Status` within each Seed/Cluster). **"Widest-uncertainty-first"** cannot rank warm-start wells using Split Conformal `Interval_Width_90` and must use `CQR_Interval_Width_90` (`177` unique values in temporal) or `Model_Disagreement`.
- **Data Leakage, Counterfactual & Fairness Issues**:
  1. **Counterfactual Unmonitored-Date Problem**: Ground-truth `WatLevel` exists only on historical `DateMsr` dates; policies cannot be evaluated on unvisited dates.
  2. **Schedule Leakage in Precomputed Tables (Critical)**: `08.4` and `08.9` tables embed `Previous_WatLevel`, `Days_Since_Previous`, `Rolling_Mean_3`, etc. computed from the **complete historical schedule**. Skipping a visit at $t-1$ in a closed-loop simulation without recomputing history features and re-calling `model.predict()` leaks unchosen observations.
  3. **Blocked Closed-Loop Re-Scoring**: Zero serialized models (`G3.1`) prevent dynamic re-scoring without a controlled parity harness.
- **Open-Loop Triage vs. Closed-Loop Simulation Boundary**:
  - **Retrospective Open-Loop Monitoring Triage Analysis (Executable Now on Grade A `08.9` Data)**: This activity is strictly **retrospective open-loop triage analysis** (NOT a demonstrated monitoring optimization or error-reduction experiment). It must explicitly distinguish: (1) error captured among selected historical observations, (2) high-risk observations identified per visit, (3) selected vs. unselected observation error distributions, (4) visit-budget efficiency under a fixed historical schedule, and (5) actual future prediction-error reduction (which **requires** controlled closed-loop simulation).
  - **Mandatory Open-Loop Constraints**: (i) Temporal (`188`), Repeated (`7,788`), and Spatial (`3,844`) regimes must be analyzed **separately**—never treat the `11,820` interval rows as `11,820` independent monitoring opportunities, and account for overlap between regimes and repeated observations; (ii) deduplicate same-date well observations using a documented rule; (iii) define candidate visits and visit budgets explicitly; (iv) use **only** information available *before* the observation outcome (`CQR_Interval_Width_90`, `Model_Disagreement`, `Days_Since_Previous`, etc.)—never use `Absolute_Error`, `Observed_WatLevel`, or other outcome-derived information as a policy-selection signal; (v) do **not** claim open-loop analysis demonstrates actual error reduction.
  - **Closed-Loop Sequential Simulation (Controlled New Experiment Required)**: Policy-conditioned causal history recomputation + dynamic model & uncertainty re-scoring over multi-year trajectories (`2020–2024` or `2015–2024`).
- **Readiness Decision**: **`Ready with prerequisites`** (**Retrospective Open-Loop Monitoring Triage Analysis** under the constraints above); **`Blocked pending controlled experiments`** (closed-loop sequential monitoring simulation).

---

## 5. Module C Readiness Assessment (Robustness and Generalization Laboratory)

- **Baseline Evidence Map**:
  - **Grade A (Row-Level Verified)**: `08.5` Temporal Test (`188`) & Unseen-Well Test (`778`, unsorted Seed `42`); `08.9` Temporal (`188`), Repeated (`7,788`, 10 sorted seeds), and Spatial (`3,844`, 5 KMeans clusters) interval artifacts (**note: model attribution is not independently recoverable from the persisted `08.9` interval artifacts because the `Model` identifier is absent**); `08.10 S3` Temporal Warm_Start (`180` `Delta_h` rows).
  - **Grade B (Aggregate-Only — NOT Independently Reproduced)**: `08.6` Repeated (`270r`) & Spatial (`135r`); `08.7` Ablation (`450r`+`225r`); `08.8` XAI (`14` CSVs); `08.10 S2` computed CSVs; `08.10 S3` repeated (`30r`) & spatial (`15r`).
  - **Grade C/D (Blocked / Must Not Be Mixed)**: `Grade D` = `08.6` `single_split_vs_repeated_audit.csv`, `08.10 S2` `stage2_model_summary.csv` & `stage2/{README,walkthrough}.md` Sec 2.A/2.B, `08.10 S3` `stage3/{README,walkthrough}.md:L91–94`. `Grade C` = `08.5` `Temporal_Validation` (`9` rows), `08.8` `11,632`-row additivity (`Layer B`). Structural boundaries: `08.5` unsorted Seed-42 (`778r`) vs `08.6–08.9` sorted (`783r`); `WatLevel` (`ft`, 170w) vs `Delta_h` (`ft`, 165w, Stage 3 `200` trees) vs AMDFE (`<=2017/18-20/21+`, `ft` vs `m` doc mismatch).
- **Readiness Decision**: **`Ready with prerequisites`** (retrospective cross-regime & tail-risk robustness on Grade A `08.9` [`11,820` rows; `Model` identifier absent] and `08.5` Seed-42 [`188`/`778` rows], excluding Grade D tables); **`Blocked pending controlled experiments`** (multi-model repeated/spatial row-level robustness, calibration robustness, and sensitivity/perturbation studies).

---

## 6. Cross-Module Dependency Analysis

*(Note on Directory Architecture: The previously approved methodology blueprint specified `src/extensions/module_a_reliability/`, `src/extensions/module_b_monitoring/`, `src/extensions/module_c_robustness/`, outputs under `data/processed/advanced_ml/extensions/`, and docs under `docs/research_extensions/`. Any shared infrastructure layer below is a **proposed architecture decision requiring review before implementation**.)*

| Prerequisite | Modules Affected | Existing Evidence | Missing Evidence | Priority | Approved / Proposed Location |
| :--- | :---: | :--- | :--- | :---: | :--- |
| **1. Controlled Baseline Parity Harness & Model Serialization** *(requires separate authorization)* | **A, B, C** *(Track C/D only)* | `src/08_5`–`08_10_stage3`, `ml/models/factory.py` | Saved `.joblib`/`.ubj` models (`models/` empty), `08.5` `Temporal_Validation` (`409r`) preds, `08.6`/`08.7`/`08.10` repeated & spatial row preds | **Critical (P0)** | Proposed shared layer (requires review) -> `data/processed/advanced_ml/extensions/` |
| **2. Calibration Residual (`D_cal`) & Temporal Quantile Store** | **A, B, C** *(Track C/D only)* | `conformal_calibration_summary.csv` (`15r`), `stage3_uncertainty_calibration.csv` (`3r`), `prediction_intervals_*.csv` (`11,820r`) | `cal_resids`, `E90`/`E95` vectors, `Temporal_Holdout` calibration row, Stage 3 repeated/spatial UQ & RF/XGB row intervals | **Critical (P0)** | Proposed shared layer (requires review) -> `data/processed/advanced_ml/extensions/` |
| **3. Canonical Split, Seed & Well-Ordering Registry** | **A, B, C** | `unseen_well_split.csv` (`778r`), `08.6`–`08.9` sorted `170`w (`783r`), `08.10` `165`w (`132/33`), `KMeans(k=5,42)` | Unified manifest distinguishing `08.5` Seed-42 vs `08.6`–`08.9` `170`w vs `08.10` `165`w vs AMDFE | **High (P1)** | Proposed shared layer (requires review) |
| **4. Dynamic Causal History-Recomputation Engine** | **B** *(closed-loop)* | Static `08.4` (`groundwater_irregular_observation_features.csv`) & `08.10 S1` | Policy-conditioned incremental computation of `Previous_WatLevel`, `Days_Since_Previous`, `Rolling_Mean_3`, `Observation_Density` | **Critical (P0 for closed-loop B)** | `src/extensions/module_b_monitoring/` (approved) |
| **5. Verified Read-Only Loader & Schema/Unit Guard** | **A, B, C** *(Track A/B)* | `G0_task1`–`G0_task3` grades, `08.9` missing `Model` col, Grade D hardcoded tables | Single loader enforcing `Model` metadata, `ft` units, `WatLevel`/`Delta_h`/AMDFE separation, and Grade D exclusion | **High (P1)** | Proposed shared layer (requires review) |
| **6. Environment Lockfile & Experiment Manifesting** | **A, B, C** | `requirements.txt` (`>=` bounds), `n_jobs=-1` in scripts | Pinned `.venv` lockfile, SHA-256 input/output tracking, seed & runtime metadata manifest | **Medium (P2)** | Proposed shared layer (requires review) |

- **Independence vs. Shared Layer**: **Track B retrospective research** (Module A diagnostics, Module B open-loop triage analysis, and Module C retrospective robustness on Grade A data) can start **immediately and independently** without controlled baseline re-execution, using a read-only loader/guard (#5). **Track D experimental extensions** (closed-loop B, conditional conformal A, multi-model repeated/spatial C) depend on **Track C** (controlled baseline parity experiments, requiring separate explicit authorization).

---

## 7. Reproducibility Strategy

1. **Mode 1 — Reproducing / Auditing From Persisted Artifacts (Read-Only)**:
   - Use **exclusively `Grade A`** persisted row-level predictions/intervals (`08.5` test `18` CSVs, `08.9` `11,820` interval rows, `08.10` S1 `3,844` rows, `08.10` S2 Cold RRPI `170` rows, `08.10` S3 Temporal `180` warm rows). Treat `Grade B` strictly as unverified aggregate references; hard-block all `Grade D` tables.
2. **Mode 2 — Re-Executing the Frozen Baseline in a Controlled Parity Harness *(Requires Separate Explicit Authorization)***:
   - Execute additively without modifying `src/08_*` or `data/processed/advanced_ml/`, using `.venv\Scripts\python.exe` + a pinned `requirements.lock` snapshot (`pip freeze`).
   - Run controlled repeatability testing with fixed seeds, thread settings (`n_jobs=1`, `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `PYTHONHASHSEED=42`), dependency versions, and input hashes, logging exact metric deltas against frozen CSVs (`< 1e-4` target).
   - Persist all missing artifacts additively into `data/processed/advanced_ml/extensions/` (serialized `.joblib`/`.ubj`/`.txt` models, `08.5` `Temporal_Validation` `409` preds, `08.6`/`08.7`/`08.10` repeated & spatial row preds, `08.9` & `08.10 S3` `D_cal` residuals + `Temporal_Holdout` calibration quantiles).
3. **Mode 3 — Developing New Research Extensions (Modules A, B, C)**:
   - **Immutable Baseline References**: Verify SHA-256 of frozen inputs (`groundwater_irregular_observation_features.csv`, `groundwater_recharge_response_stage1.csv`, `unseen_well_split.csv`) at startup; fail fast on mismatch.
   - **Approved Module Directories & Versioned Configs**: Place module code in `src/extensions/module_a_reliability/`, `src/extensions/module_b_monitoring/`, and `src/extensions/module_c_robustness/`, outputs under `data/processed/advanced_ml/extensions/<exp_id>/`, and docs under `docs/research_extensions/`. Drive every run via versioned configs specifying target, well population (`170` vs `165`), split mode, well ordering, feature list, model, hyperparams, and seeds.
   - **Mandatory Persistence Per Run (`data/processed/advanced_ml/extensions/<exp_id>/`)**: (1) `manifest.json` (git status, input/output SHA-256s, `.venv` `pip freeze`, thread/seed settings), (2) row-level predictions & intervals with explicit `Model`, `Config_Key`, `Regime`, `Split_ID`, `CSD_ID`, `DateMsr`, `Start_Type`, `y_true`, `y_pred`, `Lower_*`, `Upper_*`, (3) raw `D_cal` residual vectors + `calibration_summary.csv` (including `Temporal_Holdout`), and (4) dynamically computed summary CSVs (zero hardcoded numbers).

---

## 8. Final Readiness Decisions

| Module | Retrospective / Open-Loop Scope | Decision | Experimental / Closed-Loop Scope | Decision |
| :--- | :--- | :---: | :--- | :---: |
| **Module A** *(Reliability-Aware Prediction & Uncertainty)* | History/staleness-conditioned error & coverage, `Model_Disagreement`/distance reliability, Warm vs. Cold, tail-risk on Grade A `08.9` (`11,820` rows) | **`Ready with prerequisites`** | Conditional conformal calibration, cold-start/temporal recalibration, crossing-free stratified CQR | **`Blocked pending controlled experiments`** |
| **Module B** *(Intelligent Monitoring Optimization)* | **Retrospective Open-Loop Monitoring Triage Analysis** on Grade A `08.9` (`11,820` rows, per regime separately) using `CQR_Interval_Width_90` / `Model_Disagreement` under static-history & pre-outcome-only constraints | **`Ready with prerequisites`** | Closed-loop sequential monitoring simulation with causal history recomputation & dynamic re-scoring | **`Blocked pending controlled experiments`** |
| **Module C** *(Robustness & Generalization Laboratory)* | Retrospective cross-regime & tail-risk robustness on Grade A `08.9` (`11,820` rows; `Model` identifier absent) + `08.5` Seed-42 (`188`/`778` rows), excluding Grade D | **`Ready with prerequisites`** | Multi-model (`RF/XGB/LGBM`) repeated/spatial row-level robustness, calibration robustness, sensitivity/perturbation | **`Blocked pending controlled experiments`** |

---

## 9. Prioritized Roadmap (4 Distinct Tracks, Scoped to Modules A, B, and C)

- **Track A — Read-Only Foundation**:
  - Verified artifact loader, schema/unit validation, SHA-256 verification, evidence-grade restrictions, and exclusion of Grade D artifacts. *(Note: any shared infrastructure layer is a proposed architecture decision requiring review before implementation.)*
- **Track B — Retrospective Research** *(Executable Immediately After Track A; Does NOT Require Controlled Re-Execution)*:
  - **Module A**: Staleness/disagreement/tail-risk diagnostic report on eligible Grade A `08.9` (`11,820` rows; `Model` identifier absent).
  - **Module B**: **Retrospective Open-Loop Monitoring Triage Analysis** (per regime separately, deduplicated same-date visits, pre-outcome signals only, no error-reduction claims).
  - **Module C**: Retrospective cross-regime & tail-risk robustness on eligible Grade A `08.9` + `08.5` Seed-42.
- **Track C — Controlled Baseline Parity Experiments** *(Requires Separate Explicit Authorization)*:
  - Model serialization, missing `08.5` `Temporal_Validation` (`409r`) row-level predictions, `D_cal` calibration residual persistence, `Temporal_Holdout` calibration records, and `08.6`/`08.7`/`08.10` repeated/spatial row-level prediction artifacts under `data/processed/advanced_ml/extensions/`.
- **Track D — New Experimental Extensions** *(Depends on Track C)*:
  - **Module A** (`src/extensions/module_a_reliability/`): Conditional conformal calibration & cold-start/temporal recalibration using persisted `D_cal` residuals.
  - **Module B** (`src/extensions/module_b_monitoring/`): Dynamic causal history-recomputation engine + closed-loop sequential monitoring-policy simulation.
  - **Module C** (`src/extensions/module_c_robustness/`): Multi-model repeated/spatial row-level robustness, calibration robustness, and sensitivity/perturbation laboratory experiments.

---

## 10. Audit Integrity Statement

- **Pre- and Post-Audit `git status --short` (Identical)**:
  ```text
   M node_modules/.vite/deps/_metadata.json
   M node_modules/.vite/deps/package.json
  ?? PROJECT_REPORT.md
  ?? docs/research_extensions/
  ```
- **Read-Only Confirmation**: Zero existing source code, datasets, predictions, metric CSVs, configs, or docs were modified, renamed, or deleted. Zero models were trained, zero baseline scripts were executed, zero packages were installed, and no git commits or pushes were made. Only `docs/research_extensions/G0_task4_reproducibility_and_readiness.md` was added for Task 4.
- **Representative Frozen Baseline SHA-256 Checksums (Verified on Disk)**:

| Role | Relative Path | Size (Bytes) | Verified SHA-256 |
| :--- | :--- | ---: | :--- |
| Env Spec | `requirements.txt` | 714 | `654ec54baccd433b5875a720fb189ffd229aa5193be895a30ba56df5b82b9505` |
| Feature Script | `src/08_4_irregular_observation_features.py` | 28,109 | `744ad8bcdc983aa5b825bf50362fc1f5eab586250b0ec1cf263b91b746208fc7` |
| `08.5` Script | `src/08_5_observation_aware_ml.py` | 35,145 | `34cebe338658f542b6ea0e0b74e1b939ddbcd148fc6e67587b8f0517bdbc1fa0` |
| `08.6` Script | `src/08_6_repeated_generalization_validation.py` | 43,868 | `899b44654f1908eb1bad41ac46181ce59e36ecf13da9521b160ac3ac1b0133d0` |
| `08.7` Script | `src/08_7_feature_ablation.py` | 45,634 | `e5ee3cbec3eba59b423158d305a0a64963b45e406930029c1a0a5a9243944959` |
| `08.8` Script | `src/08_8_explainable_ai_shap.py` | 55,431 | `1eea1aaf78728d114f8b34c2a8f49b319d84bd49276e40c656edb7b3770ae95e` |
| `08.9` Script | `src/08_9_uncertainty_quantification.py` | 55,217 | `d8dc9f843d9f6acee901f1e4595cf5a06e828625fc704b13146d5bc2a2d97ba2` |
| `08.10 S1` Script | `src/08_10_stage1_data_audit.py` | 71,817 | `a4e3f0d40ef473564ee4bfb059bcfb16d51971d140f0c26412a0a59025d6a198` |
| `08.10 S2` Script | `src/08_10_stage2_recharge_modelling.py` | 60,937 | `5fceb1c53ce26d1861f759ebc7052ef28dfab618528b9c78c17ac4ae07207804` |
| `08.10 S3` Script | `src/08_10_stage3_decision_support.py` | 62,328 | `e11da47845478203c2d9e12beb72149c95d8080daa6c572afe2de04a97f9a5ed` |
| Safe Dataset | `data/processed/ml_validation/groundwater_ml_leakage_safe.csv` | 716,009 | `3a176b30a3c916d984312f9b981eba045b08ec9ef7628b85f3753437c21dadb4` |
| `08.4` Features | `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv` | 1,345,323 | `28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20` |
| `08.2`/`08.5` Split | `data/processed/advanced_ml/unseen_well/unseen_well_split.csv` | 3,883 | `308426e29e8b9a573036af297203e0765e0b88aa69141dce9d1acc5c8c38197b` |
| `07` Model (LR) | `data/processed/ml_baseline/linear_regression_environmental_model.joblib` | 2,129 | `c676800db79be78eb15beee6d095c1142cdb715470f0ee7dde2e90086e89870e` |
| `07` Model (RF) | `data/processed/ml_baseline/random_forest_environmental_model.joblib` | 67,177,306 | `3bf866e8810123c50399267b324d872aa07cfd50562b4659a411a6525bcf039d` |
