# G6 Step 3.1.1: Read-Only Audit of Step 3.1 Backend Integration Specification

## Executive Verdict
- **Classification**: **`REQUIRES REVISION`**
- **Scope**: Strictly read-only audit of `docs/research_extensions/g6_integration/g6_step3_1_backend_integration_specification.md` (`5a3564ab83f430e4c96e739a908b8cdd3f47cdc7495cb424f3dae01eb2ef5079`) and `docs/research_extensions/g6_integration/g6_step3_1_api_artifact_mapping.csv` (`0aeb45f6a1ecfbd3242d533b6e13d6acbb1787d20982f415a49f1273069537c6`). No application code, research CSVs, existing reports, Git state, or external backup were modified; Step 3.2 has **not** started.
- **Summary of Blockers Requiring Revision Before Step 3.2**:
  1. **Fabricated JSON Example in `/api/v1/monitoring-priority`**: Step 3.1 Section 6 mixes well `402107099262000` (actually Rank `151`, staleness `87`d, prior obs `41`, score `0.183230` on `2023-01-01`) with `stalenessDays: 8286` (from Rank `1` well `402756099270601`) and invented values `priorObsCount: 2`, `rHistDeficit: 0.96`, `priorityScore: 0.98`.
  2. **Non-Authoritative Primary Ranking Artifact Mapped in Module B**: Step 3.1 mapped `task20_component_scores.csv` (`969` rows, **no `Regime` column**) instead of the authoritative full-ranking artifact `task20_full_rankings.csv` (`2,907` rows = `3 regimes × 969`).
  3. **Misdiagnosed Step 2A Hash Discrepancy**: Step 3.1 attributed the SHA-256 mismatch on two Step 2A markdown files to `"post-write Windows line-ending/trailing-byte serialization"`. Byte-level verification proves **zero CRLF** (`crlf=0`) and **exclusively 1 trailing LF byte (`0x0a`) appended at EOF**.
  4. **Contract & Mapping Precision Gaps**: Omitted `n_inf` / `n_finite` on `conditioningGroups` and `warmColdSummary`, omitted `A0`-empty behavior in `conditioningGroups`, omitted `regime` parameter specification on `/api/v1/monitoring-priority`, omitted pagination/windowing rules, omitted HTTP `503` missing-artifact behavior, and omitted the 6 IEEE-754 tie-break sensitivity rows requiring precomputed CSV serving rather than CSV re-sorting.

---

## 1. Recovery & Step 2A Hash Discrepancy Audit

Inspected `g6_recovery_manifest.json`, `g6_step2a_safety_backup_manifest.json`, `g6_step2a_remote_sync_audit.md`, `g6_step2a_merge_readiness.md`, and Antigravity recovery source `step_index=1284` in `transcript_full.jsonl`:

| Artifact | Recorded SHA-256 (`g6_recovery_manifest.json`) | Recorded Bytes | Current Disk SHA-256 | Current Bytes | Line Endings | Byte Difference | Normalized Text Identical? |
|---|---|---:|---|---:|---|---|---|
| `g6_step2a_remote_sync_audit.md` | `0edd19bcde321e77db6fd3b19edce20e4d51c23f055d0ee2112b9e14ae647d5d` | `1,770` | `8903942e21ed71b4643eb698b37866cae91df37f516f1ee4d8f9c8217f477138` | `1,771` | `LF` only (`crlf=0`, `lf_only=26`, `cr_only=0`) | Exclusively `+1` trailing `\n` (`0x0a`) at EOF (`disk[:-1] == orig_utf8` is `True`) | **Yes** (`True`) |
| `g6_step2a_merge_readiness.md` | `14459ecb2cbab9e5cb211b3485491b9dcffc0ab259816397b6e162f454d2e387` | `1,688` | `43e7540a10db08a38f29a3bbe92143201ad1b69e746531cf85eb0871f04727e9` | `1,689` | `LF` only (`crlf=0`, `lf_only=19`, `cr_only=0`) | Exclusively `+1` trailing `\n` (`0x0a`) at EOF (`disk[:-1] == orig_utf8` is `True`) | **Yes** (`True`) |
| `g6_step2a_safety_backup_manifest.json` | `a2103a9190befaad51476c4759995410a888a0514e5e80effaf9acbbd861de55` | `232,697` | `a2103a9190befaad51476c4759995410a888a0514e5e80effaf9acbbd861de55` | `232,697` | `CRLF` (`3,175`) | Exact match (`0` diff) | **Yes** |
| `g6_recovery_manifest.json` | `81078770f91e29e9b665d74aade75fbc8d9cbe928d78ea6a78ef5b2694a7c66f` | `1,063` | `81078770f91e29e9b665d74aade75fbc8d9cbe928d78ea6a78ef5b2694a7c66f` | `1,063` | `CRLF` (`27`) | Exact match (`0` diff) | **Yes** |

- **Conclusion**: Textual integrity of both Step 2A reports is 100% preserved. The hash change is **not** CRLF conversion; it is strictly 1 trailing `0x0a` (`\n`) byte appended at EOF. All `395 / 395` Member 4 original files remain unchanged (`mismatches=0`).

---

## 2. Module A Artifact Audit (`GET /api/v1/reliability`)

### 2.1 File Inventory, Schemas, Nulls & Duplicate Keys

| Artifact Path (under `data/processed/advanced_ml/extensions/module_a_reliability/`) | SHA-256 | Shape (`rows × cols`) | Aggregation Keys & Duplicates | Missing Values (`NaN`) | Supported Filter Values Present |
|---|---|---|---|---|---|
| `task13_final_assessment/task13_regime_reliability_summary.csv` | `5eb51407d2305cc1be5938e46d6fe4a8883a1dce4919ddc40933e87cfdef200f` | `96 × 33` | `(Approach, Method, Level, Regime)` -> `0` duplicates | `Std_PICP`: `32` nulls (all `Temporal_Holdout`, where `Splits = 1`); all other `32` cols have `0` nulls, `0` `Inf` | `Regime`: `[Repeated_Grouped_Well, Spatial_Cluster, Temporal_Holdout]`; `Approach`: `[A0, A1, A2, A3]`; `Method`: `[CQR_Hist, CQR_Std, SplitConf_Hist, SplitConf_Std]`; `Level`: `[90, 95]` |
| `task13_final_assessment/task13_warm_cold_reliability_summary.csv` | `17d6221bf5ddfc670324a38877efd5d9f1bf22fbe58b5b195e11a32f94b3d3eb` | `192 × 29` | `(Approach, Method, Level, Regime, Cohort)` -> `0` duplicates | `14` nulls in each of `12` width/exceedance/score cols (`Mean_Exceedance`..`MaxWidth`); **all `14` occur where `n_finite = 0` (`n_inf = N = 8`)** in `Temporal_Holdout` `Cold_Start` (`SplitConf_Std` across A0–A3 & `CQR_Std` across A1–A3 at levels `90`/`95`) | Same `Regime`, `Approach`, `Method`, `Level`, plus `Cohort`: `[Cold_Start, Warm_Start]` |
| `task12_calibration_evaluation/task12_metrics_by_conditioning_group.csv` | `79475e890fd3d21502396e055550d42f408b8059e423799e0f4c6bfdbc18993f` | `416 × 29` | `(Approach, Method, Level, Regime, Group)` -> `0` duplicates | `12` nulls in each of the same `12` cols (`Mean_Exceedance`..`MaxWidth`) where `n_finite = 0` (`Temporal_Holdout` `Cold_Start` groups for `SplitConf_Std` & `CQR_Std`) | Same `Regime`, `Method`, `Level`; **`Approach`: `[A1, A2, A3]` ONLY (no `A0`)**; `17` unique `Group` strings across A1 (`<=180d`, `(180,730.5]d`, `>730.5d`, `Cold_Start`), A2 (`1-5`, `6-20`, `>20`, `Cold_Start`), A3 (`4×3 + Cold_Start x 0 (Cold_Start)`) |
| `task13_final_assessment/task13_limitations_register.csv` | `c70a82a6c61eecf0a7a6f2b0e9be2809fc5214ad93f4edc2ffc8d0ec271ddbd1` | `4 × 2` | `None` (`Category`, `Limitation`) | `0` nulls | `Category`: `[Data, Methodological, Reproducibility]` |

### 2.2 Complete Column Inventories & Field Classifications
- **`task13_regime_reliability_summary.csv` (33 cols)**:
  - *Descriptive / Key Dimensions*: `Approach` (`str`), `Method` (`str`), `Level` (`int64`), `Regime` (`str`), `Nominal` (`float64`, `0.90`/`0.95`), `Splits` (`int64`: `1`, `5`, `10`).
  - *Empirical Counts*: `Wells` (`int64`), `N` (`int64`), `n_finite` (`int64`), `n_inf` (`int64`), `Lower_Miss_Count` (`int64`), `Upper_Miss_Count` (`int64`), `Splits_Below_Nominal` (`int64`).
  - *Derived Evaluation Metrics*: `PICP`, `Coverage_Error`, `Coverage_Diff_pp`, `Lower_Miss_Rate`, `Upper_Miss_Rate`, `Mean_Exceedance`, `Median_Exceedance`, `P90_Exceedance`, `Mean_Interval_Score`, `Median_Interval_Score`, `MPIW`, `MedWidth`, `StdWidth`, `P25Width`, `P75Width`, `P90Width`, `MaxWidth`, `Min_PICP`, `Max_PICP`, `Std_PICP` (all `float64`).
- **`task13_warm_cold_reliability_summary.csv` (29 cols)** & **`task12_metrics_by_conditioning_group.csv` (29 cols)**: Identical metric columns minus the 5 split-dispersion columns (`Splits`, `Min_PICP`, `Max_PICP`, `Std_PICP`, `Splits_Below_Nominal`), replacing them with `Cohort` (Task 13) or `Group` (Task 12).
- **`task13_limitations_register.csv` (2 cols)**: `Category` (`str`, descriptive), `Limitation` (`str`, descriptive).

### 2.3 Verification of Filter Dimensions, Compatibility & Authoritativeness
- **`regime`, `approach`, `method`, `level` are genuine filter dimensions** present across Tasks 12 and 13, with exact valid enums:
  - `regime`: `Temporal_Holdout`, `Repeated_Grouped_Well`, `Spatial_Cluster`
  - `approach`: `A0`, `A1`, `A2`, `A3` (note: `A0` legitimately returns `[]` for `conditioningGroups`)
  - `method`: `SplitConf_Hist`, `SplitConf_Std`, `CQR_Hist`, `CQR_Std`
  - `level`: `90`, `95`
- **Aggregation Separation**: `regimeSummary` (regime-pooled), `warmColdSummary` (regime × cohort), and `conditioningGroups` (regime × conditioning bin) **must remain separate arrays** in the JSON response; never average across `N`, `Regime`, or `Cohort`.
- **Authoritative Mapping**: `task13_regime_reliability_summary.csv` is authoritative for `regimeSummary`; `task13_warm_cold_reliability_summary.csv` is authoritative for `warmColdSummary`; `task12_metrics_by_conditioning_group.csv` is authoritative for `conditioningGroups`; `task13_limitations_register.csv` is authoritative for `limitations`. **Requirement for Step 3.1**: `g6_step3_1_api_artifact_mapping.csv` must add `n_finite`, `n_inf`, `Nominal`, `Coverage_Diff_pp` across all three metric arrays so `MPIW: null` (`n_finite == 0`) is self-explanatory.

---

## 3. Module B Artifact Audit (`GET /api/v1/monitoring-priority`)

### 3.1 Task 15, Task 16, Task 19, Task 20 & Task 22 Artifact Inventory

| File (under `data/processed/advanced_ml/extensions/module_b_monitoring/`) | SHA-256 | Shape | Granularity & Keys | Nulls | Authoritative API Role |
|---|---|---|---|---:|---|
| `task20_aquasense_priority/task20_full_rankings.csv` | `03f96bdc6f0e23c0a1f37763c3a0b89da424a531a2539d2439eed764cf8435a4` | `2,907 × 9` | Full rankings (`Regime, Decision_Date, Rank, CSD_ID`), `3 regimes × 969` | `0` | **Primary ranking source** (omitted from Step 3.1 mapping!) |
| `task20_aquasense_priority/task20_component_scores.csv` | `be4fe5537baeac2de703ef59809d9c195795ba81fcfdf6e25f412aa614af5b28` | `969 × 8` | Regime-agnostic scores (`Decision_Date, CSD_ID`) across 6 dates (`161, 161, 161, 162, 162, 162`) | `0` | Cross-check only (lacks `Regime` column; identical scores per date) |
| `task20_aquasense_priority/task20_decision_time_features.csv` | `f97c809f3d04b4a17c5dedf2b5528be677e56b6b8741506391e855f4a27db197` | `969 × 5` | Pre-`t_d` raw features (`Decision_Date, CSD_ID, Last_Observation_Date, Staleness_At_td, Prior_Obs_Count_At_td`) | `0` | Optional metadata (`Last_Observation_Date` proves `< t_d`) |
| `task20_aquasense_priority/task20_priority_selections.csv` | `3b58c29cb0e1f023158460d7b0b5a3d4cf3d3e2e5964c21b4a63cf4a31af3de77` | `1,728 × 8` | Top-`K` selected wells (`3 regimes × 6 dates × (16+32+48) = 1,728`) | `0` | Authoritative `K=16, 32, 48` selection flags |
| `task20_aquasense_priority/task20_selection_summary.csv` | `cd3db0e47a4ce2145e1dbcb8137e3857d84c2596426f1476f9eb39aab6cd5084` | `54 × 8` | Combination summaries (`3 × 6 × 3`) | `0` | Optional summary metadata |
| `task22_budget_response/task22_overall_budget_summary.csv` | `617d5c393ec9d01a64e1488d6044a3d132b4539709836e5b10b519381debdad4` | `9 × 8` | Pooled strategy × `K` (`16, 32, 48`) metrics | `0` | Authoritative overall budget summary (`3` feasible strategies) |
| `task22_budget_response/task22_regimewise_budget_summary.csv` | `a4b9b067c4157124d634214a69fd31e5d91a93ec821f51080147be779c643324` | `27 × 9` | Strategy × `Regime` × `K` metrics | `0` | Recommended when `regime` filter is supplied |
| `task19_widest_interval/task19_interval_feasibility_audit.csv` | `31be31cef313dd096645c2585f1b6dab7f624c7a12347d861050cd6ca921017b` | `18 × 12` | All `18` `Regime × Decision_Date` feasibility audits (`0` feasible) | `0` | Authoritative proof of `Task 19` blocked status |

### 3.2 Policy, Formula, Parity & Tie-Break Verification
- **Eligible Well Counts per Date**: `2018-01-01`: `161`, `2019-01-01`: `161`, `2020-01-01`: `161`, `2021-01-01`: `162`, `2022-01-01`: `162`, `2023-01-01`: `162` (sum = `969`; `× 3` regimes = `2,907` rows).
- **Budget Values (`K`)**: `16, 32, 48` (`task15_final_configuration.csv` standardizes `K_d = 16, 32, 48`; note `task15_visit_budget_analysis.csv` shows `int(round(0.3 * 162)) = 49` theoretically, while Tasks 17–22 consistently enforce fixed `K = 48`).
- **Component vs Full-Ranking Parity**: `0` mismatches between `task20_component_scores.csv` and each of the `3` regimes in `task20_full_rankings.csv`. All `3` regimes in `task20_full_rankings.csv` have identical eligible-well rankings (verified `True`).
- **Selections Parity**: `0` mismatches between `task20_priority_selections.csv` (`1,728` rows) and `Rank <= K` slices of `task20_full_rankings.csv`.
- **Formula & Normalization Parity**: Across all `2,907` rows, `max |AquaSense_Priority_Score - (0.5 * R_stale + 0.5 * R_hist_deficit)| = 1.110e-16`, and `(average_rank - 1) / (n - 1)` recomputation produces `0` mismatches across all `18` `Regime × Decision_Date` slices.
- **Critical Finding — Floating-Point Tie-Break Sensitivity (Precomputed vs Recomputed)**:
  - Independent re-sorting of `task20_full_rankings.csv` from serialized CSV floats using `(Score DESC, Staleness_At_td DESC, Prior_Obs_Count_At_td ASC, CSD_ID ASC)` differs on **`6` rows (`2` per regime)** due to 1-ULP IEEE-754 binary64 arithmetic prior to CSV serialization:
    1. `2018-01-01` Ranks `5` & `6`: Well `403540099260002` (`R_stale=0.95625`, `R_hist_deficit=0.99375`, `0.5*a+0.5*b = 0.9750000000000001` in IEEE-754, serialized in CSV as `0.975`, Staleness `4282`) ranked `#5` ahead of `403453099322801` (`0.5*0.98125 + 0.5*0.96875 = 0.975`, Staleness `6082`) at `#6`. Both are inside `K=16`.
    2. `2023-01-01` Ranks `119`–`121`: Wells `403928099371801` and `404007099351901` (`0.5*a+0.5*b = 0.30745341614906835`, serialized as `0.3074534161490683`, Staleness `233`) ranked `#119–120` ahead of `402906099342201` (`0.3074534161490683`, Staleness `265`) at `#121`.
  - **Architectural Decision**: The API **MUST serve the verified precomputed `task20_full_rankings.csv` ordered by persisted `Rank ASC`** (not recomputed or re-sorted from CSV floats), preserving exact reproducibility with `task20_priority_selections.csv` and Tasks 21–22.
- **Task 19 Status**: Confirmed blocked across all `18/18` `Regime × Decision_Date` pairs (`BLOCKED_POST_TD_LEAKAGE` on 17 pairs; `BLOCKED_FUTURE_TIMESTAMP` on `Temporal_Holdout 2023-01-01` covering only `109/162` eligible wells) and excluded from `task22_overall_budget_summary.csv`.

### 3.3 Scientific & Data-Leakage Safeguards
- **Verified Strictly Pre-`t_d` Inputs (`0` violations in `task20_decision_time_features.csv`)**: `Last_Observation_Date < Decision_Date`, `Staleness_At_td = (t_d - Last_Observation_Date).days`, `Prior_Obs_Count_At_td = nunique(DateMsr < t_d)` per `CSD_ID`.
- **Prohibited Ranking Inputs (Must NEVER enter ranking or filtering)**:
  - Future observations (`DateMsr >= t_d`) and outcome-window targets (`Observed_WatLevel_Future`, `Post_Obs_Wells_365d`, `Unique_Events_Captured`, `Evaluability_Rate_Pct`).
  - Full-span summary columns from `groundwater_irregular_observation_features.csv` computed across `2000–2024`: `WatLevel`, `Historical_Mean`, `Historical_Std`, `Historical_Min`, `Historical_Max`, `Observation_Density`, `Long_Gap_Flag`, `Very_Long_Gap_Flag`, `Temporal_Split`, `Well_Group`.
  - Model residuals, `Absolute_Error`, and Module A `Conformal_Interval_Width` (`task16_candidate_feature_audit.csv`: `Pre_td_Safe = False`).

---

## 4. Verified API Contracts (Concrete Records from CSVs)

### 4.1 `GET /api/v1/reliability`
- **Query Parameters (All Optional)**: `regime` (`Temporal_Holdout` | `Repeated_Grouped_Well` | `Spatial_Cluster`), `approach` (`A0` | `A1` | `A2` | `A3`), `method` (`SplitConf_Hist` | `SplitConf_Std` | `CQR_Hist` | `CQR_Std`), `level` (`90` | `95`).
- **Required Top-Level Fields**: `status`, `disclaimer`, `thresholds`, `filtersApplied`, `regimeSummary`, `warmColdSummary`, `conditioningGroups`, `limitations`.
- **Pagination**: Not required (`<= 96`, `<= 192`, `<= 416`, and `4` rows maximum).
- **Error & Empty Behavior**: Invalid enum -> HTTP `400`; `approach=A0` -> HTTP `200` with populated `regimeSummary`/`warmColdSummary` and `conditioningGroups: []`; missing/corrupt CSV artifact -> HTTP `503` (never synthesize fallback numbers); `NaN`/`Inf` -> JSON `null` (`_clean_float`).
- **Concrete Verified JSON Example (`regime=Spatial_Cluster&approach=A3&method=SplitConf_Std&level=90`)**:
```json
{
  "status": "ok",
  "disclaimer": "Empirical historical conformal metrics across dependent splits; not guaranteed future or conditional coverage.",
  "thresholds": {
    "preferred": ">=50 rows and >=25 wells",
    "acceptable": ">=30 rows and >=15 wells"
  },
  "filtersApplied": {
    "regime": "Spatial_Cluster",
    "approach": "A3",
    "method": "SplitConf_Std",
    "level": 90
  },
  "regimeSummary": [
    {
      "approach": "A3",
      "method": "SplitConf_Std",
      "level": 90,
      "regime": "Spatial_Cluster",
      "wells": 170,
      "n": 3844,
      "nominal": 0.9,
      "picp": 0.7926638917793964,
      "mpiw": 18.93715841527536,
      "meanIntervalScore": 45.12216664271598,
      "nFinite": 3844,
      "nInf": 0,
      "splits": 5,
      "minPicp": 0.4782608695652174,
      "maxPicp": 0.9913151364764268,
      "stdPicp": 0.22094710704172
    }
  ],
  "warmColdSummary": [
    {
      "approach": "A3",
      "method": "SplitConf_Std",
      "level": 90,
      "regime": "Spatial_Cluster",
      "cohort": "Cold_Start",
      "wells": 170,
      "n": 170,
      "picp": 0.8823529411764706,
      "mpiw": 108.28813071172378,
      "nFinite": 170,
      "nInf": 0
    },
    {
      "approach": "A3",
      "method": "SplitConf_Std",
      "level": 90,
      "regime": "Spatial_Cluster",
      "cohort": "Warm_Start",
      "wells": 165,
      "n": 3674,
      "picp": 0.7885138813282526,
      "mpiw": 14.802791161493042,
      "nFinite": 3674,
      "nInf": 0
    }
  ],
  "conditioningGroups": [
    {
      "approach": "A3",
      "method": "SplitConf_Std",
      "level": 90,
      "regime": "Spatial_Cluster",
      "group": "(180,730.5]d x 1-5",
      "wells": 165,
      "n": 555,
      "picp": 0.8306306306306306,
      "mpiw": 14.904435033849769,
      "nFinite": 555,
      "nInf": 0
    }
  ],
  "limitations": [
    {
      "category": "Data",
      "limitation": "No DEM or remote-sensing modalities; NASA POWER date-range constraints; 3,844 rows / 170 wells."
    }
  ]
}
```

### 4.2 `GET /api/v1/monitoring-priority`
- **Query Parameters**:
  - `decision_date: str = "2023-01-01"` (valid: `["2018-01-01", "2019-01-01", "2020-01-01", "2021-01-01", "2022-01-01", "2023-01-01"]`; invalid format/date -> HTTP `400`).
  - `regime: str = "Temporal_Holdout"` (valid: `["Temporal_Holdout", "Repeated_Grouped_Well", "Spatial_Cluster"]`; invalid -> HTTP `400`).
  - `budget_k: Optional[int] = None` (valid: `16 | 32 | 48`; flags/orders top-`K` without suppressing full ranking unless `selected_only=true`; invalid -> HTTP `400`).
  - `well_id: Optional[str] = None` (exact `CSD_ID` string match; if not in eligible pool at `decision_date` -> HTTP `404`).
  - `limit: Optional[int] = None`, `offset: int = 0` (optional pagination over the `161–162` eligible wells per date; defaults to returning all `161–162` rows).
- **Missing-Artifact Behavior**: HTTP `503` if `task20_full_rankings.csv`, `task20_priority_selections.csv`, or `task22_overall_budget_summary.csv` is unreadable.
- **Concrete Verified JSON Example (`decision_date=2023-01-01&regime=Temporal_Holdout`, showing Rank 1 from `task20_full_rankings.csv` and Row 0 from `task22_overall_budget_summary.csv`)**:
```json
{
  "status": "ok",
  "policyName": "AquaSense_Priority_v1.0",
  "formula": "0.5 * R_stale + 0.5 * R_hist_deficit",
  "regime": "Temporal_Holdout",
  "decisionDate": "2023-01-01",
  "eligibleWellsCount": 162,
  "totalRankingsReturned": 162,
  "scopeDisclaimer": "Retrospective open-loop monitoring triage analysis; does not prove prospective operational error reduction.",
  "blockedStrategies": [
    {
      "strategy": "Widest_Interval",
      "task": "Task 19",
      "status": "BLOCKED — INSUFFICIENT DECISION-TIME INTERVAL DATA",
      "feasibleCombinations": "0/18"
    }
  ],
  "rankings": [
    {
      "regime": "Temporal_Holdout",
      "decisionDate": "2023-01-01",
      "rank": 1,
      "wellId": "402756099270601",
      "stalenessDays": 8286,
      "priorObsCount": 1,
      "rStale": 1.0,
      "rHistDeficit": 0.9937888198757764,
      "priorityScore": 0.9968944099378882,
      "selectedAtK16": true,
      "selectedAtK32": true,
      "selectedAtK48": true
    }
  ],
  "budgetReferenceSummary": [
    {
      "strategy": "AquaSense_Priority",
      "k": 16,
      "evaluableSelectedWells": 0.3333333333333333,
      "evaluabilityRatePct": 2.0833333333333335,
      "unevaluableRatePct": 97.91666666666669,
      "uniqueEventsCaptured": 0.3333333333333333,
      "networkEventCaptureFractionPct": 0.2583979328165375,
      "eventsPerSelectedWell": 0.0208333333333333
    }
  ]
}
```

---

## 5. Required Revisions to Step 3.1 Specification Before Step 3.2

1. **Replace fabricated Module B example (`402107099262000`)** in `g6_step3_1_backend_integration_specification.md` Section 6 with verified Rank `1` record `402756099270601` (`priorObsCount: 1`, `rStale: 1.0`, `rHistDeficit: 0.9937888198757764`, `priorityScore: 0.9968944099378882`).
2. **Switch authoritative Module B primary ranking source** in both `g6_step3_1_backend_integration_specification.md` and `g6_step3_1_api_artifact_mapping.csv` from `task20_component_scores.csv` (`969` rows) to `task20_full_rankings.csv` (`2,907` rows) sorted strictly by persisted `Rank ASC`, and add `task22_regimewise_budget_summary.csv` for regime-filtered budget summaries.
3. **Correct Step 2A hash discrepancy explanation** in Section 1 & Section 12 from `"Windows line-ending/trailing-byte"` to exact byte finding: `LF`-only (`crlf=0`) with `+1` trailing `0x0a` byte at EOF and identical text.
4. **Update Module A column mapping** in `g6_step3_1_api_artifact_mapping.csv` to include `n_finite`, `n_inf`, `Nominal`, and `Coverage_Diff_pp` across `regimeSummary`, `warmColdSummary`, and `conditioningGroups`, and document `Std_PICP = null` for `Temporal_Holdout` (`Splits=1`), `MPIW = null` when `n_finite = 0`, and `conditioningGroups = []` when `approach = A0`.
5. **Specify `regime`, `limit`/`offset`, `400`/`404`/`503` error contracts**, and **update Section 11 test assertions** to validate against `task20_full_rankings.csv` and `task20_priority_selections.csv` (including Rank 5–6 parity on `2018-01-01`).
