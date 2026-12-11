# AquaSense AI — Comprehensive Technical Analysis & Feature Report

**Repository:** `c:\Users\athar\OneDrive\Desktop\EDI Project`  
**Study Domain:** Phelps County, South-Central Nebraska, USA (High Plains / Ogallala Aquifer, 2000–2025)  
**Assessment Date:** 2026-12-04  
**Analysis Method:** 100% empirical AST/static extraction (`.venv\Scripts\python.exe`, Python 3.13.7), read-only SQLite inspection (`file:aquasense_dev.db?mode=ro`), live verification suite execution, and direct inspection of frozen CSV/JSON artifacts.

---

## 1. Title & Executive Summary

**AquaSense AI** is a hyperlocal groundwater-level intelligence, adaptive multimodal fusion, explainable AI (TreeSHAP), conformal uncertainty quantification, and GIS decision-support platform targeting 170 groundwater monitoring wells across Phelps County, Nebraska. The repository combines a modular Python machine-learning and **Adaptive Multimodal Data Fusion Engine (AMDFE v1 → v2 → v2.1 → frozen v2.2)** library (`ml/`), a 20-script chronological research pipeline (`src/*.py`), a dual-mode FastAPI backend (`app/`), and an interactive Leaflet/Chart.js web dashboard (`index.html` + prototype React/Vite scaffold in `src/`).

### Repository-Wide Empirical Totals
- **Total Non-Environment / Non-VCS Files:** **501 files** (excluding `.git/`, `.venv/`, `node_modules/`, `__pycache__/`)
  - **495 project files** mapped disjointly across Subsystems **S1–S7** (**28 features**, `F1.1`–`F7.1`)
  - **6 IDE metadata files** under `.idea/` (explicitly accounted in Section 8)
  - **5 empty placeholder/legacy directories** (`F5.3`: `data/external/`, `models/`, `processed/`, `results/`, `src/data/processed/tiff_analysis/`)
- **Total Repository Size (501 files):** **241,371,818 bytes (230.19 MiB)** (`241,365,426` bytes across S1–S7 + `6,392` bytes in `.idea/`)
- **Stratified Source & Artifact Volume:**
  - **Python Code SLOC:** **18,568** non-blank, comment/docstring-stripped lines across **80 `.py` files** (`18` in `app/`, `42` in `ml/`, `20` in `src/`)
  - **JS / JSX / MJS Code SLOC:** **1,566** lines (`src/App.jsx`, `vite.config.js`, `vite.config.mjs` [1 SLOC], `src/services/apiService.js`, `src/data/*.js`)
  - **HTML Code SLOC:** **6,953** lines (`index.html`: 3,214 SLOC; `dist/index.html`: 3,214 SLOC; 7 root `.html` utilities: 525 SLOC)
  - **Total Code SLOC:** **27,087** lines
  - **Doc / Config Lines (S1–S7):** **8,825** total lines (+ **140** lines in `.idea/`)
  - **CSV Data Records:** **228,845** data rows (excluding headers) across 236 `.csv` files (`24,906` raw + `203,900` processed + `39` in `docs/`)
  - **Binary Artifacts:** **99** binary files (`26` raw `.tif`, `64` `.png` [`62` in `F5.2` + `2` in `F7.1`], `2` `.joblib`, `6` `.jpg`, `1` `.db`)
- **Live Verification Summary:**
  - `unittest discover -s ml/tests -v`: **40 / 40 tests passing** (`1.305s`)
  - `ml/experiments/validate_amdfe_v21_statistics.py`: **PASS (0 errors)** (requires `PYTHONPATH=.`)
  - `ml/experiments/validate_amdfe_v22_logic.py`: **PASS (15/15 architectural & logical invariants verified)** (requires `PYTHONPATH=.`)
  - `app/` FastAPI and Frontend (`index.html` / `src/`): **0 automated tests**
- **Overall Project Health Score:** **74.1 / 100 (Grade C — Functional / Prototype)** across all **28 features**
  - **Code-Only Mean Score (23 Track A features):** **73.8 / 100 (Grade C)**
  - **Assets & Documentation Mean Score (5 Track B features):** **75.7 / 100 (Grade B)**

### Top 5 Architectural & Engineering Findings
1. **Strong Scientific Core (`S2: 90.9 / A`, `F5.2: 96.2 / A`, `F6.2: 95.8 / A`):** `ml/` implements strict leakage prevention (`TIFF_Value` purged, causal `Y - 1` weather lag, grouped unseen-well splits), decoupled $R_m$ source reliability and $A_{i,m}$ context observability, 40 passing unit tests, and 15 machine-verified v2.2 invariants.
2. **Backend Split-Brain & ORM Contract Defects (`S1: 68.4 / C`):** `aquasense_dev.db` has all 7 SQLAlchemy tables created with **0 rows**, while `dashboard_api.py` + `AquaSenseDataAdapter` actively serve frozen CSV/JSON artifacts (mixing live CSV reads with hardcoded KPI/benchmark/AMDFE/global-SHAP constants). Meanwhile, `app/routers/users.py` returns `{"error": ...}` against `response_model=UserResponse` (causing an HTTP 500 `ResponseValidationError` on duplicate email) and HTTP 200 on invalid login, and `app/routers/wells.py` enforces `get_current_user` only on `GET /wells/` while leaving `POST /wells/` and 5 sibling CRUD routers unauthenticated.
3. **Frontend Split-Brain & Dead 3D Stub (`S4: 64.5 / C`):** `index.html` (3,893 lines) is the active production SPA and the direct build source for `dist/index.html`; it loads `three.min.js` (`r128`) at line 91 while `initHeroSatellite()` (line 3859) is an empty no-op stub rendering static `hero_bg.jpg` instead. `src/App.jsx` (664 lines) is an unmounted React prototype (missing `src/main.jsx`) implementing only `/` plus modals while declaring 5 unimplemented routes.
4. **Research Script Monolithic Debt (`S3: 75.8 / B`):** The 20 chronological `src/*.py` scripts (`12,759` Python SLOC) establish strong empirical evidence (TreeSHAP, Split Conformal/CQR, Stage 1–3 recharge decision support), but rely on monolithic procedural top-level scripts up to `2,011` lines (`src/05_tiff_spatial_analysis.py`) and top-level decision complexity up to `117` (`src/08_4_irregular_observation_features.py`), with a Python 3.13 `SyntaxWarning` originating in `src/08_10_stage3_decision_support.py` (`readme_content` triple-quoted f-string, lines `1000–1147`, reported at lines `1147–1161`) and `rasterio` omitted from `requirements.txt`.
5. **Unit-Label & Unlinked-Modality Honesty (`ft` vs. `m`, Modality D):** All underlying `WatLevel` and `Delta_h` values are in **feet (`ft`)** below ground surface (`Groundwater_Clean.csv`, `ml/README.md`, `data_adapter.py`), whereas `docs/AMDFE_METHOD_FREEZE_v2.2.md` labels RMSE/CI values in **meters (`m`)** and cites robustness degradation numbers (`+193.0% / +55.9%`) that differ from `amdfe_v21_robustness_results.csv`. Modality D (Sentinel-1/2, Landsat, SoilGrids) remains unlinked (`R_D = 0.0`, `w_D = 0.0`), and 5 placeholder directories (`F5.3`) remain empty.

---

## 2. System Architecture & Subsystem Overview

### Runtime & Research Data Flow

```text
+-----------------------------------------------------------------------------------+
| S5: RAW & EXTERNAL DATA (F5.1: 41 files, 19.54 MiB)                               |
|   data/groundwater/Groundwater_Clean.csv (3,943 rows, 170 wells, WatLevel [ft])   |
|   data/raw/weather/NASA_POWER_2000_2025.csv                                       |
|   data/raw/groundwater/Groundwater_2000..2025.tif (26 TIFFs -> LEAKAGE EXCLUDED)  |
|   data/raw/{satellite,soil,elevation}/README.txt (Modality D: UNAVAILABLE)        |
+-----------------------------------------+-----------------------------------------+
                                          |
           +------------------------------+------------------------------+
           v                                                             v
+--------------------------------------------+    +---------------------------------+
| S3: RESEARCH PIPELINE (src/01..08_10)      |    | S2: CORE ML & AMDFE (ml/)       |
|   F3.1–F3.7 (20 scripts, 12,759 SLOC)      |    |   F2.1–F2.6 (42 files, 4,405    |
|   - TIFF leakage discovery (F3.2)          |    |     SLOC, 40/40 unit tests)     |
|   - Irregular obs + 10-seed/5-fold (F3.5)  |    |   - Leakage-safe loader (F2.1)  |
|   - TreeSHAP + Conformal/CQR (F3.6)        |    |   - AMDFE v1 -> v2.2 (F2.3-2.4) |
|   - Stage 1-3 RRPI & Decision Tiers (F3.7) |    |   - E1-E10 + validators (F2.5)  |
+----------------------+---------------------+    +----------------+----------------+
                       |                                           |
                       +---------------------+---------------------+
                                             v
+-----------------------------------------------------------------------------------+
| S5/S6: FROZEN ARTIFACTS & SPECS (F5.2: 294 files, 206.00 MiB | F6.2: 41 docs)     |
|   data/processed/ml_validation/groundwater_ml_leakage_safe.csv (3,844 rows)       |
|   data/processed/advanced_ml/{unseen_well,uncertainty,xai,recharge/stage3}/*.csv  |
|   data/processed/amdfe_v21/{experiments,statistics,quality,robustness}/*.csv      |
+-----------------------------------------+-----------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
| S1: FASTAPI SERVICE (app/: 20 files, 1,404 SLOC)                                  |
|   LIVE ARTIFACT PATH (F1.5):                                                      |
|     AquaSenseDataAdapter -> dashboard_api.py (19 GET bindings on /api/v1/*)       |
|   PARALLEL ORM CRUD PATH (F1.1–F1.4 — UNPOPULATED):                               |
|     users/wells/groundwater/weather/predictions/spatial/alerts <-> aquasense_dev.db|
|     (7 SQLAlchemy tables, currently 0 rows across all tables)                     |
+-----------------------------------------+-----------------------------------------+
                                          | HTTP JSON (2s timeout + local fallback)
              +---------------------------+---------------------------+
              v                                                       v
+-----------------------------------------------+   +-------------------------------+
| S4: ACTIVE PRODUCTION SPA (F4.1 & F4.2)       |   | S4: REACT PROTOTYPE (F4.3/4.4)|
|   index.html (3,893 lines, 3,214 SLOC)        |   |   src/App.jsx (624 SLOC)      |
|   -> dist/index.html (Vite build output)      |   |   src/services/apiService.js  |
|   6 views, 3 modals, Leaflet GIS, Chart.js    |   |   src/data/*.js (7 fallbacks) |
|   (three.min.js loaded; initHeroSatellite=noop)|   |   (src/main.jsx MISSING)      |
+-----------------------------------------------+   +-------------------------------+
```

### Subsystem Inventory Summary (S1–S7)

| Subsystem | Scope | Features | Files | Code SLOC | Doc/Config Lines | CSV Rows | Bytes (MiB) | Avg Py Comp | Subsystem Score |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **S1** | Backend Service & Data Adapter (`app/`) | 5 | 20 | 1,404 | 36 | 0 | 130,552 (0.12 MiB) | 3.31 | **68.4 (C)** |
| **S2** | Core ML & AMDFE Package (`ml/`) | 6 | 42 | 4,405 | 0 | 0 | 272,844 (0.26 MiB) | 4.99 | **90.9 (A)** |
| **S3** | Research & Modeling Pipeline Scripts (`src/*.py`) | 7 | 20 | 12,759 | 0 | 0 | 640,595 (0.61 MiB) | 2.29 | **75.8 (B)** |
| **S4** | Frontend & GIS Decision-Support Dashboard (`index.html`, `src/`, `dist/`) | 4 | 17 | 7,994 | 2,535 | 0 | 1,182,451 (1.13 MiB) | N/A | **64.5 (C)** |
| **S5** | Datasets, Model Artifacts & Output Repositories (`data/`, `external/`, `F5.3`) | 3 | 335 | 0 | 807 | 228,806 | 236,486,564 (225.53 MiB) | N/A | **66.2 (C)** |
| **S6** | Methodology, Research Audits & Engineering Docs (`docs/`, root `*.md`) | 2 | 48 | 0 | 5,447 | 39 | 390,023 (0.37 MiB) | N/A | **89.9 (B)** |
| **S7** | Standalone Root Canvas Utilities & Intermediate Visuals | 1 | 13 | 525 | 0 | 0 | 2,262,397 (2.16 MiB) | N/A | **21.5 (F)** |
| **Project Total (S1–S7)** | **All 28 Features** | **28** | **495** | **27,087** | **8,825** | **228,845** | **241,365,426 (230.18 MiB)** | — | **74.1 (C)** |
| **IDE Metadata** | `.idea/` (6 files, excluded from scoring) | — | 6 | 0 | 140 | 0 | 6,392 (0.01 MiB) | N/A | — |
| **Grand Total** | **Complete Repository (Non-VCS/Non-Env)** | **28** | **501** | **27,087** | **8,965** | **228,845** | **241,371,818 (230.19 MiB)** | — | — |

*(Note: `F4.2` is a non-additive `<script>` functional slice of `index.html` whose file count, bytes, and total lines are owned by `F4.1` so `index.html` is never double-counted. `S5` doc lines reflect `README.md`/`.txt` files in `F5.1` and `xai_local_explanations.json` in `F5.2`; `S6` CSV rows reflect the 2 CSV matrices in `docs/`.)*

---

## 3. Scoring Rubric Definition

Every feature is scored deterministically on a **0–100 scale** across five weighted dimensions derived from AquaSense AI's engineering and scientific requirements:

| Dimension | Weight | What It Measures |
|---|---:|---|
| **D1. Implementation Completeness & Functional Depth** | **30%** | Scope realized vs. documented specs; absence of stubs, broken contracts, or unimplemented routes. |
| **D2. Code Quality, Modularity & Complexity Discipline** | **20%** | Modular structure vs. monolithic scripts, separation of concerns, error handling, cyclomatic/branching complexity. |
| **D3. Testing, Leakage Audit & Empirical Validation** | **25%** | Automated `unittest` suites, statistical/leakage validation audits, conformal/bootstrap checks, empirical outputs. |
| **D4. Cross-Layer Integration & Operational Readiness** | **15%** | Active wiring across subsystems, production env guards, populated vs. empty DBs, active vs. prototype status. |
| **D5. Documentation & Scientific Traceability** | **10%** | Docstrings, inline contracts, dedicated `.md` specs, unit disclosures (`ft` vs. `m`), limitation honesty. |

$$\text{Feature Score} = 0.30 \cdot D_1 + 0.20 \cdot D_2 + 0.25 \cdot D_3 + 0.15 \cdot D_4 + 0.10 \cdot D_5$$

### Dual-Track Bands & Intra-Band Determinism
- **Track A (Code & Executable Features: `F1.1`–`F4.4`, `F7.1` — 23 features):**
  - **D1:** `90–100` (mid 95) complete end-to-end; `70–89` (mid 80) core complete with minor gaps; `45–69` (mid 57) partial/prototype/0-row DB; `0–44` (mid 22) stub or offline utility.
  - **D2:** `90–100` (mid 95) modular (`avg <= 5`, `max <= 15`); `70–89` (mid 80) moderate (`avg <= 10`, `max <= 30`) or minor smells; `45–69` (mid 57) monolithic procedural script or `max > 30`; `0–44` (mid 22) unstructured throwaway code.
  - **D3:** `90–100` (mid 95) automated `unittest` + leakage/statistical audit; `70–89` (mid 80) programmatic audit/bootstrap/CSV validation without unit tests; `40–69` (mid 55) manual/runtime verification only, 0 automated tests; `0–39` (mid 20) zero tests and zero programmatic validation.
  - **D4:** `90–100` (mid 95) active production/runtime pipeline with env guards; `70–89` (mid 80) integrated with caveats; `45–69` (mid 57) standalone batch script or prototype; `0–44` (mid 22) unwired/orphaned.
  - **D5:** `90–100` (mid 95) comprehensive docstrings/unit disclosures; `70–89` (mid 80) good headers/READMEs with minor inconsistencies; `45–69` (mid 57) minimal comments; `0–44` (mid 22) undocumented.
  - **Track A Adjustments from Midpoint:** `-5` per confirmed bug/contract mismatch; `-5` for hardcoded summary values alongside live CSVs; `-5` for auth asymmetry or missing pagination/filtering; `-5` if `Max Complexity > 30`; `-10` if runtime/API feature has `0` automated tests; `+5` if 100% deterministic & guarded with production env checks.
- **Track B (Data, Documentation & Structural Assets: `F5.1`–`F6.2` — 5 features):**
  - Bands cover Completeness (D1), Structural Organization & Schema Hygiene (D2), Provenance & Data Integrity (D3), Downstream Consumption (D4), and Unit/Boundary Clarity (D5); `0–44` (`0–39` on D3) applies to empty placeholder directories (`F5.3`).
  - **Track B Adjustments from Midpoint:** `-5` per unit/staleness discrepancy (`m` vs. `ft`, outdated tree); `-5` per unlinked promised modality (Modality D); `+5` if machine-audited with SHA-256 immutability, leakage CSVs, or canonical math freeze.

### Aggregation Formulas & Grade Tiers
- **Subsystem Score:** $S_k = \frac{1}{|F_k|} \sum_{f \in F_k} \text{Feature Score}(f)$ (rounded to 1 decimal place).
- **Overall Project Health Score:** $\frac{1}{28} \sum_{i=1}^{28} \text{Feature Score}(f_i)$ (plus **Code-Only Mean** across the 23 Track A features).
- **Grade Tiers:** **A** `90.0–100.0` (Exemplar) | **B** `75.0–89.9` (Strong / Operational) | **C** `60.0–74.9` (Functional / Prototype) | **D** `40.0–59.9` (Partial / Debt-Heavy) | **F** `0.0–39.9` (Placeholder / Orphaned).

---

## 4. Master Feature Summary Table

| Feature ID | Feature Name | Subsystem | Track | Files | Code SLOC / Doc Lines | Symbols | Complexity | Tests / Audits | D1 | D2 | D3 | D4 | D5 | Total Score | Grade |
|---|---|---|---|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---|
| **F1.1** | FastAPI App Bootstrap, Config & CORS | S1 | A | 2 | 64 SLOC / 36 Doc | 1 fn, 1 route | Avg 1.00, Max 1 (`home`), Top 8 | 0 unit tests | 80 | 85 | 45 | 95 | 57 | **72.2** | **C** |
| **F1.2** | DB Engine, ORM Schema & Pydantic | S1 | A | 5 | 252 SLOC / 0 Doc | 29 cls (7 ORM, 15 schemas), 1 fn | Avg 1.00, Max 1 (`get_db`), Top 10 | 0 tests; 7 tables (0 rows) | 57 | 85 | 45 | 75 | 57 | **62.3** | **C** |
| **F1.3** | Auth, Password Hashing & JWT | S1 | A | 4 | 121 SLOC / 0 Doc | 6 fn, 2 routes | Avg 2.00, Max 4 (`get_current_user`) | 0 unit tests | 75 | 75 | 45 | 75 | 57 | **65.7** | **C** |
| **F1.4** | Entity Persistence CRUD Routers | S1 | A | 6 | 173 SLOC / 0 Doc | 12 fn, 12 routes | Avg 1.00, Max 1 | 0 unit tests | 75 | 75 | 45 | 75 | 57 | **65.7** | **C** |
| **F1.5** | Scientific Data Adapter & Dashboard API | S1 | A | 3 | 794 SLOC / 0 Doc | 1 cls, 22 fn, 10 handlers (19 routes) | Avg 5.14, Max 31 (`get_predictions_data`) | 0 unit tests; live CSVs | 90 | 75 | 45 | 90 | 95 | **76.2** | **B** |
| **F2.1** | ML Core Config, Loader & Cleaning | S2 | A | 6 | 139 SLOC / 0 Doc | 5 fn | Avg 3.20, Max 8 (`load_groundwater_dataset`) | Tested in `ml/tests` (40/40) | 95 | 95 | 95 | 95 | 95 | **95.0** | **A** |
| **F2.2** | Feature Eng., Factory, Trainer & Metrics | S2 | A | 8 | 179 SLOC / 0 Doc | 12 fn | Avg 1.50, Max 3 (`calculate_regression_metrics`) | Tested via benchmarks & `ml/tests` | 95 | 95 | 95 | 95 | 95 | **95.0** | **A** |
| **F2.3** | AMDFE v1 Engine | S2 | A | 10 | 1,108 SLOC / 0 Doc | 3 cls, 30 fn | Avg 6.07, Max 33 (`run_leakage_validation_suite`) | 11 unit tests + leakage CSV | 90 | 75 | 95 | 80 | 95 | **87.2** | **B** |
| **F2.4** | AMDFE v2 / v2.1 / v2.2 Gated Engine | S2 | A | 6 | 827 SLOC / 0 Doc | 3 cls, 21 fn | Avg 8.29, Max 43 (`run_v2_leakage_validation_suite`) | 29 unit tests + v2.2 15-inv audit | 90 | 75 | 100 | 95 | 90 | **90.2** | **A** |
| **F2.5** | Benchmark Runners & Validators | S2 | A | 8 | 1,792 SLOC / 0 Doc | 21 fn | Avg 10.14, Max 62 (`run_full_v21_benchmark_suite`) | 2 live validators PASS | 95 | 52 | 95 | 80 | 95 | **84.2** | **B** |
| **F2.6** | Automated Unit & Invariant Test Suites | S2 | A | 4 | 360 SLOC / 0 Doc | 3 cls, 43 fn (40 tests) | Avg 1.30, Max 3 | 40 / 40 `unittest` PASS | 95 | 95 | 100 | 80 | 95 | **94.0** | **A** |
| **F3.1** | Exploratory Inspection (Steps 01–03) | S3 | A | 3 | 376 SLOC / 0 Doc | 0 fn (procedural) | Avg N/A, Top Max 6 (`01_dataset_inspection`) | 0 tests; stdout audit | 80 | 57 | 55 | 57 | 57 | **63.4** | **C** |
| **F3.2** | TIFF Spatial & Leakage Audit (Steps 04–05) | S3 | A | 2 | 1,265 SLOC / 0 Doc | 1 fn | Avg 2.00, Top Max 52 (`05_tiff_spatial_analysis`) | 35 PNG/CSV leakage artifacts | 95 | 52 | 80 | 57 | 80 | **75.5** | **B** |
| **F3.3** | Dataset Integration & Validation (06–06.5) | S3 | A | 2 | 1,760 SLOC / 0 Doc | 1 fn | Avg 3.00, Top Max 38 (`06_dataset_integration`) | 14 CSV audit/data outputs | 95 | 52 | 80 | 80 | 57 | **76.6** | **B** |
| **F3.4** | Baselines & Unseen-Well ML (07–08.3) | S3 | A | 4 | 2,200 SLOC / 0 Doc | 7 fn | Avg 2.71, Max 8, Top Max 53 (`08_3`) | Unseen-well CSVs & `.joblib` | 95 | 52 | 80 | 57 | 57 | **73.2** | **C** |
| **F3.5** | Irregular Obs, Repeated Val & Ablation | S3 | A | 4 | 2,488 SLOC / 0 Doc | 10 fn | Avg 1.90, Max 3, Top Max 117 (`08_4`) | LC-02..08 PASS + 10-seed/5-fold | 95 | 52 | 85 | 57 | 95 | **78.2** | **B** |
| **F3.6** | TreeSHAP XAI & Conformal/CQR (08.8–08.9) | S3 | A | 2 | 1,900 SLOC / 0 Doc | 14 fn | Avg 1.86, Max 6, Top Max 86 (`08_8`) | UG-01..06 & post-exec audits PASS | 95 | 52 | 85 | 80 | 95 | **81.7** | **B** |
| **F3.7** | Recharge Modelling & Decision Support (08.10) | S3 | A | 3 | 2,770 SLOC / 0 Doc | 8 fn | Avg 3.12, Max 14, Top Max 83 (`stage1`) | 14-gate `stage3_leakage_audit` PASS | 95 | 52 | 85 | 80 | 95 | **81.7** | **B** |
| **F4.1** | Production SPA Shell, Theme & Assets | S4 | A | 4 | 6,428 SLOC (`index.html` 3,214 + `dist` 3,214) | 6 views, 3 modals | Shell HTML/CSS (`initHeroSatellite` no-op) | 0 automated tests | 75 | 57 | 45 | 90 | 80 | **66.7** | **C** |
| **F4.2** | GIS Map, Forecasts, Recharge, Risk & XAI (`index.html` `<script>` slice) | S4 | A | 0 (slice of F4.1) | 1,006 `<script>` SLOC (non-additive) | 33 JS fn, 2 Chart, 1 `L.map` (5 calls) | 248 branches (24.65 / 100 SLOC) | 0 automated tests | 95 | 57 | 45 | 90 | 80 | **72.7** | **C** |
| **F4.3** | Modular React/Vite Prototype (`src/App.jsx`) | S4 | A | 5 | 635 SLOC / 2,535 Doc | 5 JS fn, 2 exports | 23 branches (3.62 / 100 SLOC) | 0 tests (`src/main.jsx` missing) | 57 | 80 | 20 | 52 | 80 | **53.9** | **D** |
| **F4.4** | Frontend API Client & Data Fallbacks | S4 | A | 8 | 931 SLOC / 0 Doc | 10 JS fn, 26 exports | 23 branches (2.47 / 100 SLOC) | 0 unit/contract tests | 80 | 95 | 20 | 57 | 80 | **64.5** | **C** |
| **F5.1** | Raw Groundwater, Weather, TIFFs & External | S5 | B | 41 | 0 SLOC / 294 Doc / 24,906 CSV rows | 26 `.tif`, 5 `.csv`, 10 docs | N/A (non-code) | Audited by `src/01`–`06` | 75 | 80 | 80 | 95 | 80 | **80.8** | **B** |
| **F5.2** | Processed Scientific Artifacts (`data/processed/`) | S5 | B | 294 | 0 SLOC / 513 Doc / 203,900 CSV rows | 229 `.csv`, 62 `.png`, 2 `.joblib`, 1 `.json` | N/A (non-code) | SHA-256 & leakage CSVs verified | 95 | 95 | 100 | 95 | 95 | **96.2** | **A** |
| **F5.3** | Empty Placeholder & Legacy Output Dirs | S5 | B | 0 (5 empty dirs) | 0 SLOC / 0 Doc | 5 empty dirs | N/A (non-code) | 0 artifacts | 22 | 22 | 20 | 22 | 22 | **21.5** | **F** |
| **F6.1** | System & Team Architecture Specifications | S6 | B | 7 | 0 SLOC / 949 Doc | 6 `.md`, 1 `.gitignore` | N/A (non-code) | Manual cross-reference | 95 | 80 | 80 | 80 | 75 | **84.0** | **B** |
| **F6.2** | AMDFE Freeze, Audits & Stage Reports | S6 | B | 41 | 0 SLOC / 4,498 Doc / 39 CSV rows | 39 `.md`, 2 `.csv` | N/A (non-code) | Backed by v2.2 15-inv & prior-art audits | 95 | 95 | 100 | 95 | 90 | **95.8** | **A** |
| **F7.1** | Offline Canvas Utilities & Source Images | S7 | A | 13 | 525 SLOC / 0 Doc | 7 `.html`, 6 binary images, 5 JS fn | 56 branches (15.22 / 100 script SLOC) | 0 tests | 22 | 22 | 20 | 22 | 22 | **21.5** | **F** |
| **OVERALL** | **28 Features (Track A: 23, Track B: 5)** | **S1–S7** | **A+B** | **495** | **27,087 SLOC / 8,825 Doc / 228,845 CSV** | — | — | **40/40 unit tests + 2 validators** | — | — | — | — | — | **74.1** | **C** |

*(Code-Only Mean across Track A [23 features]: **73.8 / C**; Track B Mean [5 features]: **75.7 / B**.)*

---

## 5. Detailed Subsystem & Feature Analysis (S1 through S7)

### Subsystem S1 — Backend Service & Data Adapter (`app/`) — Score: 68.4 (C)

#### F1.1 — FastAPI Application Bootstrap, Config & CORS Middleware
- **Purpose & Functionality:** Initializes the FastAPI `1.0.0` service (`AquaSense AI API`), executes `Base.metadata.create_all(bind=engine)`, enforces environment-aware CORS (`FRONTEND_ORIGIN` required when `ENVIRONMENT == "production"`, localhost origins in development), mounts 8 routers, and exposes `GET /`.
- **Verified File & Symbol Evidence:** `app/main.py` (`app`, `home()`, `ENVIRONMENT`, `cors_origins`), `requirements.txt`.
- **Technical Readings:** Files: `2` | Bytes: `3,333` | Code SLOC: `64` (`.py`: 79 total lines) | Doc/Config Lines: `36` (`35` non-empty in `requirements.txt`) | Classes: `0` | Functions: `1` | API Endpoints: `1` handler / `1` route (`GET /`) | Complexity: Avg `1.00`, Max `1` (`app/main.py:home`), Module Top-Level `8`, Total Decision Points `7` | Docstrings: Module `0/1`, Func `0/1` | Dependencies: `fastapi`, `python-dotenv`, `os` (plus transitive packages in `requirements.txt`, though `rasterio` used by `src/` is omitted) | Tests: `0`.
- **Rubric Breakdown (`72.2 / C`):** `D1=80` (complete app bootstrap; minor `requirements.txt` omission of `rasterio`), `D2=85` (`80 + 5` prod CORS guard; clean 64-SLOC bootstrap), `D3=45` (`55 - 10` for 0 automated API tests), `D4=95` (actively serves runtime API), `D5=57` (`0/1` docstrings, documented in `Backend, Database & APIs.md`).

#### F1.2 — Database Engine, ORM Schema & Pydantic Contracts
- **Purpose & Functionality:** Configures PostgreSQL/Supabase connection strings with URL-encoded passwords and SQLite fallback (`aquasense_dev.db`) strictly disabled in production (`ENVIRONMENT == "production"` raises `RuntimeError`). Defines 7 SQLAlchemy ORM models and 15 Pydantic request/response schemas.
- **Verified File & Symbol Evidence:** `app/database/database.py` (`engine`, `SessionLocal`, `Base`, `get_db()`), `app/models/__init__.py`, `app/models/models.py` (`User`, `Well`, `GroundwaterData`, `WeatherData`, `Prediction`, `SpatialData`, `Alert`), `app/schemas/user.py` (`UserCreate`, `UserResponse`, `WellCreate`, `WellResponse`, `GroundwaterDataCreate/Response`, `WeatherDataCreate/Response`, `PredictionCreate/Response`, `SpatialDataCreate/Response`, `AlertCreate/Response`, `LoginRequest`), `aquasense_dev.db`.
- **Technical Readings:** Files: `5` | Bytes: `74,460` (`aquasense_dev.db` = `57,344` B) | Code SLOC: `252` (`.py`: 342 total lines) | Binary: `1` (`aquasense_dev.db`, **0 rows** across all 7 tables: `alerts=0`, `groundwater_data=0`, `predictions=0`, `spatial_data=0`, `users=0`, `weather_data=0`, `wells=0`) | Classes: `29` (`7` ORM tables, `15` Pydantic `BaseModel` schemas, `7` inner `Config` classes) | Functions: `1` (`get_db`) | Complexity: Avg `1.00`, Max `1` (`get_db`), Top-Level Max `10` (`database.py:<module>`), Total DP `9` | Docstrings: Module `0/4`, Func `0/1` | Dependencies: `sqlalchemy`, `pydantic`, `python-dotenv`, `psycopg2-binary`, `email-validator` | Tests: `0`.
- **Rubric Breakdown (`62.3 / C`):** `D1=57` (schema & contracts complete, `aquasense_dev.db` unpopulated with 0 rows and no Alembic migrations), `D2=85` (`80 + 5` prod SQLite prohibition guard), `D3=45` (`55 - 10` for 0 tests), `D4=75` (`80 - 5` empty dev SQLite DB), `D5=57` (`0/4` module docstrings).

#### F1.3 — Authentication, Password Hashing & JWT Security
- **Purpose & Functionality:** Implements bcrypt password hashing via `passlib`, HS256 JWT token signing (`ACCESS_TOKEN_EXPIRE_MINUTES = 60`), HTTP Bearer extraction (`get_current_user()`), and `/users/` registration & `/users/login` endpoints. Production mode requires `SECRET_KEY` env var.
- **Verified File & Symbol Evidence:** `app/auth/dependencies.py` (`get_current_user`, `security`), `app/utils/jwt.py` (`create_access_token`), `app/utils/security.py` (`hash_password`, `verify_password`), `app/routers/users.py` (`create_user`, `login_user`).
- **Confirmed Defects:** `users.py:16-24` declares `response_model=UserResponse` on `POST /users/` but returns `{"error": "Email already registered"}` on duplicate email (triggering a FastAPI `ResponseValidationError` / HTTP 500 instead of HTTP 400/409). `users.py:43-47` returns HTTP 200 `{"message": "Invalid email or password"}` instead of `HTTPException(401)`. `jwt.py:30` uses deprecated `datetime.utcnow()`.
- **Technical Readings:** Files: `4` | Bytes: `4,155` | Code SLOC: `121` (`163` total lines) | Classes: `0` | Functions: `6` | API Endpoints: `2` handlers / `2` routes (`POST /users/`, `POST /users/login`) | Complexity: Avg `2.00`, Max `4` (`dependencies.py:get_current_user`), Top-Level Max `3` (`jwt.py`), Total DP `8` | Docstrings: `0/4` module, `0/6` func | Dependencies: `fastapi`, `python-jose`, `passlib`, `bcrypt`, `python-dotenv`, `sqlalchemy` | Tests: `0`.
- **Rubric Breakdown (`65.7 / C`):** `D1=75` (`80 - 5` contract bug in `users.py`), `D2=75` (`80 - 5` HTTP 200 error dict & `datetime.utcnow()`), `D3=45` (`55 - 10` 0 tests), `D4=75` (`80 - 5` empty `users` table in dev DB), `D5=57` (`0/4` docstrings).

#### F1.4 — Entity Persistence CRUD Routers
- **Purpose & Functionality:** Exposes `GET /` and `POST /` REST endpoints across 6 SQLAlchemy-backed domain routers (`wells`, `groundwater`, `weather`, `predictions`, `spatial`, `alerts`).
- **Verified File & Symbol Evidence:** `app/routers/wells.py` (`create_well`, `get_wells`), `app/routers/groundwater.py`, `app/routers/weather.py`, `app/routers/predictions.py`, `app/routers/spatial.py`, `app/routers/alerts.py`.
- **Confirmed Defects:** Auth asymmetry (`wells.py:34` enforces `Depends(get_current_user)` on `GET /wells/` while `POST /wells/` and all 5 sibling routers allow unauthenticated reads/writes); no pagination, filtering, `PUT/PATCH`, or `DELETE` endpoints; backed by empty 0-row SQLite tables.
- **Technical Readings:** Files: `6` | Bytes: `5,954` | Code SLOC: `173` (`232` total lines) | Classes: `0` | Functions: `12` | API Endpoints: `12` handlers / `12` routes | Complexity: Avg `1.00`, Max `1`, Total DP `0` | Docstrings: `0/6` module, `0/12` func | Dependencies: `fastapi`, `sqlalchemy` | Tests: `0`.
- **Rubric Breakdown (`65.7 / C`):** `D1=75` (`80 - 5` missing pagination/filtering/update/delete), `D2=75` (`80 - 5` auth asymmetry across routers), `D3=45` (`55 - 10` 0 tests), `D4=75` (`80 - 5` bound to empty 0-row DB), `D5=57` (`0/6` docstrings).

#### F1.5 — Scientific Artifact Data Adapter & Dashboard Integration API
- **Purpose & Functionality:** Singleton `AquaSenseDataAdapter` loads and caches frozen scientific outputs (`Groundwater_Clean.csv`, `stage3_decision_support_matrix.csv`, `prediction_intervals_temporal.csv`, `xai_local_explanations.json`, `*_test_predictions.csv`) and serves them via 10 FastAPI handlers / 19 `GET` route bindings covering `/api/v1/*` and legacy paths (`/wells/summary`, `/groundwater/overview`, `/predictions/overview`, `/recharge`, `/risk`, `/amdfe`, `/xai`, `/health`).
- **Verified File & Symbol Evidence:** `app/services/__init__.py`, `app/services/data_adapter.py` (`AquaSenseDataAdapter`, `data_adapter`, `_clean_float`, `get_wells`, `get_well_by_id`, `get_groundwater_data`, `get_predictions_data`, `get_recharge_data`, `get_risk_data`, `get_amdfe_data`, `get_xai_data`), `app/routers/dashboard_api.py` (10 handlers, 19 `@router.get` bindings).
- **Confirmed Quirks:** Hardcodes KPI summary values (`3943`, `0.38`, `76.4`, `97.3%`), `models_benchmark` (`LightGBM 0.8107`, etc.), `amdfe` modality stats (reporting Sentinel-2 `quality=88.0, weight=0.0` despite Modality D being unlinked), and `global_features` SHAP rankings instead of dynamically parsing `unseen_well_model_comparison.csv`, `modality_quality_v21.csv`, and `xai_global_feature_importance.csv`. `get_well_by_id()` silently falls back to `wells[0]` on unknown IDs instead of returning 404.
- **Technical Readings:** Files: `3` | Bytes: `42,650` | Code SLOC: `794` (`940` total lines; `data_adapter.py` = 735 SLOC) | Classes: `1` | Functions: `22` | API Endpoints: `10` handlers / `19` `GET` route bindings | Complexity: Avg `5.14`, Max `31` (`app/services/data_adapter.py:get_predictions_data`), Total DP `91` | Docstrings: Module `1/3`, Func `18/22` | Dependencies: `fastapi`, `pandas`, `json`, `math`, `pathlib` | Tests: `0`.
- **Rubric Breakdown (`76.2 / B`):** `D1=90` (`95 - 5` hardcoded summary fields + `wells[0]` fallback), `D2=75` (`80 - 5` `Max Complexity = 31 > 30`), `D3=45` (`55 - 10` 0 API unit tests), `D4=90` (`95 - 5` hardcoded metrics alongside live CSVs; actively powers UI), `D5=95` (explicit `ft` unit disclosure & provenance block, 18/22 docstrings).

---

### Subsystem S2 — Core ML & AMDFE Package (`ml/`) — Score: 90.9 (A)

#### F2.1 — ML Core Config, Leakage-Safe Data Loader & Cleaning
- **Purpose & Functionality:** Centralizes canonical paths, `PRIMARY_FEATURES` (8 features), `LEAKAGE_COLUMNS` (`['TIFF_Value', 'tiff_value', 'groundwater_depth_raster']`), `load_groundwater_dataset()` (with strict leakage purge), `split_by_unseen_wells()` (80/20 well-grouped holdout), `split_by_temporal_cutoff()`, and cleaning/integrity validators.
- **Verified File & Symbol Evidence:** `ml/__init__.py`, `ml/config.py`, `ml/data/__init__.py`, `ml/data/loader.py`, `ml/preprocessing/__init__.py`, `ml/preprocessing/cleaning.py`.
- **Technical Readings:** Files: `6` | Bytes: `7,896` | Code SLOC: `139` (`259` total lines) | Classes: `0` | Functions: `5` | Complexity: Avg `3.20`, Max `8` (`ml/data/loader.py:load_groundwater_dataset`), Total DP `11` | Docstrings: Module `6/6`, Func `5/5` | Dependencies: `numpy`, `pandas`, `scikit-learn` | Tests: Directly covered by `ml/tests` (40/40 passing).
- **Rubric Breakdown (`95.0 / A`):** `D1=95`, `D2=95` (`avg 3.20 <= 5`, `max 8 <= 15`), `D3=95`, `D4=95`, `D5=95`.

#### F2.2 — Feature Engineering, Model Factory, Trainer & Evaluation
- **Purpose & Functionality:** Provides `get_primary_feature_matrix()`, model factories (`get_model`, `get_benchmark_models` for LightGBM, XGBoost, Random Forest with locked `random_state=42` hyperparameters), `train_model()` / `train_all_benchmark_models()`, and `calculate_regression_metrics()` (`R²`, `MAE`, `RMSE`, `Pearson_r`).
- **Verified File & Symbol Evidence:** `ml/features/__init__.py`, `ml/features/engineering.py`, `ml/models/__init__.py`, `ml/models/factory.py`, `ml/training/__init__.py`, `ml/training/trainer.py`, `ml/evaluation/__init__.py`, `ml/evaluation/metrics.py`.
- **Technical Readings:** Files: `8` | Bytes: `9,384` | Code SLOC: `179` (`330` total lines) | Classes: `0` | Functions: `12` | Complexity: Avg `1.50`, Max `3` (`metrics.py:calculate_regression_metrics`), Total DP `6` | Docstrings: Module `8/8`, Func `12/12` | Dependencies: `lightgbm`, `xgboost`, `scikit-learn`, `numpy`, `pandas` | Tests: Exercised by `ml/experiments/*` and verified against `unseen_well_model_comparison.csv`.
- **Rubric Breakdown (`95.0 / A`):** `D1=95`, `D2=95` (`avg 1.50 <= 5`, `max 3 <= 15`), `D3=95`, `D4=95`, `D5=95`.

#### F2.3 — AMDFE v1 Engine (Ingestion, Quality, Reliability, Missingness, Fusion, Validation)
- **Purpose & Functionality:** First-generation Adaptive Multimodal Data Fusion Engine implementing causal `Y - 1` weather lag ingestion, modality quality assessment, reliability scoring, `LeakageSafeImputer`, `ModalityBlockScaler`, block fusion, and `run_leakage_validation_suite()`.
- **Verified File & Symbol Evidence:** `ml/amdfe/{__init__,config,ingestion,quality,reliability,missingness,features,fusion,pipeline,validation}.py` (`AMDFEPipeline`, `ModalityBlockScaler`, `LeakageSafeImputer`, `run_leakage_validation_suite`).
- **Technical Readings:** Files: `10` | Bytes: `67,056` | Code SLOC: `1,108` (`1,627` total lines) | Classes: `3` | Functions: `30` | Complexity: Avg `6.07`, Max `33` (`ml/amdfe/validation.py:run_leakage_validation_suite`), Total DP `153` | Docstrings: Module `10/10`, Func `25/30` | Dependencies: `numpy`, `pandas`, `scipy`, `scikit-learn` | Tests: `11` unit tests in `ml/tests/test_amdfe.py` (11/11 passing) + `data/processed/amdfe/validation/`.
- **Rubric Breakdown (`87.2 / B`):** `D1=90` (`95 - 5` Modality D unlinked), `D2=75` (`80 - 5` `Max Complexity = 33 > 30`), `D3=95`, `D4=80` (v1 superseded by v2.x, though `config.py`/`ingestion.py` remain shared core), `D5=95`.

#### F2.4 — AMDFE v2 / v2.1 / v2.2 Decoupled Reliability, Observability, Outliers & Gated Fusion
- **Purpose & Functionality:** Decouples training-partition Intrinsic Source Reliability ($R_m$) from point-in-time sample Context Observability ($A_{i,m}$), masks non-applicable quality dimensions rather than penalizing with `0`, enforces $A_{i,A} = 0.10$ for cold-start ($N_{\text{prior}} = 0$) and $w_{i,D} = 0.0$ zero-trust for unavailable Modality D, computes $G_{i,m} = R_m \cdot A_{i,m}$ and normalized weights $w_{i,m}$, and implements matched 32-feature `C1` (ungated) vs `C2` (gated) causal ablation alongside `C0`, `A0`, `A1`, `A6`.
- **Verified File & Symbol Evidence:** `ml/amdfe/v2_reliability.py`, `ml/amdfe/v2_observability.py` (`ContextObservabilityEngine`), `ml/amdfe/v2_outliers.py` (`RobustOutlierDetector`), `ml/amdfe/v2_fusion.py` (`extract_v2_feature_matrix`, `get_v2_feature_columns_for_configuration`), `ml/amdfe/v2_pipeline.py` (`AMDFEPipelineV2`), `ml/amdfe/v2_validation.py` (`run_v2_leakage_validation_suite`), plus `ABLATION_CONFIGS_V2` / `ABLATION_CONFIGS_V21` in `ml/amdfe/config.py`.
- **Technical Readings:** Files: `6` | Bytes: `49,711` | Code SLOC: `827` (`1,185` total lines) | Classes: `3` | Functions: `21` | Complexity: Avg `8.29`, Max `43` (`ml/amdfe/v2_validation.py:run_v2_leakage_validation_suite`), Total DP `154` | Docstrings: Module `6/6`, Func `17/21` | Dependencies: `numpy`, `pandas`, `scipy`, `scikit-learn` | Tests: `29` unit tests across `test_amdfe_v2.py` (15) + `test_amdfe_v21.py` (14) + `validate_amdfe_v22_logic.py` (15 invariants PASS).
- **Rubric Breakdown (`90.2 / A`):** `D1=90` (`95 - 5` Modality D unlinked), `D2=75` (`80 - 5` `Max Complexity = 43 > 30`), `D3=100` (`95 + 5` 29 unit tests + 15-invariant validator + SHA-256 stress isolation), `D4=95` (frozen v2.2 spec), `D5=90` (`95 - 5` `m` vs `ft` doc discrepancy).

#### F2.5 — ML & AMDFE Benchmark Runners & Statistical Validators
- **Purpose & Functionality:** Executes unseen-well ML benchmarks (`run_benchmark.py`), AMDFE v1/v2/v2.1 E1–E10 experiment suites (cluster bootstraps with 1,000 well-level resamples, temporal forward holdouts, subgroup bootstraps, sensitivity grids, robustness stress tests), and read-only statistical (`validate_amdfe_v21_statistics.py`) and logical (`validate_amdfe_v22_logic.py`) validators.
- **Verified File & Symbol Evidence:** `ml/experiments/__init__.py`, `run_benchmark.py`, `run_amdfe_benchmark.py`, `run_amdfe_v2_benchmark.py`, `run_amdfe_v21_benchmark.py`, `compute_subgroup_bootstraps.py`, `validate_amdfe_v21_statistics.py`, `validate_amdfe_v22_logic.py`.
- **Technical Readings:** Files: `8` | Bytes: `111,807` | Code SLOC: `1,792` (`2,418` total lines) | Classes: `0` | Functions: `21` | Complexity: Avg `10.14`, Max `62` (`run_amdfe_v21_benchmark.py:run_full_v21_benchmark_suite`), Total DP `201` | Docstrings: Module `8/8`, Func `18/21` | Dependencies: `numpy`, `pandas`, `scipy`, `hashlib` | Tests/Audits: Both live validators PASS (`PYTHONPATH=.` required when running script path directly).
- **Rubric Breakdown (`84.2 / B`):** `D1=95`, `D2=52` (`57 - 5` `Max Complexity = 62 > 30` & `avg 10.14`), `D3=95`, `D4=80` (batch runners + read-only validators; minor `sys.path` quirk without `PYTHONPATH=.`), `D5=95`.

#### F2.6 — Automated Unit & Scientific Invariant Test Suites (`ml/tests/`)
- **Purpose & Functionality:** Automated `unittest` suites verifying AMDFE v1 (`11` tests), v2 (`15` tests), and v2.1 (`14` tests) invariants: reliability bounds, partition-of-unity weights, zero-trust Modality D, `TIFF_Value`/`WatLevel` exclusion, causal `Y - 1` weather lag, train-only scalers/quantiles, C1/C2 32-feature parity, and SHA-256 stress immutability.
- **Verified File & Symbol Evidence:** `ml/tests/__init__.py`, `ml/tests/test_amdfe.py` (`TestAMDFEEngine`, 11 tests), `ml/tests/test_amdfe_v2.py` (`TestAMDFEVersion2`, 15 tests), `ml/tests/test_amdfe_v21.py` (`TestAMDFEV21Suite`, 14 tests).
- **Technical Readings:** Files: `4` | Bytes: `26,990` | Code SLOC: `360` (`520` total lines) | Classes: `3` | Functions: `43` (`40` test methods + `3` `setUpClass` helpers) | Complexity: Avg `1.30`, Max `3`, Total DP `16` | Docstrings: Module `4/4`, Func `40/43` | Dependencies: `unittest`, `numpy`, `pandas`, `ml.*` | Tests: **40 / 40 PASS in 1.305s**.
- **Rubric Breakdown (`94.0 / A`):** `D1=95`, `D2=95` (`avg 1.30`, `max 3`), `D3=100` (`95 + 5` 40/40 deterministic pass), `D4=80` (covers `ml/` only; 0 coverage of `app/` or frontend), `D5=95`.

---

### Subsystem S3 — Research & Modeling Pipeline Scripts (`src/*.py`) — Score: 75.8 (B)

#### F3.1 — Exploratory Inspection & Groundwater/Well Temporal Analysis (Steps 01–03)
- **Purpose & Functionality:** Performs initial raw CSV schema/size inspection (`01`), Phelps County groundwater statistical distribution & seasonal audits (`02`), and per-well observation counts & temporal span analysis (`03`).
- **Verified File & Symbol Evidence:** `src/01_dataset_inspection.py`, `src/02_groundwater_analysis.py`, `src/03_well_temporal_analysis.py`.
- **Technical Readings:** Files: `3` | Bytes: `15,157` | Code SLOC: `376` (`692` total lines) | Classes: `0` | Functions: `0` (purely procedural) | Complexity: Avg `N/A (procedural script)`, Module Top-Level Max `6` (`01_dataset_inspection.py:<module>`), Total DP `9` | Docstrings: `0/3` | Dependencies: `pandas`, `pathlib` | Tests: `0`.
- **Rubric Breakdown (`63.4 / C`):** `D1=80`, `D2=57` (procedural scripts), `D3=55` (stdout inspection only), `D4=57`, `D5=57` (`0/3` docstrings).

#### F3.2 — Groundwater TIFF Spatial Inspection, Orientation Audit & Target Leakage Discovery (Steps 04–05)
- **Purpose & Functionality:** Inspects 26 annual groundwater GeoTIFFs (`04`) and executes spatial orientation/correlation diagnostics (`05`), proving that `Groundwater_*.tif` rasters were interpolated from the same piezometric observations as `WatLevel` (target leakage) and documenting orientation mismatches.
- **Verified File & Symbol Evidence:** `src/04_tiff_inspection.py`, `src/05_tiff_spatial_analysis.py` -> outputs 35 artifacts in `data/processed/tiff_analysis/`.
- **Technical Readings:** Files: `2` | Bytes: `36,436` | Code SLOC: `1,265` (`2,120` total lines; `05` = 2,011 lines) | Classes: `0` | Functions: `1` | Complexity: Avg `2.00`, Module Top-Level Max `52` (`05_tiff_spatial_analysis.py:<module>`), Total DP `59` | Docstrings: `1/2` module, `0/1` func | Dependencies: `rasterio`, `matplotlib`, `numpy`, `pandas`, `scipy`, `scikit-learn` | Tests: `0` (backed by 35 PNG/CSV diagnostic outputs).
- **Rubric Breakdown (`75.5 / B`):** `D1=95`, `D2=52` (`57 - 5` top-level complexity `52 > 30` in 2,011-line monolith), `D3=80`, `D4=57`, `D5=80`.

#### F3.3 — Multimodal Dataset Integration & Leakage-Safe Validation (Steps 06–06.5)
- **Purpose & Functionality:** Integrates groundwater observations with annual NASA POWER weather features (`06`), audits missingness, duplicates, and feature-target correlations (`06_5`), and produces the canonical `groundwater_ml_leakage_safe.csv` (`3,844` rows × `15` cols across `170` wells, `2000–2024`).
- **Verified File & Symbol Evidence:** `src/06_dataset_integration.py`, `src/06_5_ml_dataset_validation.py` -> `data/processed/integrated/` (5 CSVs) & `data/processed/ml_validation/` (9 CSVs).
- **Technical Readings:** Files: `2` | Bytes: `54,461` | Code SLOC: `1,760` (`2,927` total lines) | Classes: `0` | Functions: `1` | Complexity: Avg `3.00`, Module Top-Level Max `38` (`06_dataset_integration.py:<module>`), Total DP `62` | Docstrings: `0/2` module, `0/1` func | Dependencies: `pandas`, `numpy`, `rasterio`, `scikit-learn` | Tests: `0` (9 validation CSVs).
- **Rubric Breakdown (`76.6 / B`):** `D1=95`, `D2=52` (`57 - 5` top-level `38 > 30`), `D3=80`, `D4=80` (produces canonical ML CSV), `D5=57` (`0/2` docstrings).

#### F3.4 — Baseline, Advanced Ensemble & Unseen-Well Generalization Modeling (Steps 07, 08, 08.2, 08.3)
- **Purpose & Functionality:** Evaluates Linear Regression and Random Forest baselines (`07`), temporal holdouts (`08`), 80/20 unseen-well RF/XGBoost/LightGBM benchmarks (`08_2`), and generalization error decomposition across observation counts and spatial coordinates (`08_3`).
- **Verified File & Symbol Evidence:** `src/07_ml_baseline_models.py`, `src/08_advanced_ml_models.py`, `src/08_2_advanced_ml_unseen_wells.py`, `src/08_3_generalization_error_analysis.py` -> `data/processed/ml_baseline/` (9 files incl. 2 `.joblib`), `data/processed/advanced_ml/` + `unseen_well/` + `generalization_analysis/`.
- **Technical Readings:** Files: `4` | Bytes: `76,055` | Code SLOC: `2,200` (`3,408` total lines) | Classes: `0` | Functions: `7` | Complexity: Avg `2.71`, Max Function `8` (`07:run_group_experiment`), Top-Level Max `53` (`08_3:<module>`), Total DP `94` | Docstrings: `0/4` module, `1/7` func | Dependencies: `lightgbm`, `xgboost`, `scikit-learn`, `joblib`, `matplotlib`, `pandas`, `numpy` | Tests: `0`.
- **Rubric Breakdown (`73.2 / C`):** `D1=95`, `D2=52` (`57 - 5` top-level `53 > 30`), `D3=80`, `D4=57` (batch script; `unseen_well_model_comparison.csv` & test CSVs read by `data_adapter.py`), `D5=57`.

#### F3.5 — Irregular Observation Features, Observation-Aware ML, Repeated Validation & Ablation (Steps 08.4–08.7)
- **Purpose & Functionality:** Engineers strictly causal prior-observation history features (`08_4`: `Previous_WatLevel`, `Rolling_Mean_3`, `Days_Since_Previous`, etc.), trains observation-aware Models A/B/C (`08_5`), runs 10-seed repeated grouped-well and 5-fold spatial-cluster validation (`08_6`), and runs paired feature-block ablations (`08_7`).
- **Verified File & Symbol Evidence:** `src/08_4_irregular_observation_features.py`, `src/08_5_observation_aware_ml.py`, `src/08_6_repeated_generalization_validation.py`, `src/08_7_feature_ablation.py` -> `data/processed/advanced_ml/{irregular_observation,observation_aware_ml,repeated_validation,ablation}/`.
- **Technical Readings:** Files: `4` | Bytes: `152,756` | Code SLOC: `2,488` (`3,511` total lines) | Classes: `0` | Functions: `10` | Complexity: Avg `1.90`, Max Function `3`, Top-Level Max `117` (`08_4:<module>`), Total DP `305` | Docstrings: `4/4` module, `6/10` func | Dependencies: `lightgbm`, `xgboost`, `scikit-learn`, `pandas`, `numpy` | Audits: `leakage_validation_report.csv` (`LC-02/03/05/07/08` all PASS).
- **Rubric Breakdown (`78.2 / B`):** `D1=95`, `D2=52` (`57 - 5` top-level `117 > 30`), `D3=85` (`80 + 5` leakage gate CSVs + 10-seed/5-fold validation), `D4=57`, `D5=95`.

#### F3.6 — Explainable AI (TreeSHAP) & Conformal Uncertainty Quantification (Steps 08.8–08.9)
- **Purpose & Functionality:** Computes TreeSHAP global/grouped/local attributions and warm- vs. cold-start shifts (`08_8`), and calibrates Split Conformal & Conformalized Quantile Regression (CQR) 90%/95% intervals across temporal, repeated unseen-well, and spatial-cluster regimes (`08_9`).
- **Verified File & Symbol Evidence:** `src/08_8_explainable_ai_shap.py`, `src/08_9_uncertainty_quantification.py` -> `xai/` (36 files: 34 non-`.md` + 2 `.md`, incl. `xai_local_explanations.json`, `xai_global_feature_importance.csv`), `uncertainty/` (14 files incl. `uncertainty_metrics_summary.csv`, `final_post_execution_audit.csv`).
- **Technical Readings:** Files: `2` | Bytes: `110,648` | Code SLOC: `1,900` (`2,610` total lines) | Classes: `0` | Functions: `14` | Complexity: Avg `1.86`, Max Function `6` (`08_8:get_feature_block`), Top-Level Max `86` (`08_8:<module>`), Total DP `181` | Docstrings: `2/2` module, `9/14` func | Dependencies: `shap`, `xgboost`, `scikit-learn`, `scipy`, `matplotlib`, `pandas`, `numpy` | Audits: `UG-01..06` & `AUDIT-01..05` all PASS.
- **Rubric Breakdown (`81.7 / B`):** `D1=95`, `D2=52` (`57 - 5` top-level `86 > 30`), `D3=85` (`80 + 5` post-exec & leakage audits PASS), `D4=80` (outputs consumed directly by `data_adapter.py`), `D5=95`.

#### F3.7 — Recharge Modelling & Operational Decision Support (Step 08.10 Stages 1–3)
- **Purpose & Functionality:** Stage 1 (`08_10_stage1_data_audit.py`) audits interval $\Delta h$ recharge targets; Stage 2 (`08_10_stage2_recharge_modelling.py`) models interval response and computes the Relative Recharge Potential Index (RRPI); Stage 3 (`08_10_stage3_decision_support.py`) combines LightGBM $\Delta h$ forecasts, 90% conformal bounds, TreeSHAP interactions, scenario stress tests (680 evaluations), and 6 candidate decision tiers across all 170 wells.
- **Verified File & Symbol Evidence:** `src/08_10_stage1_data_audit.py`, `src/08_10_stage2_recharge_modelling.py`, `src/08_10_stage3_decision_support.py` -> `data/processed/advanced_ml/recharge/{stage1,stage2,stage3}/` incl. `stage3_decision_support_matrix.csv`.
- **Technical Readings:** Files: `3` | Bytes: `195,082` | Code SLOC: `2,770` (`3,652` total lines) | Classes: `0` | Functions: `8` | Complexity: Avg `3.12`, Max Function `14` (`stage1:audit_dataset`), Top-Level Max `83` (`stage1:<module>`), Total DP `253` | Docstrings: `3/3` module, `2/8` func | Dependencies: `lightgbm`, `xgboost`, `scikit-learn`, `hashlib`, `json`, `pandas`, `numpy` | Audits: `stage3_leakage_audit.csv` (14/14 gates PASS). Note: `08_10_stage3_decision_support.py` emits a Python 3.13 `SyntaxWarning` (`\D`, `\l`) originating in the `readme_content` triple-quoted f-string (`lines 1000–1147`, reported at lines `1147–1161`).
- **Rubric Breakdown (`81.7 / B`):** `D1=95`, `D2=52` (`57 - 5` top-level `83 > 30` + Python 3.13 `SyntaxWarning`), `D3=85` (`80 + 5` 14-gate audit PASS), `D4=80` (`stage3_decision_support_matrix.csv` powers `/api/v1/wells`), `D5=95`.

---

### Subsystem S4 — Frontend & GIS Decision-Support Dashboard (`index.html`, `src/`, `dist/`) — Score: 64.5 (C)

#### F4.1 — Production Standalone SPA Shell, Navigation, Theme, Auth Portal & Runtime Visual Assets (`index.html`)
- **Purpose & Functionality:** Serves as the active production SPA (`index.html`, 3,893 total lines; bundled verbatim with hashed asset path into `dist/index.html`) with dark/light theme persistence, Tailwind CDN styling, 6-route hash/DOM navigation (`#page-home` + 5 analytical pages), 3 modals (`notif-modal`, `overview-modal`, `login-modal`), and static `hero_bg.jpg` backdrop (`dist/assets/hero_bg-CcFlX9ef.jpg`). Loads `three.min.js` (`r128`) at line 91, while `initHeroSatellite()` (line 3859) is an empty no-op stub.
- **Verified File & Symbol Evidence:** `index.html` (HTML/CSS/shell: `2,208` SLOC + `1,006` `<script>` SLOC = `3,214` Code SLOC, `3,893` total lines), `hero_bg.jpg` (`331,612` B), `dist/index.html` (`3,214` Code SLOC, `3,893` total lines), `dist/assets/hero_bg-CcFlX9ef.jpg` (`331,612` B).
- **Technical Readings:** Files: `4` | Bytes: `1,045,018` | Code SLOC: `6,428` (`index.html` `3,214` + `dist/index.html` `3,214`) | Binary: `2` | UI Surfaces: `6` `page-*` views, `3` `*-modal` dialogs | Dependencies (CDN): Tailwind CSS, Leaflet `1.9.4`, Chart.js, Three.js `r128` | Tests: `0`.
- **Rubric Breakdown (`66.7 / C`):** `D1=75` (`80 - 5` `initHeroSatellite()` no-op stub despite `three.min.js` import), `D2=57` (3,893-line single-file monolith), `D3=45` (`55 - 10` 0 automated tests), `D4=90` (`95 - 5` client-side demo login vs JWT backend), `D5=80` (clear sectioning; hero displays `3,844` obs vs `3,943` in `/api/v1/health`).

#### F4.2 — Production GIS Map, Multi-Horizon Forecasts, Recharge, Risk & XAI Views (`index.html` `<script>` Functional Slice)
- **Purpose & Functionality:** Implements the 5 analytical views inside `index.html`'s `<script>` engine: `#page-dashboard` (KPIs + AMDFE modality weights + trend chart), `#page-groundwater-map` (Leaflet `L.map` GIS well markers + risk filtering), `#page-prediction-analysis` (Chart.js hydrographs + 90% conformal uncertainty envelopes + TreeSHAP attribution bars), `#page-recharge-analysis` (RRPI tiers), and `#page-risk-assessment` (risk distribution & operational alerts), wired to `http://localhost:8000/api/v1/*` via `loadBackendData()` with embedded fallback data.
- **Verified File & Symbol Evidence:** `index.html` (embedded `<script>` functional slice; file count, bytes, and total lines owned non-additively by `F4.1`).
- **Technical Readings:** Files: `0` (non-additive slice) | Bytes: `0` (non-additive) | `<script>` Code SLOC: `1,006` (non-additive) | JS Functions: `33` (`fn_decl=33`, `fn_arrow=0`, `fn_shorthand=0`) | UI Viz: `2` `new Chart(` instances, `1` `L.map(` initialization (`5` Leaflet `L.*` calls) | Branching Complexity: `248` branch points (`if/elseif=112`, `for=2`, `catch=10`, `&&=24`, `||=35`, `ternary=65`), Density `24.65` branches / 100 SLOC | Tests: `0`.
- **Rubric Breakdown (`72.7 / C`):** `D1=95` (all 5 analytical views + Leaflet + Chart.js + API wiring complete), `D2=57` (monolithic inline `<script>`, 24.65 branch density), `D3=45` (`55 - 10` 0 automated UI/JS tests), `D4=90` (`95 - 5` hardcoded JS baseline fallback alongside live `/api/v1/*`), `D5=80`.

#### F4.3 — Modular React/Vite Prototype Framework & Build Tooling (`src/App.jsx`, Vite)
- **Purpose & Functionality:** Preserved React 18 prototype component (`src/App.jsx`) implementing the `/` hero view, unified navbar, hash router guard, login modal, and overview modal, alongside `package.json`, `package-lock.json`, `vite.config.js`, and `vite.config.mjs`. Note: `src/main.jsx` is absent and `index.html` has no React mount root, so `vite build` bundles `index.html` directly into `dist/index.html` without executing `src/App.jsx`.
- **Verified File & Symbol Evidence:** `src/App.jsx`, `package.json`, `package-lock.json`, `vite.config.js`, `vite.config.mjs`.
- **Technical Readings:** Files: `5` | Bytes: `101,790` | Code SLOC: `635` (`src/App.jsx` = `624`, `vite.config.js` = `10`, `vite.config.mjs` = `1`) | Doc/Config Lines: `2,535` (`package.json` = `30`, `package-lock.json` = `2,505`) | JS Functions: `5` | Exports: `2` | Branching Complexity: `23` branches (`3.62` / 100 SLOC across `F4.3`, `3.69` / 100 SLOC in `src/App.jsx`) | Dependencies (`package.json`): `react`, `react-dom`, `leaflet`, `react-leaflet`, `chart.js`, `react-chartjs-2`, `lucide-react`, `vite`, `tailwindcss` | Tests: `0`.
- **Rubric Breakdown (`53.9 / D`):** `D1=57` (`/` + modals only; 5 `protectedRoutes` unimplemented in React; `src/main.jsx` missing), `D2=80` (clean React hooks, 3.62 branches/100 SLOC), `D3=20` (0 tests), `D4=52` (`57 - 5` unmounted prototype), `D5=80`.

#### F4.4 — Frontend API Client Service & Domain Data Fallback Modules (`src/services/`, `src/data/`)
- **Purpose & Functionality:** Modular ES client (`apiService.js`) providing 8 async `/api/v1/*` fetch methods with `AbortSignal.timeout(2000)` fallback to 7 domain JS modules (`amdfData.js`, `groundwaterData.js`, `mockGroundwaterData.js`, `modelData.js`, `rechargeData.js`, `riskData.js`, `wellData.js`).
- **Verified File & Symbol Evidence:** `src/services/apiService.js` (`apiService` with 8 ES6 shorthand methods), `src/data/*.js` (7 modules).
- **Technical Readings:** Files: `8` | Bytes: `35,643` | Code SLOC: `931` (`1,070` total lines) | JS Functions: `10` (`8` shorthand in `apiService.js`, `2` in `src/data/*.js`) | Exports: `26` | Branching Complexity: `23` branches (`2.47` / 100 SLOC) | Tests: `0`.
- **Rubric Breakdown (`64.5 / C`):** `D1=80`, `D2=95` (clean modular ES exports, 2.47 branch density), `D3=20` (0 contract/unit tests), `D4=57` (consumed by `src/App.jsx` prototype; `index.html` uses inline `loadBackendData()` instead), `D5=80`.

---

### Subsystem S5 — Data Assets, Raw Inputs & Output Repositories (`data/`, `external/`, empty placeholders) — Score: 66.2 (C)

#### F5.1 — Raw Groundwater, Weather, Raster & External Placeholders *(Track B)*
- **Purpose & Functionality:** Houses Phelps County raw piezometric CSVs (`Groundwater_Clean.csv`: 3,943 rows × 9 cols; `Groundwater_2000_2025.csv`: 3,944 rows), NASA POWER weather (`NASA_POWER_2000_2025.csv`: **9,132 daily data rows** following 13 `-BEGIN HEADER-`..`-END HEADER-` metadata lines and 1 column header line at line 14), 26 groundwater GeoTIFFs (`Groundwater_2000..2025.tif`, leakage-excluded), and placeholder READMEs for unlinked Modality D sources (Sentinel-1/2, Landsat, SRTM DEM, SoilGrids) and external study-area metadata.
- **Verified File & Symbol Evidence:** `data/raw/` (34 files: 26 `.tif`, 3 `.csv`, 5 `.txt`), `data/groundwater/` (3 files), `data/weather/README.md` (1 file), `external/` (3 `.txt`).
- **Technical Readings:** Files: `41` | Bytes: `20,490,544` (`19.54 MiB`) | Doc/Config Lines: `294` (`209` non-empty) | CSV Rows: `24,906` across 5 CSVs (`Groundwater_Clean.csv` [3,943] & `Groundwater_2000_2025.csv` [3,944] appear in both `data/raw/groundwater/` and `data/groundwater/`, plus `NASA_POWER_2000_2025.csv` [9,132]) | Binary: `26` `.tif` files | Complexity: `N/A (non-code)`.
- **Rubric Breakdown (`80.8 / B`):** `D1=75` (`80 - 5` Modality D placeholders unlinked), `D2=80` (structured folders, minor CSV duplication), `D3=80` (audited by `src/01–06`), `D4=95` (actively consumed), `D5=80`.

#### F5.2 — Processed Scientific Artifacts (`data/processed/` non-`.md` outputs) *(Track B)*
- **Purpose & Functionality:** Stores all machine-generated outputs across pipeline stages: `integrated/` (5 CSVs), `ml_validation/` (9 CSVs incl. `groundwater_ml_leakage_safe.csv` with 3,844 rows), `tiff_analysis/` (35 PNGs/CSVs), `ml_baseline/` (9 files incl. 2 `.joblib` models totaling `64.07 MiB` [`67,179,435` bytes]), `advanced_ml/` (unseen-well, generalization error, irregular obs, observation-aware ML, repeated validation, ablation, TreeSHAP XAI incl. `xai_local_explanations.json`, conformal/CQR uncertainty, Stage 1–3 recharge & `stage3_decision_support_matrix.csv`), `amdfe/` (20 non-`.md` CSVs), `amdfe_v2/` (22 CSVs), and `amdfe_v21/` (21 CSVs).
- **Verified File & Symbol Evidence:** `294` non-`.md` files under `data/processed/` (strictly disjoint from the `17` `.md` stage reports owned by `F6.2`).
- **Technical Readings:** Files: `294` | Bytes: `215,996,020` (`206.00 MiB`) | Doc/Config Lines: `513` (`xai_local_explanations.json`) | CSV Rows: `203,900` across `229` `.csv` files | Binary: `64` (`62` `.png`, `2` `.joblib`) | Complexity: `N/A (non-code)`.
- **Rubric Breakdown (`96.2 / A`):** `D1=95`, `D2=95`, `D3=100` (`95 + 5` SHA-256 & leakage CSV validation), `D4=95` (actively consumed by `data_adapter.py` & validators), `D5=95`.

#### F5.3 — Empty Placeholder & Legacy Output Directories *(Track B)*
- **Purpose & Functionality:** Five empty directories containing 0 files left from planned or superseded repository layouts.
- **Verified File & Symbol Evidence:** `data/external/`, `models/`, `processed/`, `results/`, `src/data/processed/tiff_analysis/`.
- **Technical Readings:** Files: `0` (`5` empty directories) | Bytes: `0` | Lines: `0` | Complexity: `N/A (non-code)`.
- **Rubric Breakdown (`21.5 / F`):** `D1=22`, `D2=22`, `D3=20`, `D4=22`, `D5=22` (unpopulated structural placeholders).

---

### Subsystem S6 — Methodology, Research Audits & Engineering Docs (`docs/`, root `*.md`) — Score: 89.9 (B)

#### F6.1 — System & Team Architecture Specifications *(Track B)*
- **Purpose & Functionality:** Root architecture overview (`README.md`), 4 team member role specifications (`AI-ML , XAI, Recharge & Risk.md`, `AMDFE & Data Engineering.md`, `Backend, Database & APIs.md`, `Frontend & GIS Dashboard.md`), ML module specification (`ml/README.md`), and `.gitignore`.
- **Verified File & Symbol Evidence:** 7 files at root and `ml/README.md`.
- **Technical Readings:** Files: `7` | Bytes: `32,170` | Doc/Config Lines: `949` (`737` non-empty) | Complexity: `N/A (non-code)`.
- **Rubric Breakdown (`84.0 / B`):** `D1=95`, `D2=80` (minor space/comma naming quirk in `AI-ML , XAI, Recharge & Risk.md`), `D3=80`, `D4=80`, `D5=75` (`80 - 5` stale `ml/README.md` tree omitting `ml/amdfe/` & `ml/tests/`).

#### F6.2 — AMDFE Methodology Freeze, Audits & Stage Reports *(Track B)*
- **Purpose & Functionality:** Canonical AMDFE v2.2 methodology freeze (`docs/AMDFE_METHOD_FREEZE_v2.2.md`), mathematical definitions, prior-art and claim audits across v1–v2.2 (`docs/*.md`, `docs/*.csv`), and 17 stage `README.md` / `walkthrough.md` reports inside `data/processed/`.
- **Verified File & Symbol Evidence:** `docs/` (`24` files: 22 `.md`, 2 `.csv`) + `data/processed/**/*.md` (`17` `.md` files).
- **Technical Readings:** Files: `41` | Bytes: `357,853` | Doc/Config Lines: `4,498` (`3,507` non-empty across 39 `.md` files) | CSV Rows: `39` (`2` `.csv` matrices in `docs/`) | Complexity: `N/A (non-code)`.
- **Rubric Breakdown (`95.8 / A`):** `D1=95`, `D2=95`, `D3=100` (`95 + 5` formal claim/prior-art audits + v2.2 math freeze), `D4=95`, `D5=90` (`95 - 5` `AMDFE_METHOD_FREEZE_v2.2.md` labels RMSE/CI in `m` rather than `ft` and cites `+193.0% / +55.9%` robustness figures differing from `amdfe_v21_robustness_results.csv`).

---

### Subsystem S7 — Root Standalone Canvas/Image Utilities & Intermediate Visuals — Score: 21.5 (F)

#### F7.1 — Offline Satellite Image Extraction HTML Utilities & Intermediate Source Assets *(Track A Hybrid)*
- **Purpose & Functionality:** Seven offline browser HTML Canvas pixel-masking/cropping scripts and six intermediate/source PNG/JPG images stored in the repository root used to isolate and produce the runtime `hero_bg.jpg` backdrop (which itself is owned by `F4.1`).
- **Verified File & Symbol Evidence:** `clean_satellite_mask.html`, `extract_exact_satellite.html`, `find_corners.html`, `inspect_coords.html`, `save_bg.html`, `test_composite.html`, `upload.html`; `1000121017.png`, `earth_clean_bg.jpg`, `hero_earth_satellite_clean.jpg`, `reference_satellite.jpg`, `satellite_isolated_black.jpg`, `satellite_transparent.png`.
- **Technical Readings:** Files: `13` | Bytes: `2,262,397` (`2.16 MiB`) | Code SLOC: `525` (`649` total HTML lines; `<script>` SLOC `368`) | Binary: `6` images | JS Functions: `5` | Branching Complexity: `56` branches (`15.22` / 100 script SLOC) | Tests: `0`.
- **Rubric Breakdown (`21.5 / F`):** `D1=22`, `D2=22`, `D3=20`, `D4=22`, `D5=22` (unwired offline throwaway utilities & intermediate root visuals).

---

## 6. Test Execution, Benchmark & Runtime Verification Snapshot

### Live Verification Command Outputs

1. **Automated Unit & Scientific Invariant Suite (`ml/tests/`):**
   - Command: `.\.venv\Scripts\python.exe -m unittest discover -s ml/tests -v`
   - Outcome: **OK — Ran 40 tests in 1.305s** (`test_amdfe.py`: 11/11, `test_amdfe_v2.py`: 15/15, `test_amdfe_v21.py`: 14/14).
2. **AMDFE v2.1 Statistical Sanity-Check Validator:**
   - Command: `$env:PYTHONPATH='.'; .\.venv\Scripts\python.exe ml/experiments/validate_amdfe_v21_statistics.py` *(Note: fails with `ModuleNotFoundError: No module named 'ml'` if run without `PYTHONPATH=.`)*
   - Outcome: **PASS — ALL AMDFE V2.1 STATISTICAL SANITY CHECKS PASSED WITH ZERO ERRORS** (verified existence of all 12 artifact CSVs, exact RMSE/MAE match between `prediction_logs_v21.csv` and `run_level_results_v21.csv`, `Delta_RMSE` & `Improvement_%` formulas in `paired_effects.csv`, valid cluster bootstrap CIs across 90 rows, and exact 32-feature parity between `C1` and `C2`).
3. **AMDFE v2.2 Logic & Methodology Invariant Validator:**
   - Command: `$env:PYTHONPATH='.'; .\.venv\Scripts\python.exe ml/experiments/validate_amdfe_v22_logic.py`
   - Outcome: **PASS — ALL AMDFE V2.2 ARCHITECTURAL & LOGICAL INVARIANTS PASSED 100%**
   - Live Source Reliability ($R_m$) Computed: `modality_a = 0.924382`, `modality_b = 0.988006`, `modality_c = 1.0`, `modality_d = 0.0`
   - Verified cold-start $A_{i,A} = 0.10$, partition-of-unity $\sum w_{i,m} = 1.0000$, zero target/`TIFF_Value` leakage, exact 32-feature `C1`/`C2` gating isolation, and zero NaN/Inf.

### Verified Scientific Benchmarks (Read Directly from `data/processed/`)

#### A. Unseen-Well Environmental Benchmark (`data/processed/advanced_ml/unseen_well/unseen_well_model_comparison.csv`)
*(Train: 136 wells / 3,066 rows; Test: 34 unseen wells / 778 rows; `WatLevel` in **ft**)*

| Model | Test $R^2$ | Test MAE (ft) | Test RMSE (ft) | Pearson $r$ |
|---|---:|---:|---:|---:|
| **LightGBM (Preferred)** | **0.8107** | **12.75** | **21.55** | **0.9047** |
| **XGBoost** | 0.8046 | 12.75 | 21.89 | 0.8980 |
| **Random Forest** | 0.7848 | 14.53 | 22.97 | 0.8862 |

#### B. AMDFE v2.1 Multi-Seed & Paired Statistical Results (`data/processed/amdfe_v21/`)
- **Paired Effects (`statistics/paired_effects.csv`, LightGBM, 34 wells, 781 obs mean):**
  - **Adaptive Gating (`C2 - C1`, 32 vs 32 features):** Baseline RMSE `7.389 ft` → `6.535 ft` ($\Delta\text{RMSE} = -0.854\text{ ft}$, $+11.56\%$ improvement, 95% CI $[-4.072, +2.694]\text{ ft}$, $p = 0.170$; run std drops from `5.75` to `1.93 ft`, P95 AE drops from `19.46` to `10.88 ft`).
  - **Core AMDFE vs. GW+Weather (`C2 - A1`):** `11.857` → `6.535 ft` ($\Delta\text{RMSE} = -5.322\text{ ft}$, $+44.89\%$, 95% CI $[-9.070, -1.730]\text{ ft}$, $p = 0.060$).
  - **Robustness Extended (`A6 - C2`, 60 vs 32 features):** `6.535` → `5.927 ft` ($\Delta\text{RMSE} = -0.608\text{ ft}$, $+9.30\%$, $p = 0.452$).
- **Cold-Start Boundary (`experiments/warm_cold_start_summary.csv`, LightGBM):**
  - **Warm-Start ($N_{\text{prior}} \ge 1$, 3,738 obs):** `C0` RMSE `9.01 ft`, `C1` `8.26 ft`.
  - **Cold-Start ($N_{\text{prior}} = 0$, 170 obs):** `C0` RMSE `17.42 ft` ($R^2 = 0.900$), `C1` `18.95 ft`, `C2` `21.51 ft` ($R^2 = 0.848$) — confirming AMDFE temporal gating does not improve pure spatial cold-start extrapolation.
- **Temporal Forward Holdout (`experiments/temporal_forward_results.csv`, Train 2000–2017 / Test 2021–2024, 501 obs / 121 wells):**
  - `A0` LightGBM RMSE `4.95 ft` ($R^2 = 0.9940$); `C0` `3.36 ft` ($R^2 = 0.9972$); `C1` `3.27 ft` ($R^2 = 0.9974$); `C2` `3.99 ft` ($R^2 = 0.9961$).
- **Modality Quality (`quality/modality_quality_v21.csv`):**
  - `modality_a` (Groundwater): Completeness `0.953`, Validity `0.999`, Temporal Coverage `0.661`, 6 applicable dims.
  - `modality_b` (Weather): Completeness `0.964`, Validity `1.000`, Temporal Coverage `0.964`, 6 applicable dims.
  - `modality_c` (Spatial): Completeness `1.000`, Validity `1.000`, 5 applicable dims (`Temporal_Coverage_T = not_applicable`).
  - `modality_d` (Satellite/Soil): Completeness `0.0`, 0 applicable dims (`R_D = 0.0`, `w_D = 0.0`).

#### C. Conformal Uncertainty & TreeSHAP XAI (`uncertainty/` & `xai/`)
- **Uncertainty (`uncertainty/evaluations/uncertainty_metrics_summary.csv` & `final_post_execution_audit.csv`):**
  - **Temporal Holdout (2023–2024, N=188):** Split Conformal 90% PICP = **97.34%**, MPIW = **11.95 ft** (MAE `1.54 ft`, RMSE `2.10 ft`); CQR 90% PICP = **98.94%**, MPIW = **43.43 ft**.
  - **Repeated Grouped-Well (10 seeds, N=7,788):** Split Conformal 90% PICP = **86.59%**, MPIW = **18.15 ft** (Cold-start stratified N=340: **94.71%** coverage, **106.51 ft** MPIW); CQR 90% PICP = **88.01%**, MPIW = **47.05 ft** (2.6× wider).
  - **Spatial Cluster Holdout (5 folds, N=3,844):** Split Conformal 90% PICP = **77.34%** ($\Delta = -12.66\%$ undercoverage due to spatial distribution shift across clusters).
- **TreeSHAP Global Attribution (`xai/global/xai_global_feature_importance.csv`):**
  - Top drivers: `Previous_WatLevel` (`19.09`, `30.12%`), `Rolling_Mean_3` (`9.71`, `15.32%`), `Historical_Max` (`9.41`, `14.84%`), `Historical_Min` (`6.63`, `10.46%`), `Historical_Mean` (`6.14`, `9.69%`), `LatDD` (`5.97`, `9.42%`), `Surf_Elev` (`3.47`, `5.47%`). Observation-history features dominate warm-start predictions.

#### D. Stage 3 Operational Decision Support & SQLite Database State
- **Stage 3 Decision Matrix (`stage3_decision_support_matrix.csv`, 170 wells: 165 Warm-Start, 5 Cold-Start):**
  - Tier 1 (Active Responsive Rise): **22 wells** | Tier 2 (Buffered / Stable): **17 wells** | Tier 3 (Projected Falling Response): **38 wells** | Tier 4 (High-Uncertainty / Stale >365d): **88 wells** | Tier 5 (Cold-Start Favorable): **3 wells** | Tier 6 (Cold-Start Remote): **2 wells**.
  - Stage 3 LightGBM $\Delta h$ Temporal Holdout (N=180): MAE `1.1435 ft`, RMSE `1.5854 ft`, $R^2 = 0.3401$, 90% Conformal PICP = `98.89%`, Width = `9.5677 ft`.
- **SQLite Runtime State (`aquasense_dev.db`, read-only URI `file:aquasense_dev.db?mode=ro`):**
  - All 7 ORM tables (`alerts`, `groundwater_data`, `predictions`, `spatial_data`, `users`, `weather_data`, `wells`) exist and hold **0 rows**.

---

## 7. Cross-Cutting Engineering Findings, Technical Debt & Recommendations

1. **Backend Auth & Contract Bugs (`app/routers/users.py`, `app/routers/wells.py`, `aquasense_dev.db`):**
   - *Defect:* `POST /users/` (`users.py:16-24`) returns `{"error": "Email already registered"}` under `response_model=UserResponse`, causing a FastAPI 500 `ResponseValidationError`; `POST /users/login` (`users.py:43-47`) returns HTTP 200 on invalid credentials; `jwt.py:30` uses deprecated `datetime.utcnow()`; `wells.py:34` is the only CRUD route enforcing `get_current_user`, leaving `POST /wells/` and 5 sibling routers wide open; and `aquasense_dev.db` has 0 rows.
   - *Recommendation:* Raise `HTTPException(409)` / `HTTPException(401)` in `users.py`, enforce consistent JWT dependencies and pagination across CRUD routers, add an idempotent DB seed script from `Groundwater_Clean.csv` / `stage3_decision_support_matrix.csv`, and add FastAPI `TestClient` tests.
2. **Hardcoded KPIs & Fallback Drift in `AquaSenseDataAdapter` (`app/services/data_adapter.py`):**
   - *Defect:* `get_groundwater_data()`, `get_predictions_data()`, `get_amdfe_data()`, `get_xai_data()`, and `dashboard_api.py:health_check()` hardcode summary KPIs, benchmark metrics, modality quality (even listing Sentinel-2 quality `88.0`), and global SHAP tables rather than parsing `unseen_well_model_comparison.csv`, `modality_quality_v21.csv`, and `xai_global_feature_importance.csv`. `get_well_by_id()` returns `wells[0]` instead of HTTP 404 on unknown IDs.
   - *Recommendation:* Load all summary tables directly from their CSVs at startup and return 404 for unknown `well_id`.
3. **Frontend Split-Brain & Dead 3D Stub (`index.html` vs. `src/App.jsx`):**
   - *Defect:* `index.html` (3,893 lines) is an un-modularized monolith loading `three.min.js` (`r128`) for an empty `initHeroSatellite()` stub, while `src/App.jsx` is an unmounted prototype (missing `src/main.jsx`) with 5 unimplemented routes. Hero stats show `3,844` observations while `/api/v1/health` reports `3,943`.
   - *Recommendation:* Either remove the unused `three.min.js` CDN script and complete the React modular migration (`src/main.jsx` + 5 route views consuming `apiService.js`), or formally retire `src/App.jsx` and add Vitest/Playwright UI tests.
4. **Monolithic Research Scripts & Packaging Gaps (`src/*.py`, `requirements.txt`):**
   - *Defect:* `src/05`–`src/08_10_*` span `1,025`–`2,011` lines with top-level decision complexity up to `117`, `08_10_stage3_decision_support.py` emits a Python 3.13 `SyntaxWarning` (`\D`, `\l`) originating in `readme_content` (`lines 1000–1147`, reported at lines `1147–1161`), `rasterio` is missing from `requirements.txt`, and `ml/experiments/validate_*.py` require `PYTHONPATH=.` when executed as file paths.
   - *Recommendation:* Add `rasterio` to `requirements.txt`, fix raw/escaped strings in `08_10_stage3_decision_support.py`, refactor `src/` shared loops into `ml/` helpers, and invoke `ml.experiments.*` as `-m` modules.
5. **Unit Label & Documentation Alignment + Repository Hygiene (`docs/`, `F5.3`, `F7.1`):**
   - *Defect:* `docs/AMDFE_METHOD_FREEZE_v2.2.md` labels RMSE/CI metrics in `m` instead of `ft` and cites robustness percentages (`+193.0% / +55.9%`) not matching `amdfe_v21_robustness_results.csv`; `ml/README.md` omits `ml/amdfe/` and `ml/tests/`; 5 directories (`F5.3`) are empty; and 13 offline HTML/image artifacts (`F7.1`) clutter the root directory.
   - *Recommendation:* Standardize unit labels to `ft` across all `docs/` specs, reconcile robustness table citations, archive `F7.1` utilities out of root, and remove or document the 5 empty `F5.3` directories.

---

## 8. Appendix: Complete Repository File Coverage Map

This coverage map accounts for **100% of the 501 non-(`.git`/`.venv`/`node_modules`/`__pycache__`) repository files** (**495 project files** across Subsystems **S1–S7** plus **6 `.idea/` IDE metadata files**) and the **5 empty placeholder directories (`F5.3`)**. `F4.2` is a non-additive `<script>` functional slice of `index.html` (file footprint counted once under `F4.1`).

### Subsystem S1 — Backend Service & Data Adapter (`app/`: 20 files)
- **F1.1 (2 files):** `app/main.py`, `requirements.txt`
- **F1.2 (5 files):** `app/database/database.py`, `app/models/__init__.py`, `app/models/models.py`, `app/schemas/user.py`, `aquasense_dev.db`
- **F1.3 (4 files):** `app/auth/dependencies.py`, `app/routers/users.py`, `app/utils/jwt.py`, `app/utils/security.py`
- **F1.4 (6 files):** `app/routers/alerts.py`, `app/routers/groundwater.py`, `app/routers/predictions.py`, `app/routers/spatial.py`, `app/routers/weather.py`, `app/routers/wells.py`
- **F1.5 (3 files):** `app/routers/dashboard_api.py`, `app/services/__init__.py`, `app/services/data_adapter.py`

### Subsystem S2 — Core ML & AMDFE Package (`ml/`: 42 files)
- **F2.1 (6 files):** `ml/__init__.py`, `ml/config.py`, `ml/data/__init__.py`, `ml/data/loader.py`, `ml/preprocessing/__init__.py`, `ml/preprocessing/cleaning.py`
- **F2.2 (8 files):** `ml/evaluation/__init__.py`, `ml/evaluation/metrics.py`, `ml/features/__init__.py`, `ml/features/engineering.py`, `ml/models/__init__.py`, `ml/models/factory.py`, `ml/training/__init__.py`, `ml/training/trainer.py`
- **F2.3 (10 files):** `ml/amdfe/__init__.py`, `ml/amdfe/config.py`, `ml/amdfe/features.py`, `ml/amdfe/fusion.py`, `ml/amdfe/ingestion.py`, `ml/amdfe/missingness.py`, `ml/amdfe/pipeline.py`, `ml/amdfe/quality.py`, `ml/amdfe/reliability.py`, `ml/amdfe/validation.py`
- **F2.4 (6 files):** `ml/amdfe/v2_fusion.py`, `ml/amdfe/v2_observability.py`, `ml/amdfe/v2_outliers.py`, `ml/amdfe/v2_pipeline.py`, `ml/amdfe/v2_reliability.py`, `ml/amdfe/v2_validation.py`
- **F2.5 (8 files):** `ml/experiments/__init__.py`, `ml/experiments/compute_subgroup_bootstraps.py`, `ml/experiments/run_amdfe_benchmark.py`, `ml/experiments/run_amdfe_v21_benchmark.py`, `ml/experiments/run_amdfe_v2_benchmark.py`, `ml/experiments/run_benchmark.py`, `ml/experiments/validate_amdfe_v21_statistics.py`, `ml/experiments/validate_amdfe_v22_logic.py`
- **F2.6 (4 files):** `ml/tests/__init__.py`, `ml/tests/test_amdfe.py`, `ml/tests/test_amdfe_v2.py`, `ml/tests/test_amdfe_v21.py`

### Subsystem S3 — Research & Modeling Pipeline Scripts (`src/*.py`: 20 files)
- **F3.1 (3 files):** `src/01_dataset_inspection.py`, `src/02_groundwater_analysis.py`, `src/03_well_temporal_analysis.py`
- **F3.2 (2 files):** `src/04_tiff_inspection.py`, `src/05_tiff_spatial_analysis.py`
- **F3.3 (2 files):** `src/06_5_ml_dataset_validation.py`, `src/06_dataset_integration.py`
- **F3.4 (4 files):** `src/07_ml_baseline_models.py`, `src/08_2_advanced_ml_unseen_wells.py`, `src/08_3_generalization_error_analysis.py`, `src/08_advanced_ml_models.py`
- **F3.5 (4 files):** `src/08_4_irregular_observation_features.py`, `src/08_5_observation_aware_ml.py`, `src/08_6_repeated_generalization_validation.py`, `src/08_7_feature_ablation.py`
- **F3.6 (2 files):** `src/08_8_explainable_ai_shap.py`, `src/08_9_uncertainty_quantification.py`
- **F3.7 (3 files):** `src/08_10_stage1_data_audit.py`, `src/08_10_stage2_recharge_modelling.py`, `src/08_10_stage3_decision_support.py`

### Subsystem S4 — Frontend & GIS Decision-Support Dashboard (17 files)
- **F4.1 (4 files):** `dist/assets/hero_bg-CcFlX9ef.jpg`, `dist/index.html`, `hero_bg.jpg`, `index.html`
- **F4.2 (0 additional files — non-additive slice):** `index.html` (embedded `<script>` functional slice, counted under `F4.1`)
- **F4.3 (5 files):** `package-lock.json`, `package.json`, `src/App.jsx`, `vite.config.js`, `vite.config.mjs`
- **F4.4 (8 files):** `src/data/amdfData.js`, `src/data/groundwaterData.js`, `src/data/mockGroundwaterData.js`, `src/data/modelData.js`, `src/data/rechargeData.js`, `src/data/riskData.js`, `src/data/wellData.js`, `src/services/apiService.js`

### Subsystem S5 — Datasets, Model Artifacts & Output Repositories (335 files + 5 empty dirs)
- **F5.1 (41 files):**
  - `data/groundwater/Groundwater_2000_2025.csv`, `data/groundwater/Groundwater_Clean.csv`, `data/groundwater/README.md`
  - `data/raw/elevation/06_SRTM_DEM/README.txt`
  - `data/raw/groundwater/Groundwater_2000.tif`, `data/raw/groundwater/Groundwater_2000_2025.csv`, `data/raw/groundwater/Groundwater_2001.tif`, `data/raw/groundwater/Groundwater_2002.tif`, `data/raw/groundwater/Groundwater_2003.tif`, `data/raw/groundwater/Groundwater_2004.tif`, `data/raw/groundwater/Groundwater_2005.tif`, `data/raw/groundwater/Groundwater_2006.tif`, `data/raw/groundwater/Groundwater_2007.tif`, `data/raw/groundwater/Groundwater_2008.tif`, `data/raw/groundwater/Groundwater_2009.tif`, `data/raw/groundwater/Groundwater_2010.tif`, `data/raw/groundwater/Groundwater_2011.tif`, `data/raw/groundwater/Groundwater_2012.tif`, `data/raw/groundwater/Groundwater_2013.tif`, `data/raw/groundwater/Groundwater_2014.tif`, `data/raw/groundwater/Groundwater_2015.tif`, `data/raw/groundwater/Groundwater_2016.tif`, `data/raw/groundwater/Groundwater_2017.tif`, `data/raw/groundwater/Groundwater_2018.tif`, `data/raw/groundwater/Groundwater_2019.tif`, `data/raw/groundwater/Groundwater_2020.tif`, `data/raw/groundwater/Groundwater_2021.tif`, `data/raw/groundwater/Groundwater_2022.tif`, `data/raw/groundwater/Groundwater_2023.tif`, `data/raw/groundwater/Groundwater_2024.tif`, `data/raw/groundwater/Groundwater_2025.tif`, `data/raw/groundwater/Groundwater_Clean.csv`
  - `data/raw/satellite/03_Sentinel1/README.txt`, `data/raw/satellite/04_Sentinel2/README.txt`, `data/raw/satellite/05_Landsat/README.txt`
  - `data/raw/soil/08_SoilGrids/README.txt`
  - `data/raw/weather/NASA_POWER_2000_2025.csv`
  - `data/weather/README.md`
  - `external/01_Study_Area/README.txt`, `external/09_Metadata/README.txt`, `external/10_Documentation/README.txt`
- **F5.2 (294 files — `data/processed/` non-`.md` artifacts):**
  - `data/processed/advanced_ml/ablation/ablation_raw_runs.csv`
  - `data/processed/advanced_ml/ablation/ablation_summary.csv`
  - `data/processed/advanced_ml/ablation/leakage_validation_report.csv`
  - `data/processed/advanced_ml/ablation/paired_ablation_comparison.csv`
  - `data/processed/advanced_ml/ablation/phase_08_6_replication_audit.csv`
  - `data/processed/advanced_ml/ablation/spatial_ablation_raw_runs.csv`
  - `data/processed/advanced_ml/ablation/spatial_ablation_summary.csv`
  - `data/processed/advanced_ml/advanced_model_comparison.csv`
  - `data/processed/advanced_ml/generalization_analysis/error_statistics.csv`
  - `data/processed/advanced_ml/generalization_analysis/generalization_gap.csv`
  - `data/processed/advanced_ml/generalization_analysis/groundwater_level_error_relationship.csv`
  - `data/processed/advanced_ml/generalization_analysis/lightgbm_error_by_year.csv`
  - `data/processed/advanced_ml/generalization_analysis/lightgbm_error_distribution.png`
  - `data/processed/advanced_ml/generalization_analysis/lightgbm_error_vs_observation_count.png`
  - `data/processed/advanced_ml/generalization_analysis/lightgbm_observed_vs_predicted.png`
  - `data/processed/advanced_ml/generalization_analysis/lightgbm_spatial_error.png`
  - `data/processed/advanced_ml/generalization_analysis/lightgbm_spatial_errors.csv`
  - `data/processed/advanced_ml/generalization_analysis/lightgbm_well_error_summary.csv`
  - `data/processed/advanced_ml/generalization_analysis/lightgbm_worst_predictions.csv`
  - `data/processed/advanced_ml/generalization_analysis/mae_temporal_vs_unseen.png`
  - `data/processed/advanced_ml/generalization_analysis/observation_count_error_relationship.csv`
  - `data/processed/advanced_ml/generalization_analysis/r2_temporal_vs_unseen.png`
  - `data/processed/advanced_ml/generalization_analysis/random_forest_error_by_year.csv`
  - `data/processed/advanced_ml/generalization_analysis/random_forest_error_distribution.png`
  - `data/processed/advanced_ml/generalization_analysis/random_forest_error_vs_observation_count.png`
  - `data/processed/advanced_ml/generalization_analysis/random_forest_observed_vs_predicted.png`
  - `data/processed/advanced_ml/generalization_analysis/random_forest_spatial_error.png`
  - `data/processed/advanced_ml/generalization_analysis/random_forest_spatial_errors.csv`
  - `data/processed/advanced_ml/generalization_analysis/random_forest_well_error_summary.csv`
  - `data/processed/advanced_ml/generalization_analysis/random_forest_worst_predictions.csv`
  - `data/processed/advanced_ml/generalization_analysis/temporal_vs_unseen_comparison.csv`
  - `data/processed/advanced_ml/generalization_analysis/xgboost_error_by_year.csv`
  - `data/processed/advanced_ml/generalization_analysis/xgboost_error_distribution.png`
  - `data/processed/advanced_ml/generalization_analysis/xgboost_error_vs_observation_count.png`
  - `data/processed/advanced_ml/generalization_analysis/xgboost_observed_vs_predicted.png`
  - `data/processed/advanced_ml/generalization_analysis/xgboost_spatial_error.png`
  - `data/processed/advanced_ml/generalization_analysis/xgboost_spatial_errors.csv`
  - `data/processed/advanced_ml/generalization_analysis/xgboost_well_error_summary.csv`
  - `data/processed/advanced_ml/generalization_analysis/xgboost_worst_predictions.csv`
  - `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv`
  - `data/processed/advanced_ml/irregular_observation/irregular_feature_summary.csv`
  - `data/processed/advanced_ml/irregular_observation/irregular_observation_validation_report.csv`
  - `data/processed/advanced_ml/lightgbm_feature_importance.csv`
  - `data/processed/advanced_ml/lightgbm_test_predictions.csv`
  - `data/processed/advanced_ml/observation_aware_ml/cold_start_results.csv`
  - `data/processed/advanced_ml/observation_aware_ml/feature_importance.csv`
  - `data/processed/advanced_ml/observation_aware_ml/leakage_validation_report.csv`
  - `data/processed/advanced_ml/observation_aware_ml/model_comparison_summary.csv`
  - `data/processed/advanced_ml/observation_aware_ml/observation_aware_model_results.csv`
  - `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_a_lightgbm.csv`
  - `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_a_random_forest.csv`
  - `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_a_xgboost.csv`
  - `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_b_lightgbm.csv`
  - `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_b_random_forest.csv`
  - `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_b_xgboost.csv`
  - `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_c_lightgbm.csv`
  - `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_c_random_forest.csv`
  - `data/processed/advanced_ml/observation_aware_ml/predictions/temporal_model_c_xgboost.csv`
  - `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_a_lightgbm.csv`
  - `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_a_random_forest.csv`
  - `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_a_xgboost.csv`
  - `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_b_lightgbm.csv`
  - `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_b_random_forest.csv`
  - `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_b_xgboost.csv`
  - `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_c_lightgbm.csv`
  - `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_c_random_forest.csv`
  - `data/processed/advanced_ml/observation_aware_ml/predictions/unseen_model_c_xgboost.csv`
  - `data/processed/advanced_ml/observation_aware_ml/temporal_results.csv`
  - `data/processed/advanced_ml/observation_aware_ml/unseen_well_results.csv`
  - `data/processed/advanced_ml/observation_aware_ml/warm_start_results.csv`
  - `data/processed/advanced_ml/observation_aware_ml/warm_vs_cold_analysis.csv`
  - `data/processed/advanced_ml/random_forest_feature_importance.csv`
  - `data/processed/advanced_ml/random_forest_test_predictions.csv`
  - `data/processed/advanced_ml/recharge/stage1/groundwater_recharge_response_stage1.csv`
  - `data/processed/advanced_ml/recharge/stage1/stage1_cold_start_rrpi_audit.csv`
  - `data/processed/advanced_ml/recharge/stage1/stage1_data_audit.csv`
  - `data/processed/advanced_ml/recharge/stage1/stage1_extreme_delta_h_audit.csv`
  - `data/processed/advanced_ml/recharge/stage1/stage1_feature_availability.csv`
  - `data/processed/advanced_ml/recharge/stage1/stage1_gap_analysis.csv`
  - `data/processed/advanced_ml/recharge/stage1/stage1_interval_precipitation_audit.csv`
  - `data/processed/advanced_ml/recharge/stage1/stage1_leakage_audit.csv`
  - `data/processed/advanced_ml/recharge/stage1/stage1_precipitation_correlation.csv`
  - `data/processed/advanced_ml/recharge/stage1/stage1_spatial_split_feasibility.csv`
  - `data/processed/advanced_ml/recharge/stage1/stage1_temporal_split_feasibility.csv`
  - `data/processed/advanced_ml/recharge/stage1/stage1_weather_audit.csv`
  - `data/processed/advanced_ml/recharge/stage2/stage2_extreme_delta_h_robustness.csv`
  - `data/processed/advanced_ml/recharge/stage2/stage2_feature_catalog.csv`
  - `data/processed/advanced_ml/recharge/stage2/stage2_feature_family_ablation.csv`
  - `data/processed/advanced_ml/recharge/stage2/stage2_interval_precipitation_ablation.csv`
  - `data/processed/advanced_ml/recharge/stage2/stage2_leakage_audit.csv`
  - `data/processed/advanced_ml/recharge/stage2/stage2_model_summary.csv`
  - `data/processed/advanced_ml/recharge/stage2/stage2_precipitation_ablation.csv`
  - `data/processed/advanced_ml/recharge/stage2/stage2_repeated_grouped_results.csv`
  - `data/processed/advanced_ml/recharge/stage2/stage2_rrpi_cold_start.csv`
  - `data/processed/advanced_ml/recharge/stage2/stage2_rrpi_reference_population.csv`
  - `data/processed/advanced_ml/recharge/stage2/stage2_spatial_results.csv`
  - `data/processed/advanced_ml/recharge/stage2/stage2_temporal_results.csv`
  - `data/processed/advanced_ml/recharge/stage3/stage3_decision_support_matrix.csv`
  - `data/processed/advanced_ml/recharge/stage3/stage3_leakage_audit.csv`
  - `data/processed/advanced_ml/recharge/stage3/stage3_model_summary.csv`
  - `data/processed/advanced_ml/recharge/stage3/stage3_response_predictions_repeated.csv`
  - `data/processed/advanced_ml/recharge/stage3/stage3_response_predictions_spatial.csv`
  - `data/processed/advanced_ml/recharge/stage3/stage3_response_predictions_temporal.csv`
  - `data/processed/advanced_ml/recharge/stage3/stage3_scenario_stress_testing.csv`
  - `data/processed/advanced_ml/recharge/stage3/stage3_shap_global_importance.csv`
  - `data/processed/advanced_ml/recharge/stage3/stage3_shap_interaction_profiles.csv`
  - `data/processed/advanced_ml/recharge/stage3/stage3_uncertainty_calibration.csv`
  - `data/processed/advanced_ml/recharge/stage3/stage3_uncertainty_test_evaluation.csv`
  - `data/processed/advanced_ml/repeated_validation/leakage_validation_report.csv`
  - `data/processed/advanced_ml/repeated_validation/paired_configuration_comparison.csv`
  - `data/processed/advanced_ml/repeated_validation/repeated_holdout_raw_runs.csv`
  - `data/processed/advanced_ml/repeated_validation/repeated_holdout_summary.csv`
  - `data/processed/advanced_ml/repeated_validation/single_split_vs_repeated_audit.csv`
  - `data/processed/advanced_ml/repeated_validation/spatial_cluster_raw_runs.csv`
  - `data/processed/advanced_ml/repeated_validation/spatial_cluster_summary.csv`
  - `data/processed/advanced_ml/repeated_validation/spatial_warm_vs_cold_analysis.csv`
  - `data/processed/advanced_ml/repeated_validation/warm_vs_cold_repeated_analysis.csv`
  - `data/processed/advanced_ml/uncertainty/calibration/conformal_calibration_summary.csv`
  - `data/processed/advanced_ml/uncertainty/evaluations/cqr_benchmark_comparison.csv`
  - `data/processed/advanced_ml/uncertainty/evaluations/spatial_uncertainty_analysis.csv`
  - `data/processed/advanced_ml/uncertainty/evaluations/uncertainty_metrics_summary.csv`
  - `data/processed/advanced_ml/uncertainty/evaluations/warm_vs_cold_uncertainty.csv`
  - `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_repeated.csv`
  - `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_spatial.csv`
  - `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_temporal.csv`
  - `data/processed/advanced_ml/uncertainty/reliability/applicability_extrapolation_audit.csv`
  - `data/processed/advanced_ml/uncertainty/reliability/reliability_evidence_summary.csv`
  - `data/processed/advanced_ml/uncertainty/validation/final_post_execution_audit.csv`
  - `data/processed/advanced_ml/uncertainty/validation/leakage_validation_report.csv`
  - `data/processed/advanced_ml/unseen_well/lightgbm_unseen_well_feature_importance.csv`
  - `data/processed/advanced_ml/unseen_well/lightgbm_unseen_well_predictions.csv`
  - `data/processed/advanced_ml/unseen_well/random_forest_unseen_well_feature_importance.csv`
  - `data/processed/advanced_ml/unseen_well/random_forest_unseen_well_predictions.csv`
  - `data/processed/advanced_ml/unseen_well/unseen_well_model_comparison.csv`
  - `data/processed/advanced_ml/unseen_well/unseen_well_split.csv`
  - `data/processed/advanced_ml/unseen_well/xgboost_unseen_well_feature_importance.csv`
  - `data/processed/advanced_ml/unseen_well/xgboost_unseen_well_predictions.csv`
  - `data/processed/advanced_ml/xai/cold_start/xai_cold_start_importance.csv`
  - `data/processed/advanced_ml/xai/comparisons/model_to_model_attribution_comparison.csv`
  - `data/processed/advanced_ml/xai/comparisons/warm_vs_cold_attribution_shift.png`
  - `data/processed/advanced_ml/xai/comparisons/xai_warm_vs_cold_comparison.csv`
  - `data/processed/advanced_ml/xai/dependence/dependence_Annual_Humidity_Mean.png`
  - `data/processed/advanced_ml/xai/dependence/dependence_Historical_Max.png`
  - `data/processed/advanced_ml/xai/dependence/dependence_Historical_Mean.png`
  - `data/processed/advanced_ml/xai/dependence/dependence_Historical_Min.png`
  - `data/processed/advanced_ml/xai/dependence/dependence_LatDD.png`
  - `data/processed/advanced_ml/xai/dependence/dependence_Previous_WatLevel.png`
  - `data/processed/advanced_ml/xai/dependence/dependence_Rolling_Mean_3.png`
  - `data/processed/advanced_ml/xai/dependence/dependence_Surf_Elev.png`
  - `data/processed/advanced_ml/xai/dependence/xai_dependence_summary.csv`
  - `data/processed/advanced_ml/xai/error_analysis/error_associated_feature_patterns.png`
  - `data/processed/advanced_ml/xai/error_analysis/xai_error_cohort_comparison.csv`
  - `data/processed/advanced_ml/xai/global/shap_importance_bar.png`
  - `data/processed/advanced_ml/xai/global/shap_summary_beeswarm.png`
  - `data/processed/advanced_ml/xai/global/xai_global_feature_importance.csv`
  - `data/processed/advanced_ml/xai/global/xai_grouped_feature_importance.csv`
  - `data/processed/advanced_ml/xai/local/waterfall_Deepest_Groundwater_Case.png`
  - `data/processed/advanced_ml/xai/local/waterfall_Median_Error_Cold_Start.png`
  - `data/processed/advanced_ml/xai/local/waterfall_Median_Error_Warm_Start.png`
  - `data/processed/advanced_ml/xai/local/waterfall_P95_High_Error_Cold_Start.png`
  - `data/processed/advanced_ml/xai/local/waterfall_P95_High_Error_Warm_Start.png`
  - `data/processed/advanced_ml/xai/local/waterfall_Shallowest_Groundwater_Case.png`
  - `data/processed/advanced_ml/xai/local/xai_local_explanations.csv`
  - `data/processed/advanced_ml/xai/local/xai_local_explanations.json`
  - `data/processed/advanced_ml/xai/spatial/spatial_dominant_feature_map.png`
  - `data/processed/advanced_ml/xai/spatial/xai_spatial_held_out_attribution.csv`
  - `data/processed/advanced_ml/xai/validation/leakage_validation_report.csv`
  - `data/processed/advanced_ml/xai/validation/xai_physical_consistency_audit.csv`
  - `data/processed/advanced_ml/xai/validation/xai_prediction_reproduction_audit.csv`
  - `data/processed/advanced_ml/xai/validation/xai_stability_analysis.csv`
  - `data/processed/advanced_ml/xai/warm_start/xai_warm_start_importance.csv`
  - `data/processed/advanced_ml/xgboost_feature_importance.csv`
  - `data/processed/advanced_ml/xgboost_test_predictions.csv`
  - `data/processed/amdfe/experiments/amdfe_ablation_raw_runs.csv`
  - `data/processed/amdfe/experiments/amdfe_ablation_summary.csv`
  - `data/processed/amdfe/experiments/amdfe_effect_size_summary.csv`
  - `data/processed/amdfe/experiments/amdfe_reliability_summary.csv`
  - `data/processed/amdfe/experiments/amdfe_robustness_results.csv`
  - `data/processed/amdfe/experiments/amdfe_weight_distribution.csv`
  - `data/processed/amdfe/fused/adaptive_amdfe_fusion.csv`
  - `data/processed/amdfe/fused/fixed_weight_fusion.csv`
  - `data/processed/amdfe/fused/groundwater_only.csv`
  - `data/processed/amdfe/fused/groundwater_weather.csv`
  - `data/processed/amdfe/fused/reliability_weighted_fusion.csv`
  - `data/processed/amdfe/missingness/imputation_audit.csv`
  - `data/processed/amdfe/missingness/missingness_summary.csv`
  - `data/processed/amdfe/quality/groundwater_quality.csv`
  - `data/processed/amdfe/quality/modality_quality_summary.csv`
  - `data/processed/amdfe/quality/spatial_quality.csv`
  - `data/processed/amdfe/quality/weather_quality.csv`
  - `data/processed/amdfe/research/reliability_aggregation_sensitivity.csv`
  - `data/processed/amdfe/validation/leakage_validation_report.csv`
  - `data/processed/amdfe/validation/weather_temporal_leakage_audit.csv`
  - `data/processed/amdfe_v2/experiments/alpha_beta_sensitivity_results.csv`
  - `data/processed/amdfe_v2/experiments/amdfe_v2_ablation_raw_runs.csv`
  - `data/processed/amdfe_v2/experiments/amdfe_v2_ablation_summary.csv`
  - `data/processed/amdfe_v2/experiments/cluster_bootstrap_results.csv`
  - `data/processed/amdfe_v2/experiments/confidence_intervals.csv`
  - `data/processed/amdfe_v2/experiments/gap_cohort_results.csv`
  - `data/processed/amdfe_v2/experiments/monitoring_density_cohort_results.csv`
  - `data/processed/amdfe_v2/experiments/paired_effects.csv`
  - `data/processed/amdfe_v2/experiments/paper_experiment_matrix.csv`
  - `data/processed/amdfe_v2/experiments/temporal_forward_holdout_results.csv`
  - `data/processed/amdfe_v2/experiments/warm_cold_start_summary.csv`
  - `data/processed/amdfe_v2/fused/amdfe_robustness_metadata_a6.csv`
  - `data/processed/amdfe_v2/fused/context_adaptive_amdfe_a5.csv`
  - `data/processed/amdfe_v2/fused/global_reliability_scaled_a4.csv`
  - `data/processed/amdfe_v2/fused/groundwater_only_a0.csv`
  - `data/processed/amdfe_v2/fused/groundwater_weather_a1.csv`
  - `data/processed/amdfe_v2/fused/reliability_meta_augmented_a3.csv`
  - `data/processed/amdfe_v2/fused/unweighted_multimodal_a2.csv`
  - `data/processed/amdfe_v2/quality/modality_quality_v2.csv`
  - `data/processed/amdfe_v2/reliability/reliability_aggregation_sensitivity.csv`
  - `data/processed/amdfe_v2/robustness/amdfe_v2_robustness_results.csv`
  - `data/processed/amdfe_v2/validation/leakage_validation_report_v2.csv`
  - `data/processed/amdfe_v21/experiments/gap_cohort_results.csv`
  - `data/processed/amdfe_v21/experiments/master_experiment_matrix.csv`
  - `data/processed/amdfe_v21/experiments/model_independence_summary.csv`
  - `data/processed/amdfe_v21/experiments/monitoring_density_cohort_results.csv`
  - `data/processed/amdfe_v21/experiments/temporal_forward_results.csv`
  - `data/processed/amdfe_v21/experiments/warm_cold_start_summary.csv`
  - `data/processed/amdfe_v21/fused/a0_groundwater_only.csv`
  - `data/processed/amdfe_v21/fused/a1_groundwater_weather.csv`
  - `data/processed/amdfe_v21/fused/a6_amdfe_robustness_extended.csv`
  - `data/processed/amdfe_v21/fused/c0_unweighted_base.csv`
  - `data/processed/amdfe_v21/fused/c1_base_plus_metadata_ungated.csv`
  - `data/processed/amdfe_v21/fused/c2_core_amdfe_gated.csv`
  - `data/processed/amdfe_v21/quality/modality_quality_v21.csv`
  - `data/processed/amdfe_v21/reliability/source_reliability_v21.csv`
  - `data/processed/amdfe_v21/robustness/amdfe_v21_robustness_results.csv`
  - `data/processed/amdfe_v21/statistics/alpha_beta_sensitivity_results.csv`
  - `data/processed/amdfe_v21/statistics/cluster_bootstrap_results.csv`
  - `data/processed/amdfe_v21/statistics/observability_parameter_sensitivity.csv`
  - `data/processed/amdfe_v21/statistics/paired_effects.csv`
  - `data/processed/amdfe_v21/validation/prediction_logs_v21.csv`
  - `data/processed/amdfe_v21/validation/run_level_results_v21.csv`
  - `data/processed/integrated/annual_weather_features.csv`
  - `data/processed/integrated/groundwater_integrated_dataset.csv`
  - `data/processed/integrated/groundwater_ml_ready.csv`
  - `data/processed/integrated/integration_correlation_matrix.csv`
  - `data/processed/integrated/integration_missing_value_report.csv`
  - `data/processed/ml_baseline/best_environmental_model_test_predictions.csv`
  - `data/processed/ml_baseline/environmental_feature_importance.csv`
  - `data/processed/ml_baseline/environmental_model_test_mae.png`
  - `data/processed/ml_baseline/environmental_model_test_r2.png`
  - `data/processed/ml_baseline/environmental_model_test_rmse.png`
  - `data/processed/ml_baseline/linear_regression_environmental_model.joblib`
  - `data/processed/ml_baseline/random_forest_environmental_model.joblib`
  - `data/processed/ml_baseline/temporal_baseline_results.csv`
  - `data/processed/ml_baseline/well_group_baseline_results.csv`
  - `data/processed/ml_validation/duplicate_well_year_combinations.csv`
  - `data/processed/ml_validation/feature_classification.csv`
  - `data/processed/ml_validation/groundwater_ml_leakage_safe.csv`
  - `data/processed/ml_validation/high_predictor_correlation_pairs.csv`
  - `data/processed/ml_validation/ml_feature_target_correlations.csv`
  - `data/processed/ml_validation/ml_validation_missing_values.csv`
  - `data/processed/ml_validation/observations_by_year.csv`
  - `data/processed/ml_validation/observations_per_well.csv`
  - `data/processed/ml_validation/safe_feature_correlation_matrix.csv`
  - `data/processed/tiff_analysis/corrected_groundwater_map_2000.png`
  - `data/processed/tiff_analysis/corrected_groundwater_map_2005.png`
  - `data/processed/tiff_analysis/corrected_groundwater_map_2010.png`
  - `data/processed/tiff_analysis/corrected_groundwater_map_2015.png`
  - `data/processed/tiff_analysis/corrected_groundwater_map_2020.png`
  - `data/processed/tiff_analysis/corrected_groundwater_map_2025.png`
  - `data/processed/tiff_analysis/corrected_tiff_error_distribution.png`
  - `data/processed/tiff_analysis/corrected_watlevel_vs_tiff_scatter.png`
  - `data/processed/tiff_analysis/depth_to_water_vs_tiff_scatter.png`
  - `data/processed/tiff_analysis/groundwater_depth_map_2000.png`
  - `data/processed/tiff_analysis/groundwater_depth_map_2005.png`
  - `data/processed/tiff_analysis/groundwater_depth_map_2010.png`
  - `data/processed/tiff_analysis/groundwater_depth_map_2015.png`
  - `data/processed/tiff_analysis/groundwater_depth_map_2020.png`
  - `data/processed/tiff_analysis/groundwater_depth_map_2025.png`
  - `data/processed/tiff_analysis/groundwater_map_2000.png`
  - `data/processed/tiff_analysis/groundwater_map_2005.png`
  - `data/processed/tiff_analysis/groundwater_map_2010.png`
  - `data/processed/tiff_analysis/groundwater_map_2015.png`
  - `data/processed/tiff_analysis/groundwater_map_2020.png`
  - `data/processed/tiff_analysis/groundwater_map_2025.png`
  - `data/processed/tiff_analysis/tiff_orientation_diagnostic.csv`
  - `data/processed/tiff_analysis/tiff_orientation_overall.csv`
  - `data/processed/tiff_analysis/tiff_raster_metadata.csv`
  - `data/processed/tiff_analysis/tiff_validation_comparison.csv`
  - `data/processed/tiff_analysis/tiff_validation_error_distribution.png`
  - `data/processed/tiff_analysis/tiff_well_validation.csv`
  - `data/processed/tiff_analysis/tiff_well_validation_corrected.csv`
  - `data/processed/tiff_analysis/tiff_yearly_statistics.csv`
  - `data/processed/tiff_analysis/tiff_yearly_validation.csv`
  - `data/processed/tiff_analysis/tiff_yearly_validation_corrected.csv`
  - `data/processed/tiff_analysis/watlevel_vs_tiff_scatter.png`
  - `data/processed/tiff_analysis/well_vs_tiff_scatter.png`
  - `data/processed/tiff_analysis/yearly_corrected_watlevel_tiff_correlation.png`
  - `data/processed/tiff_analysis/yearly_watlevel_tiff_correlation.png`
- **F5.3 (5 empty directories — 0 files):** `data/external/`, `models/`, `processed/`, `results/`, `src/data/processed/tiff_analysis/`

### Subsystem S6 — Methodology, Research Audits & Engineering Docs (48 files)
- **F6.1 (7 files):** `.gitignore`, `AI-ML , XAI, Recharge & Risk.md`, `AMDFE & Data Engineering.md`, `Backend, Database & APIs.md`, `Frontend & GIS Dashboard.md`, `README.md`, `ml/README.md`
- **F6.2 (41 files):**
  - `data/processed/advanced_ml/ablation/README.md`
  - `data/processed/advanced_ml/observation_aware_ml/README.md`
  - `data/processed/advanced_ml/recharge/methodology/implementation_plan.md`
  - `data/processed/advanced_ml/recharge/methodology/stage3_methodology_plan.md`
  - `data/processed/advanced_ml/recharge/stage1/README.md`
  - `data/processed/advanced_ml/recharge/stage1/walkthrough.md`
  - `data/processed/advanced_ml/recharge/stage2/README.md`
  - `data/processed/advanced_ml/recharge/stage2/stage2_rrpi_methodology.md`
  - `data/processed/advanced_ml/recharge/stage2/walkthrough.md`
  - `data/processed/advanced_ml/recharge/stage3/README.md`
  - `data/processed/advanced_ml/recharge/stage3/walkthrough.md`
  - `data/processed/advanced_ml/repeated_validation/README.md`
  - `data/processed/advanced_ml/uncertainty/README.md`
  - `data/processed/advanced_ml/uncertainty/walkthrough.md`
  - `data/processed/advanced_ml/xai/README.md`
  - `data/processed/advanced_ml/xai/walkthrough.md`
  - `data/processed/amdfe/quality/quality_methodology.md`
  - `docs/AMDFE_METHOD_FREEZE_v2.2.md`
  - `docs/amdfe_implementation_audit.md`
  - `docs/amdfe_literature_gap_matrix.csv`
  - `docs/amdfe_methodology.md`
  - `docs/amdfe_novelty_boundary.md`
  - `docs/amdfe_research_positioning.md`
  - `docs/amdfe_v21_audit.md`
  - `docs/amdfe_v21_claim_audit.md`
  - `docs/amdfe_v21_correction_report.md`
  - `docs/amdfe_v21_final_research_report.md`
  - `docs/amdfe_v21_methodology.md`
  - `docs/amdfe_v21_novelty_assessment.md`
  - `docs/amdfe_v22_canonical_math.md`
  - `docs/amdfe_v22_definition.md`
  - `docs/amdfe_v22_final_claim_audit.md`
  - `docs/amdfe_v22_final_research_report.md`
  - `docs/amdfe_v22_fusion_audit.md`
  - `docs/amdfe_v22_groundwater_feature_audit.csv`
  - `docs/amdfe_v22_novelty_boundary.md`
  - `docs/amdfe_v22_observability_definition.md`
  - `docs/amdfe_v22_prior_art_audit.md`
  - `docs/amdfe_v2_audit.md`
  - `docs/amdfe_v2_research_report.md`
  - `docs/amdfe_weather_limitation.md`

### Subsystem S7 — Standalone Root Canvas Utilities & Intermediate Visuals (13 files)
- **F7.1 (13 files):** `1000121017.png`, `clean_satellite_mask.html`, `earth_clean_bg.jpg`, `extract_exact_satellite.html`, `find_corners.html`, `hero_earth_satellite_clean.jpg`, `inspect_coords.html`, `reference_satellite.jpg`, `satellite_isolated_black.jpg`, `satellite_transparent.png`, `save_bg.html`, `test_composite.html`, `upload.html`

### IDE Metadata Exclusion (`.idea/`: 6 files, excluded from feature scoring)
- `.idea/.gitignore`, `.idea/EDI Project.iml`, `.idea/inspectionProfiles/profiles_settings.xml`, `.idea/misc.xml`, `.idea/modules.xml`, `.idea/workspace.xml`
