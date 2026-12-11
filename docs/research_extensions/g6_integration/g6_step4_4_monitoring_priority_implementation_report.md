# AquaSense AI — G6 Step 4.4 Monitoring Priority Dashboard Implementation Report

**Project:** AquaSense AI — Reliability-Aware Groundwater Prediction & Monitoring System  
**Phase:** G6 Final Integration — Step 4.4 (`#/monitoring-priority`)  
**Modified Application File:** `index.html` only (`5,839` lines, `294,800` bytes)  
**GIS Overlay Scope:** Excluded as instructed (no GIS map overlay changes implemented; reserved for Step 4.5+).

---

## 1. Safety Backup, File Changes & Preservation Verification

- **Git HEAD:** `a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20` (no Git mutation commands executed).
- **Pre-Step-4.4 `index.html` SHA-256:** `36879bd31986c9fd36875ad831171f79b37a4ef84d76a013d3c426ccf51dd76a`
- **External Safety Backup:** `C:\Users\athar\OneDrive\Desktop\AquaSense_G6_SafetyBackups\index_html_pre_4_4_backup.html` (`BACKUP_MATCH: True`)
- **Final Step 4.4 `index.html`:** `294,800` bytes, SHA-256 `7e3aee6942edd4586bf371f66e9d0b9c8acf30c87f12a03d2ee7c354112bd5fe`.

### Protected Artifacts Unchanged

| Protected File | Size (Bytes) | Verified SHA-256 |
| --- | --- | --- |
| `app/main.py` | `2,619` | `b9ac2c31b924986c631ae87b6a0bd5e9adaa02c6b762705a918bc7afdc72e3f1` |
| `app/routers/dashboard_api.py` | `4,850` | `32ce3bb47d6c713d7140f1ec2ff01f1ebc1f4c2d93978ba388339fa0ab011076` |
| `app/services/data_adapter.py` | `57,106` | `0204b07dbd7a1d0587c1be932fbb5b5857dc771e8929e2d533a71858442cd715` |
| `app/tests/test_dashboard_api_g6.py` | `13,301` | `0bd4f8e11f187d00e66e97acd6b9efefaa5670f43b3d02baecab895f0f050fdf` |
| `package.json` | `742` | `9317f731170e26d55e8a28b78b22f0856bd9003fbdcb8661f320c1ad64b0e78a` |
| `src/App.jsx` | `34,060` | `36929e91f6c95f73c9622bbd8710b652963292e91ccd78c0d55aeae00b0592b5` |

---

## 2. Implemented Features in `index.html`

### 2.1 Protected Routing, Navigation & Theme Parity
- Added `'/monitoring-priority'` to `protectedRoutes`, `openLoginModal()` route names (`'Priority Triage'`), `allNavItems` inside `updateNavbarUI()` (rendered in desktop `#master-nav-links` and `#master-mobile-menu`), `navigate()` view routing + obsolete-request abort hook, and `setTheme()` chart re-render triggers.
- Adjusted `xl:` / `2xl:` desktop nav spacing (`space-x-0.5 xl:space-x-1 2xl:space-x-1.5 text-[11px] 2xl:text-[12px]`, `px-1.5 py-1`) so all 8 desktop links fit single-line at `1280px` (`right: 945 < themeBtnLeft: 1027`) and `1536px` (`right: 1040 < liveMonitoringLeft: 1127`) with zero collision.
- Added `html.light #page-monitoring-priority` contrast overrides matching `.mon-heading`, `.mon-subtext`, `.mon-panel-box`, table headers/rows, and `.mon-selected-row`.

### 2.2 API Integration (`GET /api/v1/monitoring-priority`)
- Implemented `buildMonitoringQueryUrl()`, `abortMonitoringRequest()`, `loadMonitoringPriorityDashboard()`, `loadMoreMonitoringRankings()`, and `retryMonitoringFetch()`.
- Supports query parameters `decision_date` (`2023-01-01` default through `2018-01-01`), `regime` (`Temporal_Holdout` default, `Repeated_Grouped_Well`, `Spatial_Cluster`), `budget_k` (`16` default, `32`, `48`), `well_id` (exact lookup), `limit` (`25` default / `50` / `200`), and `offset` (`0` default).
- Enforces `AbortController` (`5,000 ms` timeout + cancellation of superseded requests), monotonic `requestSeq` guard, loading spinner banner, Retry action, sanitized HTTP `400`/`404`/`422`/`503`/network error display, clearing of `#mon-content-container` + chart destruction on fatal errors, and zero synthetic/mock fallback data.

### 2.3 Scientific Integrity & Ranking Parity
- **Policy & Formula Display:** Renders `AquaSense_Priority_v1.0` and `Score(w, t_d) = 0.5 * R_stale + 0.5 * R_hist_deficit`, documenting pre-decision-only inputs (`R_stale` descending staleness rank; `R_hist_deficit` ascending prior-observation rank), transparent equal-weight non-tuned baseline framing, tie-breaking hierarchy (`Priority Score DESC -> Staleness DESC -> Prior Obs ASC -> CSD_ID ASC`), and verbatim backend `scopeDisclaimer`.
- **Exact Backend Order & Persisted Flags:** Rows in `#mon-rankings-table-body` render in exact backend `Rank ASC` array order with client-side sorting and score recomputation omitted. Selected state reads `selectedAtRequestedBudget` / persisted `selectedAtK16`, `selectedAtK32`, and `selectedAtK48` flags.
- **Incremental Pagination:** Initial load fetches `limit=25, offset=0`. `Load Next Page` queries `offset=monitoringState.loadedRows.length` and appends deduplicated `(rank, wellId)` rows strictly in returned order.
- **Score Component Visualization (`#monComponentChart`):** Horizontal stacked Chart.js bar chart plotting `0.5 * R_stale` and `0.5 * R_hist_deficit` for the top visible loaded wells alongside the verbatim persisted `priorityScore` in tooltips.
- **Budget Reference Comparison (`budgetReferenceSummary`):** Toggleable between `By Regime` (`byRegime`) and `Overall Pool` (`overall`) across `AquaSense_Priority`, `Random_Selection`, and `Stalest_First` at `K=16, 32, 48`, using **two separate charts** (`#monEvaluabilityChart` for Evaluability Rate `%` and `#monCaptureChart` for Network Event Capture Fraction `%`) plus `#mon-budget-table-body` and explicit definitions distinguishing the two metrics without causal or prospective superiority claims.
- **Task 19 (`Widest_Interval`) Exclusion:** Renders persistent `#mon-blocked-notice` populated from `data.blockedStrategies[0]` (`0/18 feasible`, `"BLOCKED — INSUFFICIENT DECISION-TIME INTERVAL DATA"`) and excludes `Widest_Interval` from all strategy comparisons and charts.

---

## 3. Syntax & Backend Checks

- **Inline JavaScript syntax (`node --check`):** `NODE_CHECK_RC: 0` (`150` DOM IDs, `150` unique, `0` duplicates).
- **Backend G6 Pytest Suite (`python -m pytest -v app/tests/test_dashboard_api_g6.py`):** **21 passed, 9 warnings in 3.39s**.
