# G6 Step 8.4 — Backend, API & Database Final Verification Report

**Project:** AquaSense AI (Hyperlocal Groundwater Intelligence Platform)  
**Audit Role:** `backend-auditor` (Substep 8.4 — Strictly Read-Only Verification)  
**Workspace:** `C:\Users\athar\OneDrive\Desktop\EDI Project`  
**Audit Date:** 2026-12-11  

---

## 1. Executive Summary

| Verification Track | Result | Key Evidence & Scope |
|---|---|---|
| **Backend Code & Config Audit** | **PASS WITH FINDINGS** | Inspected `app/main.py`, `app/routers/*` (8 routers), `app/services/data_adapter.py`, `app/database/database.py`, `app/models/models.py`, `app/auth/dependencies.py`, `app/utils/jwt.py`, `app/utils/security.py`, `app/schemas/user.py`, `alembic.ini`, `migrations/env.py`, `migrations/versions/0001_initial_schema.py`. |
| **Pytest Suite (`app/tests/`)** | **26 / 26 PASSED** | `python -m pytest -v app/tests/` completed in `7.14s`: **26 passed, 0 failed, 0 skipped, 11 deprecation warnings**. Uses FastAPI `TestClient` and disposable `tmp_path` SQLite DBs. |
| **In-Memory FastAPI `TestClient` Checks** | **49 / 49 PASSED** | Strictly GET-only checks across `/` + health aliases (3), legacy/dashboard routes (16), auth & empty CRUD DB reads (7), `/api/v1/reliability` (10), and `/api/v1/monitoring-priority` (13). Every response serialized as strict RFC 8259 JSON (`allow_nan=False`). |
| **`aquasense_dev.db` Read-Only Inspection** | **INTEGRITY OK / SCHEMA DRIFT NOTED** | Opened via `sqlite3.connect('file:aquasense_dev.db?mode=ro', uri=True)`. `PRAGMA integrity_check` = `ok`; all 7 tables present and intentionally empty (`0` rows each). **Schema drift:** `alembic_version` is absent, and `aquasense_dev.db` predates G6 FK constraints (`well_id -> wells.id`) and secondary indexes (`ix_wells_well_id`, `ix_*_well_id`). |
| **`aquasense_dev.db` Immutability** | **VERIFIED UNCHANGED** | SHA-256 identical before and after pytest and API checks: `2c93bb292171c4b4ec64c74fcf9eac75a922ea9df196701ee2b1334ad83899aa` (`65,536` bytes). |
| **PostgreSQL Live Runtime** | **NOT TESTED** | No live PostgreSQL server was connected or migrated; only environment-variable URL assembly and production SQLite-fallback guard (`test_postgresql_env_validation_without_live_pg`) are covered. |

---

## 2. Backend Code, Serialization, Auth & Configuration Audit

### 2.1 Application Entrypoint & CORS (`app/main.py`)
- `Base.metadata.create_all(bind=engine)` executes at import time (`app/main.py:15`).
- `ENVIRONMENT` defaults to `"development"`. When `ENVIRONMENT == "production"`, `FRONTEND_ORIGIN` is mandatory (`RuntimeError` if missing, `app/main.py:30-35`). In non-production mode, local origins (`5173`, `3000`, `8000`, `testserver`) plus optional `FRONTEND_ORIGIN` entries are permitted.
- Mounts `dashboard_router` plus 7 entity CRUD routers (`users`, `wells`, `groundwater`, `weather`, `predictions`, `spatial`, `alerts`).

### 2.2 Scientific Data Adapter & JSON / Null Semantics (`app/services/data_adapter.py`)
- **Strict JSON / NaN Guard:** `_clean_float()` (`app/services/data_adapter.py:90-99`) converts `None`, `pd.isna(val)`, `math.isnan(f)`, and `math.isinf(f)` to `default` (defaulting to `None` -> JSON `null`). All 49 `TestClient` checks passed strict `json.dumps(..., allow_nan=False)`.
- **Module A Null Semantics (`/api/v1/reliability`):**
  - Preserves `null` for `stdPicp` when `Splits == 1` (e.g., `Temporal_Holdout`, `A3`, `SplitConf_Std`, `Level=90`).
  - Preserves `nFinite=0`, `nInf=8`, `mpiw=null`, and `meanIntervalScore=null` for `Cold_Start` rows where all conformal intervals are infinite.
  - Strictly enforces allowlists for `regime`, `approach`, `method`, and `level` (`90` vs `95` kept separate), raising `InvalidQueryParameterError` -> HTTP `400`. Missing/unreadable CSVs raise `ArtifactUnavailableError` -> HTTP `503` without leaking filesystem paths.
- **Module B Ranking & Task 19 Integrity (`/api/v1/monitoring-priority`):**
  - Loads precomputed CSVs (`task20_full_rankings.csv`, `task20_priority_selections.csv`, `task22_overall_budget_summary.csv`, `task22_regimewise_budget_summary.csv`, `task19_interval_feasibility_audit.csv`).
  - Sorts strictly by persisted `Rank` ascending (`sort_values("Rank", ascending=True, kind="mergesort")`, `app/services/data_adapter.py:1067`) without re-ranking from floats, preserving IEEE-754 tie-sensitive pairs (`2018-01-01` Ranks 5 & 6).
  - Filters out `Strategy == "Widest_Interval"` from `overall` and `byRegime` budget summaries and surfaces Task 19 in `blockedStrategies` (`0/18` feasible combinations, `BLOCKED — INSUFFICIENT DECISION-TIME INTERVAL DATA`).
  - Missing `well_id` raises `ResourceNotFoundError` -> HTTP `404`; invalid `decision_date`, `regime`, `budget_k`, `limit < 1`, or `offset < 0` raise `InvalidQueryParameterError` -> HTTP `400`.

### 2.3 Legacy Endpoint & Auth Quirks (Observed in Read-Only Inspection)
1. **Legacy `/api/v1/wells/{well_id}` fallback (`app/services/data_adapter.py:143-157`):** Unknown `well_id` strings that do not match `NE-PH-XXX` fall back to `wells[0]` (`08N 20W 06 AAA`, HTTP `200`) rather than returning HTTP `404` (verified in `API-10`). By contrast, `/api/v1/monitoring-priority?well_id=...` properly returns HTTP `404`.
2. **Legacy `/api/v1/predictions` timeframe fallback (`app/services/data_adapter.py:558`):** Unknown `timeframe` values silently fall back to `trend_all` instead of returning HTTP `400`.
3. **Asymmetric Auth Coverage Across CRUD Routers:**
   - `GET /wells/` (`app/routers/wells.py:31-35`) requires `Depends(get_current_user)` (`HTTPBearer`, returning HTTP `401` when missing or invalid JWT, verified in `API-20` and `API-21`).
   - `POST /wells/` and all `GET`/`POST` routes on `/groundwater/`, `/weather/`, `/predictions/`, `/spatial/`, and `/alerts/` have no `get_current_user` dependency (`API-22`–`API-26` returned HTTP `200` unauthenticated).
4. **Legacy `app/routers/users.py` Error Handling:**
   - `POST /users/` declares `response_model=UserResponse` (`app/routers/users.py:16`), yet returns `{"error": "Email already registered"}` on duplicate email (`line 24`) instead of raising `HTTPException(status_code=400/409, ...)`, which would trigger a FastAPI `ResponseValidationError` (`500`).
   - `POST /users/login` (`lines 43-47`) returns HTTP `200` with `{"message": "Invalid email or password"}` rather than HTTP `401`.
5. **JWT Secret Guard (`app/utils/jwt.py:10-21`):** Requires `SECRET_KEY` when `ENVIRONMENT == "production"` (`RuntimeError` if unset); uses `"aquasense_dev_secret_key_local_only"` in development.

### 2.4 Database Engine, SQLite FK Pragma & Alembic (`app/database/database.py`, `app/models/models.py`, `migrations/`)
- **Env-Dependent DB URL (`app/database/database.py:10-56`):**
  - If all 5 `DATABASE_*` variables (`DATABASE_USER`, `DATABASE_PASSWORD`, `DATABASE_HOST`, `DATABASE_PORT`, `DATABASE_NAME`) are present, builds `postgresql+psycopg2://...` with URL-encoded password (`quote_plus`).
  - Else if `DATABASE_URL` is set and non-SQLite, uses `DATABASE_URL`.
  - Else if `ENVIRONMENT == "production"`, raises `RuntimeError` prohibiting SQLite fallback.
  - Else (development), defaults to `sqlite:///./aquasense_dev.db` with `{"check_same_thread": False}`.
- **SQLite Foreign Key Pragma (`app/database/database.py:59-64`):** `@event.listens_for(Engine, "connect")` executes `PRAGMA foreign_keys=ON` whenever `DATABASE_URL.startswith("sqlite")`.
- **Session Rollback Safety (`app/database/database.py:76-84`):** `get_db()` wraps `yield db` in `try/except`, calling `db.rollback()` on any raised exception before re-raising and closing in `finally`.
- **ORM Models & Constraints (`app/models/models.py`):** 7 tables (`users`, `wells`, `groundwater_data`, `weather_data`, `predictions`, `spatial_data`, `alerts`). Unique indexes on `users.email` and `wells.well_id` (`well_name` attribute); `ForeignKey("wells.id", ondelete="RESTRICT")` (`nullable=False`, indexed) on `groundwater_data.well_id`, `predictions.well_id`, and `alerts.well_id`.
- **Alembic Configuration (`alembic.ini`, `migrations/env.py`, `migrations/versions/0001_initial_schema.py`):**
  - `migrations/env.py` resolves URL via `sqlalchemy.url` -> `ALEMBIC_DATABASE_URL` -> `app.database.database.DATABASE_URL`, and enables `render_as_batch=url.startswith("sqlite")`.
  - `0001_initial_schema.py` creates all 7 tables conditionally (`if "<table>" not in existing:`) and disables destructive downgrade (`downgrade()` raises `NotImplementedError`).

---

## 3. Pytest Verification Results

**Command:** `python -m pytest -v app/tests/` (executed after verifying initial `aquasense_dev.db` SHA-256)

- **Summary:** `26 passed, 0 failed, 0 skipped, 11 warnings in 7.14s` (`exit code 0`)
  - `app/tests/test_dashboard_api_g6.py`: **21 / 21 passed** (Module A reliability filters/nulls/400/503, Module B monitoring priority defaults/Rank ASC tie preservation/budget K/pagination/empty slice/404/400/503/Task 19 exclusion, legacy route availability, and SHA-256 verification of all 9 locked Module A/B research CSVs).
  - `app/tests/test_database_integration_g6.py`: **5 / 5 passed** (Alembic `upgrade head` + safe `downgrade` block on disposable `tmp_path` SQLite DB, FK & unique `well_id` enforcement + duplicate `(well_id, observation_date)` preservation, `get_db()` rollback on exception, PostgreSQL env validation without live PG, and API persistence roundtrip on disposable DB).
- **11 Warnings Breakdown (non-failing deprecations):**
  - `2` Starlette/AnyIO deprecations (`fastapi/testclient.py:1` `httpx2`, `starlette/testclient.py:53` `anyio.abc.BlockingPortal`).
  - `7` Pydantic V2 `class Config` deprecations in `app/schemas/user.py` (`UserResponse`, `WellResponse`, `GroundwaterDataResponse`, `WeatherDataResponse`, `PredictionResponse`, `SpatialDataResponse`, `AlertResponse`).
  - `2` Alembic `prepend_sys_path` `path_separator` warnings in `test_alembic_upgrade_on_disposable_db_and_safe_downgrade`.
- **`aquasense_dev.db` Immutability Proof:**
  - Before pytest SHA-256: `2C93BB292171C4B4EC64C74FCF9EAC75A922EA9DF196701EE2B1334AD83899AA`
  - After pytest SHA-256: `2C93BB292171C4B4EC64C74FCF9EAC75A922EA9DF196701EE2B1334AD83899AA`

---

## 4. In-Memory FastAPI `TestClient` Verification Summary

All **49 / 49** strictly read-only `GET` checks passed (`0` failures, `aquasense_dev.db` SHA-256 unchanged before and after). Full per-check parameters, expected/actual status codes, strict JSON validation, and observed outputs are recorded in [g6_step8_4_api_verification_matrix.csv](file:///c:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/g6_step8_4_api_verification_matrix.csv).

| Category | Checks | Passed | Highlights Verified |
|---|---:|---:|---|
| `Legacy/Health` | 3 | 3 | `/` (`200`), `/api/v1/health` (`170` stations, `3,943` obs), `/health` alias (`200`). |
| `Legacy/Dashboard` | 16 | 16 | `/api/v1/wells` (`170`), `/wells/summary`, `?risk=Critical` (`38`), `?search=402756099270601` (`1`), `/api/v1/wells/402756099270601`, `NE-PH-001` mapping, unknown well fallback to `wells[0]`, `/api/v1/groundwater` + alias, `/api/v1/predictions` + `fiveYears` + `/{well_id}`, `/api/v1/recharge` (`170` wells across tiers), `/api/v1/risk`, `/api/v1/amdfe`, `/api/v1/xai`. |
| `Legacy/Auth` & `DB-Read` | 7 | 7 | `GET /wells/` rejects unauthenticated (`401`) and malformed JWT (`401`); unauthenticated `GET` on `/groundwater/`, `/weather/`, `/predictions/`, `/spatial/`, `/alerts/` returns `200 []` on empty `aquasense_dev.db`. |
| `ModuleA/Reliability` | 10 | 10 | Default (`96` regimeSummary, `192` warmColdSummary, `416` conditioningGroups, `4` limitations); simultaneous filters (`Spatial_Cluster`, `A3`, `CQR_Std`, `95`); `A0` empty `conditioningGroups`; null preservation (`stdPicp=null`, Cold_Start `nFinite=0, nInf=8, mpiw=null, meanIntervalScore=null`); `400` on invalid `regime`/`approach`/`method`/`level`; `422` on non-int `level`; `400` on SQLi probe. |
| `ModuleB/MonitoringPriority` | 13 | 13 | Default (`2023-01-01`, `Temporal_Holdout`, `162` eligible, `2,907` total); persisted `Rank ASC` tie preservation (`2018-01-01` Rank 5=`403540099260002`, Rank 6=`403453099322801`); `budget_k=32` (`32` selected); targeted `well_id=402756099270601`; `404` on missing well; `200 []` on `offset=500`; Task 19 `Widest_Interval` blocked (`0/18`) & excluded from overall/byRegime summaries; `400` on invalid `decision_date`/`budget_k`/`limit=0`/`offset=-1`; SQLi probes safely handled (`404`/`400`). |

---

## 5. `aquasense_dev.db` Read-Only Inspection & PostgreSQL Status

Inspected strictly read-only via `sqlite3.connect('file:aquasense_dev.db?mode=ro', uri=True)`. Full table-by-table column, FK, index, and drift inventory is recorded in [g6_step8_4_database_schema_inventory.csv](file:///c:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/g6_step8_4_database_schema_inventory.csv).

- **File Size & Integrity:** `65,536` bytes (`16` pages × `4,096` bytes, `journal_mode=delete`); `PRAGMA integrity_check` returned `ok`.
- **Tables & Row Counts:** `7` tables present (`alerts`, `groundwater_data`, `predictions`, `spatial_data`, `users`, `weather_data`, `wells`), **all with `0` rows** (intentionally empty development DB; dashboard & scientific endpoints read locked CSV/JSON artifacts via `AquaSenseDataAdapter`).
- **Schema Drift & Missing `alembic_version` Finding:**
  1. `alembic_version` table is **absent** in `aquasense_dev.db`.
  2. `alerts`, `groundwater_data`, and `predictions` in `aquasense_dev.db` have **0 foreign keys** and **no `ix_*_well_id` indexes**, whereas `app/models/models.py` and `migrations/versions/0001_initial_schema.py` define `FOREIGN KEY (well_id) REFERENCES wells(id) ON DELETE RESTRICT` and `ix_*_well_id` indexes.
  3. `wells` in `aquasense_dev.db` has only `ix_wells_id`, lacking the `ix_wells_well_id` (`UNIQUE`) index defined in `app/models/models.py` and `0001_initial_schema.py`.
  4. **Root Cause:** `aquasense_dev.db` was created before G6 relational constraints and Alembic migration `0001_initial_schema` were added; `Base.metadata.create_all(bind=engine)` does not alter existing tables, and `0001_initial_schema.py` skips tables that already exist (`if "<table>" not in existing:`). Fresh databases initialized via `alembic upgrade head` or `Base.metadata.create_all` receive all constraints and indexes cleanly (proven by `test_alembic_upgrade_on_disposable_db_and_safe_downgrade` and `test_relational_constraints_and_duplicate_well_date_preservation`).
- **Raw `sqlite3` vs SQLAlchemy Pragma Note:** A raw `sqlite3` connection opens with `PRAGMA foreign_keys = 0` by default; SQLAlchemy enforces `PRAGMA foreign_keys = ON` per connection via `@event.listens_for(Engine, "connect")` in `app/database/database.py:59-64`.
- **PostgreSQL Live Runtime:** **NOT TESTED.** Live PostgreSQL connectivity, driver execution (`psycopg2`), and Alembic `upgrade head` against a PostgreSQL instance remain unexecuted in this workspace.

---

## 6. Deliverables Inventory

1. `docs/research_extensions/g6_integration/g6_step8_4_backend_api_database_final_report.md` (this report)
2. `docs/research_extensions/g6_integration/g6_step8_4_api_verification_matrix.csv` (49 API verification rows)
3. `docs/research_extensions/g6_integration/g6_step8_4_database_schema_inventory.csv` (7 tables + `alembic_version` comparison rows)
