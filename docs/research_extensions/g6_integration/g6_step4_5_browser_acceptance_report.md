# AquaSense AI — G6 Step 4.5 GIS Priority Overlay Browser Acceptance Report

**Component Under Test:** AquaSense Priority GIS Overlay (`priorityOverlayLayer` on `#/groundwater-map`) in `index.html` against live FastAPI (`127.0.0.1:8000`)  
**Browser Engine:** Headless Google Chrome (`Chrome/158.0.8127.108`) via Chrome DevTools Protocol (CDP)  
**Target `index.html` SHA-256:** `f928f7d36c35a438710bfb494d5a24331bee4e3e5bbb29f252b8d73fd4b60980`  
**Overall Acceptance Verdict:** **PASS — READY FOR REVIEWER CLOSURE**

---

## 1. Live Browser Acceptance Summary

| Test Area | Scope Verified | Observed Evidence | Verdict |
| --- | --- | --- | --- |
| DOM Integrity | All `[id]` attributes across `index.html` | `160` total IDs, `160` unique (`0` duplicates) | **PASS** |
| Overlay Toggle Lifecycle | Default OFF, enable, disable, re-enable, dates, regimes, K=16/32/48 | Initially `checked=false`, `riskMarkerCount=170`, `priorityMarkerCount=0`; toggling ON loads `16` pins; K32 → `32` pins; K48 → `48` pins; disabling clears only `priorityOverlayLayer` (`0` pins) while preserving `markersLayer`, center `[40.5175, -99.4114]`, and zoom `11` | **PASS** |
| Scientific & Coordinate Parity | K16 (`2023-01-01`), K32, K48 + `2018-01-01` Temporal, `2020-01-01` Repeated, `2022-01-01` Spatial | Exact `Rank ASC` order and `wellId` parity (`orderAndIdsMatch: true` on all checks); exact counts `16/16`, `32/32`, `48/48`; `skippedCount: 0` across all `162`/`161` pools; `100%` valid WGS84 coordinates | **PASS** |
| Marker Popup & Legend | Click on Rank `#1` pin (`402756099270601`) + Legend + Disclaimer | Popup renders Rank `#1`, `Budget K=16`, ID, date, regime, `Priority Score: 0.9969`, `Staleness: 8286 days \| Prior Obs: 1`, `R_stale: 1.0000 \| R_hist_deficit: 0.9938`, `Selection: Selected at K=16 (K16: Yes, K32: Yes, K48: Yes)`, `WGS84: 40.4663° N, 99.4548° W`, and retrospective baseline note (`261×205 px` within viewport) | **PASS** |
| Layer Independence | Risk `Critical` filter + Priority Overlay ON/OFF/K32/date switches + risk marker click | `Critical` filter drops `markersLayer` `170 → 38` while keeping `priorityOverlayLayer` at `16`; changing priority budget updates overlay `16 → 32` leaving `markersLayer=38`, center, and zoom unchanged; disabling overlay leaves `38` risk markers; risk click updates `#panel-well-id` (`08N 20W 06 AAA`) | **PASS** |
| Failure, Cancellation & Pagination | Rapid filter race, HTTP `400`, `422`, `503`, `ERR_CONNECTION_REFUSED`, empty `[]`, 2-page K48 pagination, unmatched ID `UNMATCHED_FAKE_999`, `#gis-priority-retry-btn` | Superseded calls canceled (`CANCELED`); HTTP error/fail states clear overlay (`0` pins) with sanitized messages and Retry recovery (`16` pins restored); 2-page mock pagination collects all `48` selected pins sequentially; unmatched fake ID skipped cleanly (`15` pins rendered + warning banner without fabricated coordinates) | **PASS** |
| Responsive & Themes | `1536×960` Dark, `1280×800` Light, `375×812` Dark (+ expanded drawer) & Light | Zero horizontal page overflow (`scrollWidth <= innerWidth`, `overflowX: false` on all 4 viewports + `drawerOverflow: false`) | **PASS** |
| All 8 Views Regression | Home, Dashboard, Map (`170+16`), Prediction (`predictionChartCanvas`), Recharge, Risk (`15`), Reliability (`96`), Monitoring Priority (`25`) | All `8` views active and healthy; `0` runtime JavaScript exceptions (`runtimeExceptions: []`) | **PASS** |

*Note on Known Constraints & Limitations:*
- `5,000 ms` `AbortError` timeout expiry and direct `file://` origin rejection share `AbortController`/`buildGisPriorityPageUrl()` logic matching Step 4.3/4.4 and were verified statically while rapid `AbortController` cancellations, `503`, `400`, `422`, network refusal, empty responses, and multi-page pagination were exercised live via CDP.
- External CartoDB basemap tile requests in headless Chrome displayed Carto's upstream `"API KEY REQUIRED carto.com/basemaps/apikey"` placeholder tiles; this originates from the existing base tile layer URL in `initFullMap()` rather than Step 4.5.

---

## 2. Generated Acceptance Screenshots & Verification Hashes

| Viewport & State | File Path | Size (Bytes) | SHA-256 |
| --- | --- | --- | --- |
| Desktop `1536×960` Overlay OFF (Dark) | `docs/research_extensions/g6_integration/screenshots/g6_step4_5_desktop_1536_overlay_off_dark.png` | `182,270` | `2433eed1bdd9b54cdb2fb8fc5e9961fcdafdb53621b2cf49700b59655f9bd915` |
| Desktop `1536×960` K=16 Overlay ON (Dark) | `docs/research_extensions/g6_integration/screenshots/g6_step4_5_desktop_1536_k16_dark.png` | `207,010` | `df609375cc9349b8052c2db58d3064e094ec291ada3ba731f3ced00a536e05d1` |
| Desktop `1280×800` K=32 Overlay ON (Light) | `docs/research_extensions/g6_integration/screenshots/g6_step4_5_desktop_1280_k32_light.png` | `186,857` | `cf14751394e846340591709b17a2be25e951fd9944221ea8c982f1acee382d5f` |
| Desktop `1536×960` K=48 Overlay ON (Dark) | `docs/research_extensions/g6_integration/screenshots/g6_step4_5_desktop_1536_k48_dark.png` | `239,931` | `fd56b10e90bd98fa75cdb3424b90dbfcf9e9e710f7aa0d45522ba2ddb19d1874` |
| Desktop K=16 Priority Marker Popup (Dark) | `docs/research_extensions/g6_integration/screenshots/g6_step4_5_desktop_popup_k16_dark.png` | `228,340` | `0604e186c4d31a7e4fba5e1e65191a6674d41ea19c30c46ed0fbe7c0f964b054` |
| Desktop `Critical` Risk + K=16 Overlay (Dark) | `docs/research_extensions/g6_integration/screenshots/g6_step4_5_desktop_risk_critical_plus_k16.png` | `190,134` | `be0f2a7f55646d8ad358ecf5913252f80a656ec9ce1b7737142f38bc190351a9` |
| Mobile `375×812` K=16 Overlay ON (Dark) | `docs/research_extensions/g6_integration/screenshots/g6_step4_5_mobile_375_overlay_dark.png` | `58,098` | `9b31c0204953fefc016a21ea8e9e4e8a4e2aa1cfd130ec90966d33f3b1645173` |
| Mobile `375×812` K=16 Overlay ON (Light) | `docs/research_extensions/g6_integration/screenshots/g6_step4_5_mobile_375_overlay_light.png` | `54,513` | `13f0a29232e57b386a0b6987743d90d9fd6f541b7fd66b40914aec5943708bc9` |

---

## 3. Backend Pytest & Process Verification

- **`python -m pytest -v app/tests/test_dashboard_api_g6.py`:** **21 passed, 9 warnings in 4.49s**.
- **Listening port audit (`:8000`, `:5173`, `:9229`):** `0` temporary processes left running.
