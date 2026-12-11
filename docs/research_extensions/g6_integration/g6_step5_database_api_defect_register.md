# G6 Step 5 — Database & API Defect Register

**Audit Mode:** Strictly Read-Only (0 modifications applied)

| Defect ID | Severity | Component | Description |
| --- | --- | --- | --- |
| `DB-01` | High | `aquasense_dev.db` / ORM Routers | SQLite development database exists (`7` tables) but all `7` tables have `0` rows; `/groundwater/`, `/predictions/`, `/alerts/` return `[]`. |
| `DB-02` | Medium | `app/models/models.py` | Zero foreign keys defined (`well_id` in `groundwater_data`, `predictions`, `alerts` is unlinked `INTEGER`); `wells.well_id` is nullable without `UNIQUE`. |
| `DB-03` | Medium | Schema Migrations | No Alembic or versioned migration strategy; relies solely on `Base.metadata.create_all(bind=engine)` at startup. |
| `INFO-01` | Informational | `data_adapter.py` | `/api/v1/*` dashboard and Module A/B endpoints read CSV/JSON artifacts directly rather than querying the relational database. |
| `INFO-02` | Informational | `app/tests/test_dashboard_api_g6.py` | `9` pre-existing Starlette/anyio/Pydantic deprecation warnings (`21/21` tests passing). |
