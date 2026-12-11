# G6 Substep 8.7 — Documentation, Reports & Evidence Audit

**Project:** AquaSense AI — Hyperlocal Groundwater Intelligence Platform  
**Repository:** `C:\Users\athar\OneDrive\Desktop\EDI Project`  
**Git HEAD (Read-Only):** `a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20`  
**Audit Mode:** Strictly Read-Only (zero edits to existing documentation, source code, CSVs, or evidence)  
**Audit Cutoff:** Covers all pre-Step-8 documentation (`161` Markdown files, `10` metadata `.txt` files, `18` G6 `.csv` matrices, `9` G6 `.json` files) and all `53` pre-Step-8 evidence artifacts across `8` G6 evidence/screenshot subdirectories (inventoried in [g6_step8_7_evidence_inventory.csv](file:///c:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/g6_step8_7_evidence_inventory.csv)).

---

## 1. Documentation & Evidence Corpus Summary

| Corpus Category | Directory / Scope | File Count | Audit Coverage |
|---|---|---:|---|
| Root Project & Team Role Docs | `README.md`, `PROJECT_REPORT.md`, `4` member `.md` files | 6 `.md` | Full read-only inspection |
| Core ML Package Docs | `ml/README.md` | 1 `.md` | Full read-only inspection |
| Dataset & Raw Metadata Docs | `data/**/*.md`, `data/raw/**/*.txt`, `external/**/*.txt` | 19 `.md`, 10 `.txt` | Sampled & link/ref scanned |
| AMDFE Methodology & Audits | `docs/*.md`, `docs/*.csv` | 22 `.md`, 2 `.csv` | Key freeze/audit docs read + repo-wide scan |
| Research Extensions (G0, Mod A, Mod B, Track C) | `docs/research_extensions/*.md` + `stage08_9_recovery/` | 39 `.md` | G0 Task 4, Module A Task 13, Module B Task 23 read + scan |
| G6 Integration Reports (Steps 1–6) | `docs/research_extensions/g6_integration/` (excl. `g6_step8_*`) | 73 `.md`, 18 `.csv`, 9 `.json` | Key Step 1–6 reports read + repo-wide scan |
| Pytest Cache Note | `.pytest_cache/README.md` | 1 `.md` | Tool-generated (excluded from content audit) |
| **G6 Evidence & Screenshots** | `screenshots/`, `evidence_step4_6_4_7/`, `evidence_def47_01/`, `evidence_step5_*`, `evidence_step6_*` | **53 files** (`45` `.png`, `6` `.json`, `2` `.txt`) | **100% hashed, header/JSON-validated + representative visual PNG inspection** |

---

## 2. Detailed Documentation Audit Findings

### 2.1 Outdated Architecture & Directory Descriptions
1. **`README.md` Repository Tree (`lines 230–245`) is Obsolete:** Documents `AquaSense-AI/frontend/`, `backend/`, `amdf/`, and `tests/`, all of which were deleted in commits `9b9383e`–`a2f395b` (`origin/frontend`) and replaced by `index.html`, `src/`, `app/`, `ml/amdfe/`, `app/tests/`, `ml/tests/`, `src/extensions/`, `migrations/`, and `docs/research_extensions/`.
2. **`README.md` Development Status (`lines 317–350`) is Stale:** Lists XAI, Uncertainty, Recharge prediction, Risk/decision support, Backend integration, and GIS integration under *"In Progress"*, even though all are implemented and integrated, and omits Module A (`A0–A3` conformal reliability), Module B (`AquaSense_Priority_v1.0`), Alembic migrations, and `aquasense_dev.db`.
3. **`PROJECT_REPORT.md` Predates G6 Steps 2–6 (`Assessment Date: 2026-12-04`):**
   - Reports `495` project / `501` total files (`lines 15–16`), `0` automated tests for `app/` and `index.html` (`line 32`), *"no Alembic migrations"* (`line 204`), `index.html` at `3,893` lines with `6` views (`lines 40, 93`), and `dashboard_api.py` with `10` handlers / `19` routes (`line 221`).
   - Current state post-G6 includes `app/tests/` (`26` passing pytest tests), `alembic.ini` + `migrations/versions/0001_initial_schema.py`, `index.html` at `6,445` lines (`8` hash routes + GIS Priority Overlay + Data Explorer), `dashboard_api.py` with `/api/v1/reliability` and `/api/v1/monitoring-priority`, plus `src/extensions/`, `data/processed/advanced_ml/extensions/`, `models/extensions/`, and `docs/research_extensions/`.
4. **Early G6 Step 1 & Step 5 Snapshots Superseded by Later G6 Steps:**
   - `g6_integration_plan.md` (`lines 13–15`), `g6_application_architecture_audit.md` (`lines 4–5`), `g6_open_issues.csv` (`G6-O1`), and `g6_team_contribution_inventory.md` (`line 11`) targeted `src/App.jsx` for UI wiring before `g6_step1_3_revised_g6_plan.md` (`lines 14–15`) and `g6_step4_2_frontend_integration_specification.md` (`line 9`) clarified that `index.html` is the active production SPA and `src/App.jsx` is an unmounted prototype.
   - `g6_step5_1_database_architecture_audit.md` (`line 14`) and `g6_step5_database_api_defect_register.md` (`DB-02`, `DB-03`) state Alembic and FKs are absent—accurate at Step 5.1, but resolved in Step 5.6 (`alembic.ini`, `migrations/`, `models.py` FKs).
   - `g6_step4_6_4_7_final_audit_summary.md` (`line 39`) leaves `DEF-47-01` open; it was subsequently fixed in `g6_def47_01_data_explorer_correction_report.md`.

### 2.2 Missing Setup, Environment & Run Instructions
1. **`README.md` Lacks Executable Setup & Run Guide:** Contains zero commands to install Python/Node dependencies, configure `.env`, run Alembic (`alembic upgrade head`), start FastAPI (`uvicorn app.main:app`), serve `index.html`, or run `ml/tests` and `app/tests`.
2. **Missing `.env.example`:** Neither `.env.example` nor `.env` exists in the repository, yet `app/main.py` (`ENVIRONMENT`, `FRONTEND_ORIGIN`), `app/database/database.py` (`DATABASE_USER`, `DATABASE_PASSWORD`, `DATABASE_HOST`, `DATABASE_PORT`, `DATABASE_NAME`, `DATABASE_URL`), and `app/utils/jwt.py` (`SECRET_KEY`) enforce production runtime guards on these environment variables.
3. **Dependency Gaps in `requirements.txt`:**
   - `rasterio` (imported by `src/04_tiff_inspection.py`–`src/06_dataset_integration.py`) is omitted.
   - `ml/` dependencies (`numpy`, `pandas`, `scikit-learn`, `xgboost`, `lightgbm`, `shap`) use unbounded `>=` pins without a lockfile (`G0_task4` `G9.1`).
   - `psycopg2-binary==2.9.12` is listed in `requirements.txt` (`line 20`), but is absent from the active local Python 3.13.7 `.venv` (requiring Step 5.6 test accommodation for `No module named 'psycopg2'`).
4. **`ml/README.md` Incomplete Coverage (`lines 133–159, 177–196`):** Omits `ml/amdfe/`, `ml/tests/`, `validate_amdfe_v21_statistics.py`, and `validate_amdfe_v22_logic.py` (which require `PYTHONPATH=.` or `python -m` execution).

### 2.3 Broken References, Foreign Paths & Incorrect Filenames
1. **Incorrect Filename `task22_budget_summary.csv`:** Referenced in earlier Step 6 verification tracking (`g6_step6_8_supplemental_evidence_reconciliation.csv` `SUP-01`), resolved in `g6_step6_8_review04_task22_artifact_resolution.md`: the file does not exist; the actual Task 22 summary files are `task22_overall_budget_summary.csv` and `task22_regimewise_budget_summary.csv`.
2. **Hardcoded Local Machine Link (`docs/amdfe_v2_research_report.md:24`):** Links `[docs/amdfe_literature_gap_matrix.csv](file:///c:/Users/dell/Desktop/AMDFE/AquaSense-AI/docs/amdfe_literature_gap_matrix.csv)` pointing to a non-existent `C:\Users\dell\...` path.
3. **Missing Target / Placeholder References:**
   - `PROJECT_REPORT.md` references `src/main.jsx` (missing; `src/App.jsx` has no mount point).
   - `docs/amdfe_v21_audit.md:45` references `data/processed/amdfe_v{2,21}/observability/` directories that do not exist (`G0_task4` `G7.6`).
   - `data/processed/advanced_ml/recharge/methodology/implementation_plan.md` references superseded `src/08_10_recharge_prediction.py` (`G0_task4` `G1.1`).
   - `G0_task4_reproducibility_and_readiness.md:8` notes `AquaSense_AI_Research_Extension_Methodology_Blueprint.docx` is absent from the workspace.
   - `g6_step6_8_review03_complete_preservation_manifest.csv` (row 22) and `g6_step6_8_supplemental_preservation_manifest.csv` (row 11) recorded a 63-char truncated SHA-256 for `g6_step6_8_evidence_reconciliation.csv` (corrected to 64 chars in `g6_step6_8_review06_backup_baseline_report.md`).

### 2.4 Inconsistent API Descriptions & Runtime Contract Mismatches
1. **Endpoint Path Divergence (`Backend, Database & APIs.md` vs `app/routers/dashboard_api.py`):**
   - `Backend, Database & APIs.md` (`lines 29–56`) specifies `/api/wells`, `/api/wells/{well_id}`, `/api/wells/{well_id}/observations`, `/api/predictions`, `/api/recharge`, `/api/risk`, `/api/explanations/{well_id}`.
   - Actual `dashboard_api.py` exposes `/api/v1/{wells,groundwater,predictions,recharge,risk,amdfe,xai,health,reliability,monitoring-priority}` plus legacy aliases (`/wells/summary`, `/groundwater/overview`, `/predictions/overview`, `/recharge`, `/risk`, `/amdfe`, `/xai`, `/health`), while ORM CRUD routers mount at `/users/`, `/wells/`, `/groundwater/`, `/weather/`, `/predictions/`, `/spatial/`, `/alerts/`.
2. **Sample Payload Mismatch (`README.md:296-313` & `Frontend & GIS Dashboard.md:20-32`):** Illustrates `{well_id, latitude, longitude, observed_level, predicted_level, risk_level, recharge_potential, confidence}`, whereas actual `/api/v1/wells` returns `id`, `wellId`, `lat`, `lon`, `waterDepthFt`, `predictedDepthFt`, `predictedDeltaHFt`, `conformalLower90`, `conformalUpper90`, `rrpiScore`, `riskCategory`, and `/api/v1/reliability` & `/api/v1/monitoring-priority` are undocumented in `README.md` and `Backend, Database & APIs.md`.
3. **ORM Router Contract & Auth Bugs (`app/routers/users.py`, `wells.py`, `data_adapter.py`):**
   - `users.py:16-24` returns `{"error": "Email already registered"}` under `response_model=UserResponse` (HTTP 500 `ResponseValidationError`); `users.py:43-47` returns HTTP 200 on invalid login.
   - `wells.py:34` requires JWT (`get_current_user`) on `GET /wells/` while `POST /wells/` and `5` sibling CRUD routers are unauthenticated.
   - `data_adapter.py:143-157` (`get_well_by_id`) silently falls back to `wells[0]` on unknown `well_id`, conflicting with `/api/v1/monitoring-priority` (`404 Not Found`) and REST expectations.

### 2.5 Unit Discrepancies (`ft` vs `m`), Hardcoded Metrics & Unsupported Claims
1. **Widespread `ft` vs `m` Unit Confusion:** All `WatLevel` and `Delta_h` values in `Groundwater_Clean.csv` and `stage3_decision_support_matrix.csv` are in **feet (`ft`)**, yet:
   - `docs/AMDFE_METHOD_FREEZE_v2.2.md` (`lines 65–73, 82`) and `docs/amdfe_v22_final_research_report.md` (`lines 102–116`) label RMSE, $\Delta\text{RMSE}$, and 95% CIs in **meters (`m`)**.
   - `docs/research_extensions/module_b_task23_robustness_lab.md` (`lines 35, 47`) labels tail errors (`48.5–49.7 m`, `6.431 m`) and widths (`18.94–19.27 m`) in **meters (`m`)**.
   - `index.html` Well Information Panel displays `Uncertainty Envelope: ±0.9 m` directly below `ft` depths (confirmed visually in `gis_04_k16_rank1_popup_1536_dark.png`), and the Data Explorer modal labels `Level` in `m` (`5.68 m`, confirmed in `def47_01_explorer_dark_1536.png`).
   - `data_adapter.py` retains `waterDepthM` / `predictedDepthM` / `meanWaterDepthM` aliases carrying `ft` numeric values for backwards compatibility.
2. **Hardcoded & Contradictory Modality Claims in Runtime Adapter & UI:**
   - `app/services/data_adapter.py:823-831` (`get_amdfe_data()`) hardcodes `Sentinel-2 Multi-Spectral` (`quality: 88.0, completeness: 85.0, validity: 96.0, weight: 0.0`) and `get_recharge_data()` (`lines 707–708`) attributes weights to `SoilGrids` (`28%`) and `SRTM 30m DEM` (`20%`). Both directly contradict `docs/AMDFE_METHOD_FREEZE_v2.2.md:86`, `docs/amdfe_v22_final_claim_audit.md` (`CLM-07`), and `G0_task4` (`G2.1/G2.2`), which prove Modality D (`Sentinel-1/2`, `Landsat`, `SoilGrids`) and `SRTM DEM` are **unlinked / unavailable** (`README.txt` placeholders only).
   - `data_adapter.py` also hardcodes KPIs (`0.38`, `76.4`, `97.3%`), model benchmarks (`LightGBM 0.8107`), and global SHAP table rather than reading `unseen_well_model_comparison.csv`, `modality_quality_v21.csv`, and `xai_global_feature_importance.csv`.
   - `index.html` displays static GIS risk-filter counts (`Critical (24)`, `High (19)`, `Moderate (42)`, `Stable (85)` vs actual `38/88/17/27`), synthetic `Temp/Rain/Soil` values in Data Explorer, and `3,844` vs `3,943` observation counts across hero/health endpoints.
3. **Stress-Result & Research-Stage Table Mismatches:**
   - `AMDFE_METHOD_FREEZE_v2.2.md:70` cites `+193.0% / +55.9%` stress degradation figures that differ from `amdfe_v21_robustness_results.csv` (noted in `PROJECT_REPORT.md:42, 466`).
   - `G0_task4_reproducibility_and_readiness.md` documents persisted script-vs-disk/README drifts: `G7.2` (`stage2_model_summary.csv` & README), `G7.3` (`stage3` scenario README), `G8.1` (`08.5` README), and `G8.2` (stale counts in `08.6`/`08.7`/`08.10` READMEs).

### 2.6 Missing Scientific Limitations in Top-Level Documentation
`README.md` omits critical limitations established in AMDFE v2.2, Module A, Module B, and G6:
- **Spatial Cluster Undercoverage:** `Spatial_Cluster` conformal 90% PICP is `0.7690–0.7927` (`min` cluster `0.4532–0.4783`), well below nominal `0.90`.
- **Cold-Start Extrapolation Boundary:** For `N_prior = 0`, AMDFE `C2` (`21.51 ft` RMSE) underperforms unweighted `C0` (`17.42 ft`), and Module A `Cold_Start` P95 error reaches `48.5–49.7 ft`.
- **Task 19 Permanently Blocked:** `Widest_Interval` (`0/18` feasible) is excluded due to missing decision-time conformal intervals.
- **Open-Loop Scope Only:** Module B (`AquaSense_Priority_v1.0`) is a retrospective open-loop triage benchmark and does not prove prospective error reduction (`Random_Selection` achieves higher raw evaluability due to non-random historical persistence in dormant wells).
- **Modality D & Database Caveats:** Satellite/SoilGrids/DEM inputs are unlinked (`w_D = 0.0`), `aquasense_dev.db` is empty (`0` rows), and live PostgreSQL runtime is untested (`LIM-PG-01`).

---

## 3. Evidence & Screenshot Readability Audit

All `53` pre-Step-8 evidence artifacts under `docs/research_extensions/g6_integration/` (`45` PNG screenshots, `6` JSON telemetry files, `2` pytest TXT summaries) were structurally audited (`100%` valid PNG headers with non-zero dimensions `1536×900`, `1536×960`, `1280×800`, or `375×812`; `100%` valid UTF-8 JSON/TXT) and logged in [g6_step8_7_evidence_inventory.csv](file:///c:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/g6_step8_7_evidence_inventory.csv). Representative screenshots (`gis_04_k16_rank1_popup_1536_dark.png`, `step6_priority_1536_dark.png`, `def47_01_explorer_dark_1536.png`) were directly inspected visually:
- **Readability:** `53 / 53` artifacts are **READABLE** (`0` corrupt PNGs, `0` malformed JSONs, `0` empty files). Typography, contrast, charts, tables, popups, and responsive layouts are legible across dark and light themes.
- **Duplicate Evidence File Noted:** `evidence_step4_6_4_7/step4_7_mobile_375_dark.png` and `screenshots/g6_step4_4_mobile_375_dark.png` are byte-identical (`78,305` B, SHA-256 `b74b5f210baf003df53e936cce8bc96bd5ace2ba96adc00efcc4e6da3cb8c47a`).
- **Visual Defects Observed in Screenshots:** CartoDB `API KEY REQUIRED` basemap watermark (`gis_04`), static risk filter labels (`24/19/42/85`), `±0.9 m` panel unit mismatch (`gis_04`), and Data Explorer `m` labels + synthetic Temp/Rain/Soil values (`def47_01_explorer_dark_1536.png`).

---

## 4. Prioritized Improvement Recommendations (No Existing Docs Edited)

1. **P0 — Standardize Units to `ft` Everywhere:** Correct `m` -> `ft` labels in `docs/AMDFE_METHOD_FREEZE_v2.2.md`, `docs/amdfe_v22_final_research_report.md`, `docs/research_extensions/module_b_task23_robustness_lab.md`, and `index.html` (Well Information Panel & Data Explorer modal), and deprecate `*M` aliases in `data_adapter.py`.
2. **P0 — Remove Unlinked Modality D Hardcoding in `data_adapter.py` & UI:** Update `get_amdfe_data()`, `get_recharge_data()`, `get_groundwater_data()`, and `get_xai_data()` to parse `modality_quality_v21.csv`, `unseen_well_model_comparison.csv`, and `xai_global_feature_importance.csv` directly—removing fabricated `Sentinel-2` (`quality=88.0`) and `SoilGrids`/`DEM` weights, and replacing synthetic Temp/Rain/Soil values in Data Explorer.
3. **P1 — Update `README.md` & `PROJECT_REPORT.md` to Post-G6 Reality:** Replace the deleted `frontend/backend/amdf/tests` tree in `README.md`, add `.env.example` plus exact setup/run/test/Alembic commands, document `/api/v1/reliability` and `/api/v1/monitoring-priority`, reconcile `Backend, Database & APIs.md` endpoint paths, and add the missing scientific limitations section (spatial undercoverage, cold-start boundary, Task 19 blocked, open-loop scope, Modality D unlinked, `LIM-PG-01`).
4. **P1 — Fix Packaging & Foreign Links:** Add `rasterio` (and verify `psycopg2-binary` wheel compatibility) in `requirements.txt`, replace the `C:\Users\dell\...` link in `docs/amdfe_v2_research_report.md:24` with a relative path (`docs/amdfe_literature_gap_matrix.csv`), and formally retire or complete `src/App.jsx` + rebuild `dist/`.
5. **P2 — Fix Legacy Auth/ORM Bugs & Clean Git State:** Fix `POST /users/` HTTP 500 & `/users/login` HTTP 200 in `app/routers/users.py`, standardize JWT auth across CRUD routers, return HTTP 404 in `get_well_by_id()`, and commit/track Member 4 extensions and G6 changes on a clean release branch after review.
