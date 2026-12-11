# Phase 1, Module A, Task 7: Reliability Groups and Minimum Sample-Size Rules

**Date:** 2026-12-07  
**Author:** `report-author` (verified against `src/extensions/module_a_reliability/task07_reliability_groups.py` and `data/processed/advanced_ml/extensions/module_a_reliability/task07_reliability_groups/`)  
**Scope:** Strictly read-only, non-parametric evaluation of candidate reliability grouping schemes and minimum sample-size/fallback rules across the three frozen Stage `08.9` evaluation regimes (`Temporal`, `Repeated`, `Spatial`). No frozen baseline files, Task 5 outputs, or Task 6 outputs were modified; no models were retrained; no conformal calibration was executed; no `Model` ID was inferred.

---

## 1. Research Objective

Tasks 5 and 6 established that prediction error and empirical 90% interval coverage vary substantially by prior-history availability (`Warm_Start` vs. `Cold_Start`), staleness (`Time_Since_Last_Days`), and prior observation count (`Num_Previous_Obs`) in the frozen Stage `08.9` interval datasets. To support downstream conformal and reliability-aware extensions in **Tasks 8–11**—specifically:
- **A0:** Global baseline (unconditional / existing `Warm_Start` vs. `Cold_Start` split),
- **A1:** Staleness-stratified reliability groups,
- **A2:** Observation-history-stratified reliability groups, and
- **A3:** Combined staleness + history reliability groups—

Task 7 defines candidate grouping schemes, audits their sample sizes (both prediction rows and unique wells) at the regime and per-split (`1` Temporal split, `10` Repeated seeds, `5` Spatial clusters) levels, and establishes an explicit **Minimum Sample-Size Policy** and **Fallback Policy** so that no downstream calibration unit is starved of data.

> **Methodological Boundary:** Defining reliability groups and minimum sample-size rules does **not** guarantee conditional coverage within any group. Group-level finite-sample behavior remains subject to split-conformal exchangeability, within-well dependence, spatial shift, and quantile estimation variance (Section 8).

---

## 2. Input Audit

All three Grade A Stage `08.9` prediction-interval CSVs were verified unchanged before and after execution (`sha256_match: true` in `manifest.json`), with `0` `Warm_Cold` mapping mismatches:

| Regime | Relative Path | Rows | Cols | Bytes | SHA-256 |
|---|---|---:|---:|---:|---|
| **Temporal** | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_temporal.csv` | 188 | 35 | 82,805 | `a25ba4c79d180a1dc161744b97b2cdddeaeac05fec1490d641aa176781548dff` |
| **Repeated** | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_repeated.csv` | 7,788 | 35 | 3,369,009 | `4d96b4f5688dee48488611227bc6bb4ea7b1575db7f45501e7a1040c7a5a2ba4` |
| **Spatial** | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_spatial.csv` | 3,844 | 36 | 1,738,311 | `ea5743f7e84f3c25d66e2eae323dcad877b38d37c8928148674fb2f93e9b67b5` |

- **Split structure:** Temporal has `1` split (`N=188`); Repeated has `10` random seeds (`N=7,788` total); Spatial has `5` geographic clusters (`N=3,844` total).
- **Prior-task references:** Bin definitions and empirical motivation are drawn directly from `docs/research_extensions/module_a_task05_staleness_analysis.md` (Task 5) and `docs/research_extensions/module_a_task06_history_analysis.md` (Task 6).
- **Regime separation:** All analyses keep `Temporal`, `Repeated`, and `Spatial` strictly separate, and keep `Warm_Start` (`Num_Previous_Obs >= 1`) strictly separate from `Cold_Start (0)` (`Num_Previous_Obs == 0`).

---

## 3. Candidate Group Definitions

Seven candidate grouping schemes were evaluated across three families (`A1`, `A2`, `A3`), plus the full `5 x 7` Cartesian cross-tabulation:

1. **`A1_Staleness_Fine` (6 groups):** `Cold_Start (0)` + 5 Warm staleness bins: `<=180d`, `(180,365.25]d`, `(365.25,730.5]d`, `(730.5,1095.75]d`, `>1095.75d`.
2. **`A1_Staleness_Coarse` (4 groups):** `Cold_Start (0)` + 3 Warm staleness bins: `<=180d`, `(180,730.5]d`, `>730.5d`.
3. **`A2_Count_Fine` (8 groups):** `Cold_Start (0)` + 7 Warm count bins: `1 (Single_Prior)`, `2-5`, `6-10`, `11-15`, `16-20`, `21-30`, `>30`.
4. **`A2_Count_Coarse_v1` (4 groups):** `Cold_Start (0)` + 3 Warm count bins: `1-15`, `16-30`, `>30`.
5. **`A2_Count_Coarse_v2` (4 groups):** `Cold_Start (0)` + 3 Warm count bins: `1-5`, `6-20`, `>20`.
6. **`A3_Combined_Compact` (4 groups):** `Cold_Start (0)`, `Warm_Standard (<=20)`, `Warm_HighFreq_HighCount (<=180d & >20)`, `Warm_HighCount_Other (>180d & >20)`.
7. **`A3_Combined_2Tier_Warm` (3 groups):** `Cold_Start (0)`, `Warm_Standard (1-20)`, `Warm_HighCount (>20)`.

### Full `5 x 7` Cartesian Sparsity (`task07_cartesian_sparsity.csv`, 108 rows)
Cross-tabulating the 5 Warm staleness bins by the 7 Warm observation-count bins (`35` Warm cells + `Cold_Start`) is **unviable in every regime**:
- **Temporal:** `17` empty cells; `33/35` Warm cells are `Below_Minimum`; `0/35` are `Preferred`.
- **Repeated (10 seeds):** `30/35` Warm cells are `Below_Minimum` in `>=1` seed (`12` empty in `>=1` seed); only `3/35` are `Preferred` in all 10 seeds.
- **Spatial (5 clusters):** `30/35` Warm cells are `Below_Minimum` in `>=1` cluster (`15` empty in `>=1` cluster); only `1/35` is `Preferred` in all 5 clusters.

---

## 4. Per-Regime Sample-Size Analysis

Per-regime and per-split counts are recorded in `task07_candidate_group_sizes.csv` (99 rows) and `task07_per_split_group_sizes.csv` (528 rows), and summarized at the scheme level in `task07_policy_recommendations.csv` (21 rows).

### 4.1 Temporal (`N = 188`, 1 split)
- `Cold_Start (0)`: `8` rows / `8` unique wells (`Cold_Pooled_Fallback`).
- **A1:** `<=180d` has only `19` rows / `19` wells (`Below_Minimum`), and `>1095.75d` has `2` rows / `2` wells (`Below_Minimum`). Both `A1_Staleness_Fine` and `A1_Staleness_Coarse` require fallback.
- **A2:** `A2_Count_Fine` has `6` groups `Below_Minimum` (down to `1` row/`1` well in `6-10` and `11-15`). `A2_Count_Coarse_v1` fails in `1-15` (`11` rows / `9` wells). `A2_Count_Coarse_v2` fails in `1-5` (`9` rows / `7` wells) and `6-20` (`26` rows / `23` wells).
- **A3:** `A3_Combined_Compact` fails in `Warm_HighFreq_HighCount (<=180d & >20)` (`16` rows / `16` wells). **`A3_Combined_2Tier_Warm`** is the **only** scheme where all Warm groups pass in Temporal: `Warm_Standard (1-20)` (`35` rows / `30` wells, `Acceptable`, MAE `1.506`) and `Warm_HighCount (>20)` (`145` rows / `98` wells, `Preferred`, MAE `1.476`).

### 4.2 Repeated (`N = 7,788`, 10 seeds)
- `Cold_Start (0)`: `340` total rows (`34` rows / `34` wells per seed; `Cold_Dedicated_Eligible` in `10/10` seeds, MAE `12.515`).
- **A1:** `A1_Staleness_Fine` fails in `(730.5,1095.75]d` (`10–19` rows, `8–16` wells) and `>1095.75d` (`2–8` rows/wells) across `10/10` seeds. `A1_Staleness_Coarse` still fails in `>730.5d` (`13–27` rows, `10–21` wells) across `10/10` seeds.
- **A2:** `A2_Count_Fine` and `A2_Count_Coarse_v1` fail in `>30` across `10/10` seeds (`32–109` rows, but only `5–11` unique wells `< 15`). **`A2_Count_Coarse_v2`** passes `Minimum` in `10/10` seeds (`1-5`: `147–163` rows / `32–34` wells; `6-20`: `371–426` rows / `28–32` wells; `>20`: `132–264` rows / `17–25` wells).
- **A3:** `A3_Combined_Compact` fails in `Warm_HighFreq_HighCount` in `9/10` seeds (`20–50` rows, `10–15` wells). **`A3_Combined_2Tier_Warm`** passes `10/10` seeds: `Warm_Standard (1-20)` (`519–583` rows / `>=32` wells, `Preferred 10/10`, MAE `3.499`, CQR90 `0.898`) and `Warm_HighCount (>20)` (`132–264` rows / `>=17` wells, `Acceptable/Preferred 10/10`, MAE `4.554`, CQR90 `0.832`).

### 4.3 Spatial (`N = 3,844`, 5 clusters)
- `Cold_Start (0)`: `170` total rows (`27–37` rows/wells per cluster; `Cold_Constrained_95_Tie` in 1 cluster [`n=27`], `Cold_Dedicated_Eligible` in 4 clusters, MAE `18.101`).
- **A1:** `A1_Staleness_Fine` fails in `(730.5,1095.75]d` (`7–25` rows, `6–15` wells) and `>1095.75d` (`1–6` rows/wells) in `5/5` clusters. `A1_Staleness_Coarse` fails in `>730.5d` (`11–26` rows, `7–17` wells) in `5/5` clusters.
- **A2:** `A2_Count_Fine` fails in `1 (Single_Prior)` (`26–37` rows/wells, `1/5` clusters `< 30`) and `>30` (`4–137` rows, `4–11` wells, `5/5` clusters). `A2_Count_Coarse_v1` fails in `>30` (`4–11` wells, `5/5` clusters). **`A2_Count_Coarse_v2`** passes `Minimum` in `5/5` clusters (`1-5`: `126–175` rows / `26–37` wells; `6-20`: `343–445` rows / `25–33` wells; `>20`: `96–263` rows / `19–25` wells).
- **A3:** `A3_Combined_Compact` fails in `Warm_HighFreq_HighCount` in `4/5` clusters (`9–56` rows, `8–20` wells). **`A3_Combined_2Tier_Warm`** passes `5/5` clusters: `Warm_Standard (1-20)` (`469–619` rows / `>=26` wells, `Preferred 5/5`, MAE `4.172`, CQR90 `0.794`) and `Warm_HighCount (>20)` (`96–263` rows / `>=19` wells, `Acceptable/Preferred 5/5`, MAE `5.355`, CQR90 `0.718`).

---

## 5. Unique-Well Analysis

A central finding of Task 7 is that **row count alone overstates effective sample size** in `Warm_Start`:
- In `Repeated` `>30` (`A2_Count_Fine` / `A2_Count_Coarse_v1`), a single seed can have `32–109` prediction rows, yet those rows come from only **`5–11` unique wells**.
- Similarly, in `Spatial` `>30`, `137` rows can come from only `11` unique wells (and as few as `4` rows / `4` wells in the smallest cluster).
- Because repeated observations from the same well are temporally and physically correlated, `N_rows` is not the number of independent calibration units. Requiring **both** a minimum row count and a minimum unique-well count prevents a handful of heavily sampled wells from dominating a conformal quantile.

---

## 6. Minimum Sample-Size Policy

The following explicit policy was applied to every calibration/evaluation unit (`task07_policy_recommendations.csv`, `manifest.json`):

### Warm_Start Rules
- **`Preferred`:** `n_rows >= 50` **AND** `n_unique_wells >= 25`
- **`Acceptable` (Minimum):** `n_rows >= 30` **AND** `n_unique_wells >= 15` (when not `Preferred`)
- **`Below_Minimum`:** `n_rows < 30` **OR** `n_unique_wells < 15`

### Explicit `Cold_Start (0)` Rules (`1` row per well)
- **`Cold_Dedicated_Eligible`:** `n_rows >= 30` **AND** `n_unique_wells >= 30`
- **`Cold_Constrained_95_Tie`:** `15 <= n_rows < 30` (matches Stage `08.9` `n_cold >= 15` floor; finite-sample `Q90 == Q95` tie occurs when `n <= 28`)
- **`Cold_Pooled_Fallback`:** `n_rows < 15` (matches Stage `08.9` pooled fallback; triggered in Temporal `n = 8`)

**Statistical Reasoning:** At nominal `90%` coverage (`alpha = 0.10`), split-conformal quantile estimation requires `n >= 29` just to avoid degenerate `100%` / `Q95` ties, and `>= 30` rows with `>= 15` unique wells provides a minimal buffer against single-well leverage and extreme quantile variance.

---

## 7. Fallback Policy

When any group is classified `Below_Minimum` at the per-split level:
1. **`Merge_Adjacent`:** Merge the sparse bin with its adjacent neighbor along the same ordinal axis (e.g., `<=180d` into `<=365.25d` or `<=730.5d`; `>30` into `>20` or `>15`; `Warm_HighFreq_HighCount` into `Warm_HighCount (>20)`), **provided** the merged group satisfies `Acceptable` (`>= 30` rows and `>= 15` unique wells).
2. **`Global_Warm_Fallback`:** If merging adjacent bins still fails `Acceptable`, fall back to the regime/split-level global `Warm_Start` calibration.
3. **`Cold_Pooled_Fallback`:** For `Cold_Start (0)` with `n < 15` (Temporal `n = 8`), fall back to the Stage `08.9` pooled calibration rather than estimating an unstable dedicated cold quantile.

---

## 8. Statistical Limitations

1. **Split-conformal exchangeability:** Finite-sample marginal coverage guarantees require exchangeability between calibration and test points, which is violated under temporal drift (`Temporal`) and geographic domain shift (`Spatial`).
2. **Repeated-well dependence:** Multiple rows per well in `Warm_Start` are positively correlated; effective sample size lies between `n_unique_wells` and `n_rows`.
3. **Spatial clustering & distribution shift:** Held-out geographic clusters (`Spatial`) exhibit systematic shift (`Cold_Start` MAE `18.101`, `Warm_HighCount (>20)` CQR90 `0.718`), which grouping alone cannot eliminate.
4. **Small-sample quantile instability:** Groups near `n = 30` or `15 <= n < 30` (`Cold_Constrained_95_Tie`) experience discrete quantile jumps and high coverage variance.
5. **No guaranteed conditional coverage:** Stratifying into reliability groups organizes *where* calibration is applied, but does not mathematically guarantee `90%` conditional coverage within every subgroup.

---

## 9. Recommended Grouping Framework for Tasks 8–11

- **Primary Cross-Regime Policy (`A3_Combined_2Tier_Warm`):**
  - `Cold_Start (0)` (isolated under `>= 30 / >= 15 / < 15` fallback hierarchy)
  - `Warm_Standard (1-20)`
  - `Warm_HighCount (>20)`
  - **Rationale:** This is the **only** candidate scheme achieving `Zero_Fallback` (`100%` of Warm groups satisfy `>= 30` rows and `>= 15` unique wells) across **every split in all three regimes** (`Temporal`, `Repeated`, `Spatial`).
- **Secondary Repeated/Spatial-Only Policy (`A2_Count_Coarse_v2`):**
  - `Cold_Start (0)`, `1-5`, `6-20`, `>20`
  - **Rationale:** Satisfies `Minimum` in `10/10` Repeated seeds and `5/5` Spatial clusters, but fails in Temporal (`1-5`: `9` rows/`7` wells; `6-20`: `26` rows/`23` wells). Use only for Repeated/Spatial-specific analyses where Temporal parity is not required.
- **A0 / A1 / A2 / A3 Mapping for Tasks 8–11:** Use `A0` (existing `Warm_Start` / `Cold_Start` baseline), `A1` (`A1_Staleness_Coarse` with mandatory `Merge_Adjacent` / `Global_Warm_Fallback` on `>730.5d` and Temporal `<=180d`), `A2` (`A2_Count_Coarse_v2`), and `A3` (`A3_Combined_2Tier_Warm`).

---

## 10. Reproducibility and Integrity Evidence

- **Script:** `src/extensions/module_a_reliability/task07_reliability_groups.py` (executed under `.venv\Scripts\python.exe`, Python `3.13.7`, `numpy 2.5.2`, `pandas 3.0.5`).
- **Outputs (`data/processed/advanced_ml/extensions/module_a_reliability/task07_reliability_groups/`):**
  - `task07_candidate_group_sizes.csv` — `99` rows, `22` cols, `21,086` B, SHA-256 `3cb978ac5dbd56bb1f00a54d1f77000abfc39b9dce8fec9e3998f66bcbc4aa2e`
  - `task07_per_split_group_sizes.csv` — `528` rows, `8` cols, `44,357` B, SHA-256 `0f1e2acdfec946de8b8928bdb2463dee5589766afff489a9ecd6763d9917cb21`
  - `task07_cartesian_sparsity.csv` — `108` rows, `13` cols, `10,669` B, SHA-256 `431db6d5b442699f555efd87f2e05a55f3c8f2c910c96bffc83784e5347f018e`
  - `task07_policy_recommendations.csv` — `21` rows, `11` cols, `2,141` B, SHA-256 `f5605c0328a4f0b9684b0bf4924be649dabeeae2c6640b9f39efd3ea933a2113`
  - `manifest.json` — full input/output SHA-256 manifest (`sha256_match: true` for all 3 frozen `08.9` inputs).
- **Frozen Baseline Integrity:** Zero frozen baseline, Task 5, or Task 6 files were modified.

---

## 11. Independent Final Audit

### 11.1 Complete `A3_Combined_2Tier_Warm` Per-Split Counts (`A3_DIRECT_MISMATCHES = 0`)
*(Note: Counts below are verified directly on the persisted Grade A `08.9` **evaluation/test splits**; `D_cal` calibration splits are not persisted in `08.9` and must be checked identically in Tasks 8–11.)*

- **Temporal (`Temporal_2023_2024`)**: `Cold_Start (0)`: `8` rows / `8` wells (`Cold_Pooled_Fallback`); `Warm_Standard (1-20)`: `35` rows / `30` wells (`Acceptable`, meets both); `Warm_HighCount (>20)`: `145` rows / `98` wells (`Preferred`, meets both).
- **Repeated (10 Seeds)**:
  - `Cold_Start (0)`: `34` rows / `34` wells in all 10 seeds (`Cold_Dedicated_Eligible`).
  - `Warm_Standard (1-20)`: `Seed_101` (`519 / 32`), `Seed_202` (`566 / 33`), `Seed_303` (`581 / 34`), `Seed_404` (`568 / 32`), `Seed_42` (`583 / 34`), `Seed_505` (`556 / 34`), `Seed_606` (`557 / 34`), `Seed_707` (`577 / 32`), `Seed_808` (`556 / 32`), `Seed_909` (`539 / 34`) — **10/10 `Preferred`**, meets both.
  - `Warm_HighCount (>20)`: `Seed_101` (`132 / 17`), `Seed_202` (`151 / 17`), `Seed_303` (`215 / 19`), `Seed_404` (`139 / 21`), `Seed_42` (`166 / 22`), `Seed_505` (`264 / 23`), `Seed_606` (`195 / 23`), `Seed_707` (`256 / 25`, `Preferred`), `Seed_808` (`189 / 21`), `Seed_909` (`139 / 21`) — **9/10 `Acceptable`, 1/10 `Preferred`**, meets both in 10/10 seeds.
- **Spatial (5 Clusters)**:
  - `Cold_Start (0)`: `Cluster_0` (`33 / 33`, `Cold_Dedicated_Eligible`), `Cluster_1` (`27 / 27`, `Cold_Constrained_95_Tie`), `Cluster_2` (`36 / 36`, `Cold_Dedicated_Eligible`), `Cluster_3` (`37 / 37`, `Cold_Dedicated_Eligible`), `Cluster_4` (`37 / 37`, `Cold_Dedicated_Eligible`).
  - `Warm_Standard (1-20)`: `Cluster_0` (`519 / 31`), `Cluster_1` (`469 / 26`), `Cluster_2` (`619 / 36`), `Cluster_3` (`613 / 37`), `Cluster_4` (`583 / 35`) — **5/5 `Preferred`**, meets both.
  - `Warm_HighCount (>20)`: `Cluster_0` (`96 / 21`, `Acceptable`), `Cluster_1` (`263 / 19`, `Acceptable`), `Cluster_2` (`205 / 22`, `Acceptable`), `Cluster_3` (`156 / 25`, `Preferred`), `Cluster_4` (`151 / 20`, `Acceptable`) — **5/5 meets both**.

### 11.2 Statistical Rationale, Dependence & Fallback Summary
- **Operational vs. Guaranteed Coverage**: `30/15` (Minimum) and `50/25` (Preferred) are operational stability thresholds to prevent extreme finite-sample conformal quantile instability; they do **not** guarantee conditional coverage. Under the split-conformal finite-sample order-statistic rule $k = \min(n, \lceil (n+1)(1-\alpha) \rceil)$ (1-indexed), for $n=20$ the $90\%$ ($\alpha=0.10$) index is $\lceil 21 \times 0.90 \rceil = 19$ ($x_{(19)}$) and the $95\%$ ($\alpha=0.05$) index is $\lceil 21 \times 0.95 \rceil = 20$ ($x_{(20)}$). Equal numerical quantiles (`Q90 == Q95`) occur when selected calibration scores are tied or when the implemented quantile procedure/cap produces equal values; empirically in `08.9` (`conformal_calibration_summary.csv`), `Q90_Cold == Q95_Cold` was observed in `14/15` splits (`Cal_Cold_Obs <= 28`) and differed in `Cluster_1` (`Cal_Cold_Obs = 29`).
- **Dependence**: Repeated observations from the same well are temporally autocorrelated, and spatial clusters share hydrogeologic/climatic structure; therefore, unique wells are not strictly independent units, and future cluster- or well-level conformal extensions may be required if row-level exchangeability fails.
- **Fallback**: `Below_Minimum` groups (`<30` rows or `<15` wells) trigger `Merge_Adjacent` within the same regime, then `Global_Warm_Fallback` (for Warm) or `Cold_Pooled_Fallback` (for Cold `<15`), never merging across Temporal, Repeated, or Spatial regimes.

### 11.3 Candidate-Group Arithmetic & Integrity
- Verified exact row counts: `task07_candidate_group_sizes.csv` (`99` rows), `task07_per_split_group_sizes.csv` (`528` rows), `task07_cartesian_sparsity.csv` (`108` rows), `task07_policy_recommendations.csv` (`21` rows).
- All 4 CSVs match `manifest.json` (`95f185fd...`), `task07_reliability_groups.py` (`33d9fc8d...`), and all 3 Grade A `08.9` input SHA-256s (`a25ba4c7...`, `4d96b4f5...`, `ea5743f7...`) remain unchanged.

---

## 12. Narrowly Scoped Correction & Failed Verification Log

- **Section 11.2 Correction**: Clarified that $n \le 28$ is an empirical observation in `08.9` (`conformal_calibration_summary.csv`), not a universal mathematical condition for `Q90 == Q95` equality; added the finite-sample order-statistic example for $n=20$ ($k_{90}=19$, $k_{95}=20$).
- **Exact Causes of the Three Failed Task 7 Verification Attempts (Exit Code 1)**:
  1. **Attempt 1**: PowerShell `ParserError: ExpressionsMustBeFirstInPipeline` caused by `\"` inside PowerShell double quotes in `print(f\"...\")`.
  2. **Attempt 2**: `KeyError: 'Scheme'` on `task07_per_split_group_sizes.csv` (actual column name: `Scheme_ID`).
  3. **Attempt 3**: `KeyError: 'Group'` on `task07_per_split_group_sizes.csv` (actual column name: `Group_Label`).
  *(Attempt 4 exited with code 0 and verified `A3_DIRECT_MISMATCHES = 0`.)*
