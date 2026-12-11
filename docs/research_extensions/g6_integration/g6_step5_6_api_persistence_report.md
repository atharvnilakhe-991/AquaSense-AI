# G6 Step 5.6 — API Persistence & Hybrid Separation Report

- **ORM Entity Routers (`/wells/`, `/groundwater/`, `/predictions/`, `/alerts/`):** Verified CRUD persistence (`POST` + `GET`) on a disposable SQLite test database (`test_api_persistence_roundtrip_on_disposable_db`), `401` auth guard on `GET /wells/`, and `422` validation on malformed payloads.
- **Scientific Endpoints (`/api/v1/*`):** Preserved 100% unchanged (`data_adapter.py` CSV/JSON backing; zero redirection to SQLite/PostgreSQL).
