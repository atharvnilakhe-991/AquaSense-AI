# G6 Step 6.8 — Review 05: Live GIS Runtime Verification Resolution

**Project:** AquaSense AI  
**Phase:** G6 Step 6.8 — Live GIS Runtime Resolution (Strictly Read-Only Verification)  
**Supersedes / Resolves:** [`g6_step6_8_review02_gis_runtime_audit.md`](file:///C:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/g6_step6_8_review02_gis_runtime_audit.md) (`NOT TESTED` due to `DevToolsActivePort` ENOENT)  
**Decision:** **PASS** (`9 / 9` GIS checks verified live; `0` runtime JS exceptions; `0` console errors; `0` failed network requests)  
**Telemetry Evidence:** [`step6_review_gis_telemetry.json`](file:///C:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/evidence_step6_review/step6_review_gis_telemetry.json)

---

## 1. Execution Environment & Endpoint Topology

- **Backend Server (Temporary):** `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000` (stopped cleanly after verification).
  - Direct probe `GET http://127.0.0.1:8000/` returned `HTTP 200` (`{"message":"AquaSense AI Backend is running"}`).
  - Direct probe `GET http://127.0.0.1:8000/api/v1/wells` returned `HTTP 200` with `170` station records.
- **Frontend SPA Server (Temporary, Read-Only):** `python -m http.server 5173 --bind 127.0.0.1` serving `index.html` at `http://127.0.0.1:5173/#/groundwater-map` (`API_BASE_URL` in `index.html` resolves to `http://localhost:8000` when served from `127.0.0.1` or `localhost`; port `:8000` serves only the REST API JSON, not `index.html`).
- **Browser Automation:** Isolated headless Google Chrome driven over Python WebSocket CDP (`--remote-debugging-port=9229`, isolated temporary `--user-data-dir`, `1536×900` viewport), without touching any existing Chrome profile.
- **Authentication Guard Flow:** Navigating unauthenticated to `http://127.0.0.1:5173/#/groundwater-map` blocked `#page-groundwater-map` (`mapPageHidden: true`) and opened `#login-modal` with destination banner `"Groundwater Map"`. Calling `performDemoLogin()` set `localStorage.aquasense_auth = "true"`, closed `#login-modal`, and rendered `#page-groundwater-map`.

---

## 2. Verification Matrix (Checks a–i)

| Check | Requirement | Expected | Observed Live Behavior | Status |
| :--- | :--- | :--- | :--- | :--- |
| **(a)** | Original groundwater risk markers | `170` markers | `allWells.length = 170` from `GET /api/v1/wells`; `markersLayer.getLayers().length = 170`; `171` interactive SVG paths (`170` `L.circleMarker` stations + `1` Phelps County `L.rectangle` boundary). Live risk counts: `Critical: 38`, `High: 88`, `Moderate: 17`, `Stable: 27` (total `170`). | **PASS** |
| **(b)** | K16 priority pins | `16` pins | Toggle ON (`2023-01-01`, `Temporal_Holdout`, `budget_k=16`): `priorityOverlayLayer.getLayers().length = 16`, DOM `.gis-priority-pin` count = `16`, `selectedItems.length = 16`, badge `"16 of 162 selected (K=16)"`, legend `"Priority Selected Marker (K=16: 16 shown • 2023-01-01)"`, `#gis-priority-status` hidden. | **PASS** |
| **(c)** | K32 priority pins | `32` pins | Switched `#gis-priority-budget` to `32`: `priorityOverlayLayer.getLayers().length = 32`, DOM `.gis-priority-pin` count = `32`, `selectedItems.length = 32`, badge `"32 of 162 selected (K=32)"`, legend `"Priority Selected Marker (K=32: 32 shown • 2023-01-01)"`. | **PASS** |
| **(d)** | K48 priority pins | `48` pins | Switched `#gis-priority-budget` to `48`: `priorityOverlayLayer.getLayers().length = 48`, DOM `.gis-priority-pin` count = `48`, `selectedItems.length = 48`, badge `"48 of 162 selected (K=48)"`, legend `"Priority Selected Marker (K=48: 48 shown • 2023-01-01)"`. | **PASS** |
| **(e)** | Priority-to-map well joins | Match `wellId === well.id` | K16: `16/16` matched (`0` unmatched, `0` overlapping coords). K32: `32/32` matched (`0` unmatched, `1` shared coord pair `40.554300,-99.430300` × `2` disambiguated by radial offset). K48: `48/48` matched (`0` unmatched, `2` shared coord pairs `40.627700,-99.474300` × `2` and `40.554300,-99.430300` × `2`). `skippedUnmatchedIds = []` across all 3 budgets. | **PASS** |
| **(f)** | Popup contents | Rank, score, staleness, prior obs + well popup | Priority Rank `#1` (`402756099270601`) popup rendered: `Rank #1`, `Budget K=16`, `Decision Date: 2023-01-01`, `Regime: Temporal_Holdout`, `Priority Score: 0.9969`, `Staleness: 8286 days \| Prior Obs: 1`, `R_stale: 1.0000 \| R_hist_deficit: 0.9938`, `Selection: Selected at K=16 (K16: Yes, K32: Yes, K48: Yes)`, `WGS84: 40.4663° N, 99.4548° W`, and retrospective baseline scope disclaimer. Original risk marker (`08N 20W 06 AAA`) popup rendered `Cluster 3 Township`, `Depth: 5.68 ft`, `Status: Moderate` and updated `#panel-well-id`, `#panel-location`, `#panel-coords`, `#panel-depth`, and `#panel-risk-badge`. | **PASS** |
| **(g)** | Budget & filter switching | Dynamic update | `K=16 → 32 → 48 → 16` dynamically re-queried `/api/v1/monitoring-priority` (`HTTP 200`) and updated pin counts (`16 → 32 → 48 → 16`). Switching `Regime` to `Spatial_Cluster` (`2023-01-01`) and `Decision Date` to `2022-01-01` each triggered live `HTTP 200` fetches and rendered `16` pins. | **PASS** |
| **(h)** | Overlay visibility toggle | Show/hide overlay | Toggling `#gis-priority-toggle` OFF cleared `priorityOverlayLayer` (`0` layers, `0` `.gis-priority-pin` DOM nodes), updated badge to `"Overlay OFF"` and legend to `"Priority Selected Marker (Overlay OFF)"`, while keeping `170` risk markers. Toggling back ON restored `16` priority pins (`"16 of 162 selected (K=16)"`). | **PASS** |
| **(i)** | Independence from original risk-marker layer | Layers decoupled | With Priority Overlay ON (`K=16`), clicking `#map-btn-critical`, `#map-btn-high`, `#map-btn-moderate`, `#map-btn-stable`, and `#map-btn-all` changed `markersLayer.getLayers().length` (`38 → 88 → 17 → 27 → 170`) while `priorityOverlayLayer.getLayers().length` and `.gis-priority-pin` stayed `16`. Under `critical` filter (`38` risk markers), toggling Priority Overlay OFF (`0` pins) and back ON (`16` pins) left `markersLayer` unchanged at `38`. | **PASS** |

---

## 3. Runtime Telemetry & Pre-Existing Observations

- **Runtime Stability:** `0` uncaught JS exceptions (`runtime_exceptions: []`), `0` console errors (`console_errors: []`), `1` expected Tailwind CDN warning.
- **Network Telemetry:** `17 / 17` `/api/v1/*` requests returned `HTTP 200` (`0` failed requests); `16 / 16` CartoDB Voyager basemap tile requests returned `HTTP 200`.
- **Pre-Existing Observation 1 (`LIM-CARTO-01`):** CartoDB Voyager basemap tiles return `HTTP 200` with carto.com's `API KEY REQUIRED carto.com/basemaps/apikey` watermark baked into the upstream tiles.
- **Pre-Existing Observation 2 (Cosmetic Button Labels):** The Risk Filter buttons in `index.html` retain static HTML label counts (`Critical (24)`, `High (19)`, `Moderate (42)`, `Stable (85)` matching `generateWells()` demo defaults), whereas live `/api/v1/wells` filtering operates accurately on the `170` real backend stations (`38`, `88`, `17`, `27`).
- **Pre-Existing Observation 3 (Endpoint Topology):** Port `:8000` serves the FastAPI REST API only; `index.html` must be served over HTTP (e.g., `:5173`) to inspect `#/groundwater-map`.

---

## 4. Evidence Screenshots & Cleanliness Verification

All screenshots were saved under `docs/research_extensions/g6_integration/evidence_step6_review/`:
1. [`gis_01_login_guard_1536_dark.png`](file:///C:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/evidence_step6_review/gis_01_login_guard_1536_dark.png) — Protected-route `#login-modal` intercepting `#/groundwater-map`
2. [`gis_02_overlay_off_1536_dark.png`](file:///C:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/evidence_step6_review/gis_02_overlay_off_1536_dark.png) — `170` original risk markers with Priority Overlay OFF
3. [`gis_03_k16_overlay_1536_dark.png`](file:///C:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/evidence_step6_review/gis_03_k16_overlay_1536_dark.png) — `K=16` priority pins (`16 of 162 selected`)
4. [`gis_04_k16_rank1_popup_1536_dark.png`](file:///C:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/evidence_step6_review/gis_04_k16_rank1_popup_1536_dark.png) — Rank `#1` priority pin popup (`402756099270601`)
5. [`gis_05_k32_overlay_1536_dark.png`](file:///C:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/evidence_step6_review/gis_05_k32_overlay_1536_dark.png) — `K=32` priority pins (`32 of 162 selected`)
6. [`gis_06_k48_overlay_1536_dark.png`](file:///C:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/evidence_step6_review/gis_06_k48_overlay_1536_dark.png) — `K=48` priority pins (`48 of 162 selected`)
7. [`gis_07_independence_critical_plus_k16_1536_dark.png`](file:///C:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/evidence_step6_review/gis_07_independence_critical_plus_k16_1536_dark.png) — Layer independence (`Critical` risk filter = `38` markers + `K=16` overlay = `16` pins)

**Post-Run Cleanliness:**
- Temporary `uvicorn` (`:8000`), `http.server` (`:5173`), and isolated Chrome (`:9229`) processes were terminated and confirmed absent on ports `:8000`, `:5173`, and `:9229`.
- All project code, CSVs, tests, earlier reports, and `aquasense_dev.db` (`SHA-256: 2C93BB292171C4B4EC64C74FCF9EAC75A922EA9DF196701EE2B1334AD83899AA`) remain unmodified.
