# Module B — Task 15: Final Scientific Verification Before Closure

## 1. Source Data Integrity
- **Dataset**: `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv`
- **SHA-256**: `28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20` (**MATCH**)
- **Dimensions**: `3,844` rows × `31` columns, `170` unique `CSD_ID`s, `18` duplicate `(CSD_ID, DateMsr)` pairs (`36` rows).

## 2. Independent Verification of All Six Decision Dates (`W = 365` days)
| Decision Date (`t_d`) | Eligible Wells (`< t_d`) | Wells With Outcome | Wells Without Outcome | Evaluability | Unique Well-Date Events | Source Rows | `K_d` (`10%/20%/30%`, floor) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `2018-01-01` | 161 | 128 | 33 | 79.50% | 129 | 129 | `16 / 32 / 48` |
| `2019-01-01` | 161 | 122 | 39 | 75.78% | 122 | 122 | `16 / 32 / 48` |
| `2020-01-01` | 161 | 95 | 66 | 59.01% | 96 | 96 | `16 / 32 / 48` |
| `2021-01-01` | 162 | 109 | 53 | 67.28% | 169 | 169 | `16 / 32 / 48` |
| `2022-01-01` | 162 | 85 | 77 | 52.47% | 144 | 144 | `16 / 32 / 48` |
| `2023-01-01` | 162 | 104 | 58 | 64.20% | 113 | 113 | `16 / 32 / 48` |

## 3. Candidate Outcome Windows (`t_d = 2020-01-01`, `161` Eligible Wells)
- `W = 90d`: `0` (`0.00%`); `W = 180d`: `95` (`59.01%`); `W = 270d`: `95` (`59.01%`); `W = 365d`: `95` (`59.01%`); `W = 540d`: `111` (`68.94%`).
- `W = 365d` aligns with the within-well `338.5d` median and `365.0d` 75th-percentile inter-observation gap while keeping all 6 annual windows non-overlapping.

## 4. Widest-Interval Feasibility & Duplicate Outcome Counting
- **Widest-Interval**: **NOT YET FEASIBLE** for `2018–2022` `t_d` (Module A `Temporal_Holdout` intervals exist only for `2023–2024`; `Repeated`/`Spatial` are pooled `2000–2024`). Excluded from the multi-year executable strategy set.
- **Duplicate Outcome Counting**: `1` well-visit capture per `(CSD_ID, DateMsr)`, both `Row_Seq`s preserved, no `WatLevel` averaging.

## 5. Reproducibility & Preservation
- `task15_manifest.json`: `10/10` CSVs verified (`T15_MANIFEST_OK=True`).
- `task14_manifest.json`: `8/8` CSVs verified (`T14_MANIFEST_OK=True`).
- `module_b_task15_simulation_configuration.md`: `209b7a8db84d12de2059b17a8122f81df31dcb081055d7d704805d37f83b97a5`.

## 6. Final Verdict
| Audit Area | Verdict | Evidence |
|---|---|---|
| Source data integrity | **VERIFIED** | `3,844 × 31`, `170` wells, SHA-256 matched. |
| Decision-date validity | **VERIFIED** | All `6` dates (`2018–2023`) verified; `161–162` eligible wells. |
| Eligibility-rule validity | **VERIFIED** | `>= 1` obs `< t_d`; strictly pre-decision. |
| Outcome-window validity | **VERIFIED** | `W = 365d` supported by `338.5d` median / `365.0d` 75th-pct gap. |
| Evaluability denominator | **VERIFIED** | `52.47%–79.50%`; unevaluable wells retained in denominator. |
| Budget calculations | **VERIFIED** | `floor(pct * elig)` = `16, 32, 48` for `10%, 20%, 30%`. |
| Duplicate outcome handling | **VERIFIED** | `1` capture per `(CSD_ID, DateMsr)`, `Row_Seq` preserved, no averaging. |
| Widest-Interval feasibility | **VERIFIED** | Correctly classified **NOT YET FEASIBLE** for `2018–2022` `t_d`. |
| Regime separation | **VERIFIED** | `Temporal_Holdout`, `Repeated_Grouped_Well`, `Spatial_Cluster` separated. |
| Leakage prevention | **VERIFIED** | Strict `< t_d` eligibility and feature cutoff. |
| Reproducibility | **VERIFIED** | `10/10` Task 15 CSVs + `8/8` Task 14 CSVs verified. |
| Task 15 closure readiness | **VERIFIED** | Ready for formal closure. |
| Task 16 readiness | **VERIFIED** | Ready to proceed to Task 16 upon authorization. |
