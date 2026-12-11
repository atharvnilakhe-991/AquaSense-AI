# Module A — Task 11: A3 Combined Conditional Conformal Calibration

## 1. Objective & Scope
Task 11 evaluates **A3: Combined Conditional Conformal Calibration** (`A3_Combined_Group = Staleness_Group x History_Group`) against A0 (Global), A1 (Staleness-conditioned), and A2 (History-conditioned) across `Temporal_Holdout`, `Repeated_Grouped_Well`, and `Spatial_Cluster` regimes using `XGBRegressor_A3` persisted Stage 08.9 recovery artifacts.

## 2. Conditioning Variables & Cold-Start Consistency
- **Staleness groups**: `<=180d`, `(180,730.5]d`, `>730.5d`, `Cold_Start`
- **History groups**: `0 (Cold_Start)`, `1-5`, `6-20`, `>20`
- **Cold-start consistency**:
  - `D_cal` (`9,928` rows): `419` `Cold_Start x 0 (Cold_Start)` rows, **0** inconsistent records.
  - `D_test` (`11,820` rows): `518` `Cold_Start x Cold_Start` rows, **0** inconsistent records.

## 3. Calibration Group Sizes & Fallback Audit
Out of `157` non-empty `(Regime, Split_ID, Combined_Group)` cells in `D_cal`, `74` meet the Task 7 minimum (`>= 30` rows and `>= 15` unique wells) and `83` are below minimum (all `16` `Cold_Start` cells, all `>730.5d` cells, and `15/16` `<=180d x >20` cells).
Across `632` fallback-audit records (`158` split-group-method combinations × `4` methods):
- `Exact_Combined`: `296`
- `Merge_Adjacent_Staleness`: `252`
- `Merge_Adjacent_History`: `16`
- `Fallback_History_Group_A2`: `4`
- `Fallback_All_Calibration_Historical`: `32` (Historical methods only; Warm+Cold pooling explicitly documented)
- `Cold_Start_Preserved_Below_Min`: `32` (Standard methods only; returns `+inf` when `k > n`)

## 4. Independent Verification Results
- **Manifest**: `14/14` CSV SHA-256 hashes verified (`MANIFEST_OK=True`).
- **Intervals (`11,820` rows per configuration)**:
  - `A3_SplitConf_Hist_{90,95}`: `mis=0`, `inf_mis=0`, `max_d=5.684e-14`
  - `A3_SplitConf_Std_{90,95}`: `mis=0`, `inf_mis=0`, `max_d=5.684e-14`
  - `A3_CQR_Hist_{90,95}`: `mis=0`, `inf_mis=0`, `max_d=8.527e-14`
  - `A3_CQR_Std_{90,95}`: `mis=0`, `inf_mis=0`, `max_d=8.527e-14`

## 5. Comparison Summary (Descriptive, `ALL` Cohort)
- **A3 vs A0**: mean `Delta_PICP_90 = -0.0014`, mean `Delta_MPIW_90 = +0.1927`
- **A3 vs A1**: mean `Delta_PICP_90 = -0.0021`, mean `Delta_MPIW_90 = -0.1404`
- **A3 vs A2**: mean `Delta_PICP_90 = +0.0009`, mean `Delta_MPIW_90 = +0.1606`

Joint conditioning introduces substantial sparsity (`83/157` cells below minimum), requiring frequent fallback to adjacent staleness/history groups. Overall coverage remains within `0.21` percentage points of A0/A1/A2.

## 6. Final Assessment
- **Historical Split Conformal A3**: **APPROVED WITH LIMITATIONS** (sparsity in `>730.5d` and `<=180d x >20` requires fallback; Cold_Start pools Warm+Cold under historical convention).
- **Standard Split Conformal A3**: **APPROVED** (strictly preserves Cold_Start separation and finite-sample `+inf` when `k > n`).
- **Historical CQR A3**: **APPROVED WITH LIMITATIONS** (same sparsity/fallback and Cold_Start pooling caveats).
- **Standard CQR A3**: **APPROVED** (strictly preserves Cold_Start separation and finite-sample `+inf` when `k > n`).
