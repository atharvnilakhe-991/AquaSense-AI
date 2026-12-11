# G6 Research-to-Application Integration Plan

## Phase 1 — Backend Data Adapter Extension (Read-Only Consuming Frozen CSVs)
Extend `app/services/data_adapter.py` (without altering upstream Member 4 CSVs) to expose:
1. **Module A Conformal & Reliability Metadata** (`task12_metrics_by_regime.csv`, `task12_metrics_by_conditioning_group.csv`, `task13_regime_reliability_summary.csv`): `A0`–`A3` coverage/widths, reliability thresholds, and `Spatial_Cluster` / `Cold_Start` uncertainty disclosures.
2. **Module B Monitoring Priority Intelligence** (`task20_component_scores.csv` for `AquaSense_Priority_v1.0`, strictly preserving `Score = 0.5 * R_stale + 0.5 * R_hist_deficit`, `Staleness_At_td`, `Prior_Obs_Count_At_td`, and ranking; plus `task22_overall_budget_summary.csv` / `task23_module_b_regime_robustness.csv`, explicitly noting `Task 19 Widest-Interval` is blocked).

## Phase 2 — FastAPI Endpoint Exposure (`app/routers/dashboard_api.py`)
Add read-only endpoints (preserving existing routes):
- `GET /api/v1/reliability` — Module A (`A0`–`A3`) regime/cohort/conditioning-group conformal summaries & limitations.
- `GET /api/v1/monitoring-priority` — Task 20 `AquaSense_Priority_v1.0` rankings (`2023-01-01` latest decision snapshot + historical dates), staleness, prior observation count, and Task 21–23 open-loop disclaimers.

## Phase 3 — Frontend Wiring (`src/services/apiService.js` & `src/App.jsx`)
1. Connect `src/App.jsx` to `apiService.js` (with clean offline fallback to existing static data).
2. Add API client methods `getReliabilityData()` and `getMonitoringPriority(decisionDate)` in `src/services/apiService.js`.
3. Display reliability tiers, conformal intervals (noting `Spatial` shift & `Cold_Start` limits), TreeSHAP explanations (`/api/v1/xai`), and `AquaSense_Priority_v1.0` monitoring triage rankings in the dashboard & Leaflet GIS views.
