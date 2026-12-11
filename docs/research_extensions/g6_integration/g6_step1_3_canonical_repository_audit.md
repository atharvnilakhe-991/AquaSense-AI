# G6 Step 1.3: Canonical GitHub Repository Alignment Audit

## 1. Canonical Repository Inspection (`https://github.com/atharvnilakhe-991/AquaSense-AI`)
- **Public Search Result**: `search_web` for `"atharvnilakhe-991/AquaSense-AI"` returned **no indexed public GitHub repository** (likely private repository or not search-indexed). Because `git fetch` and network authentication are prohibited in Step 1.3, **live remote GitHub state is `NOT VERIFIED`**.
- **Local Remote & Cached Tracking Evidence**:
  - `origin` URL: `https://github.com/atharvnilakhe-991/AquaSense-AI.git` (both fetch & push match canonical URL).
  - Current local branch: `main`, tracking `origin/main` at commit `a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20` (`Merge pull request #5 from atharvnilakhe-991/deployment-prep`).

## 2. Actual Repository Entry Points (`README.md` lines 95–97 & `index.html`)
- **Active Standalone GIS Dashboard (`index.html`, `3,893` lines)**: Production entry point (`lines 5–16`). Already integrates Tailwind CSS CDN, Leaflet 1.9.4, Chart.js, Three.js, and calls live `/api/v1/{wells,groundwater,predictions,recharge,risk,amdfe,xai}` endpoints (`lines 2743, 3326, 3750, 3803–3828`).
- **Modular / Prototype Frontend (`src/App.jsx`, `664` lines)**: Preserved as modular React prototype (`src/data/*.js`); `src/services/apiService.js` (`166` lines) is defined but not called by `src/App.jsx`.
- **Backend (`app/main.py`, `app/routers/dashboard_api.py`, `app/services/data_adapter.py`)**: FastAPI 0.141.1 + SQLAlchemy 2.0.51 + SQLite `aquasense_dev.db`.
- **AMDFE (`ml/amdfe/`)**: Member 2 data engineering & fusion engine (`v2`, `v2.1`, `v2.2`) + `ml/tests/test_amdfe*.py`.
- **Note**: Proposed `frontend/`, `backend/`, or `amdf/` folder names do **not** exist; actual directories are `index.html`/`src/`, `app/`, and `ml/amdfe/`.

## 3. Member 4 Untracked Local Work
- Local-only (untracked in Git index): `src/extensions/` (`16` files), `data/processed/advanced_ml/extensions/` (`226` files), `models/extensions/` (`96` files), `docs/research_extensions/` (`51` files prior to Step 1.3), `PROJECT_REPORT.md` (`1` file).
- Already committed in `main`: `src/01`..`08_10_*.py`, `app/services/data_adapter.py`, Stage 08.9/XAI/recharge outputs.
