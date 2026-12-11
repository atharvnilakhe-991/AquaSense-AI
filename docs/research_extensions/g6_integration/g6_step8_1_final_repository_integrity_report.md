# G6 Step 8.1 — Final Repository & Git Integrity Audit Report

**Project:** AquaSense AI — Groundwater Reliability, Prediction and Monitoring Intelligence System  
**Phase:** G6 Step 8.1 — Final Repository & Git Integrity Audit (Strictly Read-Only on Existing Files, DB, Scientific CSVs, and External Backups)  
**Workspace / Repo Root:** `C:\Users\athar\OneDrive\Desktop\EDI Project`  
**External Backup Root:** `C:\Users\athar\OneDrive\Desktop\AquaSense_G6_SafetyBackups\`  
**Baseline Reference:** Git `HEAD` `a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20` | Step 6 Closure (`2026-12-11T11:32:43`)  
**Verdict:** **PASS WITH DOCUMENTED WORKSPACE HYGIENE & BASELINE CAVEATS**

---

## 1. Executive Summary

A strictly read-only repository, Git state, and external backup integrity audit was performed after Step 6 closure (`g6_step6_8_review06_final_gap_summary.md`, `2026-12-11T11:32:43`) without executing any mutating Git commands, editing existing source/DB/scientific files, altering external backups, starting servers, or running tests.

- **Repository & Git Identity:** `git rev-parse --show-toplevel` resolves to `C:/Users/athar/OneDrive/Desktop/EDI Project`, currently on branch `main`, with `HEAD` at `a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20` — an exact match to expected baseline `a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20` (`Merge pull request #5 from atharvnilakhe-991/deployment-prep`).
- **Working-Tree Summary (`git status --porcelain=v1 -uall` prior to Step 8 deliverables):**
  - **Tracked files in Git index (`git ls-files`):** `7,600`
  - **Tracked modified files (` M`):** `8` (`6` authorized G6 application/config edits + `2` pre-existing Vite dev cache files accidentally tracked in `HEAD`)
  - **Untracked files (`??`):** `515` (`362` Member 4 local files [`16` `src/extensions/`, `226` `data/processed/advanced_ml/extensions/`, `80` `models/extensions/`, `39` non-G6 `docs/research_extensions/`, `1` `PROJECT_REPORT.md`] + `6` new G6 code/test/migration/config files [`alembic.ini`, `3` `migrations/`, `2` `app/tests/`] + `147` G6 documentation/evidence files under `docs/research_extensions/g6_integration/`)
  - **Ignored paths (`!!` via `git status --ignored --porcelain=v1`):** `56` top-level/matched ignore entries (including `aquasense_dev.db`, `16` `models/extensions/**/*.joblib`, `2` `data/processed/ml_baseline/*.joblib`, `data/raw/`, `dist/`, `.venv/`, `.idea/`, `.pytest_cache/`, `10` untracked `node_modules/.vite/deps/*` files, and `21` `__pycache__/` directories).
- **Post-Step-6 Closure Integrity:** `0` pre-existing project, database, scientific CSV, test, or Step 1–6 report files were modified after `2026-12-11T11:32:43`. The only post-Step-6 workspace artifact observed prior to Step 8 deliverable creation was the empty directory `docs/research_extensions/g6_integration/evidence_step8/` created for parallel Step 8 browser verification.
- **External Backup Reconciliation (`AquaSense_G6_SafetyBackups\`):**
  - `backup_20261209_174447\`: **`395 / 395`** files verified on disk against `g6_step2a_safety_backup_manifest.json` (`0` mismatches, `0` missing, `0` extra) and **`395 / 395`** current workspace files match byte-for-byte SHA-256.
  - `step5_6_backup\`: **`5 / 5`** files verified (`aquasense_dev.db` and `app/main.py` match current; `database.py`, `models.py`, and `requirements.txt` match CRLF `HEAD` and differ from current due to authorized Step 5.6 edits).
  - `index_html_pre_*.html`: **`4 / 4`** intermediate post-Step-4.3 snapshots verified (`252,433` B, `239,166` B, `294,800` B, `319,007` B); all mismatch current `index.html` (`323,959` B) and pre-G6 `HEAD` CRLF (`191,214` B).

---

## 2. Git Repository State, Branches, Remotes & Commit History

### 2.1 Core Git Identity & Tracking State

| Property | Verified Value |
| :--- | :--- |
| **Workspace Path** | `C:\Users\athar\OneDrive\Desktop\EDI Project` |
| **Git Top-Level (`git rev-parse --show-toplevel`)** | `C:/Users/athar/OneDrive/Desktop/EDI Project` |
| **Current Branch (`git rev-parse --abbrev-ref HEAD`)** | `main` |
| **Current `HEAD` Commit (`git rev-parse HEAD`)** | `a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20` |
| **Expected Baseline `HEAD`** | `a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20` (**EXACT MATCH**) |
| **Configured Remote (`git remote -v`)** | `origin` -> `https://github.com/atharvnilakhe-991/AquaSense-AI.git` (fetch & push) |
| **Remote Tracking Ref** | `refs/remotes/origin/main` -> `a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20` (`origin/HEAD -> origin/main`) |

### 2.2 Local & Remote-Tracking Branches (`git branch -a -vv` / `git show-ref`)

All `7` local branches and `11` remote-tracking refs (`10` branches + `origin/HEAD`) are ancestors of or identical to `main` (`a8bbf6d`), as previously cataloged in `g6_step2a_branch_comparison.csv`:

| Branch / Ref | Commit SHA | Upstream / Tracking | Role / Provenance |
| :--- | :--- | :--- | :--- |
| `main` | `a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20` | `origin/main` | Active integration & deployment-prep head (PR #5) |
| `deployment-prep` / `origin/deployment-prep` | `34e0d542a6da29c19ebd9b467c91195cfe4b634e` | `origin/deployment-prep` | Deployment readiness (`index.html`, `requirements.txt`) |
| `fix/prediction-functional-audit` / `origin/fix/prediction-functional-audit` | `fe536178ea856f0f247ae83a875aa8c5430cb613` | `origin/fix/prediction-functional-audit` | Prediction & UI functional fixes (`dashboard_api.py`, `data_adapter.py`, `index.html`) |
| `application-integration` / `origin/application-integration` | `2905230b9274233ef6cc312d2878795a877ba239` | `origin/application-integration` | Backend adapter + dashboard integration |
| `final-integration` / `origin/final-integration` | `883b2a5839ebaf3a3dd5610955ead2fa6f854d7a` | `origin/final-integration` | Sequenced integration of Member 4 (`168013e`), Member 2 (`c827eb8`), Member 3 (`f73ea91`), Member 1 (`883b2a5`) |
| `ml-training` / `origin/ml-training` | `cd94dbb61ef9355c622f53a1a3eea81adbaeb6f1` | `origin/ml-training` | Member 4 ML & decision support pre-integration state (`292` files) |
| `backup-member4-before-final-integration` / `origin/backup-member4-before-final-integration` | `cd94dbb61ef9355c622f53a1a3eea81adbaeb6f1` | (remote ref exists; local untracked) | Safety tag/branch of Member 4 pre-integration |
| `origin/amdfe` *(remote-tracking only)* | `1f662661058f108cf8c71c38f9ae04733e2e7910` | — | Member 2 AMDFE v2.2 branch (`123` files, merged via `c827eb8`) |
| `origin/backend` *(remote-tracking only)* | `3d7e3bf99ca3b4caa161ca15bd7f39814d3f554e` | — | Member 3 backend/DB/API branch (`22` files, merged via `f73ea91`) |
| `origin/frontend` *(remote-tracking only)* | `fb0efedb03a069701b4a3b0ddad3a617a29bfde7` | — | Member 1 frontend/GIS branch (`7,173` files, merged via `883b2a5`; includes `node_modules/`) |

### 2.3 Integration Commit History & Integrated Components

First-parent and merge integration milestones leading to `HEAD` (`a8bbf6d`):

1. `7c4d5cd`..`751b809` (`2026-09-10`): Initial repository setup, `README.md`, and 4 member responsibility markdown files (`Frontend & GIS Dashboard.md`, `AMDFE & Data Engineering.md`, `Backend, Database & APIs.md`, `AI-ML , XAI, Recharge & Risk.md`).
2. `168013e` (`2026-09-30 23:44:30 +0530`, PR #2 base): Merged Member 4 (`cd94dbb`) — `.gitignore`, `src/01`..`08_10_*.py`, `ml/` core scaffolding, `data/processed/{integrated,ml_baseline,ml_validation,tiff_analysis,advanced_ml}`. (`287` files added).
3. `c827eb8` (`2026-10-01 00:00:07 +0530`): Merged Member 2 (`origin/amdfe` `1f66266`) — `ml/amdfe/*`, `ml/experiments/*`, `ml/tests/*`, `data/groundwater/*`, `data/weather/README.md`, `data/processed/{amdfe,amdfe_v2,amdfe_v21}/*`, `docs/amdfe*` & `docs/AMDFE_METHOD_FREEZE_v2.2.md`. (`118` files added).
4. `f73ea91` (`2026-10-01 00:00:52 +0530`): Merged Member 3 (`origin/backend` `3d7e3bf`) — `app/main.py`, `app/auth/dependencies.py`, `app/database/database.py`, `app/models/*`, `app/routers/{alerts,groundwater,predictions,spatial,users,weather,wells}.py`, `app/schemas/user.py`, `app/utils/{jwt,security}.py`, `requirements.txt`. (`16` files added).
5. `883b2a5` (`2026-10-01 00:01:50 +0530`, PR #2 `1a3537b`): Merged Member 1 (`origin/frontend` `fb0efed`) — `index.html`, `src/App.jsx`, `src/services/apiService.js`, `src/data/*.js`, `package.json`, `package-lock.json`, `vite.config.{js,mjs}`, root HTML utilities/images, and accidentally `node_modules/` (`7,173` files).
6. `2905230` (`2026-10-02 10:24:36 +0530`, PR #3 `5b8d78f`): `application-integration` — introduced `app/routers/dashboard_api.py` and `app/services/data_adapter.py`, updated `app/main.py`, `app/database/database.py`, `app/utils/jwt.py`, `index.html`, `README.md`, `.gitignore`.
7. `fe53617` (`2026-10-02 11:50:50 +0530`, PR #4 `a59a76e`): `fix/prediction-functional-audit` — expanded `dashboard_api.py`, `data_adapter.py`, and `index.html` functional wiring.
8. `34e0d54` (`2026-10-02 12:27:53 +0530`, PR #5 `a8bbf6d`): `deployment-prep` — deployment CORS/API updates in `index.html` and `requirements.txt`.

---

## 3. Working-Tree Classification (`HEAD` vs Disk)

### 3.1 Tracked Modified Files (`8` Total)

| File Path | Status | `HEAD` Blob (LF / CRLF Bytes) | Current Disk Bytes & SHA-256 | Classification |
| :--- | :---: | :--- | :--- | :--- |
| `app/database/database.py` | ` M` | `2,161` B LF / `2,231` B CRLF (`f31028d6...`) | `2,605` B (`84439ba7841b84dc02856077c65fcafb71f42331619eef65670f27ede9a8cfb8`) | **Authorized G6 Change** (Step 5.6: SQLite `PRAGMA foreign_keys=ON` listener, `get_db()` rollback) |
| `app/models/models.py` | ` M` | `2,999` B LF / `3,124` B CRLF (`c055b679...`) | `3,795` B (`f62c0457a8ab0735615496544dd2aa29cd95a1e695ae6a02399e2ebd3e138198`) | **Authorized G6 Change** (Step 5.6: `ondelete="RESTRICT"` FKs, non-nullable `well_id`/`observation_date`, `well_id` unique index) |
| `app/routers/dashboard_api.py` | ` M` | `2,846` B LF / `2,936` B CRLF (`d7a4f9a2...`) | `4,850` B (`32ce3bb47d6c713d7140f1ec2ff01f1ebc1f4c2d93978ba388339fa0ab011076`) | **Authorized G6 Change** (Step 3.2: added `/api/v1/reliability` & `/api/v1/monitoring-priority`) |
| `app/services/data_adapter.py` | ` M` | `38,833` B LF / `39,682` B CRLF (`0c8210ee...`) | `57,106` B (`0204b07dbd7a1d0587c1be932fbb5b5857dc771e8929e2d533a71858442cd715`) | **Authorized G6 Change** (Step 3.2: Module A/B read-only adapter + allowlist validation) |
| `index.html` | ` M` | `187,322` B LF / `191,214` B CRLF (`96e58d8a...`) | `323,959` B (`301cd4bd4717445ca5948ef2eaf4836967a7e7ccf7634191896890e5be3ab73e`) | **Authorized G6 Change** (Steps 4.3, 4.4, 4.5, `DEF-47-01`: `#/reliability`, `#/monitoring-priority`, GIS overlay, Explorer modal/CSV) |
| `requirements.txt` | ` M` | `678` B LF / `714` B CRLF (`654ec54b...`) | `731` B (`3fc08ab4bd49702a3c8d02ce81b616322b04d5b0eac0d17217a13e32e884b087`) | **Authorized G6 Change** (Step 5.6: added `alembic>=1.13.0` on line 19; runtime venv uses `alembic==1.20.1`) |
| `node_modules/.vite/deps/_metadata.json` | ` M` | `867` B LF (`79d016e0...`) | `867` B (`7e04c5b1072e941bd14c98b7948714388ca775833e5a28220423551fde9d71ea`) | **Pre-Existing Dev Cache Artifact** (Vite pre-bundle hash drift; `node_modules/` was erroneously tracked in `883b2a5` despite `.gitignore`) |
| `node_modules/.vite/deps/package.json` | ` M` | `23` B LF (`3ca9d4af...`) | `23` B (`3ca9d4afd21425087cf31893b8f9f63c81b0b8408db5e343ca76e5f8aa26ab9a`) | **Pre-Existing Dev Cache Artifact (Stat/Line-Ending Only)** (Disk bytes match `HEAD` LF blob identically; `git diff --stat` is empty) |

**Unexpected Modifications:** **`0`** (all `6` code/config edits are documented G6 steps, and the `2` Vite cache entries are pre-existing non-code artifacts).

### 3.2 Untracked Files (`515` Prior to Step 8)

| Path / Scope | Count | Provenance & Classification |
| :--- | ---: | :--- |
| `PROJECT_REPORT.md` | `1` | **Pre-G6 Member 4 Local File** (preserved in `backup_20261209_174447`; `103,390` B) |
| `src/extensions/` (`module_a_reliability/`, `module_b_monitoring/`) | `16` | **Pre-G6 Member 4 Local Scripts** (Tasks 5–12, 17–23, `recover_stage08_9.py`; `393,201` B) |
| `data/processed/advanced_ml/extensions/` | `226` | **Pre-G6 Member 4 Local Scientific Outputs** (Module A & Module B artifacts; `78.47 MiB`) |
| `models/extensions/stage08_9_recovery/` (`.ubj`, `.json`, `.txt`) | `80` | **Pre-G6 Member 4 Local Model Artifacts** (remaining `16` `.joblib` files are ignored; `80 + 16 = 96` total backed up) |
| `docs/research_extensions/` (excl. `g6_integration/`) | `39` | **Pre-G6 Member 4 Local Research Docs** (`G0_task1..4`, `module_a_*`, `module_b_*`, `track_c_*`, `stage08_9_recovery/stage08_9_recovery_report.md`) |
| `alembic.ini` + `migrations/` (`env.py`, `script.py.mako`, `versions/0001_initial_schema.py`) | `4` | **New G6 Files** (Step 5.6 Alembic migration framework) |
| `app/tests/` (`test_dashboard_api_g6.py`, `test_database_integration_g6.py`) | `2` | **New G6 Files** (Step 3.2 & Step 5.6 automated pytest suites) |
| `docs/research_extensions/g6_integration/` (prior to Step 8) | `147` | **New G6 Files** (Step 1–6 audit reports, specs, manifests, screenshots, telemetry JSONs; note `18` early G6 docs existed before `backup_20261209_174447`? Actually `56 - (39) = 17` early G6 docs were captured in `backup_20261209_174447`!) |
| **Total Untracked (Pre-Step 8)** | **`515`** | **`362`** pre-G6 Member 4 local files (`+ 17` early G6 docs in `backup_20261209_174447`) + **`6`** new G6 code/test/migration files + **`130`** subsequent G6 integration docs/evidence = **`515`** |

### 3.3 Relevant Ignored Files (`56` Entries Reported by `git status --ignored`)

- **Application Database:** `aquasense_dev.db` (`65,536` B, SHA-256 `2c93bb292171c4b4ec64c74fcf9eac75a922ea9df196701ee2b1334ad83899aa`, ignored via `*.db`).
- **Model Binaries (`*.joblib`):** `16` `rf_reference_a3.joblib` files under `models/extensions/stage08_9_recovery/` + `2` baseline `.joblib` files under `data/processed/ml_baseline/`.
- **Raw Data (`data/raw/`):** `34` files (`26` target-derived `Groundwater_2000..2025.tif` rasters excluded from ML predictors to prevent leakage, `2` groundwater CSVs, `1` `NASA_POWER_2000_2025.csv`, `5` Modality D placeholder `README.txt` files).
- **Frontend Build & Cache:** `dist/` (`2` stale pre-Step-4.3 Vite build files: `dist/index.html` `190,580` B and `dist/assets/hero_bg-CcFlX9ef.jpg`), `10` `node_modules/.vite/deps/*` cache files.
- **Environments, IDE & Test Caches:** `.venv/` (`18,362` files), `.idea/` (`6` files), `.pytest_cache/` (`5` files), and `21` `__pycache__/` folders (`84` `.pyc` files).

---

## 4. External Safety Backup & Baseline Reconciliation

### 4.1 Direct Disk Verification of `C:\Users\athar\OneDrive\Desktop\AquaSense_G6_SafetyBackups\`

1. **`backup_20261209_174447\` & `g6_step2a_safety_backup_manifest.json` (`2026-12-09T12:15:10+00:00`):**
   - Total manifest entries: **`395`** (`1,553,087,624` bytes across `src\extensions` [`16`], `data\processed\advanced_ml\extensions` [`226`], `models\extensions` [`96`], `docs\research_extensions` [`56`], `PROJECT_REPORT.md` [`1`]).
   - Direct SHA-256 check of backup files on disk: **`395 / 395` MATCH** (`0` mismatches, `0` missing, `0` extra files).
   - Direct SHA-256 check of current workspace files vs manifest: **`395 / 395` MATCH** (`0` mismatches, `0` missing). **100% of Member 4's local research extensions and models remain byte-for-byte intact.**
2. **`step5_6_backup\` (`5` flat-named pre-Step-5.6 files):**
   - `aquasense_dev.db` (`65,536` B, `2c93bb292171c4b4ec64c74fcf9eac75a922ea9df196701ee2b1334ad83899aa`): **EXACT MATCH** to current `aquasense_dev.db`.
   - `main.py` (`2,619` B, `b9ac2c31b924986c631ae87b6a0bd5e9adaa02c6b762705a918bc7afdc72e3f1`): **EXACT MATCH** to current `app/main.py` and CRLF `HEAD`.
   - `database.py` (`2,231` B, `f31028d6c409dda8173436226c09e0ef622135bc7b37c699c718bfaa0a0f12cb`): Matches CRLF `HEAD`; **MISMATCH** vs current `app/database/database.py` (`2,605` B) due to authorized Step 5.6 edit.
   - `models.py` (`3,124` B, `c055b679bbe5dd58e787398a471513f919d89ca86d5058f3fe99adc2a2e5d99c`): Matches CRLF `HEAD`; **MISMATCH** vs current `app/models/models.py` (`3,795` B) due to authorized Step 5.6 edit.
   - `requirements.txt` (`714` B, `654ec54baccd433b5875a720fb189ffd229aa5193be895a30ba56df5b82b9505`): Matches CRLF `HEAD`; **MISMATCH** vs current `requirements.txt` (`731` B) due to authorized Step 5.6 edit adding `alembic>=1.13.0`.
3. **Incremental Frontend Snapshots (`4` files):**
   - `index_html_pre_4_3_fix_backup.html` (`252,433` B, `ee372e14f4973034532d41bfbca263ac478831c3a12d08d22c6ef6bb58c73a3d`)
   - `index_html_pre_4_4_backup.html` (`239,166` B, `36879bd31986c9fd36875ad831171f79b37a4ef84d76a013d3c426ccf51dd76a`)
   - `index_html_pre_4_5_backup.html` (`294,800` B, `7e3aee6942edd4586bf371f66e9d0b9c8acf30c87f12a03d2ee7c354112bd5fe`)
   - `index_html_pre_def47_01_backup.html` (`319,007` B, `f928f7d36c35a438710bfb494d5a24331bee4e3e5bbb29f252b8d73fd4b60980`)
   - All `4` are intermediate post-Step-4.3 snapshots and mismatch current `index.html` (`323,959` B).

### 4.2 Reconciliation Against `g6_step6_8_review06_backup_baseline_resolution.csv` (`24` Rows)

Re-hashing all `24` files on disk confirms **`24 / 24` exact matches** against the `Current_SHA256` and `Current_Size_Bytes` recorded in `g6_step6_8_review06_backup_baseline_resolution.csv`:

| Category / Status | Count | Files |
| :--- | ---: | :--- |
| **Exact Baseline `MATCH`** | **8** | `aquasense_dev.db`, `app/main.py` (`step5_6_backup`), `task13_regime_reliability_summary.csv`, `task13_warm_cold_reliability_summary.csv`, `task12_metrics_by_conditioning_group.csv`, `task13_limitations_register.csv`, `task20_full_rankings.csv`, `task20_priority_selections.csv` (`backup_20261209_174447`) |
| **Authorized G6 `MISMATCH`** | **4** | `index.html` (pre-Step-4.3 `191,214` B / CRLF `HEAD` vs `323,959` B), `app/database/database.py` (`2,231` B vs `2,605` B), `app/models/models.py` (`3,124` B vs `3,795` B), `requirements.txt` (`714` B vs `731` B) |
| **`BASELINE_NOT_AVAILABLE` — Modified Without External Backup** | **2** | `app/routers/dashboard_api.py` (`4,850` B), `app/services/data_adapter.py` (`57,106` B) — pre-Step-3.2 LF blobs preserved in Git `HEAD` (`2,846` B / `38,833` B), unbacked up in `AquaSense_G6_SafetyBackups\` |
| **`BASELINE_NOT_AVAILABLE` — New G6 Files** | **10** | `alembic.ini`, `migrations/env.py`, `migrations/versions/0001_initial_schema.py`, `app/tests/test_dashboard_api_g6.py`, `app/tests/test_database_integration_g6.py`, and the `5` Step 6.8 reports (`g6_step6_8_final_acceptance_report.md`, `g6_step6_8_evidence_reconciliation.csv`, `g6_step6_8_final_defect_register.md`, `g6_step6_8_preservation_verification.md`, `g6_step6_8_reviewer_decision.md`) |

*(Note: `migrations/script.py.mako` [`592` B, SHA-256 `f19a902ea43cb1ea85523b9c27c5319039af6e724dcee8e23df34870a0e924d3`] is also a new Step 5.6 file tracked in `g6_step5_6_file_hash_manifest.csv` [`13` files] alongside the `24` `review06` entries.)*

---

## 5. Integrity Verdict & Repository Hygiene Notes

1. **Git & Baseline Integrity:** Verified intact. `HEAD` remains `a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20` on `main`, zero unexpected code mutations exist, all `395` Member 4 safety-backup files match disk `100%`, and zero protected files changed after Step 6 closure (`2026-12-11T11:32:43`).
2. **Hygiene Note (`node_modules/` in Git):** `node_modules/` was committed in `883b2a5`, causing `node_modules/.vite/deps/_metadata.json` and `package.json` to appear as modified tracked files (`M`). Untracking `node_modules/` (outside this read-only audit) is recommended before final repository archival.
3. **Uncommitted G6 & Member 4 Deliverables:** `515` files (plus Step 8 audit deliverables) remain untracked on disk, and `6` tracked files hold authorized uncommitted G6 changes. Any future commit/PR should preserve Member 4's extensions cleanly on a dedicated branch or integration commit without overwriting `main` blindly.
