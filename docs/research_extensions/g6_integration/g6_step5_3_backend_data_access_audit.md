# G6 Step 5.3 — Backend Database Integration Audit

**Audit Mode:** Strictly Read-Only

---

## 1. Two-Tier Backend Data-Access Architecture (`app/main.py`)
1. **ORM Entity Routers (`users`, `wells`, `groundwater`, `weather`, `predictions`, `spatial`, `alerts`):**
   - Use FastAPI `Depends(get_db)` (`SessionLocal` bound to `aquasense_dev.db`).
   - Because `aquasense_dev.db` has `0` rows in all 7 tables, `GET /groundwater/`, `GET /predictions/`, and `GET /alerts/` return `200 []` (`GET /wells/` returns `401` unauthenticated).
2. **Dashboard & Scientific Adapter (`app/routers/dashboard_api.py` → `app/services/data_adapter.py`):**
   - Serves all `/api/v1/*` endpoints consumed by `index.html`.
   - **Zero database queries:** Reads persisted CSV/JSON artifacts into in-memory caches (`_wells_cache`, `_reliability_cache`, `_monitoring_priority_cache`).
   - **Module A (`/api/v1/reliability`):** Reads `task13_regime_reliability_summary.csv`, `task13_warm_cold_reliability_summary.csv`, `task12_metrics_by_conditioning_group.csv`, and `task13_limitations_register.csv`; preserves `None` (`null` in JSON) for unavailable `stdPicp`, `mpiw`, and `meanIntervalScore`.
   - **Module B (`/api/v1/monitoring-priority`):** Reads `task20_full_rankings.csv`, `task20_priority_selections.csv`, `task22_overall_budget_summary.csv`, `task22_regimewise_budget_summary.csv`, and `task19_interval_feasibility_audit.csv`; sorts strictly by persisted `Rank ASC` (`mergesort`), never recalculates scores, and excludes `Widest_Interval` (`0/18` blocked).
