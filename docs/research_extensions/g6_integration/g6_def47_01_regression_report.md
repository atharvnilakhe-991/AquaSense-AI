# AquaSense AI — G6 DEF-47-01 Regression Report

**Scope:** Post-correction verification of all 11 existing and Module A/B dashboard features + backend pytest suite.  
**Verdict:** **PASS**

---

## 1. Frontend Feature Regression (Live Chrome CDP)

| Feature | Observed Result | Status |
| --- | --- | --- |
| Home (`#/`) | `#page-home` visible | **PASS** |
| Dashboard (`#/dashboard`) + AMDFE | `dashTrendChart` active, `#open-explorer-btn` operational | **PASS** |
| Groundwater Map (`#/groundwater-map`) | `170` risk markers active | **PASS** |
| GIS Priority Overlay | Toggles ON (`K=16` → `16` markers) independently | **PASS** |
| Prediction Analysis (`#/prediction-analysis`) + XAI | `predictionChartCanvas` active, `#pred-shap-container` populated | **PASS** |
| Recharge Analysis (`#/recharge-analysis`) | `#page-recharge-analysis` visible | **PASS** |
| Risk Assessment (`#/risk-assessment`) | `15` risk table rows rendered | **PASS** |
| Reliability Dashboard (`#/reliability`) | `96` regime rows rendered | **PASS** |
| Monitoring Priority Dashboard (`#/monitoring-priority`) | `25` ranking rows rendered | **PASS** |

---

## 2. Backend Pytest & Process Cleanup

- **Command:** `python -m pytest -v app/tests/test_dashboard_api_g6.py`
- **Result:** **21 passed, 9 pre-existing deprecation warnings in 4.99s**.
- **Cleanup:** `0` temporary processes listening on `:8000`, `:5173`, or `:9229`.
