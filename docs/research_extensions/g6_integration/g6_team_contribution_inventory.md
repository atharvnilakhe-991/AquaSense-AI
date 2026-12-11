# G6 Team Contribution Inventory (Read-Only)

| Member | Focus | Branch / Merge Commit in `main` | Major Contributed Directories & Files | Sync Status vs `main` |
|---|---|---|---|---|
| **Member 1** | Frontend & GIS Dashboard | `remotes/origin/frontend` (`fb0efed`), `final-integration` (`883b2a5`) | `index.html`, `package.json`, `vite.config.js`, `src/App.jsx`, `src/data/*.js`, `src/services/apiService.js` | `0` commits ahead (already in `main`) |
| **Member 2** | AMDFE & Data Engineering | `remotes/origin/amdfe` (`1f66266`), merged `c827eb8` | `ml/amdfe/*.py`, `ml/experiments/*.py`, `ml/tests/test_amdfe*.py` | `0` commits ahead (already in `main`) |
| **Member 3** | Backend, Database & APIs | `remotes/origin/backend` (`3d7e3bf`), merged `f73ea91` | `app/main.py`, `app/database/`, `app/models/`, `app/routers/`, `app/schemas/`, `app/utils/`, `aquasense_dev.db` | `0` commits ahead (already in `main`) |
| **Member 4** | AI/ML, XAI, Recharge & Research Extensions | `ml-training` (`cd94dbb`) + untracked local working tree | `src/01`..`08_10_*.py` (tracked) + `app/services/data_adapter.py` (tracked) + untracked `src/extensions/`, `data/processed/advanced_ml/extensions/`, `models/extensions/`, `docs/research_extensions/` | Baseline in `main`; Tasks `5–23` local untracked |

- **Limitation**: `git fetch` was prohibited during Step 1, so live GitHub remote state beyond local `remotes/origin/*` refs cannot be verified until authorized fetch.
- **Expected Merge Conflicts**: Low/None from existing local member branches (`0` commits ahead of `main`); new untracked `src/extensions/` and `docs/research_extensions/` live in isolated directories. Integrating research extensions into `app/services/data_adapter.py`, `app/routers/dashboard_api.py`, and `src/App.jsx` will target existing application files cleanly.
