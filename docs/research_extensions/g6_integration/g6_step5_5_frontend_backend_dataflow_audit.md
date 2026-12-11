# G6 Step 5.5 — Frontend-to-Backend-to-Data-Source Verification

**Audit Mode:** Strictly Read-Only

---

## 1. End-to-End Component Dataflow (`index.html` → `/api/v1/*` → `data_adapter.py`)
- **All 11 active frontend components** (`Dashboard`, `Groundwater Map`, `Prediction Analysis`, `Recharge Analysis`, `Risk Assessment`, `AMDFE`, `XAI`, `Data Explorer`, `Reliability Dashboard`, `Monitoring Priority Dashboard`, `GIS Priority Overlay`) route through `/api/v1/*` endpoints backed by `data_adapter.py` CSV/JSON files—**none** consume the empty SQLAlchemy ORM tables in `aquasense_dev.db`.
- **Module A (`#/reliability`):** Live `/api/v1/reliability` only; zero synthetic fallback; `null` metrics render as `Unavailable (nFinite=0)`, `N/A (Single split)`, or `N/A — insufficient data`; `AbortController` + `requestSeq` prevent stale responses.
- **Module B (`#/monitoring-priority` & GIS Priority Overlay):** Live `/api/v1/monitoring-priority` only; zero synthetic fallback; preserves backend `Rank ASC` order and `selectedAtK16`/`32`/`48` flags; Task 19 remains blocked (`0/18`); verbatim retrospective disclaimers rendered.
- **Original Legacy Views (`Dashboard`, `Groundwater Map`, `Prediction Analysis`, `Data Explorer`):** Retain pre-existing client-side demonstration fallbacks (`generateWells`, `generateObservations`) when `API_BASE_URL` is unreachable.
