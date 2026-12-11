# G6 Application Architecture Audit (Read-Only)

- **Frontend (`React 18.2.0`, `Vite 5.1.6`, `TailwindCSS 3.4.1`, `Leaflet 1.9.4`, `Chart.js 4.4.2`)**:
  - Entry: `index.html`, `src/App.jsx` (`664` lines) with hash-based routing (`#/` .. `#/risk-assessment`), Leaflet map, Chart.js charts, and `localStorage` auth modal.
  - Data Layer: `src/services/apiService.js` (`166` lines) defines `/api/v1/{wells,groundwater,predictions,recharge,risk,amdfe,xai}` calls with static JS fallbacks (`src/data/*.js`), **however `src/App.jsx` currently reads static `src/data/*.js` imports directly and has `0` calls to `apiService.js`**.
- **Backend (`FastAPI 0.141.1`, `Uvicorn`, `SQLAlchemy 2.0.51`, `SQLite aquasense_dev.db`)**:
  - Entry: `app/main.py` (`79` lines) with CORS middleware and mounted routers.
  - Routers: `app/routers/dashboard_api.py` (`/api/v1/wells`, `/api/v1/groundwater`, `/api/v1/predictions`, `/api/v1/recharge`, `/api/v1/risk`, `/api/v1/amdfe`, `/api/v1/xai`, `/api/v1/health`) plus CRUD/entity routers (`users`, `wells`, `groundwater`, `weather`, `predictions`, `spatial`, `alerts`) and JWT auth (`app/utils/jwt.py`, `app/auth/dependencies.py`).
  - Data Adapter: `app/services/data_adapter.py` (`849` lines) currently loads legacy Stage 08.9/unseen-well/recharge/TreeSHAP/AMDFE artifacts, and **does not yet expose Module A (`A0`–`A3` / Task 12–13 reliability summaries) or Module B (`AquaSense_Priority_v1.0` Task 20–23 outputs)**.
