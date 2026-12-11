# G6 Step 3.2: Backend Implementation Report

## 1. Implementation Architecture
- Extended the existing singleton adapter (`AquaSenseDataAdapter` in `app/services/data_adapter.py`) and existing dashboard router (`router` in `app/routers/dashboard_api.py`, mounted by `app/main.py`) without introducing duplicate FastAPI applications, duplicate routers, or database migrations.
- Both new endpoints load frozen Module A and Module B CSV artifacts lazily into process-scoped in-memory caches (`_reliability_cache` and `_monitoring_priority_cache`), keyed by path signature so monkeypatched unit tests cleanly detect missing/altered paths without polluting production caching.

---

## 2. New Endpoint Descriptions
1. **`GET /api/v1/reliability`**: Exposes Module A conformal uncertainty evaluation summaries across separate, non-aggregated reporting tables (`regimeSummary`, `warmColdSummary`, `conditioningGroups`, `limitations`) alongside nominal thresholds and empirical coverage disclaimers.
2. **`GET /api/v1/monitoring-priority`**: Exposes Module B precomputed retrospective triage rankings under `AquaSense_Priority_v1.0` (`2,907` full ranking rows across `3` regimes × `6` decision dates), `K=16/32/48` budget selection flags, `Task 22` budget-response summaries, and explicit `Task 19` blocked status.

---

## 3. Source Artifact Mappings
All mappings strictly follow [g6_step3_1_api_artifact_mapping.csv](file:///c:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/g6_step3_1_api_artifact_mapping.csv):
- **`GET /api/v1/reliability`**:
  - `module_a_reliability/task13_final_assessment/task13_regime_reliability_summary.csv` -> `regimeSummary` (`96` rows)
  - `module_a_reliability/task13_final_assessment/task13_warm_cold_reliability_summary.csv` -> `warmColdSummary` (`192` rows)
  - `module_a_reliability/task12_calibration_evaluation/task12_metrics_by_conditioning_group.csv` -> `conditioningGroups` (`416` rows)
  - `module_a_reliability/task13_final_assessment/task13_limitations_register.csv` -> `limitations` (`4` rows)
- **`GET /api/v1/monitoring-priority`**:
  - `module_b_monitoring/task20_aquasense_priority/task20_full_rankings.csv` -> `rankings` (`2,907` rows, strictly `ORDER BY Rank ASC`)
  - `module_b_monitoring/task20_aquasense_priority/task20_priority_selections.csv` -> `selectedAtK16`, `selectedAtK32`, `selectedAtK48` (`1,728` rows)
  - `module_b_monitoring/task22_budget_response/task22_overall_budget_summary.csv` -> `budgetReferenceSummary.overall` (`9` rows)
  - `module_b_monitoring/task22_budget_response/task22_regimewise_budget_summary.csv` -> `budgetReferenceSummary.byRegime` (`27` rows across `3` regimes)
  - `module_b_monitoring/task19_widest_interval/task19_interval_feasibility_audit.csv` -> `blockedStrategies` (`0/18` feasible)

---

## 4. Query Parameters
- **`GET /api/v1/reliability`**:
  - `regime` (optional): `Temporal_Holdout` | `Repeated_Grouped_Well` | `Spatial_Cluster`
  - `approach` (optional): `A0` | `A1` | `A2` | `A3`
  - `method` (optional): `SplitConf_Hist` | `SplitConf_Std` | `CQR_Hist` | `CQR_Std`
  - `level` (optional): `90` | `95`
- **`GET /api/v1/monitoring-priority`**:
  - `decision_date` (default `"2023-01-01"`): `2018-01-01` .. `2023-01-01`
  - `regime` (default `"Temporal_Holdout"`): `Temporal_Holdout` | `Repeated_Grouped_Well` | `Spatial_Cluster`
  - `budget_k` (optional): `16` | `32` | `48`
  - `well_id` (optional): exact `CSD_ID` filter within `(regime, decision_date)`
  - `limit` (optional, `>= 1`), `offset` (default `0`, `>= 0`)

---

## 5. Actual Live Response Examples
- **`GET /api/v1/reliability?regime=Spatial_Cluster&approach=A3&method=SplitConf_Std&level=90`** (truncated arrays to first item):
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
      "wells": 170,
      "n": 170,
      "nominal": 0.9,
      "picp": 0.8823529411764706,
      "coverageError": -0.0176470588235294,
      "coverageDiffPp": -1.764705882352946,
      "nFinite": 170,
      "nInf": 0,
      "meanIntervalScore": 159.72100389682544,
      "mpiw": 108.28813071172378,
      "cohort": "Cold_Start"
    }
  ],
  "conditioningGroups": [
    {
      "approach": "A3",
      "method": "SplitConf_Std",
      "level": 90,
      "regime": "Spatial_Cluster",
      "wells": 165,
      "n": 555,
      "nominal": 0.9,
      "picp": 0.8306306306306306,
      "coverageError": -0.0693693693693694,
      "coverageDiffPp": -6.936936936936943,
      "nFinite": 555,
      "nInf": 0,
      "meanIntervalScore": 36.22798550387545,
      "mpiw": 14.904435033849769,
      "group": "(180,730.5]d x 1-5"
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
- **`GET /api/v1/monitoring-priority?decision_date=2023-01-01&regime=Temporal_Holdout&limit=1&offset=0`** (truncated budget arrays to first item):
```json
{
  "status": "ok",
  "policyName": "AquaSense_Priority_v1.0",
  "formula": "0.5 * R_stale + 0.5 * R_hist_deficit",
  "regime": "Temporal_Holdout",
  "decisionDate": "2023-01-01",
  "eligibleWellsCount": 162,
  "totalFullRankingRows": 2907,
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
        "evaluabilityRatePct": 2.083333333333333,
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

## 6. Error-Handling Behavior
- `200 OK`: Valid filtered responses, including empty collections (`approach=A0` -> `conditioningGroups: []`, `offset >= eligibleWellsCount` -> `rankings: []`).
- `400 Bad Request`: Unsupported `regime`, `approach`, `method`, `level`, `decision_date`, `budget_k`, `limit < 1`, or `offset < 0` (also FastAPI `422` for type-mismatch integers).
- `404 Not Found`: Targeted `well_id` absent from `(regime, decision_date)` eligible pool (never falls back silently to `wells[0]`).
- `503 Service Unavailable`: Missing or unreadable authoritative CSV artifact, with sanitized messages leaking zero local filesystem paths.

---

## 7. Scientific & Leakage Safeguards
- **Module A Null & Level Preservation**: `_clean_float` emits JSON `null` (`None`) for `NaN`/`Inf`; `Std_PICP` on single-split `Temporal_Holdout` (`32` rows) and interval metrics when `n_finite == 0` (`Temporal_Holdout` `Cold_Start` on `SplitConf_Std`/`CQR_Std`) remain `null` rather than `0`. Incompatible aggregation tables stay strictly separate.
- **Module B Precomputed Order**: `task20_full_rankings.csv` (`2,907` rows) is sorted strictly by persisted `Rank ASC` (`kind="mergesort"`), preventing the `6` IEEE-754 float-serialization tie-break flips (`2018-01-01` Ranks `5–6`, `2023-01-01` Ranks `119–121`).
- **No Future Leakage**: No future observations (`DateMsr >= t_d`), residuals, `Observed_WatLevel_Future`, full-span columns, or `Conformal_Interval_Width` enter rankings.
- **Task 19 Exclusion**: Explicitly listed in `blockedStrategies` (`0/18` feasible) and excluded from `budgetReferenceSummary`.

---

## 8. Files Modified & Created
- **Modified**:
  - `app/services/data_adapter.py`
  - `app/routers/dashboard_api.py`
- **Created**:
  - `app/tests/test_dashboard_api_g6.py`
  - `docs/research_extensions/g6_integration/g6_step3_2_backend_implementation_report.md`
- **Unmodified**: `index.html`, `src/`, ML/extension scripts, research CSVs, external backup, `395 / 395` Member 4 files (`mismatches=0`), Git `HEAD` (`a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20`).

---

## 9. Automated Test Results & 10. Backward Compatibility
- Command: `python -m pytest -v app/tests/test_dashboard_api_g6.py` (executed with `BypassSandbox: true` because Windows `socket.socketpair()` required by Starlette `TestClient`/`anyio` blocks inside the network-isolated sandbox).
- Result: **`21 passed, 9 warnings in 2.52s`** (`0` failed, `0` skipped).
- OpenAPI Route Count: `28 -> 30` routes; all `28` prior routes remain mounted and all `/api/v1/{health,wells,groundwater,predictions,recharge,risk,amdfe,xai}` endpoints returned HTTP `200`.

---

## 11. Known Limitations
1. Starlette `TestClient` (via `anyio` `BlockingPortal`) requires `BypassSandbox: true` on Windows due to loopback `socket.socketpair()` creation.
2. Scientific scope remains retrospective empirical reliability (Module A) and retrospective open-loop triage (Module B); prospective operational improvements are not claimed.

---

## 12. Deliverable SHA-256 Hashes
- `app/services/data_adapter.py`: `0204b07dbd7a1d0587c1be932fbb5b5857dc771e8929e2d533a71858442cd715` (`57,106` bytes)
- `app/routers/dashboard_api.py`: `32ce3bb47d6c713d7140f1ec2ff01f1ebc1f4c2d93978ba388339fa0ab011076` (`4,850` bytes)
- `app/tests/test_dashboard_api_g6.py`: `0bd4f8e11f187d00e66e97acd6b9efefaa5670f43b3d02baecab895f0f050fdf` (`13,301` bytes)
- `docs/research_extensions/g6_integration/g6_step3_2_backend_implementation_report.md`: recorded in final verification output.
