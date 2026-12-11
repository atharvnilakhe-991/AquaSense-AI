# G6 Step 5.4 — API-to-Data-Source Integration Verification

**Audit Mode:** Strictly Read-Only (`GET`-only `TestClient(app)` + `pytest`)

---

## 1. Live GET Verification Summary
- **Backend Pytest (`python -m pytest -v app/tests/test_dashboard_api_g6.py`):** **21 passed, 0 failed** (`9` pre-existing Starlette/anyio/Pydantic deprecation warnings, `3.69s`).
- **Live GET Sampling (`evidence_step5_initial/step5_api_get_samples.json`):**
  - `/api/v1/health`: `200` (`dict`, `6` keys)
  - `/api/v1/wells`: `200` (`list`, `170` wells)
  - `/api/v1/groundwater`: `200` (`dict`, `3` keys)
  - `/api/v1/predictions`: `200` (`dict`, `9` keys)
  - `/api/v1/recharge`: `200` (`dict`, `4` keys)
  - `/api/v1/risk`: `200` (`dict`, `2` keys)
  - `/api/v1/amdfe`: `200` (`dict`, `2` keys)
  - `/api/v1/xai`: `200` (`dict`, `3` keys)
  - `/api/v1/reliability`: `200` (`dict`, `8` keys; nulls preserved, `A0` `conditioningGroups: []`)
  - `/api/v1/monitoring-priority?decision_date=2023-01-01&regime=Temporal_Holdout&budget_k=16&limit=5&offset=0`: `200` (`dict`, `15` keys; persisted `Rank ASC`, Task 19 `0/18` blocked)
  - `/wells/`: `401` (JWT auth required)
  - `/groundwater/`, `/predictions/`, `/alerts/`: `200` (`list`, `0` rows from empty `aquasense_dev.db`)
