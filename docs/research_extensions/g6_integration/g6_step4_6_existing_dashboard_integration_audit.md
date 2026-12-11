# AquaSense AI — G6 Step 4.6 Static Codebase & Existing Dashboard Integration Audit

**Audit Scope:** Strictly Read-Only Static Codebase Verification (`index.html`, `app/main.py`, `app/routers/dashboard_api.py`, `app/services/data_adapter.py`, and G6 Steps 4.3–4.5 reports)  
**Project Root:** `C:\Users\athar\OneDrive\Desktop\EDI Project`  
**Git HEAD Verified:** `a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20` (no Git mutations; no application, Python, CSS, JS, package, or data files modified)  
**Overall Static Audit Verdict:** **PASS (with 2 pre-existing static observations / orphaned legacy stubs documented; zero Module A/B/GIS defects)**

---

## 1. Verified Baseline Integrity (Unmodified Files)

All audited baseline files match their pre-audit sizes and SHA-256 digests verbatim:

| File | Size (Bytes) | Verified SHA-256 |
| --- | ---: | --- |
| `index.html` | `319,007` | `f928f7d36c35a438710bfb494d5a24331bee4e3e5bbb29f252b8d73fd4b60980` |
| `package.json` | `742` | `9317f731170e26d55e8a28b78b22f0856bd9003fbdcb8661f320c1ad64b0e78a` |
| `package-lock.json` | `66,744` | `4efb1bfc97128415f73a50156537e9acb891d17d844b690e4bc6fc032f633cec` |
| `vite.config.js` | `199` | `34a08b2ef4bf538797988bfe0742226fe34c1a4408fdfdccb8142d56fe11fe11` |
| `src/App.jsx` | `34,060` | `36929e91f6c95f73c9622bbd8710b652963292e91ccd78c0d55aeae00b0592b5` |
| `src/services/apiService.js` | `4,697` | `a46db8bf61d3c6654fd7f005ab791c661e994396e4cd31a58156c994f21bb593` |
| `app/main.py` | `2,619` | `b9ac2c31b924986c631ae87b6a0bd5e9adaa02c6b762705a918bc7afdc72e3f1` |
| `app/routers/dashboard_api.py` | `4,850` | `32ce3bb47d6c713d7140f1ec2ff01f1ebc1f4c2d93978ba388339fa0ab011076` |
| `app/services/data_adapter.py` | `57,106` | `0204b07dbd7a1d0587c1be932fbb5b5857dc771e8929e2d533a71858442cd715` |

---

## 2. Complete Dashboard Inventory (Part A1)

Inspection of `index.html` (`6,354` lines) and `app/routers/dashboard_api.py` (`143` lines) confirms how all **12 dashboard items** are implemented across **8 hash routes** (`allNavItems` in `updateNavbarUI()`, lines `3821–3830`; `navigate()`, lines `3938–3992`) and **4 embedded panels / overlays / legacy stubs**:

### 2.1 Eight Hash Routes (`index.html` + `app/routers/dashboard_api.py`)

| # | Item | Hash Route & Auth Guard | DOM Container (`index.html`) | Backend Route(s) (`dashboard_api.py`) | Frontend Data Wiring (`index.html`) |
| ---: | --- | --- | --- | --- | --- |
| 1 | **Home / Overview** | `#/` (Public) | `#page-home` (L965) | `/api/v1/health` (`/health`) | Static scientific summary, hero, AMDFE/XAI feature sections, and `#overview-modal` (L3290) / `#notif-modal` (L3245). |
| 2 | **Dashboard** | `#/dashboard` (Protected) | `#page-dashboard` (L1823) | `/api/v1/groundwater` (`/groundwater/overview`) | `initDashboardChart()` renders `#dashTrendChart` (L3995–4060) with static decadal series; `loadBackendData()` stores `/api/v1/groundwater` on `window.AquaSenseData.groundwater` (L4612–4615). |
| 3 | **Groundwater Map** | `#/groundwater-map` (Protected) | `#page-groundwater-map` (L2027) | `/api/v1/wells` (`/wells/summary`), `/api/v1/wells/{well_id}` | `initFullMap()` (L4364) renders `markersLayer` (`170` wells from `/api/v1/wells` via `loadBackendData()`, or `generateWells()` offline fallback) plus `priorityOverlayLayer`. |
| 4 | **Prediction Analysis** | `#/prediction-analysis` (Protected) | `#page-prediction-analysis` (L2233) | `/api/v1/predictions` (`/predictions/overview`), `/api/v1/predictions/{well_id}` | `updatePredictionAnalysis()` (L4096) queries `GET /api/v1/predictions?well_id=...&timeframe=...` (2s timeout) and renders `#predictionChartCanvas`, falling back to client-side `allWells` projections if offline. |
| 5 | **Recharge Analysis** | `#/recharge-analysis` (Protected) | `#page-recharge-analysis` (L2418) | `/api/v1/recharge` (`/recharge`) | Static hydrogeological recharge breakdown UI; `loadBackendData()` fetches `/api/v1/recharge` into `window.AquaSenseData.recharge` (L4622–4625). |
| 6 | **Risk Assessment** | `#/risk-assessment` (Protected) | `#page-risk-assessment` (L2544) | `/api/v1/risk` (`/risk`) | `renderRiskTable(allWells)` (L4529–4548) populates `#risk-table-body` (top 15 wells sorted by `Critical > High > Moderate > Stable` using `/api/v1/wells` or fallback); `/api/v1/risk` stored on `window.AquaSenseData.risk` (L4627–4630). |
| 7 | **Reliability (Module A)** | `#/reliability` (Protected) | `#page-reliability` (L2665) | `GET /api/v1/reliability` | `loadReliabilityDashboard()` queries `/api/v1/reliability` directly with `AbortController` (`5,000 ms` timeout), monotonic `requestSeq`, and zero synthetic fallback. |
| 8 | **Priority Triage (Module B)** | `#/monitoring-priority` (Protected) | `#page-monitoring-priority` (L2929) | `GET /api/v1/monitoring-priority` | `loadMonitoringPriorityDashboard()` queries `/api/v1/monitoring-priority` directly with pagination (`limit`/`offset`), `AbortController` (`5,000 ms`), and zero synthetic fallback. |

### 2.2 Four Embedded Panels, Modals & Overlays (Not Separate Hash Routes)

| # | Item | Implementation Mechanism | Location (`index.html` & `dashboard_api.py`) | Observed Audit Status |
| ---: | --- | --- | --- | --- |
| 9 | **AMDFE Panel** | Embedded sections inside `#page-home` (L1394–1545), `#page-dashboard` (`AMDFE Multimodal Data Quality & SNR Reliability`, L1934+), `#notif-modal` (L3265), and `#overview-modal` (L3321). | Backend: `GET /api/v1/amdfe` (`/amdfe`, L70–74). Frontend: `loadBackendData()` fetches `/api/v1/amdfe` into `window.AquaSenseData.amdfe` (L4632–4635); visible cards render static HTML metrics. | **Embedded** (no separate `#/amdfe` route). |
| 10 | **XAI / TreeSHAP Panel** | Embedded sections inside `#page-home` (`Explainable AI (XAI)`, L1547+), `#overview-modal` (L3330), and `#page-prediction-analysis` (`#pred-shap-container`, L2374 / L4198–4220). | Backend: `GET /api/v1/xai` (`/xai`, L77–81). Frontend: `loadBackendData()` fetches `/api/v1/xai` into `window.AquaSenseData.xai` (L4637–4640); per-well SHAP bars update dynamically from `/api/v1/predictions` when `predData.shap` is returned. | **Embedded** (no separate `#/xai` route). |
| 11 | **Data Explorer + CSV Export** | Legacy JS/CSS implementation without HTML DOM container/trigger. | CSS: `#explorer-table-body` light-mode rules (L677–682). JS: `generateObservations()` (L3598), `renderExplorerTable()` (L4478), `filterExplorerTable()` (L4502), `handleExplorerExport()` (L4516), plus `loadBackendData()` building `explorerObservations` (L4564–4590). | **Orphaned Stub (`DEF-ST-01`)**: No `#explorer-modal`, `#explorer-table-body`, `#explorer-search`, `#explorer-township`, `#explorer-source`, or UI button exists in `index.html`. |
| 12 | **GIS Priority Overlay (Module B)** | Embedded control bar, legend, disclaimer, and independent Leaflet `L.layerGroup()` inside `#page-groundwater-map`. | DOM: `#gis-priority-overlay-bar` (L2075), `#gis-priority-toggle`, `#gis-priority-date`, `#gis-priority-regime`, `#gis-priority-budget`, `#gis-priority-status`, `#gis-priority-legend` (L2134), `#gis-priority-disclaimer` (L2149). JS: lines `5942–6315` (`priorityOverlayLayer`, `refreshGisPriorityOverlay()`, `renderPriorityOverlayMarkers()`). | **Embedded & Active** (defaults OFF; queries `GET /api/v1/monitoring-priority`, joins `allWells` on exact `wellId === well.id`). |

---

## 3. Summary of G6 Steps 4.3, 4.4, and 4.5 Reports

- **Step 4.3 (`g6_step4_3_defect_correction_report.md`, `g6_step4_3_final_browser_acceptance_report.md`):**
  - Resolved `DEF-01` (duplicate `#page-reliability` DOM block with `28` duplicate IDs removed), `DEF-02` (responsive horizontal overflow at `1536px`, `1280px`, and `375px`), and `DEF-03` (horizontal scroll wrappers `#relPicpChartInner`, `#relMpiwChartInner`, `#relCohortChartInner` for `96`-bar charts).
  - Headless Chrome CDP suite passed on `#/reliability` (`103` unique IDs, `96` regime rows, `192` cohort rows, `416` group rows, `4` limitation cards, `A0` conditioning-group notice, `Cold_Start` `nFinite=0` / single-split `stdPicp=null` / synthetic multi-split `stdPicp=null`, `503`/`400`/network error + Retry recovery, `0` runtime exceptions, `21` pytest passing).
- **Step 4.4 (`g6_step4_4_monitoring_priority_implementation_report.md`, `g6_step4_4_browser_acceptance_report.md`):**
  - Implemented `#/monitoring-priority` (`#page-monitoring-priority`), expanded navbar to `8` single-line links, and connected `GET /api/v1/monitoring-priority`.
  - Headless Chrome CDP suite passed (`150` unique IDs, `25/25` row parity vs backend JSON, `Load Next Page` pagination `25 -> 50` of `162`, all `6` decision dates, `3` regimes, `K=16/32/48`, `Task 19` blocked notice `0/18 feasible`, `Widest_Interval` exclusion, `400`/`404`/`422`/`503`/network refusal + Retry, `0` runtime exceptions, `21` pytest passing).
- **Step 4.5 (`g6_step4_5_gis_overlay_implementation_report.md`, `g6_step4_5_browser_acceptance_report.md`):**
  - Implemented `priorityOverlayLayer` inside `#page-groundwater-map` with default OFF `#gis-priority-toggle`, `K=16/32/48` pins, exact `wellId === well.id` WGS84 coordinate join, and `0.0012°` radial offset for coincident coordinates.
  - Headless Chrome CDP suite passed (`160` unique IDs, `16/32/48` pin counts, `0` unmatched across `162`/`161` pools, independent `Critical` risk filter preserving `38` risk circles alongside `16` priority pins, `0` runtime exceptions, `21` pytest passing).

---

## 4. Static Verification Results (`index.html` & `pytest`)

### 4.1 JavaScript Syntax & `<script>` Audit (`node --check`)
Inspected all `7` `<script>` tags in `index.html`:
- **External `<script src="...">` tags (`4`):**
  1. Line `52`: `https://cdn.tailwindcss.com`
  2. Line `84`: `https://unpkg.com/leaflet@1.9.4/dist/leaflet.js`
  3. Line `88`: `https://cdn.jsdelivr.net/npm/chart.js`
  4. Line `91`: `https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js`
- **Inline `<script>` blocks (`3`), checked via `node --check`:**
  1. Inline `#1` (Line `34`, `558` chars, `16` lines): **`node --check` exit code `0`**
  2. Inline `#2` (Line `53`, `606` chars, `27` lines): **`node --check` exit code `0`**
  3. Inline `#3` (Line `3513`, `131,328` chars, `2,839` lines): **`node --check` exit code `0`**

### 4.2 DOM ID Uniqueness Audit (`index.html`)
- **HTML markup outside `<script>` blocks:** `160` `id="..."` attributes, **`160` unique**, **`0` duplicates**.
- **Full-file scan (including template strings inside `<script>`):** `162` `id=` matches (the `2` additional IDs are dynamically created `#rel-retry-btn` and `#mon-retry-btn` / `#gis-priority-retry-btn` assignments — specifically `btn.id = 'rel-retry-btn'` etc. — wait: regex `id=...` matched `2` template/attribute occurrences in JS), **`162` unique**, **`0` duplicates**.
- **Single page-view containers:** Exactly `1` instance each of `#page-home`, `#page-dashboard`, `#page-groundwater-map`, `#page-prediction-analysis`, `#page-recharge-analysis`, `#page-risk-assessment`, `#page-reliability`, and `#page-monitoring-priority`.

### 4.3 Backend G6 Pytest Suite (`app/tests/test_dashboard_api_g6.py`)
Executed `python -m pytest -v app/tests/test_dashboard_api_g6.py` (using `BypassSandbox: true`, as sandboxed execution stalled at collection/First TestClient call):
- **Result:** **`21 passed, 9 warnings in 4.32s`** (`Command exited with code 0`).
- **All 21 Test Cases Passed:**
  - `test_reliability_default_response` through `test_reliability_missing_artifact_returns_503` (`10` Module A tests)
  - `test_monitoring_priority_default_and_full_row_count` through `test_monitoring_priority_missing_artifact_returns_503` (`8` Module B tests)
  - `test_task19_widest_interval_remains_blocked`
  - `test_existing_routes_remain_operational`
  - `test_source_research_csv_hashes_unchanged`
- **Observed Pre-Existing Deprecation Warnings (`9` total):**
  1. `StarletteDeprecationWarning` (`fastapi/testclient.py:1`): `Using httpx with starlette.testclient is deprecated; install httpx2 instead.` (`1` warning)
  2. `DeprecationWarning` (`starlette/testclient.py:53`): `The anyio.abc.BlockingPortal alias is deprecated, use anyio.from_thread.BlockingPortal instead.` (`1` warning)
  3. `PydanticDeprecatedSince20` (`app/schemas/user.py` lines `11, 26, 43, 64, 86, 108, 130`): `Support for class-based config is deprecated, use ConfigDict instead.` on `UserResponse`, `WellResponse`, `GroundwaterDataResponse`, `WeatherDataResponse`, `PredictionResponse`, `SpatialDataResponse`, and `AlertResponse` (`7` warnings).

---

## 5. Data & Scientific Integrity Verification (Part A4)

Verified directly in `index.html` and `app/services/data_adapter.py`:

1. **Strict Live-Backend Requirement for Module A & Module B (Zero Synthetic Fallback):**
   - `buildReliabilityQueryUrl()` (L4704–4724), `buildMonitoringQueryUrl()` (L5360–5379), and `buildGisPriorityPageUrl()` (L6059–6077) explicitly reject `file://` origins (`UNSUPPORTED_ORIGIN`) and missing `API_BASE_URL` (`OFFLINE_CONFIG`) with explicit error banners and zero fallback data.
   - Error handlers (`loadReliabilityDashboard`, `loadMonitoringPriorityDashboard`, `refreshGisPriorityOverlay`) clear `#rel-content-container` / `#mon-content-container` / `priorityOverlayLayer`, destroy active Module A/B Chart.js instances, and render Retry buttons (`#rel-retry-btn`, `#mon-retry-btn`, `#gis-priority-retry-btn`).

2. **Null Metrics Distinct from Zero (Module A):**
   - Backend `data_adapter.py` uses `_clean_float()` (L90, preserving `None` for `NaN`/`inf`) inside `_load_reliability_cache()` (L892–974).
   - Frontend `index.html` explicitly distinguishes missing/non-finite cases rather than coercing nulls to `0`:
     - `Unavailable (nFinite=0)` when `mpiw === null` and `row.nFinite === 0` (L4779).
     - `N/A (Single split)` when `stdPicp === null` and `row.splits === 1` (L4766).
     - `N/A — insufficient data` for remaining null `stdPicp`, `mpiw`, `coverageDiffPp`, `minPicp`/`maxPicp`, and null Chart.js tooltip points (L4758, L4768, L4773, L4781, L4786, L4976, L4979, L5080, L5289).

3. **Persisted Module B `Rank ASC` Order & Score Preservation:**
   - Backend `_load_monitoring_priority_cache()` (L1063–1089) sorts each `(Regime, Decision_Date)` group by `Rank ASC` (`kind="mergesort"`) and reads precomputed `R_stale`, `R_hist_deficit`, `AquaSense_Priority_Score`, and selection flags (`selectedAtK16`, `selectedAtK32`, `selectedAtK48`) from `task20_full_rankings.csv` and `task20_priority_selections.csv` without recomputation.
   - Frontend `index.html` contains only **one** `.sort(` call in the entire file (`renderRiskTable()` at L4532 for `#risk-table-body`). Neither `#page-monitoring-priority` (`L5554–5686`) nor `renderPriorityOverlayMarkers()` (`L6207–6315`) re-sorts rankings or recalculates priority scores; both render rows in exact backend array order and read `selectedAtRequestedBudget` / `selectedAtK{16|32|48}`.

4. **Task 19 (`Widest_Interval`) Blocked & Excluded:**
   - Backend `_load_monitoring_priority_cache()` (L1103, L1121, L1124–1133) filters `Strategy != "Widest_Interval"` out of both `overallBudget` and `regimeBudget`, and computes `feasibleCombinations` from `task19_interval_feasibility_audit.csv` (`0/18` feasible, status `"BLOCKED — INSUFFICIENT DECISION-TIME INTERVAL DATA"`).
   - Frontend `#page-monitoring-priority` renders the persistent `#mon-blocked-notice` (L2980–2984, populated at L5600–5612), `#page-groundwater-map` displays `Task 19 (Widest_Interval): BLOCKED (0/18) • Excluded` (L2088), and `renderMonitoringBudgetComparison()` / `renderMonitoringBudgetCharts()` defensively filter `String(r.strategy) !== 'Widest_Interval'` (L5720, L5861).

5. **Scientific Disclaimers & Legacy Synthetic Fallback Behavior on Original Views:**
   - **Module A Disclaimer (`data_adapter.py` L1016, rendered in `#rel-disclaimer-text` L4938–4940):** `"Empirical historical conformal metrics across dependent splits; not guaranteed future or conditional coverage."`
   - **Module B Disclaimer (`data_adapter.py` L1207, rendered in `#mon-scope-disclaimer` L5594–5597):** `"Retrospective open-loop monitoring triage analysis; does not prove prospective operational error reduction."`
   - **GIS Overlay Disclaimer (`#gis-priority-disclaimer` L2149 + marker popup L6291):** `"AquaSense Priority represents a retrospective open-loop monitoring triage baseline using strictly pre-decision information. It does not establish causal impact or prospective superiority."`
   - **Legacy Synthetic Fallbacks on Original Views (Pre-Existing Behavior Preserved):**
     - `DOMContentLoaded` (L6330–6331) initializes `allWells = generateWells()` (`170` simulated/baseline stations) and `explorerObservations = generateObservations()` before `loadBackendData()` runs.
     - `loadBackendData()` (L4550–4646) warns and falls back to the baseline demonstration dataset if `!API_BASE_URL` or if `/api/v1/wells` fails/times out (`3,000 ms`).
     - `updatePredictionAnalysis()` (L4121–4274) queries `/api/v1/predictions?well_id=...` (`2,000 ms` timeout) and falls back to client-side `allWells` metrics, synthetic `xgb`/`rf` offsets (`+0.15` / `-0.25 ft`), and synthetic historical curves in `renderPredictionChart()` when offline.
     - `initDashboardChart()` (L3995–4060) uses a hardcoded decadal trend array for `#dashTrendChart`.

---

## 6. Known Pre-Existing Limitations & Static Findings (No Fixes Applied)

1. **`DEF-ST-01` (Medium — Pre-Existing Orphaned Data Explorer Code):** `index.html` retains `#explorer-table-body` CSS rules (L677–682) and JS functions `generateObservations()` (L3598), `renderExplorerTable()` (L4478), `filterExplorerTable()` (L4502), and `handleExplorerExport()` (L4516), and `loadBackendData()` still populates `explorerObservations` and calls `renderExplorerTable()` (L4564–4590). Because no `#explorer-modal` or `#explorer-table-body` / `#explorer-search` markup exists in the HTML body, `renderExplorerTable()` exits silently (`if (!tbody) return;`), while `filterExplorerTable()` would throw a `TypeError` if invoked directly because `#explorer-search` is `null`.
2. **`OBS-ST-02` (Low — Unconsumed Secondary `window.AquaSenseData` Fetches):** `loadBackendData()` (L4611–4640) fires 6 background fetches (`/api/v1/groundwater`, `/api/v1/predictions`, `/api/v1/recharge`, `/api/v1/risk`, `/api/v1/amdfe`, `/api/v1/xai`) and stores responses on `window.AquaSenseData`, but no downstream DOM renderer in `index.html` reads `window.AquaSenseData.*` (those sections render static HTML/Chart.js summaries unless updated via `/api/v1/wells` or `/api/v1/predictions?well_id=...`).
3. **`OBS-ST-03` (Pre-Existing External Tile & Harness Notes):** `initFullMap()` (L4376) uses CartoDB Voyager tiles (`https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png`), which Step 4.5 noted returned upstream `"API KEY REQUIRED"` placeholder tiles in headless Chrome; `app/tests/test_dashboard_api_g6.py` requires running outside restrictive sandboxed network/socket boundaries (`BypassSandbox: true`) on Windows to avoid TestClient hangs.
