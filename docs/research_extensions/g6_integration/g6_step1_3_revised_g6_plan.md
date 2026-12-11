# G6 Step 1.3: Repository-Aligned G6 Integration Plan

## Corrected Architectural Flow
```text
Groundwater & Environmental Data (data/processed/advanced_ml/irregular_observation/)
  -> Member 2 AMDFE (ml/amdfe/)
  -> Member 4 Prediction, Reliability & Uncertainty (src/01..08_10_*.py + Module A Task 12/13)
  -> XAI, Recharge & Monitoring Triage (TreeSHAP + Stage 3 + Module B AquaSense_Priority_v1.0)
  -> Member 3 Backend APIs (app/services/data_adapter.py + app/routers/dashboard_api.py)
  -> Member 1 Active GIS Dashboard (index.html; prototype src/App.jsx optional secondary)
```

## Critical Step 1.3 Plan Correction
- Earlier Step 1/1.1 audits targeted `src/App.jsx` as the primary UI wiring point. Direct inspection of `README.md` (`lines 95–97`) and `index.html` (`lines 5–16, 2743, 3326, 3750, 3803–3828`) confirms **`index.html` is the active standalone production GIS dashboard** and already consumes `/api/v1/*` endpoints.
- Therefore, G6 Step 2 UI integration should add `/api/v1/reliability` and `/api/v1/monitoring-priority` displays primarily to **`index.html`** (preserving Tailwind/Leaflet/Chart.js structure), while keeping `src/App.jsx` / `src/services/apiService.js` synced only if desired.

## Safe Integration Sequence
1. **Sync Verification**: Run authorized `git fetch --all --prune` to verify live GitHub state against `a8bbf6d` (`origin/main`) while preserving all untracked Member 4 extension files.
2. **Backend Adapter & Routes**: Extend `app/services/data_adapter.py` and `app/routers/dashboard_api.py` with read-only endpoints `/api/v1/reliability` (Module A `A0–A3`) and `/api/v1/monitoring-priority` (Module B `AquaSense_Priority_v1.0`, `Task 19` excluded).
3. **Active Frontend Wiring**: Integrate `/api/v1/reliability` and `/api/v1/monitoring-priority` cards/triage table into `index.html` with existing offline fallback and non-causal open-loop/spatial-shift disclosures.
4. **Regression & Immutability Verification**: Run `ml/tests/test_amdfe*.py`, new `pytest` `TestClient` API tests, and SHA-256 immutability verification for `groundwater_irregular_observation_features.csv` and Tasks `1–23`.
