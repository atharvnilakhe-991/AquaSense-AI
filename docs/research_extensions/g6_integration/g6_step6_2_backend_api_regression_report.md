# G6 Step 6.2 — Backend & API Regression Report

- **Pytest Suite (`python -m pytest -v app/tests/`):** **26 passed, 0 failed, 0 skipped, 11 warnings in 8.30s**.
- **Scientific `/api/v1/*` Endpoints (`10/10` HTTP `200`):** `/api/v1/health`, `/api/v1/wells` (`170`), `/api/v1/groundwater`, `/api/v1/predictions`, `/api/v1/recharge`, `/api/v1/risk`, `/api/v1/amdfe`, `/api/v1/xai`, `/api/v1/reliability`, `/api/v1/monitoring-priority`.
- **Legacy ORM Endpoints:** `/wells/` (`401` unauthenticated), `/groundwater/` (`200 []`), `/predictions/` (`200 []`), `/alerts/` (`200 []`).
- **Error & Parameter Validation:** Invalid `regime` → `400`, invalid `budget_k` → `400`, SQLi-like `well_id` → `404` (safe parameterized handling).
