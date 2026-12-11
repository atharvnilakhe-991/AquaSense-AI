# G6 Step 6.8 — Final Defect & Limitation Register

**Project:** AquaSense AI  
**Phase:** G6 Step 6.8 — Final Regression Acceptance Audit  
**New Regressions Found:** `0`

---

## 1. Active Limitations (Carried Forward)

| ID | Category | Description | Impact | Mitigation / Status |
| :--- | :--- | :--- | :--- | :--- |
| `LIM-PG-01` | Database Runtime | Live PostgreSQL server was not tested locally; only SQLite (`aquasense_dev.db`), disposable SQLite DBs, and PostgreSQL environment validation were executed. | Low (for local dev); Medium (for PG deployment) | `test_postgresql_env_validation_without_live_pg` passes; run Alembic + pytest against target PostgreSQL instance during deployment. |
| `LIM-CARTO-01` | External Map Tiles | CartoDB basemap tiles display an API-key watermark in the live browser view. | Cosmetic only | Does not affect Leaflet marker rendering, GIS Priority Overlay (`priorityOverlayLayer`), or data accuracy. |
| `LIM-WARN-01` | Test Warnings | `11` pre-existing deprecation warnings during `pytest` (`starlette.testclient` / `httpx`, `anyio.abc.BlockingPortal`, Pydantic V2 class-based `config`, Alembic `path_separator`). | None (all 26 tests pass) | Tracked as technical debt; no functional impact. |

---

## 2. Closed / Clarified Observations

- **Frontend Item Count (`11` vs `12`):** Clarified that `index.html` exposes `8` distinct hash routes plus `4` embedded/overlay features (including `priorityOverlayLayer` inside `#page-groundwater-map`), accounting for all `12` named items.
