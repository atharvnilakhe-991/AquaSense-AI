# Module A — Task 12: Comprehensive Evaluation of Conformal Calibration Methods (A0–A3)

## 1. Objective & Scope
Task 12 evaluates **A0 (Global)**, **A1 (Staleness-conditioned)**, **A2 (History-conditioned)**, and **A3 (Combined Staleness × History)** across `Temporal_Holdout` (`188` rows), `Repeated_Grouped_Well` (`7,788` rows across 10 seeds), and `Spatial_Cluster` (`3,844` rows across 5 clusters) using `XGBRegressor_A3` persisted evaluation intervals (`11,820` matched rows total, `0` duplicate keys, `0` alignment mismatches).

## 2. Key Comparative Results (`SplitConf_Std`, 90% Nominal)
| Approach | Regime | PICP90 | MPIW90 | Mean Interval Score |
| :--- | :--- | :---: | :---: | :---: |
| A0 | Temporal_Holdout | 0.9787 | 11.82 | 12.05 |
| A1 | Temporal_Holdout | 0.9840 | 11.85 | 12.02 |
| A2 | Temporal_Holdout | 0.9681 | 10.45 | 10.91 |
| A3 | Temporal_Holdout | 0.9787 | 11.42 | 11.68 |
| A0 | Repeated_Grouped_Well | 0.8629 | 16.11 | 43.57 |
| A1 | Repeated_Grouped_Well | 0.8580 | 15.93 | 43.69 |
| A2 | Repeated_Grouped_Well | 0.8608 | 16.23 | 43.67 |
| A3 | Repeated_Grouped_Well | 0.8715 | 19.27 | 44.68 |
| A0 | Spatial_Cluster | 0.7690 | 17.12 | 46.46 |
| A1 | Spatial_Cluster | 0.7773 | 17.25 | 45.96 |
| A2 | Spatial_Cluster | 0.7732 | 17.16 | 46.55 |
| A3 | Spatial_Cluster | 0.7927 | 18.94 | 45.12 |

## 3. Scientific Conclusions
1. **Overall Coverage**: A3 achieves the highest `PICP90` in `Repeated_Grouped_Well` (`0.8715`) and `Spatial_Cluster` (`0.7927`), though both remain below `0.90` due to distribution shift and well/spatial dependence.
2. **Interval Width**: A2 produces the narrowest intervals in `Temporal_Holdout` (`10.45`, lowest interval score `10.91`), while A3 widens intervals in `Repeated` (`19.27`) and `Spatial` (`18.94`) due to smaller conditional calibration groups.
3. **A3 vs A1/A2**: Joint conditioning (A3) improves `Spatial_Cluster` interval score (`45.12` vs `46.46` A0) but introduces sparsity (`83/157` calibration cells below minimum), requiring fallback for `15.03%` of evaluation rows.
4. **Statistical Interpretation**: All pooled regime metrics are descriptive summaries only; repeated observations within wells and spatial clusters are dependent.

## 4. Verification & Integrity
- `task12_manifest.json`: `14/14` artifacts (`10` CSVs + `4` PNGs) verified (`MANIFEST_OK=True`).
- All Tasks 5–11 and Stage 08.9 recovery artifacts remain unmodified.
- **Final Verdict**: **APPROVED** for Task 12 closure.
