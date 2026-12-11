# G6 Step 3.1: Recovery Verification & Backend Integration Specification (Revised — Step 3.1.2)

> **Revision Status**: Revised per [g6_step3_1_1_specification_audit.md](file:///c:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/g6_step3_1_1_specification_audit.md) and documented in [g6_step3_1_2_specification_revision_note.md](file:///c:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/g6_step3_1_2_specification_revision_note.md). Read-only specification only; Step 3.2 implementation remains unauthorized until reviewed.

---

## 1. Recovery Verification Summary
- **Git State**: Branch `main` at `a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20`, tracking `origin/main` (`https://github.com/atharvnilakhe-991/AquaSense-AI.git`); only Vite dev cache (`node_modules/.vite/deps/`) modified among tracked files; `0` application code files altered.
- **External Safety Backup (`395` Files)**: All `395 / 395` Member 4 original files (`src/extensions`: `16`, `data/processed/advanced_ml/extensions`: `226`, `models/extensions`: `96`, `docs/research_extensions`: `56`, `PROJECT_REPORT.md`: `1`) verified intact (`checked=395, mismatches=0`).
- **Step 2A & Recovery Deliverables**:
  - `g6_step2a_safety_backup_manifest.json`: `a2103a9190befaad51476c4759995410a888a0514e5e80effaf9acbbd861de55` (**MATCH**)
  - `g6_step2a_branch_comparison.csv`: `7dd048fe8e14ca57374a3a2634f696aca1f123e4892db8aa297edb7fbf89477d` (**MATCH**)
  - `g6_recovery_manifest.json`: `81078770f91e29e9b665d74aade75fbc8d9cbe928d78ea6a78ef5b2694a7c66f` (**MATCH**)
  - `g6_recovery_verification.md`: `3d23f7e3e40031a59bc153c4f7194bf3768afceccdcf807591dfd694d396ff78` (**MATCH**)
  - `g6_step2a_remote_sync_audit.md` (`1,771` bytes, current SHA-256 `8903942e21ed71b4643eb698b37866cae91df37f516f1ee4d8f9c8217f477138` vs recorded `0edd19bcde321e77db6fd3b19edce20e4d51c23f055d0ee2112b9e14ae647d5d` at `1,770` bytes) & `g6_step2a_merge_readiness.md` (`1,689` bytes, current SHA-256 `43e7540a10db08a38f29a3bbe92143201ad1b69e746531cf85eb0871f04727e9` vs recorded `14459ecb2cbab9e5cb211b3485491b9dcffc0ab259816397b6e162f454d2e387` at `1,688` bytes):
    - **Actual Byte Cause**: Both files use strictly **`LF` (`\n`) line endings** (`crlf=0`), **not** CRLF conversion. Each current disk file differs from the recorded recovery content by **exclusively one trailing `0x0A` (`\n`) byte** appended at EOF; removing that single final byte reproduces the exact recorded SHA-256 (`disk[:-1] == orig_utf8` is `True`), and normalized textual content is 100% identical.

---

## 2. Current Backend Architecture & 3. Existing API Inventory
- **Entry (`app/main.py`, lines 1–79)**: FastAPI `1.0.0`, CORS middleware, SQLAlchemy `Base.metadata.create_all` (`aquasense_dev.db`), mounts `dashboard_router` plus 7 CRUD entity routers (`/users`, `/wells`, `/groundwater`, `/weather`, `/predictions`, `/spatial`, `/alerts`).
- **Dashboard Endpoints (`app/routers/dashboard_api.py`, lines 1–90)**:
  - `GET /api/v1/wells`, `GET /api/v1/wells/{well_id}`
  - `GET /api/v1/groundwater`
  - `GET /api/v1/predictions`, `GET /api/v1/predictions/{well_id}`
  - `GET /api/v1/recharge`, `GET /api/v1/risk`, `GET /api/v1/amdfe`, `GET /api/v1/xai`, `GET /api/v1/health`
- **Adapter (`app/services/data_adapter.py`, lines 1–849)**: Singleton `AquaSenseDataAdapter` (`data_adapter`) caching legacy CSV/JSON files in memory; `_clean_float` converts `NaN`/`Inf` to `None` (JSON `null`). Zero DB queries are used by `dashboard_api.py`, so no DB migration is needed.
- **API Error Convention Alignment**: Existing `get_wells` returns `200 []` when a filter yields zero matches, whereas `app/auth/dependencies.py` uses `fastapi.HTTPException`. Unlike legacy `get_well_by_id()` (which silently falls back to `wells[0]`), the new research endpoints MUST never synthesize fallback data: invalid parameters return `400`, unfound targeted `well_id` returns `404` (while legitimate empty slices such as `approach=A0` `conditioningGroups` or `offset >= total` return `200` with `[]`), and missing/unreadable research CSVs return `503`.

---

## 4. Module A Artifact-to-API Mapping (`GET /api/v1/reliability`)

### 4.1 Authoritative Read-Only Source Files (Kept Strictly Separate — Never Combined)
1. `data/processed/advanced_ml/extensions/module_a_reliability/task13_final_assessment/task13_regime_reliability_summary.csv` (`96 × 33`, `0` key duplicates on `(Approach, Method, Level, Regime)`) -> `regimeSummary`
2. `data/processed/advanced_ml/extensions/module_a_reliability/task13_final_assessment/task13_warm_cold_reliability_summary.csv` (`192 × 29`, `0` key duplicates on `(Approach, Method, Level, Regime, Cohort)`) -> `warmColdSummary`
3. `data/processed/advanced_ml/extensions/module_a_reliability/task12_calibration_evaluation/task12_metrics_by_conditioning_group.csv` (`416 × 29`, `0` key duplicates on `(Approach, Method, Level, Regime, Group)`) -> `conditioningGroups`
4. `data/processed/advanced_ml/extensions/module_a_reliability/task13_final_assessment/task13_limitations_register.csv` (`4 × 2`) -> `limitations`

### 4.2 Query Parameters & Valid Source Enum Values
- `regime: Optional[str] = None` — valid: `Temporal_Holdout`, `Repeated_Grouped_Well`, `Spatial_Cluster`
- `approach: Optional[str] = None` — valid: `A0`, `A1`, `A2`, `A3`
- `method: Optional[str] = None` — valid: `SplitConf_Hist`, `SplitConf_Std`, `CQR_Hist`, `CQR_Std`
- `level: Optional[int] = None` — valid: `90`, `95`
- *Date handling*: Not applicable (`Temporal_Holdout`, `Repeated_Grouped_Well`, and `Spatial_Cluster` metrics in Tasks 12–13 are pre-aggregated split/regime summaries with no date query filter).

### 4.3 Mapped Fields, Null Semantics & Error Behavior
- **Mapped Fields**: Every metric entry exposes exact source attributes (`approach`, `method`, `level`, `regime`, `wells`, `n`, `nominal`, `picp`, `coverageError`, `coverageDiffPp`, `nFinite`, `nInf`, `meanIntervalScore`, `mpiw`, plus `splits`/`minPicp`/`maxPicp`/`stdPicp`/`splitsBelowNominal` in `regimeSummary`, `cohort` in `warmColdSummary`, and `group` in `conditioningGroups`).
- **Null Metrics (Do NOT Replace `null` With `0` and Do NOT Fabricate Rows)**:
  - `Std_PICP` is legitimately `null` across all `32` `Temporal_Holdout` rows in `task13_regime_reliability_summary.csv` because `Splits == 1`.
  - When `n_finite == 0` (`n_inf == N`), interval-width, exceedance, and interval-score metrics (`MPIW`, `MedWidth`, `Mean_Interval_Score`, etc.) are legitimately `null` (`14` rows in `task13_warm_cold_reliability_summary.csv` and `12` rows in `task12_metrics_by_conditioning_group.csv`, specifically `Temporal_Holdout` `Cold_Start` for `SplitConf_Std` and `CQR_Std` where infinite fallback intervals occur).
- **Empty Collections (`approach=A0`)**: `A0` is global calibration and has **zero** conditioning-group records in `task12_metrics_by_conditioning_group.csv` (`Approach` in `{A1, A2, A3}`). When `approach=A0` is requested, `/api/v1/reliability` returns HTTP `200` with populated `regimeSummary` (`24` unfiltered by regime or `8` per regime) and `warmColdSummary`, and `conditioningGroups: []`.
- **Error Responses**: Invalid filter value -> HTTP `400 Bad Request`; missing/unreadable authoritative CSV -> HTTP `503 Service Unavailable`.

---

## 5. Module B Artifact-to-API Mapping (`GET /api/v1/monitoring-priority`)

### 5.1 Authoritative Read-Only Source Files (Kept Conceptually Separate)
1. `data/processed/advanced_ml/extensions/module_b_monitoring/task20_aquasense_priority/task20_full_rankings.csv` (`2,907 × 9`, `0` nulls; keys `(Regime, Decision_Date, Rank, CSD_ID)`) -> **Primary ranking source** (`rankings` + `eligibleWellsCount`). **Do NOT use `task20_component_scores.csv` (`969` rows, lacks `Regime`) as the primary ranking source.**
2. `data/processed/advanced_ml/extensions/module_b_monitoring/task20_aquasense_priority/task20_priority_selections.csv` (`1,728 × 8`, keys `(Regime, Decision_Date, K, Rank, CSD_ID)`) -> Derives `selectedAtK16`, `selectedAtK32`, `selectedAtK48` boolean flags without altering full rankings.
3. `data/processed/advanced_ml/extensions/module_b_monitoring/task22_budget_response/task22_overall_budget_summary.csv` (`9 × 8`) -> `budgetReferenceSummary.overall` (`3` feasible strategies × `K=16, 32, 48`).
4. `data/processed/advanced_ml/extensions/module_b_monitoring/task22_budget_response/task22_regimewise_budget_summary.csv` (`27 × 9`) -> `budgetReferenceSummary.byRegime` (filtered to the requested `regime`).
5. `data/processed/advanced_ml/extensions/module_b_monitoring/task19_widest_interval/task19_interval_feasibility_audit.csv` (`18 × 12`) -> Surfaces `Task 19 Widest-Interval` explicitly in `blockedStrategies` as `BLOCKED — INSUFFICIENT DECISION-TIME INTERVAL DATA` (`0/18` feasible).

### 5.2 Policy Integrity & Mandatory Precomputed Rank Preservation
- **Approved Formula & Tie-Break Specification**: `Score(w, t_d) = 0.5 * R_stale(w, t_d) + 0.5 * R_hist_deficit(w, t_d)` with specification tie-break `(Score DESC, Staleness_At_td DESC, Prior_Obs_Count_At_td ASC, CSD_ID ASC)`, computed strictly from `DateMsr < t_d` inputs (`Staleness_At_td` and `Prior_Obs_Count_At_td`).
- **Critical Serialization Rule (`ORDER BY Rank ASC`)**: The Step 3.1.1 audit established **`6` ranking differences (`2` per regime)** if `task20_full_rankings.csv` is re-sorted from serialized CSV floats (`2018-01-01` Ranks `5–6` at `0.9750000000000001` vs `0.975`; `2023-01-01` Ranks `119–121` at `0.30745341614906835` vs `0.3074534161490683`). Therefore, the API **MUST serve the verified precomputed `task20_full_rankings.csv` ordered strictly by persisted `Rank ASC`**, and MUST **NOT** recompute scores or re-rank from serialized CSV floats.

### 5.3 Query Parameters, Pagination & Error Behavior
- `decision_date: str = "2023-01-01"` — valid: `["2018-01-01", "2019-01-01", "2020-01-01", "2021-01-01", "2022-01-01", "2023-01-01"]` (`161` wells for `2018–2020`, `162` wells for `2021–2023`); invalid value -> HTTP `400`.
- `regime: str = "Temporal_Holdout"` — valid: `["Temporal_Holdout", "Repeated_Grouped_Well", "Spatial_Cluster"]`; invalid value -> HTTP `400`.
- `budget_k: Optional[int] = None` — valid: `16`, `32`, `48`; adds `selectedAtRequestedBudget` indicator while keeping full rankings inspectable unless filtered; invalid value -> HTTP `400`.
- `well_id: Optional[str] = None` — exact `CSD_ID` lookup within `(regime, decision_date)`; valid ID absent from eligible pool -> HTTP `404 Not Found`.
- `limit: Optional[int] = None` (`>= 1` if provided; `None` returns all `161–162` wells) & `offset: int = 0` (`>= 0`); invalid `limit < 1` or `offset < 0` -> HTTP `400`; `offset >= eligibleWellsCount` -> HTTP `200` with `rankings: []`.
- Missing/unreadable Module B CSV artifact -> HTTP `503 Service Unavailable`.

---

## 6. Verified Representative Response Examples (Actual CSV Records)

### 6.1 `GET /api/v1/reliability?regime=Spatial_Cluster&approach=A3&method=SplitConf_Std&level=90`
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
      "coverageError": -0.1073361082206035,
      "coverageDiffPp": -10.733610822060358,
      "nFinite": 3844,
      "nInf": 0,
      "meanIntervalScore": 45.12216664271598,
      "mpiw": 18.93715841527536,
      "splits": 5,
      "minPicp": 0.4782608695652174,
      "maxPicp": 0.9913151364764268,
      "stdPicp": 0.22094710704172,
      "splitsBelowNominal": 2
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
      "nominal": 0.9,
      "picp": 0.8823529411764706,
      "coverageError": -0.0176470588235294,
      "coverageDiffPp": -1.764705882352946,
      "nFinite": 170,
      "nInf": 0,
      "meanIntervalScore": 159.72100389682544,
      "mpiw": 108.28813071172378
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
      "nominal": 0.9,
      "picp": 0.8306306306306306,
      "coverageError": -0.0693693693693694,
      "coverageDiffPp": -6.936936936936943,
      "nFinite": 555,
      "nInf": 0,
      "meanIntervalScore": 36.22798550387545,
      "mpiw": 14.904435033849769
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

### 6.2 `GET /api/v1/monitoring-priority?decision_date=2023-01-01&regime=Temporal_Holdout&limit=1&offset=0`
```json
{
  "status": "ok",
  "policyName": "AquaSense_Priority_v1.0",
  "formula": "0.5 * R_stale + 0.5 * R_hist_deficit",
  "regime": "Temporal_Holdout",
  "decisionDate": "2023-01-01",
  "eligibleWellsCount": 162,
  "limit": 1,
  "offset": 0,
  "totalRankingsReturned": 1,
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
  "budgetReferenceSummary": {
    "overall": [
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
    ],
    "byRegime": [
      {
        "strategy": "AquaSense_Priority",
        "regime": "Temporal_Holdout",
        "k": 16,
        "evaluableSelectedWells": 0.3333333333333333,
        "evaluabilityRatePct": 2.083333333333333,
        "unevaluableRatePct": 97.91666666666669,
        "uniqueEventsCaptured": 0.3333333333333333,
        "networkEventCaptureFractionPct": 0.2583979328165375,
        "eventsPerSelectedWell": 0.0208333333333333
      }
    ]
  }
}
```

---

## 7. Data Validation, 8. Performance & 9. Scientific Safeguards
- All authoritative CSVs are loaded once into lazy singleton caches in `AquaSenseDataAdapter` (`data_adapter.py`).
- `_clean_float` converts `NaN`/`Inf` into JSON `null` (`None`); nulls are never converted to `0`.
- **Leakage Prevention**: `/api/v1/monitoring-priority` serves only strictly pre-`t_d` features (`Last_Observation_Date < t_d`) from verified Task 20 outputs and **prohibits** future outcome metrics, full-span (`2000–2024`) features (`WatLevel`, `Historical_Mean/Std/Min/Max`, `Observation_Density`, `Long_Gap_Flag`, `Very_Long_Gap_Flag`), model residuals, and `Conformal_Interval_Width`.

---

## 10. Required Implementation Files, 11. Required Tests & 12–13. Step 3.2 Readiness
- **Files to Modify in Step 3.2**: `app/services/data_adapter.py` (`get_reliability_data()` and `get_monitoring_priority_data()`) and `app/routers/dashboard_api.py` (mount `/api/v1/reliability` and `/api/v1/monitoring-priority`).
- **Required Tests in Step 3.2**: New `app/tests/test_dashboard_api_g6.py` validating:
  1. HTTP `200`, valid JSON, and exact field parity against `task13_regime_reliability_summary.csv`, `task13_warm_cold_reliability_summary.csv`, `task12_metrics_by_conditioning_group.csv`, and `task13_limitations_register.csv` (including `Std_PICP=null` for `Temporal_Holdout`, `MPIW=null` where `n_finite=0`, and `conditioningGroups: []` for `approach=A0`).
  2. Exact persisted-`Rank ASC` ordering against `task20_full_rankings.csv` (`2,907` rows, explicitly verifying `2018-01-01` Ranks `5–6` order) and selection flags against `task20_priority_selections.csv` (`1,728` rows), plus `task22_overall_budget_summary.csv` and `task22_regimewise_budget_summary.csv`.
  3. Task 19 `Widest_Interval` surfaced strictly as `BLOCKED — INSUFFICIENT DECISION-TIME INTERVAL DATA`.
  4. HTTP `400` on invalid filters/dates/budgets/pagination, HTTP `404` on absent `well_id`, HTTP `503` on missing source CSVs (simulated cleanly via monkeypatch in test), and SHA-256 immutability of Module A/B research CSVs.
- **Step 3.2 Authorization Gate**: Revised specification awaits final review before Step 3.2 begins.
