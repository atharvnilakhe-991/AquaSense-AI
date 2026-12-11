# G6 Regression & Testing Plan

## Current Testing Inventory
- **ML/AMDFE Unit Tests**: `ml/tests/test_amdfe.py`, `test_amdfe_v2.py`, `test_amdfe_v21.py`.
- **Module A/B Research Validations**: Executable validation CSVs (`task17`–`task23`, verified through `task23_validation_results.csv`).
- **Missing Coverage**: No `pytest` backend FastAPI/SQLite integration suite (`app/tests/`) and no automated frontend unit/build test script (`package.json` only defines `vite build`).

## Proposed G6 Step 2–3 Regression Suite
1. **Backend API & Adapter Tests (`pytest` + `fastapi.testclient.TestClient`)**: Verify `/api/v1/{health,wells,predictions,recharge,risk,amdfe,xai}` plus new `/api/v1/{reliability,monitoring-priority}` return HTTP 200, finite JSON (no `NaN`/`Inf`), and exact `AquaSense_Priority_v1.0` scores matching Task 20 CSVs.
2. **Research Immutability Guard**: Re-verify SHA-256 hashes of `groundwater_irregular_observation_features.csv`, Module A final report, and Tasks `14–23` manifests after application integration.
3. **Frontend Build & Smoke Check**: Run `npm run build` (`vite build`) and verify zero build errors and live `/api/v1/*` rendering + fallback resilience.
