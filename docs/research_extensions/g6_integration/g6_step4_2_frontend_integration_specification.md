# G6 Step 4.2: Frontend Integration Specification (Standalone `index.html` SPA)

> **Status**: Specification Only (Step 4.2) — Read-only with respect to application code. No edits to `index.html`, backend modules, research CSVs, or `package.json` have been performed.

---

## 1. Approved Architecture Verification
Direct inspection of [index.html](file:///c:/Users/athar/OneDrive/Desktop/EDI%20Project/index.html) (`3,893` lines, `191,214` bytes), [dashboard_api.py](file:///c:/Users/athar/OneDrive/Desktop/EDI%20Project/app/routers/dashboard_api.py), and [data_adapter.py](file:///c:/Users/athar/OneDrive/Desktop/EDI%20Project/app/services/data_adapter.py) confirms:
- **Target SPA**: `index.html` is the sole active production frontend (`src/App.jsx` and `src/services/apiService.js` are unmounted React prototype assets with no `src/main.jsx` entry).
- **Routing (`lines 3153–3192`)**: `navigate(route)` maps hash routes (`#/`, `#/dashboard`, `#/groundwater-map`, `#/prediction-analysis`, `#/recharge-analysis`, `#/risk-assessment`) to `<main id="page-*" class="page-view">` containers by toggling Tailwind `hidden`.
- **Navbar (`lines 750–836`, `2948–3150`)**: `updateNavbarUI()` renders `#master-nav-links` (`hidden xl:flex whitespace-nowrap`) and `#master-mobile-menu` from `allNavItems`.
- **Authentication (`lines 2845–2910`, `3158`)**: `protectedRoutes` gates analytical views via `isAuthenticated = localStorage.getItem('aquasense_auth') === 'true'`, opening `#login-modal` on unauthenticated clicks (`openLoginModal(route)`).
- **Theme System (`lines 34–49`, `555–740`, `2913–2946`)**: `setTheme(theme)` persists `aquaSenseTheme` (`dark` default, `light` optional), sets `html.dark` / `html.light`, and re-initializes active charts (`initDashboardChart()`, `initPredictionChart()`) and map filter styles (`filterMapMarkers()`).
- **Chart.js Pattern (`lines 3195–3260`, `3476–3543`)**: Global `Chart.defaults.color` / `borderColor` are updated per theme, prior `Chart` instances are explicitly `.destroy()`ed before creation, and canvas height is bounded via `.h-[...]` wrapper with `responsive: true, maintainAspectRatio: false`.
- **Leaflet GIS Architecture (`lines 3564–3670`)**: `initFullMap()` initializes `L.map('full-leaflet-gis-map')` at `[40.5175, -99.4114]` zoom `11` with CartoDB Voyager tiles, Phelps County boundary rectangle, and `markersLayer = L.layerGroup().addTo(fullMap)`. `renderMapMarkers()` renders `170` WGS84 `L.circleMarker([well.lat, well.lon])` points clickable to populate `updateWellPanel(well)`.
- **API Base URL (`lines 2738–2752`)**: `API_BASE_URL` resolves to `window.AQUASENSE_API_URL || (localhost/127.0.0.1 ? "http://localhost:8000" : "")`.

---

## 2. Module A: Reliability View Specification (`#/reliability`)

### 2.1 Container & Section Layout
Add `<main id="page-reliability" class="page-view hidden max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6 flex-1 w-full">` matching `page-prediction-analysis` / `page-risk-assessment`.

### 2.2 Filter Controls (`A`)
- `<select id="rel-filter-regime">`: `""` (`All Regimes`), `"Temporal_Holdout"`, `"Repeated_Grouped_Well"`, `"Spatial_Cluster"`
- `<select id="rel-filter-approach">`: `""` (`All Approaches`), `"A0"`, `"A1"`, `"A2"`, `"A3"`
- `<select id="rel-filter-method">`: `""` (`All Methods`), `"SplitConf_Hist"`, `"SplitConf_Std"`, `"CQR_Hist"`, `"CQR_Std"`
- `<select id="rel-filter-level">`: `""` (`All Levels`), `"90"` (`90%`), `"95"` (`95%`)
- Reset Filters button (`resetReliabilityFilters()`) and live Loading / Error banner slot (`#rel-status-banner`).

### 2.3 Distinct Aggregation Panels (Strictly Never Combined)
1. **Regime Reliability (`regimeSummary`, `B`)**:
   - **KPI Summary Strip**: Rendered row count (`<= 96`), nominal target indicator (`90% / 95%`), and explicit note reminding users that Temporal (`Splits=1`), Repeated (`Splits=10`), and Spatial (`Splits=5`) regimes evaluate distinct generalization axes.
   - **Chart 1 (`#relPicpChart`, Chart.js grouped `bar` + dashed `line` target)**: X-axis = `${regime} • ${approach} (${method}, ${level}%)` (or grouped by `Approach` when single regime selected); Y-axis = `PICP * 100` (`0–105%`) vs dashed horizontal reference line at `nominal * 100` (`90%` / `95%`).
   - **Chart 2 (`#relMpiwChart`, Chart.js `bar`)**: Plots finite `MPIW` (ft) across filtered configurations, labeling any `mpiw === null` entries cleanly with `N/A` in tooltip callbacks.
   - **Regime Summary Table**: Displays `Regime`, `Approach`, `Method`, `Level`, `Wells`, `N`, `nFinite`, `nInf`, `Nominal`, `PICP`, `Coverage Diff (pp)`, `MPIW`, `Splits`, `Min/Max PICP`, and `Std PICP`.
   - **Exact Null Metric Formatting Contract** (preserving raw JSON `null`; **never replacing `null` with `0`**):
     - **`stdPicp === null`**: Render `"N/A (Single split)"` **only** when `Number.isFinite(row.splits) && row.splits === 1`. If `row.splits` is `null`/unavailable or `row.splits !== 1`, render `"N/A — insufficient data"`.
     - **`mpiw === null` or `meanIntervalScore === null`**: Using `row.nFinite`, when `row.nFinite === 0` render exact label **`"Unavailable (nFinite=0)"`**; if `row.nFinite !== 0` (or `row.nFinite` is unavailable), render `"N/A — insufficient data"`. Do **not** display an infinity symbol (`∞`) merely because a metric is `null`; report `row.nInf` in its dedicated `nInf` column and display an infinity indicator only where the underlying source count (`row.nInf > 0`) explicitly establishes infinite intervals rather than in place of `Unavailable (nFinite=0)`.
2. **Warm-Start vs. Cold-Start Comparison (`warmColdSummary`, `C`)**:
   - **Chart 3 (`#relCohortChart`, Chart.js grouped `bar`)**: Compares `Warm_Start` vs `Cold_Start` empirical `PICP (%)` across filtered approaches/regimes (omitting unavailable bars with explicit gap annotation rather than substituting `0`).
   - **Warm/Cold Table**: Displays `Cohort` (`Warm_Start` / `Cold_Start`), `Regime`, `Approach`, `Method`, `Level`, `Wells`, `N`, `nFinite`, `nInf`, `PICP`, `MPIW`, and `Mean Interval Score`. When `row.nFinite === 0` and `mpiw === null` / `meanIntervalScore === null` (e.g., `Temporal_Holdout Cold_Start` on `SplitConf_Std` / `CQR_Std`), render **`"Unavailable (nFinite=0)"`** (and `"N/A — insufficient data"` if `nFinite` is unavailable).
3. **Conditioning-Group Analysis (`conditioningGroups`, `D`)**:
   - Scrollable `overflow-x-auto` table displaying `Group`, `Approach`, `Method`, `Level`, `Regime`, `Wells`, `n`, `nFinite`, `nInf`, `PICP`, `MPIW` (`"Unavailable (nFinite=0)"` when `mpiw === null && row.nFinite === 0`, else `"N/A — insufficient data"` when `null`), and `Coverage Diff (pp)`.
   - Sample-size Reliability Badge next to `n`/`Wells` using `thresholds` (`< 30 rows or < 15 wells` -> amber `"Below Acceptable Sample"`, `30–49 rows or 15–24 wells` -> slate `"Acceptable Sample"`, `>= 50 rows and >= 25 wells` -> emerald `"Preferred Sample"`).
   - **Explicit `A0` Empty State**: When `filtersApplied.approach === "A0"` (or `conditioningGroups.length === 0`), render an informational card: `"Approach A0 performs global conformal calibration and has no conditioning-group partitions (conditioningGroups: [])."`
4. **Scientific Limitations & Framing (`limitations` + `disclaimer`, `E`)**:
   - Dedicated `.aqua-card` footer banner showing backend `disclaimer` verbatim (`"Empirical historical conformal metrics across dependent splits; not guaranteed future or conditional coverage."`) and all `4` `limitations` items (`Category`, `Limitation`), avoiding any claim of guaranteed conditional coverage or universal approach superiority.

---

## 3. Module B: Monitoring Priority View Specification (`#/monitoring-priority`)

### 3.1 Container & Policy Banner (`B`, `F`)
Add `<main id="page-monitoring-priority" class="page-view hidden max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6 flex-1 w-full">`.
- **Policy Header Card**: Shows `policyName` (`AquaSense_Priority_v1.0`), `formula` (`0.5 * R_stale + 0.5 * R_hist_deficit`), active `decisionDate`, `regime`, `eligibleWellsCount` (`161` or `162` of `2,907` full rows), and verbatim `scopeDisclaimer` (`"Retrospective open-loop monitoring triage analysis; does not prove prospective operational error reduction."`).
- **Blocked Strategy Notice (Mandatory, Persistent)**: Prominent amber card generated directly from `blockedStrategies[0]`:
  - `Widest_Interval (Task 19)` — **`BLOCKED — INSUFFICIENT DECISION-TIME INTERVAL DATA`** (`0/18` feasible combinations). Strictly excluded from budget comparisons and charts.

### 3.2 Filter, Lookup & Pagination Controls (`A`)
- `<select id="mon-filter-date">`: `"2023-01-01"` (default) through `"2018-01-01"`.
- `<select id="mon-filter-regime">`: `"Temporal_Holdout"` (default), `"Repeated_Grouped_Well"`, `"Spatial_Cluster"`.
- `<select id="mon-filter-budget">`: `""` (`All Tiers`), `"16"`, `"32"`, `"48"`.
- `<input id="mon-filter-well">` + Lookup button (`CSD_ID` exact query via `well_id` param; displays HTTP `404` inline message when absent from eligible pool).
- Pagination bar: Page size selector (`limit`: `20` default / `50` / `All`), Prev / Next buttons adjusting `offset`, displaying `Showing ${start}–${end} of ${eligibleWellsCount}` (or `"1 matching well"` during `well_id` lookup).
- **Strict Ordering Invariant**: Table rows render **in the exact array order returned by `/api/v1/monitoring-priority`** (`ORDER BY Rank ASC`, preserving `2018-01-01` Ranks `5–6`). Frontend code MUST NOT provide client-side column sorting or score recomputation.

### 3.3 Ranked Table & Visualizations (`C`, `D`, `E`)
1. **Ranked Triage Table (`rankings`)**: Columns `Rank`, `Well ID (CSD_ID)`, `Staleness (days)`, `Prior Obs Count`, `R_stale`, `R_hist_deficit`, `Priority Score`, `K16`, `K32`, `K48` (`✓` / `—`), plus `Inspect Well` (`analyzeWell(wellId)`) and `Locate on Map` (`focusPriorityWellOnMap(wellId)`) actions. When `requestedBudgetK` is set, highlight rows where `selectedAtRequestedBudget === true`.
2. **Score Component Breakdown Chart (`#monComponentChart`, Chart.js horizontal stacked `bar`)**: Displays top visible ranked wells (up to `15` rows per view), with stacked bars `0.5 * rStale` and `0.5 * rHistDeficit` rendered strictly from backend values.
3. **Budget-Response Comparison (`budgetReferenceSummary`, `D` & `E`)**:
   - View toggle between `Regime-Specific (${regime})` (`byRegime`) and `Overall Across Regimes` (`overall`), showing only the `3` feasible strategies (`AquaSense_Priority`, `Random_Selection`, `Stalest_First`) at `K = 16, 32, 48`.
   - **Two Separate Sub-Charts / Clear Metric Columns** (`#monBudgetChart` + compact table): Explicitly separate **`Evaluability Rate (%)`** (`Evaluable_Selected_Wells / K * 100`) from **`Network Event Capture Fraction (%)`** (`Unique_Events_Captured / Total_Eligible_Events * 100`) so the metrics are never conflated and retrospective outcomes are not framed as prospective error guarantees.

---

## 4. GIS Priority Overlay Specification (`page-groundwater-map`)
- **Non-Destructive Layer**: Inside `initFullMap()` (`line 3564`), create a sibling layer `priorityOverlayLayer = L.layerGroup().addTo(fullMap)` separate from `markersLayer` (`line 3590`).
- **Default State & Independence**: `priorityOverlayState = { enabled: false, budgetK: 16, decisionDate: '2023-01-01', regime: 'Temporal_Holdout', items: [], skippedUnmatchedIds: [] }`. Remains **disabled by default** and completely independent of existing `markersLayer` risk markers and `filterMapMarkers()` risk filters.
- **Exact API Request, Pagination & Selection Logic**:
  1. Uses the currently selected `decisionDate`, `regime`, and budget tier `budgetK` (`16`, `32`, or `48`).
  2. Requests `GET /api/v1/monitoring-priority?decision_date=${date}&regime=${regime}&budget_k=${budgetK}&limit=${pageLimit}&offset=${offset}` (default initial `pageLimit = 200`, `offset = 0`).
  3. **Pagination Verification Loop**: Even if a server/proxy caps `limit` or paginates below `eligibleWellsCount`, accumulates returned `rankings` pages sequentially (`offset += page.rankings.length`) while iterating until **both** (a) all required `selectedAtK${budgetK}` (or `selectedAtRequestedBudget`) rows for the selected `budgetK` are obtained **or** `offset >= page.eligibleWellsCount` / `page.rankings.length === 0`. Explicitly verifies `selectedItems.length === Math.min(budgetK, eligibleWellsCount)`; if fewer than expected are found after exhaustion, surfaces an explicit incomplete-overlay warning without inventing rows.
  4. **Preserved Order & Persisted Flags**: Filters strictly using backend flags (`item[`selectedAtK${budgetK}`] === true` / `item.selectedAtRequestedBudget === true`) and processes items in **exact backend `Rank ASC` order** — never sorts ranking rows in the frontend.
- **Coordinate Integrity**: Every priority marker joins strictly on exact well ID `const well = allWells.find(w => String(w.id).trim() === String(item.wellId).trim())`. Only matched stations with finite numeric `well.lat` and `well.lon` (`EPSG:4326`) render (`L.circleMarker([well.lat, well.lon], { radius: 11, color: '#f59e0b', fillOpacity: 0.15, weight: 2.5 })`). Unmatched `wellId`s or non-finite coordinates are skipped cleanly, recorded in `skippedUnmatchedIds`, and reported in the overlay status readout (`"Skipped unmatched coordinates: N"`); coordinates are **never invented**.
- **Lifecycle**:
  - `togglePriorityOverlay(enabled)`: Enables/disables overlay; when disabled, calls `priorityOverlayLayer.clearLayers()` cleanly without touching `markersLayer` or `filterMapMarkers()`.
  - `updatePriorityOverlay()`: Calls `priorityOverlayLayer.clearLayers()` before adding updated rings (`0` duplicate layers), binds non-destructive popups showing `#${item.rank} (${item.wellId})`, `Priority Score`, `Staleness`, `Prior Obs`, and `Selected K16/32/48`, and keeps `updateWellPanel(well)` intact on click (plus optional read-only priority badge `#panel-priority-badge` inside Well Information Panel hidden when overlay is off).

---

## 5. API Integration Design
- **Browser Compatibility**: Use standard `AbortController` + `setTimeout(() => controller.abort(), 5000)` paired with `clearTimeout()` in `finally` (supported across Chrome 66+, Firefox 57+, Safari 12.1+, Edge 79+; avoids `AbortSignal.any` compatibility limits).
- **Reusable Functions in `index.html`**:
  - `buildApiUrl(path, paramsObj)`: Validates `API_BASE_URL` cleanly (`file://` or empty non-localhost `API_BASE_URL` immediately rejects with a structured `{ code: 'OFFLINE_CONFIG', userMessage: ... }` state, instructing deployment config of `window.AQUASENSE_API_URL` / local server without `file://` CORS failure).
  - `fetchJsonWithAbort(slotKey, url)`: Aborts any active controller for `slotKey` (`'reliability'`, `'monitoring'`, `'gisOverlay'`), sets a monotonic `requestSeq` token so only the latest response renders, and catches `400`, `404`, `422`, `503`, timeouts, and network errors into safe user-facing inline cards (`detail` parsed safely without raw JS stacks or local paths).
  - `fetchReliabilityData()` & `fetchMonitoringPriorityData()`: **Zero mock/synthetic fallbacks** on failure — failures clear stale table/chart views cleanly or preserve explicit error alerts.

---

## 6. Chart, Table & Security Lifecycle
- **Chart Management**: Global handles `relPicpChart`, `relMpiwChart`, `relCohortChart`, `monComponentChart`, `monBudgetChart`. Every render function executes `if (chartVar) { chartVar.destroy(); chartVar = null; }` prior to `new Chart(...)` and registers active-page re-renders inside `setTheme()`.
- **Safe Text Rendering**: Add small `escapeHtml(val)` helper for all dynamic strings inserted into innerHTML tables (`Limitation`, `Category`, `CSD_ID`, `Group`, `detail`), using `.textContent` for status/error banners.
- **Event Binding**: Use explicit inline handlers (`onchange="onReliabilityFilterChange()"`) or single `DOMContentLoaded` listeners—never attach listeners inside render loops.

---

## 7. Navigation, Authentication & Responsive Widths
- **Routes & Labels**: Add `{ route: '/reliability', label: 'Reliability' }` and `{ route: '/monitoring-priority', label: 'Priority Triage' }` to `allNavItems` (`line 3038`) and `#master-mobile-menu` (`line 3098`), plus `names` in `openLoginModal()` (`line 2867`) and `navigate()` (`line 3184`).
- **Authentication Policy Recommendation**: **Add `'/reliability'` and `'/monitoring-priority'` to `protectedRoutes` (`line 2846`)** so all analytical dashboard pages (`#page-dashboard` through `#page-monitoring-priority`) follow an identical access-control policy (`openLoginModal` on unauthenticated click, zero silent bypass). Update desktop nav spacing slightly (`space-x-2.5 2xl:space-x-4 text-[12px] xl:text-[13px] 2xl:text-sm`) to keep all `8` concise labels on a single line at `1280px` and `1536px` without horizontal overflow, wrapping cleanly into `#master-mobile-menu` below `1280px`.

---

## 8. Design System Consistency
Reuse `.aqua-card`, `.aqua-card-elevated`, `Inter`/`JetBrains Mono`, dark `#080D18` / `#111A2A` surfaces, status pills (`.badge-critical`, `.badge-high`, `.badge-moderate`, `.badge-stable`), and add explicit `html.light #page-reliability ...` and `html.light #page-monitoring-priority ...` overrides (`text-slate-900`, light borders `#e2e8f0`, light table hover rows) so dark and light themes render with high contrast.

---

## 9. File-by-File Implementation Plan (Step 4.3 Target)
| File | Location / Function | Proposed Addition | Dependency | Risk | Testing Requirement |
|---|---|---|---|---|---|
| `index.html` | CSS block (`~line 739`), `#master-nav-links`, `<main>` sections (`~after line 2682`), `protectedRoutes`, `updateNavbarUI()`, `navigate()`, `setTheme()`, `initFullMap()`, new Module A/B script functions | Add `#page-reliability`, `#page-monitoring-priority`, `light` theme styles, `priorityOverlayLayer`, `fetchReliabilityData()`, `fetchMonitoringPriorityData()`, charts, pagination, and sanitized error/empty states | `GET /api/v1/reliability`, `GET /api/v1/monitoring-priority`, `GET /api/v1/wells` | Medium (`index.html` single-file size) | Full 20-point automated/manual browser verification against live `uvicorn` backend |
| `src/App.jsx`, `src/services/apiService.js`, `app/*`, `package*.json`, `data/*` | Unchanged | None | None | None | SHA-256 parity check post-Step 4.3 |

---

## 10. Comprehensive Verification & Test Plan (Step 4.3 Gate)
1. Both `#/reliability` and `#/monitoring-priority` views load cleanly when authenticated (and prompt login modal consistently when logged out).
2. All `/api/v1/reliability` filters (`regime`, `approach`, `method`, `level`) fetch and update charts/tables accurately.
3. Module A nulls (`stdPicp=null` with `splits===1` -> `"N/A (Single split)"`; `stdPicp=null` without `splits===1` -> `"N/A — insufficient data"`; `mpiw=null` / `meanIntervalScore=null` with `nFinite===0` -> `"Unavailable (nFinite=0)"`) render accurately without `0` or spurious `∞` symbols.
4. `approach=A0` renders populated regime/warm-cold sections plus explicit empty `conditioningGroups: []` notice.
5. `#/monitoring-priority` preserves exact backend `Rank ASC` order (including `2018-01-01` Ranks `5–6`), with no client re-sorting.
6. `K16`/`K32`/`K48` selection flags match `task20_priority_selections.csv`.
7. `Task 19 Widest_Interval` blocked banner (`0/18`, `"BLOCKED — INSUFFICIENT DECISION-TIME INTERVAL DATA"`) stays visible and excluded from budget comparison charts.
8. Pagination (`limit`/`offset`) navigates cleanly across `161–162` eligible wells without losing persisted ranks.
9. `well_id` lookup displays exact matching row (`402756099270601`) and clean `404` notice for nonexistent IDs.
10. GIS Priority Overlay toggles ON (`K16`/`K32`/`K48` rings via exact `allWells` coordinate join) and OFF (`clearLayers()`) cleanly with zero phantom coordinates.
11. Existing risk filter buttons and `markersLayer` behavior remain untouched.
12. Dark theme renders all cards, tables, alerts, and charts legibly.
13. Light theme renders all cards, tables, alerts, and charts legibly (triggered cleanly by `setTheme()`).
14. Desktop navbar stays single-line without overflow at `1280px` and `1536px`.
15. Mobile drawer and `overflow-x-auto` tables work cleanly at `375px` width.
16. Backend offline / empty `API_BASE_URL` / `file://` warning shows explicit connection error without synthetic fallback data.
17. Backend HTTP `400`, `404`, `422`, and `503` responses display sanitized detail messages without raw stack traces or local paths.
18. All 6 existing views (`page-home` through `page-risk-assessment`) remain fully operational.
19. Repeated filter clicks and theme switches trigger zero duplicate listeners or un-destroyed `Chart` canvas warnings.
20. `data/*` CSVs, `app/*`, `package.json`, and `src/App.jsx` hashes remain unchanged.

---

## 11. Preservation Baseline & Step 4.3 Acceptance Criteria
- **Git HEAD**: `a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20`
- **Git Status (`git status --short`)**: `M app/routers/dashboard_api.py`, `M app/services/data_adapter.py`, `M node_modules/.vite/deps/_metadata.json`, `M node_modules/.vite/deps/package.json`, `?? PROJECT_REPORT.md`, `?? app/tests/`, `?? data/processed/advanced_ml/extensions/`, `?? docs/research_extensions/`, `?? models/`, `?? src/extensions/`
- **Baseline SHA-256 Hashes**:
  - `index.html` (`191,214` bytes): `96e58d8a059f24b400cad8151ecae08b3e905128eb11a77f2cb942754d8aa064`
  - `package.json` (`742` bytes): `9317f731170e26d55e8a28b78b22f0856bd9003fbdcb8661f320c1ad64b0e78a`
  - `package-lock.json` (`66,744` bytes): `4efb1bfc97128415f73a50156537e9acb891d17d844b690e4bc6fc032f633cec`
  - `vite.config.js` (`199` bytes): `34a08b2ef4bf538797988bfe0742226fe34c1a4408fdfdccb8142d56fe61fe11`
  - `src/App.jsx` (`34,060` bytes): `36929e91f6c95f73c9622bbd8710b652963292e91ccd78c0d55aeae00b0592b5`
  - `src/services/apiService.js` (`4,697` bytes): `a46db8bf61d3c6654fd7f005ab791c661e994396e4cd31a58156c994f21bb593`
  - `app/routers/dashboard_api.py` (`4,850` bytes): `32ce3bb47d6c713d7140f1ec2ff01f1ebc1f4c2d93978ba388339fa0ab011076`
  - `app/services/data_adapter.py` (`57,106` bytes): `0204b07dbd7a1d0587c1be932fbb5b5857dc771e8929e2d533a71858442cd715`
- **Known Risks**: Single-file size of `index.html` (`~3.9k -> ~4.5k` lines), desktop navbar width at `1280px` with `8` links, non-localhost `API_BASE_URL` unset behavior, and `Chart.js` theme re-render state.
- **Step 4.3 Acceptance Criteria**: Step 4.3 passes only when all 20 verification items pass against the live FastAPI backend, all existing views remain intact, and zero non-`index.html` code/data artifacts are modified.
