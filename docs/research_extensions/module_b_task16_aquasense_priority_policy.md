# Module B — Task 16: Finalize AquaSense Monitoring-Priority Policy

## 1. Final Policy Specification
- **Policy Name**: `AquaSense_Priority_v1.0`
- **Formula**:
  $$\text{Score}(w, t_d) = 0.5 \cdot R_{\text{stale}}(w, t_d) + 0.5 \cdot R_{\text{hist\_deficit}}(w, t_d)$$
  where:
  - $R_{\text{stale}}(w, t_d) \in [0, 1]$ is the descending percentile rank of `Staleness_At_td` $= (t_d - \max(\text{DateMsr} < t_d))$ in days (stalest $= 1.0$).
  - $R_{\text{hist\_deficit}}(w, t_d) \in [0, 1]$ is the ascending percentile rank of `Prior_Obs_Count_At_td` $= \text{count}(\text{unique } (\text{CSD\_ID}, \text{DateMsr}) < t_d)$ (fewest prior observations $= 1.0$).
- **Ranking Direction**: Descending `Score(w, t_d)` (`1` entry per eligible `CSD_ID` at `t_d`).
- **Tie-Breaking**: (1) Higher `Staleness_At_td` descending, (2) Lower `Prior_Obs_Count_At_td` ascending, (3) `CSD_ID` ascending.
- **Missing Values**: `0` missing values possible among eligible wells (`>= 1` prior observation strictly before `t_d`).

## 2. Decision-Time Feature Audit
- **Included**: `Staleness_At_td` (days) and `Prior_Obs_Count_At_td` (count), both strictly pre-`t_d` (`DateMsr < t_d`).
- **Excluded**: `Conformal_Interval_Width` (**NOT YET FEASIBLE** for `2018–2022` `t_d`), future `Observed_WatLevel`, and future `Absolute_Error`.

## 3. Fair Comparison & Regime Separation
- Uses the exact Task 15 configuration: `6` decision dates (`2018-01-01` .. `2023-01-01`), `W = 365` days, `K_d = 16, 32, 48` (`10%, 20%, 30%`), and `>= 1` obs `< t_d` eligibility.
- Compatible with `Temporal_Holdout`, `Repeated_Grouped_Well`, and `Spatial_Cluster` without cross-regime or future leakage.

## 4. Overall Verdict
- **PASS WITH LIMITATIONS** (`Conformal_Interval_Width` excluded until historical pre-`t_d` intervals are available) — Ready for **Task 17** upon explicit authorization.
