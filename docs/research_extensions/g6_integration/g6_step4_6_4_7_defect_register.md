# AquaSense AI — G6 Steps 4.6 & 4.7 Combined Defect Register

**Audit Scope:** Verification-only audit of existing dashboard integration (Step 4.6) and cross-page integration (Step 4.7).  
**Corrections Applied:** **0** (Strictly read-only; no defects were modified or repaired during this execution).

---

## 1. Defect Summary by Severity

| Severity | Count | Identifiers |
| --- | --- | --- |
| Critical | 0 | — |
| High | 0 | — |
| Medium | 1 | `DEF-47-01` (`DEF-ST-01`) |
| Low | 1 | `INFO-04` (`OBS-ST-02`) |
| Informational | 3 | `INFO-01`, `INFO-02`, `INFO-03` |

---

## 2. Detailed Defect & Observation Entries

### `DEF-47-01` (`DEF-ST-01`) — Orphaned Data Explorer & CSV Export Markup Missing
- **Severity:** **Medium** (Pre-existing legacy UI gap; not introduced by Steps 4.3–4.5)
- **Affected Page / Component:** Data Explorer (`#explorer-modal`, `#explorer-table-body`, `renderExplorerTable()`, `filterExplorerTable()`, `handleExplorerExport()`) in `index.html`.
- **Reproduction Steps:**
  1. Load `index.html` and authenticate.
  2. Query DOM for `#explorer-modal`, `#explorer-table-body`, `#explorer-search`, `#explorer-township`, `#explorer-source`, or `#explorer-row-count`.
- **Expected Behavior:** Either a visible Data Explorer modal/section and CSV export trigger exist in `index.html`, or the feature is explicitly retired from the active SPA.
- **Actual Behavior:** CSS overrides (`html.light #explorer-table-body ...`) and JavaScript handlers (`renderExplorerTable`, `filterExplorerTable`, `handleExplorerExport`) exist in `index.html` and run during `loadBackendData()`, but no corresponding HTML container or trigger button exists (`modalExists: false`, `tbodyExists: false`), resulting in a silent no-op.
- **Evidence:** `step4_6_4_7_cdp_telemetry.json` (`explorerCheck`), `g6_step4_6_4_7_combined_test_matrix.csv` (`T-09` FAIL), and static audit `g6_step4_6_existing_dashboard_integration_audit.md`.
- **Recommended Correction:** Either restore the `#explorer-modal` HTML markup + CSV export button or remove the orphaned CSS/JS handlers in a future authorized cleanup step.

### `INFO-01` — External CartoDB Basemap API Key Placeholder
- **Severity:** **Informational** (Pre-existing known limitation)
- **Affected Page / Component:** `#page-groundwater-map` (`initFullMap()` CartoDB Voyager tile URL).
- **Behavior & Impact:** CartoDB's external tile endpoint returns `"API KEY REQUIRED carto.com/basemaps/apikey"` tiles in headless Chrome. Existing `170` risk markers and `16`/`32`/`48` Step 4.5 GIS Priority Overlay pins remain visible and interactive over the canvas.

### `INFO-02` — Legacy Synthetic Fallback on Original Dashboard Views
- **Severity:** **Informational** (Pre-existing known limitation)
- **Affected Page / Component:** Original baseline functions (`generateWells()`, `generateObservations()`, `loadBackendData()` fallback, `updatePredictionAnalysis()` fallback).
- **Behavior & Impact:** Original views retain pre-existing demonstration fallbacks when offline; newly integrated Module A (`#/reliability`), Module B (`#/monitoring-priority`), and GIS Priority Overlay strictly prohibit synthetic fallback and display explicit error/Retry banners.

### `INFO-03` — Pre-Existing Backend Pytest Deprecation Warnings
- **Severity:** **Informational** (Pre-existing known limitation)
- **Affected Component:** `app/tests/test_dashboard_api_g6.py` (`21 passed, 9 warnings in 4.32s`).
- **Behavior & Impact:** `1` Starlette `httpx2` warning, `1` `anyio.abc.BlockingPortal` warning, and `7` Pydantic V2 class-based `config` warnings in `app/schemas/user.py`. Zero test failures.

### `INFO-04` (`OBS-ST-02`) — Unused `window.AquaSenseData` Secondary Fetches
- **Severity:** **Low** (Non-blocking)
- **Affected Component:** `loadBackendData()` in `index.html` (`/api/v1/groundwater`, `/api/v1/recharge`, `/api/v1/risk`, `/api/v1/amdfe`, `/api/v1/xai` secondary fetches).
- **Behavior & Impact:** Populates `window.AquaSenseData`, while `#page-dashboard` AMDFE and `#page-prediction-analysis` TreeSHAP (`#pred-shap-container`) continue to render cleanly via their primary endpoints/state.
