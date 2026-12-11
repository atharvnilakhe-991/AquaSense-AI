# G6 Step 6.1 — Regression Readiness Report

- **Architecture:** Hybrid (SQLAlchemy `aquasense_dev.db` SQLite + Alembic `0001_initial_schema` for application entities; `app/services/data_adapter.py` CSV/JSON pipeline for `/api/v1/*` scientific & dashboard APIs; root `index.html` active SPA).
- **Test Inventory:** `26` backend pytest cases (`21` in `test_dashboard_api_g6.py`, `5` in `test_database_integration_g6.py`), `14` GET API endpoints, `11` frontend views/features, and `3` responsive viewports (`1536×900`, `1280×800`, `375×812`).
- **Environment Dependencies & Limitations:** `alembic==1.20.1` installed; `psycopg2-binary` not installed locally (live PostgreSQL not testable); CartoDB external basemap tile API-key watermark pre-existing.
