# G6 Step 8.2 — Complete Project Structure & Deliverables Audit

**Project:** AquaSense AI — Groundwater Reliability, Prediction and Monitoring Intelligence System  
**Phase:** G6 Step 8.2 — Complete Project Structure & Deliverables Audit (Strictly Read-Only)  
**Repository Root:** `C:\Users\athar\OneDrive\Desktop\EDI Project` (Git `HEAD`: `a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20`)  
**Machine-Readable Inventory:** [`g6_step8_2_project_structure_inventory.csv`](file:///c:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/g6_step8_2_project_structure_inventory.csv) (`358` rows accounting for `100%` of the repository)

---

## 1. Executive Repository Composition

Snapshot baseline prior to Step 8 report creation (**`1,026` project files, `1,804,742,404` bytes / `1.68 GiB`**) plus **`26,061` environment/VCS/cache/IDE files (`914,783,924` bytes)**:

| Top-Level Area | Files | Size (Bytes) | Tracked | Untracked | Ignored | Role & Integration State |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `(root)` | `29` | `3,176,786` | `26` | `2` | `1` | Active `index.html`, `aquasense_dev.db`, `alembic.ini`, `requirements.txt`, `README.md`, `PROJECT_REPORT.md`, 4 member specs, Vite/Node configs, plus 7 obsolete root HTML canvas tools & 6 unused/duplicate images |
| `app/` | `20` | `104,609` | `18` | `2` | `0` | FastAPI backend (`main.py`, `auth/`, `database/`, `models/`, `routers/`, `schemas/`, `services/data_adapter.py`, `utils/`) + `2` untracked G6 pytest suites (`26` tests) |
| `migrations/` | `3` | `7,593` | `0` | `3` | `0` | Step 5.6 Alembic framework (`env.py`, `script.py.mako`, `0001_initial_schema.py`) — untracked |
| `ml/` | `43` | `284,149` | `43` | `0` | `0` | Core ML scaffolding + AMDFE v1/v2/v2.1/v2.2 library (`16` files), `8` experiment/validator scripts, `4` unittest files |
| `src/` | `45` | `1,103,499` | `29` | `16` | `0` | `20` chronological research scripts (`01`..`08_10`), `16` untracked Member 4 extension scripts (`src/extensions/`), plus `9` unused React prototype files (`App.jsx`, `apiService.js`, `data/*.js`) |
| `data/` | `575` | `298,977,722` | `313` | `226` | `36` | Groundwater/weather CSVs, `34` ignored `data/raw/` files (26 excluded TIFFs + 5 Modality D READMEs), core processed ML/AMDFE/XAI/recharge outputs, and `226` untracked Module A/B extension artifacts |
| `models/` | `96` | `1,489,784,720` | `0` | `80` | `16` | Stage 08.9 recovered XGBoost `.ubj`/metadata (`80` untracked) and RF `.joblib` (`16` gitignored) |
| `docs/` | `210` | `10,778,625` | `24` | `186` | `0` | `24` AMDFE specs/audits, `39` Member 4 Module A/B & G0 reports, and `147` G6 integration docs/manifests/evidence files (pre-Step 8) |
| `external/` | `3` | `2,509` | `3` | `0` | `0` | Study area, metadata, and GEE/USGS external dataset ID READMEs |
| `dist/` | `2` | `522,192` | `0` | `0` | `2` | Stale pre-Step-4.3 Vite build (`dist/index.html` `190,580` B vs active `323,959` B) |
| **Project Total** | **`1,026`** | **`1,804,742,404`** | **`456`** | **`515`** | **`55`** | **`55` ignored project files + `7,144` tracked `node_modules/` = `7,600` tracked in Git index** |

*(Environment/VCS/IDE/cache trees excluded from the `1,026` project total: `.venv/` `18,362` files, `node_modules/` `7,154` files, `.git/` `450` files, `__pycache__/` `84` files, `.idea/` `6` files, `.pytest_cache/` `5` files = `26,061` files. Plus `4` pre-existing empty directories: `data/external`, `processed`, `results`, `src/data/processed/tiff_analysis`, and active Step 8 directory `docs/research_extensions/g6_integration/evidence_step8/`.)*

---

## 2. Subsystem & Deliverable Audit

### 2.1 Active Frontend vs Prototype Frontend
- **Active Production Entry Point:** [`index.html`](file:///c:/Users/athar/OneDrive/Desktop/EDI%20Project/index.html) (`323,959` B, `6,445` lines, SHA-256 `301cd4bd4717445ca5948ef2eaf4836967a7e7ccf7634191896890e5be3ab73e`). Implements `8` hash routes (`#/`, `#/dashboard`, `#/groundwater-map`, `#/prediction-analysis`, `#/recharge-analysis`, `#/risk-assessment`, `#/reliability`, `#/monitoring-priority`) plus `4` embedded/overlay modules (AMDFE, XAI, Data Explorer with `DEF-47-01` modal & CSV export, GIS Priority Overlay `priorityOverlayLayer`). Verified in G6 Steps 4.3–4.7, `DEF-47-01`, and Step 6.8 live Chrome CDP (`0` runtime exceptions, `169` unique DOM IDs).
- **Unused Modular React Prototype:** [`src/App.jsx`](file:///c:/Users/athar/OneDrive/Desktop/EDI%20Project/src/App.jsx) (`664` lines, `34,060` B), [`src/services/apiService.js`](file:///c:/Users/athar/OneDrive/Desktop/EDI%20Project/src/services/apiService.js) (`166` lines, `4,697` B), and `7` mock files under [`src/data/`](file:///c:/Users/athar/OneDrive/Desktop/EDI%20Project/src/data/). `src/main.jsx` is missing, leaving `src/App.jsx` unmounted; `src/services/apiService.js` is never imported even by `src/App.jsx` and lacks `/api/v1/reliability` and `/api/v1/monitoring-priority`.

### 2.2 Backend, Database, Migrations & Tests
- **Scientific Integration Layer (`app/routers/dashboard_api.py`, `app/services/data_adapter.py`):** Actively serves all `/api/v1/*` endpoints from frozen CSV/JSON artifacts (`170` wells, `3,943` observations, Stage 3 decision support, TreeSHAP XAI, Module A reliability, Module B monitoring priority). Covered by `21` tests in `app/tests/test_dashboard_api_g6.py`.
- **Relational ORM & Legacy CRUD Layer (`app/database/database.py`, `app/models/models.py`, `app/routers/{users,wells,groundwater,weather,predictions,spatial,alerts}.py`, `app/schemas/user.py`):** Defines `7` SQLAlchemy tables with Step 5.6 `ondelete="RESTRICT"` FKs, unique `wells.well_id` index, and SQLite `PRAGMA foreign_keys=ON`. `aquasense_dev.db` (`65,536` B) intentionally holds `0` rows and has no `alembic_version` table on disk; `alembic upgrade head` (`migrations/versions/0001_initial_schema.py`) and CRUD roundtrips were verified on disposable SQLite DBs by `5` tests in `app/tests/test_database_integration_g6.py` (`26/26` total pytest pass in Step 6.8).

### 2.3 Core AI/ML, AMDFE & Scientific Extensions
- **AMDFE (`ml/amdfe/`, `ml/experiments/`, `ml/tests/`):** Complete v1 -> v2 -> v2.1 -> frozen v2.2 library (`40/40` unit tests and v2.1/v2.2 validator scripts reported passing in `PROJECT_REPORT.md`; not re-run in Step 8). Only `modality_quality_v21.csv` is consumed live by `data_adapter.py`.
- **Core Pipeline (`src/01`..`08_10_*.py`) & Extensions (`src/extensions/module_a_reliability/`, `module_b_monitoring/`):** `36` batch Python scripts producing leakage-safe ML, TreeSHAP XAI, conformal/CQR intervals, Stage 1–3 recharge/decision support, and Module A/B outputs (`226` extension artifacts + `96` Stage 08.9 recovered models). Outputs are canonical and verified by parity/API audits, while the `.py` scripts themselves have `0` unit tests.

---

## 3. Explicit Gap, Defect & Debt Findings

### 3.1 Missing Expected Components
1. **`src/main.jsx`:** Expected Vite/React entry point for `src/App.jsx` is missing.
2. **`.env` / `.env.example`:** No environment template exists in the repo documenting `ENVIRONMENT`, `DATABASE_URL`, `DATABASE_*`, `JWT_SECRET`, or `FRONTEND_ORIGIN`.
3. **Modality D Local Datasets (`data/raw/{satellite,soil,elevation}`):** Sentinel-1/2, Landsat 8, SoilGrids, and SRTM DEM exist only as GEE dataset-ID `README.txt` pointers (`w_D = 0.0` in AMDFE).
4. **`task22_budget_summary.csv`:** Referenced in early G6 planning/specs but never created on disk; actual canonical files are `task22_overall_budget_summary.csv` and `task22_regimewise_budget_summary.csv` (reconciled in `review04`).
5. **`rasterio` in `requirements.txt`:** Imported by `src/04_tiff_inspection.py` and `src/05_tiff_spatial_analysis.py` but omitted from `requirements.txt`.
6. **Legacy CRUD Negative/Auth Unit Tests:** No automated tests cover `users.py`, `weather.py`, `spatial.py`, or negative auth enforcement across write endpoints.

### 3.2 Duplicates & Obsolete Code/Assets
1. **Duplicate Hero Image:** `1000121017.png` (`331,612` B, SHA-256 `98db496c3dc59c6d2fe54be843843faf5f726369abf8695602bee7ecce7bc00b`) is an exact byte-for-byte duplicate of `hero_bg.jpg` (and `dist/assets/hero_bg-CcFlX9ef.jpg`).
2. **Duplicate Raw Groundwater CSVs:** `data/raw/groundwater/Groundwater_Clean.csv` (`351,298` B) and `Groundwater_2000_2025.csv` (`351,382` B) duplicate tracked files in `data/groundwater/`.
3. **Redundant Vite Config:** `vite.config.mjs` (`45` B) merely re-exports `vite.config.js` (`199` B).
4. **Obsolete Root Canvas Utilities & Intermediate Images:** `7` root HTML scripts (`clean_satellite_mask.html`, `extract_exact_satellite.html`, `find_corners.html`, `inspect_coords.html`, `save_bg.html`, `test_composite.html`, `upload.html`) and `5` unreferenced root images (`earth_clean_bg.jpg`, `hero_earth_satellite_clean.jpg`, `reference_satellite.jpg`, `satellite_isolated_black.jpg`, `satellite_transparent.png`).
5. **Stale Build Directory:** `dist/index.html` (`190,580` B) reflects pre-G6 `index.html` (`191,214` B), not current `index.html` (`323,959` B).
6. **Empty Legacy Directories (`4`):** `data/external/`, `processed/`, `results/`, `src/data/processed/tiff_analysis/`.
7. **Tracked `node_modules/` in Git:** `7,144` tracked files committed in `883b2a5` despite `.gitignore`.

### 3.3 Unused Prototypes & Dead Modules
- `src/App.jsx` (`664` lines) — unmounted React prototype (`5` routes unimplemented, relies on static `src/data/*.js`).
- `src/services/apiService.js` (`166` lines) — dead ES-module API client never imported anywhere.
- `src/data/*.js` (`7` files) — mock data unused in active `index.html`.
- `initHeroSatellite()` in `index.html` — empty no-op function while `three.min.js` (`r128`) is loaded.

### 3.4 Incomplete Integrations & Pre-Existing Defects
- **Backend Split-Brain:** `aquasense_dev.db` (`7` tables, `0` rows, no `alembic_version`) is disconnected from `/api/v1/*` scientific endpoints, which read frozen CSVs/JSONs via `data_adapter.py`.
- **`app/routers/users.py` Contract & Status Bugs:** Duplicate email registration returns `{"error": "Email already registered"}` against `response_model=UserResponse` (triggering `ResponseValidationError` / HTTP 500), and invalid login returns HTTP 200 `{"message": "Invalid email or password"}`.
- **Auth Asymmetry:** `get_current_user` is enforced on `GET /wells/` only; `POST /wells/` and `groundwater`, `weather`, `predictions`, `spatial`, `alerts` CRUD routers remain unauthenticated.
- **Static Summaries Alongside Live CSVs:** `data_adapter.py` uses hardcoded constants for legacy KPI/AMDFE/benchmark fields alongside live CSV reads, and `index.html` risk filter buttons display static demo counts (`24`/`19`/`42`/`85`) while filtering `170` live stations (`38`/`88`/`17`/`27`).
- **Python 3.13 `SyntaxWarning`:** `src/08_10_stage3_decision_support.py` contains invalid escape sequences in a triple-quoted f-string (`readme_content`).

### 3.5 Missing / Outdated Documentation
- `README.md` describes PostgreSQL/Supabase without documenting SQLite dev fallback, Alembic (`migrations/`), `index.html` G6 Module A/B routes, or `/api/v1/{reliability,monitoring-priority}`.
- `PROJECT_REPORT.md` (`2026-12-04`) predates G6 Steps 3–6 (reports `0` `app/` tests).
- `docs/AMDFE_METHOD_FREEZE_v2.2.md` labels `WatLevel`/RMSE units in meters (`m`) instead of feet (`ft`) and cites robustness degradation numbers differing from `amdfe_v21_robustness_results.csv`.

### 3.6 Unverified Components
- **Live PostgreSQL Runtime (`LIM-PG-01`):** Only SQLite (`aquasense_dev.db` + disposable test DBs) and PostgreSQL env-var validation were verified; live PostgreSQL execution and `alembic upgrade head` on PostgreSQL remain untested.
- **AMDFE `ml/tests/` (`40` tests) & `ml/experiments/validate_amdfe_v2*.py`:** Not re-executed in G6/Step 8 (prior pass evidence recorded in `PROJECT_REPORT.md`).
- **Batch Research Scripts (`src/*.py`, `src/extensions/**/*.py`) & `ml/` Non-AMDFE Scaffolding:** No automated unit test suites exist; validated only via frozen output artifacts and Step 6.8 scientific parity checks.
- **Legacy CRUD Routers (`users.py`, `weather.py`, `spatial.py`) & Unused Prototype (`src/App.jsx`, `src/services/apiService.js`):** No automated runtime test coverage.
