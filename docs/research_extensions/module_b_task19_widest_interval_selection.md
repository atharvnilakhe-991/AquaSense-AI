# Module B — Task 19 (G4): Widest-Interval Selection Feasibility & Blocker Report

## 1. Scientific Objective
Task 19 evaluates whether the **Widest-Interval Selection** strategy (`Interval_Width = Upper_Bound - Lower_Bound` descending, deterministic `CSD_ID` ascending tie-break) can be validly implemented using **only genuine, persisted Module A (`A0`–`A3`) conformal intervals available strictly before each Task 15 decision date** (`2018-01-01` .. `2023-01-01`) across all three evaluation regimes (`Temporal_Holdout`, `Repeated_Grouped_Well`, `Spatial_Cluster`), without retraining models, generating new predictions, or leaking future outcomes.

## 2. Interval Source & Provenance
Authoritative persisted Module A / Stage 08.9 artifacts inspected:
- Evaluation intervals: `data/processed/advanced_ml/extensions/module_a_reliability/task08_global_conformal/task08_a0_intervals_{temporal,repeated,spatial}.csv` (and corresponding `A1`, `A2`, `A3` outputs).
- Calibration residuals: `data/processed/advanced_ml/extensions/module_a_reliability/stage08_9_recovery/dcal_residuals_{temporal,repeated,spatial}.csv` (`XGBRegressor_A3`).
- Source dataset: `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv` (`3,844 × 31`, `170` wells, SHA-256 `28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20`).

## 3. Decision-Time Availability Methodology
An interval is valid for decision date $t_d$ only if:
1. Its model training and conformal calibration (`D_cal`) strictly predate $t_d$.
2. Its prediction/interval row does not depend on future observation presence or post-$t_d$ timestamps (`DateMsr > t_d`).
3. Coverage across the Task 15 eligible well population (`161` wells for `2018–2020`, `162` wells for `2021–2023`) is complete (`0` missing eligible wells), avoiding arbitrary exclusion or fabricated widths.

## 4. Date-Wise and Regime-Wise Feasibility (`0/18` Feasible)
| Regime | Decision Dates | Eligible Wells | Valid Pre-$t_d$ Intervals | Missing / Invalid | Provenance & Blocker Summary | Feasibility Status |
|---|---|---:|---:|---:|---|---|
| `Temporal_Holdout` | `2018-01-01` .. `2022-01-01` | 161–162 | 0 | 161–162 | `D_cal` spans `2020-04-13 .. 2022-10-31`; evaluation intervals span `2023-04-06 .. 2024-05-01` (`> t_d`). | **BLOCKED_POST_TD_LEAKAGE** |
| `Temporal_Holdout` | `2023-01-01` | 162 | 0 | 162 | `D_cal` predates `2023-01-01`, but evaluation intervals carry future `DateMsr` (`2023-04-06 .. 2024-05-01`) and exist for only `109/162` eligible wells (`53` missing). | **BLOCKED_FUTURE_TIMESTAMPS_AND_PARTIAL_COVERAGE** |
| `Repeated_Grouped_Well` | `2018-01-01` .. `2023-01-01` | 161–162 | 0 | 142–149 / 13–20 | Models & `D_cal` span `2000-04-04 .. 2024-05-01` (`>= t_d` leakage across all `10` seeds). | **BLOCKED_POST_TD_LEAKAGE** |
| `Spatial_Cluster` | `2018-01-01` .. `2023-01-01` | 161–162 | 0 | 161–162 | Models & `D_cal` span `2000-04-04 .. 2024-05-01` (`>= t_d` leakage across all `5` clusters). | **BLOCKED_POST_TD_LEAKAGE** |

## 5. Implementation Decision
Because **0 of 18** `(Regime, Decision_Date)` combinations satisfy decision-time availability and completeness (Case B & Case C), **Widest-Interval ranking and well selection are NOT implemented**. Per Section 6 restrictions, empty or misleading `task19_full_rankings.csv`, `task19_widest_interval_selections.csv`, and `task19_selection_summary.csv` files were intentionally omitted.

## 6. Ranking Formula (If Feasible in Future Work)
Not executed in Task 19 due to verified blocker (`Interval_Width = Upper_Bound - Lower_Bound` descending, `CSD_ID` ascending tie-break).

## 7. Validation & Reproducibility Results (`9/9` PASS)
All `9` executable assertions in `src/extensions/module_b_monitoring/task19_widest_interval.py` (`task19_reproducibility_tests.csv` and `task19_validation_results.csv`) passed (`9/9`):
- Source dataset SHA-256 unchanged (`T01`).
- All `18` combinations audited with `0` leak-free complete combinations (`T02`, `T03`).
- Post-`t_d` `D_cal` leakage verified for `Repeated` and `Spatial` (`T04`), future timestamps and `109/162` partial overlap verified for `Temporal_Holdout` `2023-01-01` (`T05`, `T06`).
- Absence of invalid ranking/selection files (`T07`).
- Preservation of Module A (`T08`) and Tasks 14–18 manifests (`T09`).

## 8. Leakage Controls
Strict prohibition enforced: no post-`t_d` training/calibration intervals, no future-timestamp outcome rows (`2023-04-06..2024-05-01`) treated as decision-time inputs, no synthetic widths, and no substitution of Task 16 priority scores or `Absolute_Error`.

## 9. Comparison Compatibility
Widest-Interval remains **excluded** from the multi-year (`2018–2023`), three-regime executable comparison alongside `Random` (Task 17), `Stalest-First` (Task 18), and `AquaSense Priority` (Task 20).

## 10. Limitations & 11. Unresolved Blockers
- **B1**: `Repeated_Grouped_Well` & `Spatial_Cluster` models and `D_cal` span `2000-04-04 .. 2024-05-01`.
- **B2**: `Temporal_Holdout` has no pre-`2023` evaluation intervals (`2018–2022` `t_d`).
- **B3**: `Temporal_Holdout` `2023-01-01` persisted intervals carry future observation dates (`2023-04-06 .. 2024-05-01`) and omit `53/162` eligible wells.

## 12. Artifact Manifest & Hashes
Generated under `data/processed/advanced_ml/extensions/module_b_monitoring/task19_widest_interval/`:
1. `task19_interval_feasibility_audit.csv` (`18` rows)
2. `task19_reproducibility_tests.csv` (`9` rows)
3. `task19_validation_results.csv` (`9` rows)
4. `task19_open_issues.csv` (`3` rows)
5. `task19_manifest.json` (verified `4/4` CSV hashes and byte sizes).

## 13. Explicit Conclusion & Verdict
- **Verdict**: **`BLOCKED — INSUFFICIENT DECISION-TIME INTERVAL DATA`**
- Widest-Interval cannot be scientifically executed under the no-retrain, leak-free Task 15–19 protocol and remains excluded from Tasks 21–22 comparative simulations unless historical pre-`t_d` rolling models are separately authorized in future research.
