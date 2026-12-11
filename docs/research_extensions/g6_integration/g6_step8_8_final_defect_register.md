# G6 Step 8.8 — Consolidated Final Defect, Limitation & Risk Register

**Project:** AquaSense AI — Groundwater Reliability, Prediction and Monitoring Intelligence System  
**Phase:** G6 Step 8.8 — Final Defect & Risk Consolidation (Strictly Read-Only on Existing Code, DB, Datasets & Prior Reports)  
**Machine-Readable Risk Register:** [`g6_step8_8_final_risk_register.csv`](file:///c:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/g6_step8_8_final_risk_register.csv) (`29` open items)  
**Consolidation Scope:** All G6 Steps 1–6 registers (`g6_open_issues.csv`, `g6_step4_6_4_7_defect_register.md`, `g6_step5_database_api_defect_register.md`, `g6_step5_7_final_defect_register.md`, `g6_step6_initial_defect_register.md`, `g6_step6_8_final_defect_register.md`, `g6_step6_8_review01`–`review06`), G0 baseline (`G0_task4_reproducibility_and_readiness.md`), and Step 8.1–8.7 audit reports.

---

## 1. Governance Rule & Summary Counts

- **No Silent Closures or Severity Downgrades:** No previously open defect or limitation was closed without documented verification evidence, and no severity was downgraded without basis. `LIM-PG-01` is retained at **Medium** (reflecting Step 6.8's `Low (for local dev); Medium (for PG deployment)` assessment rather than downgrading to Low), `G6-O2` (`GIT-UNTRACKED-01`) and `G6-O3` (`SCI-TASK19-01`) remain **High**, and `G0_task4` baseline reproducibility gaps remain represented at **Critical** / **High** with explicit mitigation context.
- **Total Open Items Consolidated:** **`29`**

| Severity | Count | Identifiers |
| :--- | ---: | :--- |
| **Critical** | **1** | `SCI-G0-BASE-01` |
| **High** | **6** | `SCI-TASK19-01`, `SCI-G0-HIGH-01`, `API-USERS-01`, `API-AUTH-01`, `GIT-UNTRACKED-01`, `PKG-ENV-01` |
| **Medium** | **9** | `LIM-PG-01`, `DB-DRIFT-01`, `API-ADAPTER-01`, `FE-PROTO-01`, `FE-EXPLORER-01`, `FE-TEST-01`, `SCI-MODD-01`, `DOC-UNIT-01`, `DOC-STALE-01` |
| **Low** | **8** | `LIM-GIS-LABEL-01`, `FE-MON-404-01`, `LIM-STEP68-01`, `LIM-STEP68-02`, `GIT-HYGIENE-01`, `CODE-SYNTAX-01`, `DOC-TASK22-01`, `DOC-REFS-01` |
| **Informational** | **5** | `DB-EMPTY-01`, `LIM-CARTO-01`, `LIM-WARN-01`, `LIM-STEP32-01`, `LIM-STEP32-02` |
| **Total Open** | **29** | All tracked in `g6_step8_8_final_risk_register.csv` |

---

## 2. Open Defects, Limitations & Risks (Grouped by Severity)

### 2.1 Critical (`1`)
1. **`SCI-G0-BASE-01` — Pre-Extension G0 Baseline Reproducibility Gaps (`G3.1`, `G4.2`, `G5.1`, `G7.1`, `G7.2`)**
   - **Component:** `models/`, `src/08_5`–`08_10`, `data/processed/advanced_ml/`
   - **Evidence:** `G0_task4_reproducibility_and_readiness.md`; `g6_step8_2_project_deliverables_audit.md` (§3.6); `g6_step8_6_team_integration_audit.md` (§2.4).
   - **Impact & Acceptance Boundary:** Root `models/` has `0` serialized `08.5`–`08.10`/AMDFE estimators, Stages `08.6`/`08.7` lack row-level predictions, raw `D_cal` residuals were discarded, and `08.5`–`08.9` (`778r` vs `783r`) plus Stage 2 scripts exhibit baseline drift. **Mitigation:** Stage 08.9 recovered models (`96` files in `models/extensions/stage08_9_recovery/`) and frozen Module A/B CSVs are `100%` intact and verified; therefore this does **not** block G6 application acceptance (`ACCEPTED WITH LIMITATIONS`), though it blocks raw end-to-end retraining/recalibration without an authorized additive harness.

### 2.2 High (`6`)
2. **`SCI-TASK19-01` (`G6-O3`) — Task 19 `Widest-Interval` Permanently Blocked (`0/18` Feasible)**
   - **Component:** `src/extensions/module_b_monitoring/task19_widest_interval.py`, `task19_interval_feasibility_audit.csv`
   - **Evidence:** `g6_open_issues.csv`, `g6_step8_3_scientific_artifact_integrity_report.md` (§4.2), `app/tests/test_dashboard_api_g6.py` (`test_task19_widest_interval_remains_blocked`).
   - **Impact:** `17` slices blocked for post-`t_d` leakage and `1` for future timestamps/partial coverage. Correctly blocked and surfaced in `/api/v1/monitoring-priority` (`blockedStrategies`) and `#/monitoring-priority` UI; must remain excluded.
3. **`SCI-G0-HIGH-01` — G0 High Reproducibility & Dependency Pinning Gaps (`G4.1`, `G4.3`, `G4.4`, `G5.2`, `G5.3`, `G6.1`, `G7.3`, `G9.1`, `G9.2`)**
   - **Component:** `data/processed/advanced_ml/`, `src/08_5`–`08_10`, `requirements.txt`, `.venv`
   - **Evidence:** `G0_task4_reproducibility_and_readiness.md`, `g6_step8_7_documentation_audit.md` (§2.2, §2.5).
   - **Impact:** Missing `08.5` validation (`409r`) and Stage 2/3 row-level predictions, missing `Temporal_Holdout` row in `conformal_calibration_summary.csv`, small cold-start calibration (`Cal_Cold_Obs <= 28`, `n_cal_cold = 1`), no raw `11,632 × 20` SHAP tensor, Stage 3 scenario table drift, unbounded `>=` ML pins, and `.venv` vs system Python (`shap` missing in system Python).
4. **`API-USERS-01` — Legacy `app/routers/users.py` HTTP 500 & HTTP 200 Contract Bugs**
   - **Component:** `app/routers/users.py` (`lines 16–24`, `43–47`)
   - **Evidence:** `g6_step8_4_backend_api_database_final_report.md` (§2.3.4), `g6_step8_6_team_integration_audit.md` (§2.3).
   - **Impact:** `POST /users/` returns `{"error": "Email already registered"}` under `response_model=UserResponse` (raising FastAPI `ResponseValidationError` / HTTP `500`), and `POST /users/login` returns HTTP `200` on invalid credentials instead of HTTP `401`. Unused by `index.html`, but **blocks deployment** if user registration/login endpoints are exposed.
5. **`API-AUTH-01` — Asymmetric Auth & Incomplete CRUD Coverage Across Legacy ORM Routers**
   - **Component:** `app/routers/{wells,groundwater,weather,predictions,spatial,alerts}.py`
   - **Evidence:** `g6_step8_4_backend_api_database_final_report.md` (§2.3.3, §4), `g6_step8_4_api_verification_matrix.csv` (`API-20`–`API-26`).
   - **Impact:** `GET /wells/` enforces `Depends(get_current_user)` (`401`), whereas `POST /wells/` and all `GET`/`POST` routes on `groundwater`, `weather`, `predictions`, `spatial`, and `alerts` have no JWT guard (`200` unauthenticated), and `PUT`/`PATCH`/`DELETE`/pagination are absent. **Blocks deployment** if legacy CRUD routes are publicly exposed.
6. **`GIT-UNTRACKED-01` (`G6-O2`) — Uncommitted Member 4 Extensions & G6 Integration Edits**
   - **Component:** Git working tree (`HEAD a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20`)
   - **Evidence:** `g6_open_issues.csv`, `g6_step8_1_final_repository_integrity_report.md` (§1, §3), `g6_step8_6` (§2.4).
   - **Impact:** `362` Member 4 local files (`src/extensions/`, `data/processed/advanced_ml/extensions/`, `models/extensions/`, `docs/research_extensions/`, `PROJECT_REPORT.md`), `6` new G6 code/test/migration files, `6` authorized modified tracked files, and G6 audit/evidence artifacts remain local-only. **Blocks deployment** from `origin/main` until cleanly committed on a reviewed release branch.
7. **`PKG-ENV-01` — Missing `.env.example`, Missing `rasterio` & Absent Local `psycopg2-binary`**
   - **Component:** Repository root, `requirements.txt`, `.venv`
   - **Evidence:** `g6_step8_2_project_deliverables_audit.md` (§3.1), `g6_step8_4` (§2.1, §2.3.5, §2.4), `g6_step8_7` (§2.2).
   - **Impact:** Production guards (`ENVIRONMENT=production`) raise `RuntimeError` without `FRONTEND_ORIGIN`, `SECRET_KEY`, and PostgreSQL `DATABASE_*`/`DATABASE_URL`, yet no `.env.example` exists; `rasterio` (imported by `src/04–06`) is missing from `requirements.txt`; `psycopg2-binary==2.9.12` is absent in local Python 3.13.7 `.venv`. **Blocks deployment** until `.env` and PostgreSQL driver are provisioned.

### 2.3 Medium (`9`)
8. **`LIM-PG-01` — Live PostgreSQL Runtime Not Tested Locally**
   - **Component:** `app/database/database.py`, `migrations/`, target PostgreSQL DB
   - **Evidence:** `g6_step5_7_final_defect_register.md`, `g6_step6_8_final_defect_register.md`, `g6_step8_4` (§1, §5).
   - **Impact:** Only SQLite (`aquasense_dev.db` + disposable DBs) and `test_postgresql_env_validation_without_live_pg` ran; `alembic upgrade head` and pytest on a live PostgreSQL instance remain unexecuted (**blocks PostgreSQL deployment**).
9. **`DB-DRIFT-01` — `aquasense_dev.db` Missing `alembic_version` & Schema Drift vs `models.py`**
   - **Component:** `aquasense_dev.db` (`65,536` B), `app/models/models.py`, `migrations/versions/0001_initial_schema.py`
   - **Evidence:** `g6_step8_4_backend_api_database_final_report.md` (§1, §5), `g6_step8_4_database_schema_inventory.csv`.
   - **Impact:** On-disk `aquasense_dev.db` lacks `alembic_version`, lacks `FOREIGN KEY (well_id)->wells.id ON DELETE RESTRICT` and `ix_*_well_id` indexes on `alerts`/`groundwater_data`/`predictions`, and lacks unique `ix_wells_well_id` on `wells` (unlike disposable Alembic DBs, because `create_all` and `0001_initial_schema.py` skip existing tables). Target DBs must be initialized fresh via `alembic upgrade head`.
10. **`API-ADAPTER-01` — Legacy `data_adapter.py` Fallbacks & Hardcoded Summaries**
    - **Component:** `app/services/data_adapter.py`
    - **Evidence:** `g6_step8_4` (§2.3.1–2), `g6_step8_4_api_verification_matrix.csv` (`API-10`), `g6_step8_7` (§2.5.2).
    - **Impact:** `get_well_by_id()` (`lines 143–157`) silently falls back to `wells[0]` (HTTP `200`) on unknown `well_id` instead of HTTP `404`; `/api/v1/predictions` (`line 558`) falls back to `trend_all` on invalid `timeframe`; `get_amdfe_data()`, `get_recharge_data()`, `get_xai_data()`, and `get_groundwater_data()` hardcode summary values including unlinked `Sentinel-2` (`quality=88.0`) and `SoilGrids`/`DEM` weights (`28%`/`20%`).
11. **`FE-PROTO-01` (`G6-O1`) — Unmounted React Prototype, Stale `dist/` & Unused Three.js Stub**
    - **Component:** `src/App.jsx`, `src/services/apiService.js`, `src/data/*.js`, `dist/index.html`, `index.html`
    - **Evidence:** `g6_open_issues.csv`, `g6_step8_2` (§2.1, §3.3), `g6_step8_5` (§1), `g6_step8_6` (§2.1).
    - **Impact:** `src/main.jsx` is missing so `src/App.jsx` (`664` lines, static mocks) is unmounted; `apiService.js` (`166` lines) is dead code; `dist/index.html` (`190,580` B) lags `index.html` (`323,959` B); `index.html` loads `three.min.js` (`r128`) for an empty `initHeroSatellite()` no-op.
12. **`FE-EXPLORER-01` — Data Explorer & Dashboard Static Card Discrepancies**
    - **Component:** `index.html` (`#explorer-modal`, `#page-dashboard`, `#page-recharge-analysis`, Home XAI)
    - **Evidence:** `g6_step8_5` (§2.3, §2.6, §2.9, §2.10), `g6_step8_5_frontend_workflow_matrix.csv` (`WF-04`, `WF-07`, `WF-10`, `WF-11`), `g6_step8_7` (§2.5).
    - **Impact:** `#explorer-township` only contains `All Townships` (`township` unused in `filterExplorerTable()` at `index.html:4595`), modal/CSV header (`Water_Depth_m`) label values in `m` despite `ft` data, Temp/Rain/Soil values are synthetic, and Dashboard KPI cards show static `m` values (`50.7 m`/`52.3 m`) alongside `ft` chart.
13. **`FE-TEST-01` (`G6-O5` Partial) — No Automated JS Unit / E2E Test Runner**
    - **Component:** `package.json`, `index.html`
    - **Evidence:** `g6_open_issues.csv`, `g6_step8_6_team_integration_audit.md` (§2.1).
    - **Impact:** Backend pytest (`26` tests) was added, while frontend regressions remain verified via scripted Chrome CDP sessions rather than an `npm test` suite.
14. **`SCI-MODD-01` (`G2.1`, `G2.2`) — Modality D & SRTM DEM Unlinked (`w_D = 0.0`)**
    - **Component:** `data/raw/{satellite,soil,elevation}`, `ml/amdfe/`
    - **Evidence:** `G0_task4` (`G2.1`, `G2.2`), `g6_step8_2` (§3.1.3), `g6_step8_3`.
    - **Impact:** Sentinel-1/2, Landsat, SoilGrids, and SRTM DEM exist only as `README.txt` placeholders (`DEM_Elevation = 100% NaN`, `R_D = 0.0`).
15. **`DOC-UNIT-01` (`G8.3`) — `ft-vs-m` Unit Mismatches Across Docs, UI & Adapter**
    - **Component:** `docs/AMDFE_METHOD_FREEZE_v2.2.md`, `docs/amdfe_v22_final_research_report.md`, `docs/research_extensions/module_b_task23_robustness_lab.md`, `index.html`, `app/services/data_adapter.py`
    - **Evidence:** `G0_task4` (`G8.3`), `g6_step8_2` (§3.5), `g6_step8_7` (§2.5.1).
    - **Impact:** `WatLevel`/`Delta_h` are in feet (`ft`), yet AMDFE v2.2 docs, Task 23 report, Data Explorer, Well Panel (`±0.9 m`), and legacy `*M` adapter keys label/present them in meters (`m`).
16. **`DOC-STALE-01` — Outdated `README.md`, `PROJECT_REPORT.md`, `Backend, Database & APIs.md` & `ml/README.md`**
    - **Component:** Top-level and package documentation
    - **Evidence:** `g6_step8_7_documentation_audit.md` (§2.1, §2.2, §2.4, §2.6), `g6_step8_2` (§3.5).
    - **Impact:** `README.md` depicts deleted `frontend/backend/amdf/tests` dirs, omits setup/Alembic/`.env`/Module A&B/limitations, and marks implemented modules "In Progress"; `PROJECT_REPORT.md` (`2026-12-04`) predates G6 Steps 2–6; `Backend, Database & APIs.md` paths diverge from `/api/v1/*`.

### 2.4 Low (`8`)
17. **`LIM-GIS-LABEL-01` — Static GIS Risk Filter Button Labels & `±0.9 m` Panel Text** (`index.html` `#page-groundwater-map`: `24/19/42/85` demo labels vs live `38/88/17/27`, plus static `±0.9 m` at `index.html:2222`; `g6_step8_5_gis_verification_matrix.csv` `GIS-01`, `GIS-08`, `GIS-13`).
18. **`FE-MON-404-01` — Monitoring Priority Nonexistent `well_id` UX** (`index.html` `#/monitoring-priority`: `HTTP 404` triggers `#mon-status-banner` and hides `#mon-content-container` instead of rendering `#mon-rankings-empty`; `g6_step8_5` `WF-13`).
19. **`LIM-STEP68-01` — Regression Probes vs Load/Penetration Testing** (`g6_step6_7`, `g6_step6_8`, `g6_step8_4`: single-request latency timings and targeted SQLi/validation probes are not multi-user load benchmarks or full security penetration testing).
20. **`LIM-STEP68-02` — Missing Pre-G6 External Backups for 2 Adapter/Router Files & Historical Manifest Typo** (`AquaSense_G6_SafetyBackups\`: `BASELINE_NOT_AVAILABLE` for `dashboard_api.py` & `data_adapter.py` [LF blobs preserved in Git `HEAD a8bbf6d`]; Step 6.8 `preservation_verification.md` verified post-Step-5.6 checkpoint; `63`-char hash typo in `review03`/supplemental CSVs corrected in `review06`).
21. **`GIT-HYGIENE-01` — Tracked `node_modules/`, Duplicate Files & Obsolete Root Utilities** (`7,144` tracked `node_modules/` files causing `.vite/deps/` `M` status; `7` obsolete root HTML tools; `5` unused root images; duplicate `1000121017.png == hero_bg.jpg` & groundwater CSVs; `vite.config.mjs`; `4` empty legacy dirs; duplicate Step 4.4/4.7 PNG).
22. **`CODE-SYNTAX-01` — Python 3.13 `SyntaxWarning` & Zero Batch-Script Unit Tests** (`src/08_10_stage3_decision_support.py` invalid escape sequences in `readme_content`; `0` unit tests on `36` batch research scripts).
23. **`DOC-TASK22-01` — `task22_budget_summary.csv` Historical Document Misnomer** (referenced in `SUP-01`, confirmed non-existent on disk and backup; canonical files are `task22_overall_budget_summary.csv` and `task22_regimewise_budget_summary.csv` per `review04`, Step 8.3, Step 8.7).
24. **`DOC-REFS-01` — Broken Foreign Path & Minor Scientific Text Drifts** (`docs/amdfe_v2_research_report.md:24` `C:\Users\dell\...` link; `amdfe_v21_audit.md:45` missing `observability/` dirs; `AMDFE_METHOD_FREEZE_v2.2.md:70` stress numbers vs `amdfe_v21_robustness_results.csv`; `module_b_task21_final_scientific_review.md:15` K=32/48 label swap vs canonical CSVs; `G0_task4` `G1.1/G8.1/G8.2` drifts).

### 2.5 Informational (`5`)
25. **`DB-EMPTY-01` (`DB-01`) — `aquasense_dev.db` Intentionally Empty Under Accepted Hybrid Architecture** (`7` tables, `0` rows; `/api/v1/*` serves frozen CSVs/JSONs; legacy CRUD routes return `[]` until seeded).
26. **`LIM-CARTO-01` — CartoDB Voyager External Basemap API-Key Watermark** (`HTTP 200` upstream tiles carry Carto's baked-in `API KEY REQUIRED` watermark; markers/overlays unaffected).
27. **`LIM-WARN-01` — `11` Pre-Existing Pytest Deprecation Warnings** (`2` Starlette/AnyIO, `7` Pydantic V2 `class Config` in `app/schemas/user.py`, `2` Alembic `path_separator`; `26/26` tests pass).
28. **`LIM-STEP32-01` — Module A & Module B Scientific Scope Boundaries** (Module A retrospective empirical reliability over dependent splits—no conditional/future guarantee, `Spatial_Cluster` `PICP90 = 0.7690–0.7927`, `min = 0.4532–0.4783`, `Temporal Cold_Start N = 8`, `15.03%` A3 fallback; Module B retrospective open-loop capture triage—identical `161/162` well pool across regimes, no prospective operational claim).
29. **`LIM-STEP32-02` — Windows Sandbox Loopback Constraint for Starlette `TestClient`** (`BypassSandbox: true` required on Windows due to `socket.socketpair()` blocking inside network-isolated sandboxes).

---

## 3. Historically Resolved / Clarified Items (Verified With Evidence)

| Historical ID | Summary | Verification Evidence |
| :--- | :--- | :--- |
| **`DEF-47-01` (`DEF-ST-01`)** | Orphaned Data Explorer `#explorer-modal` & CSV export markup missing in `index.html` | **Resolved** in `g6_def47_01_data_explorer_correction_report.md`; re-verified live in Step 8.5 (`WF-11`: `20/3,844` rows, CSV download `2,264` B). |
| **`DB-02`** | Missing `ix_wells_well_id` unique index, `ondelete="RESTRICT"` FKs, SQLite `PRAGMA foreign_keys=ON` | **Resolved in code/migrations** in Step 5.6 (`models.py`, `database.py`, `0001_initial_schema.py`), verified on disposable DBs (`5/5` tests in `test_database_integration_g6.py`). *(Pre-G6 `aquasense_dev.db` drift tracked separately as `DB-DRIFT-01`.)* |
| **`DB-03`** | Missing Alembic migration framework | **Resolved in code** in Step 5.6 (`alembic.ini`, `migrations/`), verified on disposable DBs (`alembic upgrade head`). *(Pre-G6 `aquasense_dev.db` drift tracked as `DB-DRIFT-01`.)* |
| **`GIS-RUNTIME-01`** | Initial Step 6.8 `NOT TESTED` GIS runtime checks (`DevToolsActivePort` ENOENT) | **Resolved** in `g6_step6_8_review05_gis_runtime_resolution.md` (`9/9` PASS) and re-verified in Step 8.5 (`14/14` GIS checks PASS). |
| **`FRONTEND-COUNT-01`** | Step 6 `11` vs `12` frontend item count ambiguity | **Clarified** in `g6_step6_8_supplemental_gis_verification.md` and Step 8.5 (`8` hash routes + `4` embedded/overlay features = `12` items). |
| **`G6-O4`** | Unverified live remote sync in Step 1 (`git fetch` initially prohibited) | **Resolved** in Step 2A (`g6_step2a_remote_sync_audit.md`) and Step 8.1 (`origin/main` = `HEAD a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20`, `0` ahead on all member branches). |
| **`G6-O5` (Backend)** | Missing backend pytest integration suite in Step 1 | **Resolved** in Steps 3.2 & 5.6 (`26/26` pytest tests passing in `app/tests/`). *(Frontend JS test gap remains open as `FE-TEST-01`.)* |
