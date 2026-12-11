# G6 Step 6.6 — End-to-End Integration Regression Report

All `11` end-to-end workflows traced and verified against live FastAPI + `index.html`:
1. **Dashboard → `/api/v1/health` & `/api/v1/groundwater`:** `dashTrendChart` active (`PASS`).
2. **Groundwater Map → `/api/v1/wells`:** `170` WGS84 markers rendered (`PASS`).
3. **Prediction Analysis → `/api/v1/predictions`:** `predictionChartCanvas` active (`PASS`).
4. **Recharge Analysis → `/api/v1/recharge`:** View and charts active (`PASS`).
5. **Risk Assessment → `/api/v1/risk` & `/api/v1/wells`:** `15` risk rows rendered (`PASS`).
6. **AMDFE → `/api/v1/amdfe`:** Quality indicators active (`PASS`).
7. **XAI → `/api/v1/xai` & `/api/v1/predictions`:** `4` TreeSHAP attributions rendered (`PASS`).
8. **Data Explorer → `explorerObservations`:** `20` rows rendered + CSV export (`PASS`).
9. **Reliability → `/api/v1/reliability`:** `96` regime rows + charts (`PASS`).
10. **Monitoring Priority → `/api/v1/monitoring-priority`:** `25` rows in `Rank ASC` order (`PASS`).
11. **GIS Priority Overlay → `/api/v1/monitoring-priority`:** `16` independent pins (`PASS`).
