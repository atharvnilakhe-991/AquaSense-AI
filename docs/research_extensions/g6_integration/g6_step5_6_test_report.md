# G6 Step 5.6 — Automated Test Report

- **Command:** `python -m pytest -v app/tests/`
- **Result:** **26 passed, 11 warnings in 6.36s** (`0` failed, `0` skipped).
  - `app/tests/test_dashboard_api_g6.py`: `21 passed` (existing Module A/B & CSV hash parity).
  - `app/tests/test_database_integration_g6.py`: `5 passed` (Alembic upgrade/downgrade on disposable DB, FK & unique constraints, duplicate `(well_id, observation_date)` preservation, `get_db()` rollback, PostgreSQL env validation without live PG server, CRUD persistence roundtrip).
- **Warnings:** `9` pre-existing Starlette/anyio/Pydantic warnings + `2` Alembic `path_separator` warnings.
