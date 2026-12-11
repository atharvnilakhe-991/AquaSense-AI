# G6 Step 8.3 — Scientific Research Artifacts & Dataset Integrity Audit

**Project:** AquaSense AI  
**Phase:** G6 Final Integration Audit — Substep 8.3 (Strictly Read-Only)  
**Repository Root:** `C:\Users\athar\OneDrive\Desktop\EDI Project`  
**External Backup Root:** `C:\Users\athar\OneDrive\Desktop\AquaSense_G6_SafetyBackups\` (`backup_20261209_174447`)  

---

## 1. Executive Summary & Audit Verdict

A strictly read-only scientific and dataset integrity audit was conducted across **Module A (Reliability & Conformal Calibration)**, **Module B (Monitoring Priority & Comparative Simulation)**, the primary groundwater datasets, and the external Step 2A safety backup (`backup_20261209_174447`). Zero existing scientific CSVs, JSON manifests, models, reports, databases, or external backups were regenerated, recalculated-to-disk, or modified.

- **Dataset & Safety Backup Preservation (`395/395` MATCH):** All `395` extension files recorded in `docs/research_extensions/g6_integration/g6_step2a_safety_backup_manifest.json` (`1,553,087,624` bytes across `src/extensions` `16`, `data/processed/advanced_ml/extensions` `226`, `models/extensions` `96`, `docs/research_extensions` `56`, and `PROJECT_REPORT.md` `1`) match **100%** (`395/395`, `0` mismatches, `0` missing, `0` extra files in extension directories) in both the live workspace and `C:\Users\athar\OneDrive\Desktop\AquaSense_G6_SafetyBackups\backup_20261209_174447\`.
- **Primary Groundwater Dataset Integrity:** `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv` is intact (`1,345,323` bytes, `3,844` rows × `31` cols, `170` unique `CSD_ID` wells, `18` duplicate `(CSD_ID, DateMsr)` pairs preserved, SHA-256 `28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20`).
- **Module A (`10/10` Manifests, `109/109` Entries Verified):** All canonical Task 12–13 CSVs (`96`, `192`, `416`, `4` rows) and Stage 08.9 / Tasks 5–13 manifests match disk hashes and scientific conclusions (`PASS WITH LIMITATIONS`).
- **Module B (`10/10` Manifests, `97/97` Entries Verified):** Task 20 (`2,907` rankings, `1,728` selections), Task 21 (`13` CSVs), Task 22 (`11` CSVs, with `task22_budget_summary.csv` confirmed absent as a historical misnomer), Task 23 (`15` CSVs), and Task 19 (`Widest-Interval` blocked `0/18`) are intact and internally consistent (`PASS WITH LIMITATIONS`).

**Overall Substep 8.3 Verdict:** **`VERIFIED — PASS WITH LIMITATIONS`** (scientifically sound and preserved; inherent methodological limitations remain explicitly documented).

---

## 2. Dataset & Safety Backup Integrity Verification

### 2.1 Step 2A Safety Backup Manifest (`395` Files)
Verification of `g6_step2a_safety_backup_manifest.json` (`timestamp_utc`: `2026-12-09T12:15:10.652694+00:00`, `1,553,087,624` bytes):

| Directory / Scope | Manifest Count | Live Repo Match | Backup (`backup_20261209_174447`) Match | Extra Non-Manifest Files | Total Bytes |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `src/extensions` | 16 | 16 / 16 | 16 / 16 | 0 | 393,201 |
| `data/processed/advanced_ml/extensions` | 226 | 226 / 226 | 226 / 226 | 0 | 62,308,547 |
| `models/extensions` | 96 | 96 / 96 | 96 / 96 | 0 | 1,489,784,720 |
| `docs/research_extensions` (excl. `g6_integration/`) | 56 | 56 / 56 | 56 / 56 | 0 | 497,766 |
| `PROJECT_REPORT.md` | 1 | 1 / 1 | 1 / 1 | 0 | 103,390 |
| **Total** | **395** | **395 / 395** | **395 / 395** | **0** | **1,553,087,624** |

### 2.2 Primary Groundwater & Pre-Extension Datasets
Pre-extension datasets under `data/` reside outside the 395-file Step 2A extension backup and were verified directly on disk:
- `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv`: `1,345,323` bytes, `3,844` rows × `31` cols, SHA-256 `28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20` (exact match to `task20_aquasense_priority.py` `EXPECTED_DS_SHA` and all Module A/B manifests).
- `data/raw/groundwater/Groundwater_2000_2025.csv` & `data/groundwater/Groundwater_2000_2025.csv`: identical (`351,382` bytes, `3,944` rows × `9` cols, SHA-256 `73adaa86198dbb5a1e827161b79ec61f041a1e292deb53fa245659bd1aa0d494`).
- `data/raw/groundwater/Groundwater_Clean.csv` & `data/groundwater/Groundwater_Clean.csv`: identical (`351,298` bytes, `3,943` rows × `9` cols, SHA-256 `5f92b762446cfb4baf457168c16019a3534c376da6a1baa21365ad60aa40f85b`).
- `data/processed/integrated/groundwater_integrated_dataset.csv`: `739,054` bytes, `3,943` rows × `16` cols, SHA-256 `7b7c47b80834861075bc48f32bc8601a7dca21071602ce88cad232a120cb30b2`.
- `data/processed/integrated/groundwater_ml_ready.csv`: `636,238` bytes, `3,844` rows × `13` cols, SHA-256 `01940524278df11cc88e4d3a63c31bdc5754297c40f0ab5be0b509a0f28f4090`.
- `data/processed/ml_validation/groundwater_ml_leakage_safe.csv`: `716,009` bytes, `3,844` rows × `15` cols, SHA-256 `3a176b30a3c916d984312f9b981eba045b08ec9ef7628b85f3753437c21dadb4`.

Full file-level hashes, dimensions, and backup reconciliation statuses are recorded in `docs/research_extensions/g6_integration/g6_step8_3_scientific_dataset_manifest.csv` (`57` rows).

---

## 3. Module A — Reliability & Conformal Calibration Audit

### 3.1 Canonical Schema, Row Counts & Null/Inf Semantics
All `10` Module A manifests (`stage08_9_recovery` `21/21`, `task05` `8/8`, `task06` `11/11`, `task07` `4/4`, `task08` `11/11`, `task09` `9/9`, `task10` `11/11`, `task11` `14/14`, `task12` `14/14`, `task13` `6/6` — `109/109` entries total) passed SHA-256 verification.

| Canonical Artifact | Rows × Cols | Null Cells | `±inf` Cells | Structural / Scientific Meaning of Nulls & Shape |
| :--- | :---: | :---: | :---: | :--- |
| `task13_regime_reliability_summary.csv` | `96 × 33` | `32` | `0` | `4` approaches (`A0`–`A3`) × `4` methods (`SplitConf_Hist`, `SplitConf_Std`, `CQR_Hist`, `CQR_Std`) × `2` levels (`90`, `95`) × `3` regimes (`32` each). All `32` nulls occur strictly in `Std_PICP` for `Temporal_Holdout` because `Splits = 1` (sample std across 1 split is undefined). |
| `task13_warm_cold_reliability_summary.csv` | `192 × 29` | `168` | `0` | `96 × 2` cohorts (`Warm_Start`, `Cold_Start`). Exactly `14` rows have `n_finite = 0` (`n_inf = 8`, `N = 8`, `PICP = 1.0`, all `Temporal_Holdout Cold_Start` under Standard methods `SplitConf_Std` for `A0`–`A3` and `CQR_Std` for `A1`–`A3` at `90`/`95`). Each of these `14` rows has meaningful `NaN` across `12` finite-width/exceedance/interval-score columns (`14 × 12 = 168`). |
| `task12_metrics_by_conditioning_group.csv` | `416 × 29` | `144` | `0` | Breakdown by conditioning group: `A1 = 96`, `A2 = 96`, `A3 = 224`, and **`A0 = 0`** (global baseline has no conditioning groups). Exactly `12` rows have `n_finite = 0` (`A1`/`A2`/`A3` `Temporal_Holdout Cold_Start` Standard methods × `2` methods × `2` levels = `12 × 12 = 144` meaningful nulls). |
| `task13_limitations_register.csv` | `4 × 2` | `0` | `0` | Documents `Data` (`3,844` rows / `170` wells / no DEM / NASA POWER limits), `Methodological` (dependence & no conditional coverage guarantee), `Methodological` (`83/157` A3 cells `<30/15`, `15.03%` fallback), and `Reproducibility` (Stage 08.9 recovery & Task 11 split-comparison CSVs absent). |

Supporting Task 13 CSVs (`task13_a0_a3_final_comparison.csv` `120 × 12`, `task13_calibration_recommendations.csv` `3 × 4`, `task13_scientific_contributions.csv` `5 × 2`) also verified with `0` nulls and `0` infinities.

### 3.2 Scientific Conclusions Consistency (`SplitConf_Std` 90% Nominal)
Direct recalculation from `task13_regime_reliability_summary.csv` matches `module_a_final_reliability_assessment.md`:

| Approach | Regime | Splits | `PICP90` | `MPIW90` | `Mean_Interval_Score` | `Min_PICP` | `Max_PICP` | `Splits_Below_Nominal` |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| A0 | Temporal_Holdout | 1 | 0.9787 | 11.8231 | 12.0544 | 0.9787 | 0.9787 | 0 / 1 |
| A1 | Temporal_Holdout | 1 | 0.9840 | 11.8524 | 12.0202 | 0.9840 | 0.9840 | 0 / 1 |
| A2 | Temporal_Holdout | 1 | 0.9681 | 10.4515 | 10.9112 | 0.9681 | 0.9681 | 0 / 1 |
| A3 | Temporal_Holdout | 1 | 0.9787 | 11.4196 | 11.6841 | 0.9787 | 0.9787 | 0 / 1 |
| A0 | Repeated_Grouped_Well | 10 | 0.8629 | 16.1084 | 43.5748 | 0.7663 | 0.9676 | 8 / 10 |
| A1 | Repeated_Grouped_Well | 10 | 0.8580 | 15.9344 | 43.6938 | 0.7637 | 0.9501 | 8 / 10 |
| A2 | Repeated_Grouped_Well | 10 | 0.8608 | 16.2296 | 43.6713 | 0.7791 | 0.9609 | 8 / 10 |
| A3 | Repeated_Grouped_Well | 10 | 0.8715 | 19.2660 | 44.6818 | 0.7931 | 0.9595 | 8 / 10 |
| A0 | Spatial_Cluster | 5 | 0.7690 | 17.1227 | 46.4645 | 0.4532 | 0.9851 | 2 / 5 |
| A1 | Spatial_Cluster | 5 | 0.7773 | 17.2544 | 45.9608 | 0.4598 | 0.9864 | 2 / 5 |
| A2 | Spatial_Cluster | 5 | 0.7732 | 17.1617 | 46.5485 | 0.4638 | 0.9888 | 2 / 5 |
| A3 | Spatial_Cluster | 5 | 0.7927 | 18.9372 | 45.1222 | 0.4783 | 0.9913 | 2 / 5 |

Verified scientific takeaways:
1. **No universal winner:** Regime characteristics dictate the preferred calibrator (`A2` efficiency in Temporal; `A3` coverage in Repeated and Spatial).
2. **Temporal_Holdout (`188` rows):** **A2** delivers the best interval efficiency (`MPIW90 = 10.45`, lowest interval score `10.91`, `PICP90 = 0.9681`), while **A1** achieves the highest coverage (`0.9840`).
3. **Repeated_Grouped_Well (`7,788` rows, `10` seeds):** **A3** achieves the highest coverage (`0.8715` vs `0.8629` A0) at the cost of wider intervals (`19.27` vs `16.11`) and `16.11%` (`1,255/7,788`) fallback; `8/10` seeds remain `< 0.90`.
4. **Spatial_Cluster (`3,844` rows, `5` clusters):** **A3** improves coverage (`0.7927` vs `0.7690`) and interval score (`45.12` vs `46.46`), but severe spatial undercoverage persists (`2/5` clusters `< 0.90`, minimum cluster `PICP90 = 0.4783`).
5. **Sparsity & Fallback (`task11_a3_per_split_group_sizes.csv` & `task11_a3_fallback_audit.csv`):** `83/157` non-empty A3 calibration cells fall below Task 7 minimums (`< 30` rows or `< 15` unique wells), triggering fallback for `1,777 / 11,820 = 15.0338%` (`15.03%`) of evaluation observations (`10,043` `Exact_Combined`, `958` `Merge_Adjacent_Staleness`, `518` `Cold_Start`, `265` `Merge_Adjacent_History`, `36` `Fallback_History_Group_A2`).
6. **Methodological boundaries preserved:** No guaranteed conditional coverage (Task 7 thresholds `>= 50/25` Preferred, `>= 30/15` Acceptable are operational stability rules only); no causal claims (observational staleness/history associations only); small `Temporal_Holdout Cold_Start` sample (`N = 8`, `Cal_N = 1`); and `NaN` values carry structural meaning (single-split `Std_PICP` and `+inf` interval widths).

---

## 4. Module B — Monitoring Priority & Simulation Audit

### 4.1 Task 20 (`task20_full_rankings.csv`, `task20_priority_selections.csv`, `task20_aquasense_priority.py`)
- **Row Counts & Structure:** `task20_full_rankings.csv` contains **`2,907`** rows (`0` nulls; `3` regimes × `969` well-dates: `161` wells in `2018-01-01`..`2020-01-01`, `162` wells in `2021-01-01`..`2023-01-01`). `task20_priority_selections.csv` contains **`1,728`** rows (`3` regimes × `6` dates × (`16 + 32 + 48`) = `288` at `K=16`, `576` at `K=32`, `864` at `K=48`), strictly nested (`K16 ⊂ K32 ⊂ K48`).
- **50/50 Formula & Persisted `Rank ASC`:** Independently verified `max |AquaSense_Priority_Score - (0.5 * R_stale + 0.5 * R_hist_deficit)| = 1.110e-16` across all `2,907` rows. Persisted `Rank` (`1..161` / `1..162` ASC) within every `(Regime, Decision_Date)` slice matches in-memory `task20_aquasense_priority.build_priority_outputs()` with `0/2,907` mismatches.
  - **IEEE-754 1-ULP Audit Finding:** On `2018-01-01`, Rank `5` (`403540099260002`: `R_stale = 153/160 = 0.95625`, `R_hist_deficit = 159/160 = 0.99375`) computes in float64 to `0.9750000000000001`, whereas Rank `6` (`403453099322801`: `157/160 = 0.98125`, `155/160 = 0.96875`) computes to `0.975` (difference `1.110e-16`). CSV serialization rounds both to `0.975`. Thus, consuming `task20_full_rankings.csv` via persisted **`Rank ASC`** (as implemented in `app/services/data_adapter.py`) is essential to preserve canonical ordering.
- **Pre-Decision Leakage & Duplicate Preservation:** `task20_aquasense_priority.py` filters strictly `df["dt"] < td` (`DateMsr < t_d`, line `70`), confirming `Last_Observation_Date < Decision_Date` across all `969` feature rows (`0` violations). All `18` duplicate `(CSD_ID, DateMsr)` pairs (`36` rows) in `groundwater_irregular_observation_features.csv` remain untouched while `Prior_Obs_Count_At_td` counts unique `DateMsr` (`0` recomputation mismatches across all `969` rows).

### 4.2 Tasks 19, 21, 22, and 23 Outputs & Limitations
- **Task 19 (`Widest-Interval`) Blocked/Excluded:** `task19_interval_feasibility_audit.csv` (`18` rows) confirms **`0/18`** feasible `(Regime, Decision_Date)` slices (`17` `BLOCKED_POST_TD_LEAKAGE`, `1` `BLOCKED_FUTURE_TIMESTAMPS_AND_PARTIAL_COVERAGE`). Task 19 is cleanly excluded from Tasks 20–23 and flagged in `task19_manifest.json`.
- **Task 21 (`13` CSVs + `task21_manifest.json`, `13/13` verified):** `task21_strategy_comparison.csv` (`54` rows, `33` nulls from zero-denominator divisions where deterministic evaluable wells = `0`) and `task21_random_trial_metrics.csv` (`1,620` rows) are intact.
  - *Documentation Note:* In `docs/research_extensions/module_b_task21_final_scientific_review.md` (line `15`), the parenthetical strategy order at `K=32` (`2.60%, 11.46%`) and `K=48` (`18.75%, 23.96%`) lists Stalest-First before AquaSense despite K=16 listing AquaSense before Stalest-First; canonical CSVs (`task22_overall_budget_summary.csv`, `task23_reconciliation_note.md`) unambiguously establish `AquaSense = 2.08% / 11.46% / 23.96%` and `Stalest-First = 1.04% / 2.60% / 18.75%`.
- **Task 22 (`11` CSVs + `task22_manifest.json`, `11/11` verified):**
  - `task22_overall_budget_summary.csv` (`9` rows × `8` cols, `0` nulls) and `task22_regimewise_budget_summary.csv` (`27` rows × `9` cols, `0` nulls) are intact.
  - **`task22_budget_summary.csv` Absence Confirmed:** Does not exist on disk or in `backup_20261209_174447`; confirmed as a historical misnomer for `task22_overall_budget_summary.csv` and `task22_regimewise_budget_summary.csv` (consistent with `g6_step6_8_review04_task22_artifact_resolution.md`).
- **Task 23 (`15` CSVs + `task23_manifest.json`, `15/15` verified):** Manifest resides at `task23_robustness_lab/cross_analysis/task23_manifest.json` with paths relative to `task23_robustness_lab/` (`15/15` verified). `task23_validation_results.csv` records `22/22` PASS (`14` genuine executable assertions + `8` structural/proxy checks, per `module_b_task23_reconciliation_note.md`).
- **Retrospective Open-Loop Triage Interpretation:** Across `K = 16 / 32 / 48`, `Random_Selection` achieves `66.26% / 66.73% / 66.32%` evaluability (`9.89% / 19.96% / 29.77%` network event capture), `AquaSense_Priority` achieves `2.08% / 11.46% / 23.96%` (`0.26% / 2.91% / 9.39%`), and `Stalest_First` achieves `1.04% / 2.60% / 18.75%` (`0.13% / 0.65% / 7.32%`). Because historical monitoring schedules are non-random, dormant under-monitored wells rarely received unscheduled follow-ups in `(t_d, t_d + 365d]`. Module B strictly evaluates retrospective open-loop historical capture, not prospective closed-loop field deployment. Moreover, all `3` Module B regime labels share the identical `161/162` eligible-well pool (`969` well-dates), unlike Module A's distinct evaluation splits (`188 / 7,788 / 3,844`).

---

## 5. Step 8.3 Deliverables Inventory & Hashes

Only the following three artifacts were created under `docs/research_extensions/g6_integration/`:

| Deliverable Path | Purpose | Rows | Size (Bytes) | SHA-256 |
| :--- | :--- | :---: | :---: | :--- |
| `docs/research_extensions/g6_integration/g6_step8_3_scientific_artifact_integrity_report.md` | Comprehensive Substep 8.3 scientific & dataset integrity report | — | *(see final board post)* | *(see final board post)* |
| `docs/research_extensions/g6_integration/g6_step8_3_scientific_dataset_manifest.csv` | Hash, size, row/col, null/inf, and backup manifest for 57 primary + Module A/B artifacts (incl. 1 confirmed absent misnomer) | 57 | 24,481 | `783fdcc392aa331245f6f51e55563c3f940f17ee43cbafe044006a3fecfd3ae2` |
| `docs/research_extensions/g6_integration/g6_step8_3_module_a_module_b_reconciliation.csv` | 28-check structured reconciliation across Module A, Module B, and cross-module datasets | 28 | 10,827 | `1e8b6f617c4c2b1ad8702efef30c12d8292706d2fff1e0a3d60c170f3c743d22` |
