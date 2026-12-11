# G6 Pre-Push Read-Only Git LFS Feasibility Audit Report

**Project:** AquaSense AI — Groundwater Reliability, Prediction and Monitoring Intelligence System  
**Scope:** Strictly read-only Git LFS feasibility audit for the `16` excluded `.joblib` recovery models under `models/extensions/stage08_9_recovery/`  
**Repository Root:** `C:\Users\athar\OneDrive\Desktop\EDI Project`  
**Remote (`origin`):** `https://github.com/atharvnilakhe-991/AquaSense-AI.git`  
**Baseline `HEAD`:** `a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20` (`main`)  
**Companion Manifest:** [`g6_git_lfs_model_manifest.csv`](file:///C:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/g6_git_lfs_model_manifest.csv) (`16` rows)

---

## 1. Git LFS Installation Status (`Check 1`)

- **Installed:** Yes
- **Exact Version (`git lfs version`):** `git-lfs/3.7.1 (GitHub; windows amd64; go 1.25.1; git b84b3384)`
- **Git Version (`git lfs env`):** `git version 2.55.0.windows.5`

---

## 2. Repository-Level Git LFS Initialization (`Check 2`)

Git LFS is **not initialized** inside this repository's `.git` metadata or hooks:

- **`.git/hooks/`:** Contains only the `14` default `.sample` hook templates (`applypatch-msg.sample`, `commit-msg.sample`, `fsmonitor-watchman.sample`, `post-update.sample`, `pre-applypatch.sample`, `pre-commit.sample`, `pre-merge-commit.sample`, `pre-push.sample`, `pre-rebase.sample`, `pre-receive.sample`, `prepare-commit-msg.sample`, `push-to-checkout.sample`, `sendemail-validate.sample`, `update.sample`). **Zero active LFS hooks** (`pre-push`, `post-checkout`, `post-commit`, `post-merge`) are installed.
- **`.git/lfs/`:** Does **not** exist.
- **`.gitattributes`:** Does **not** exist in the working tree or on any inspected remote branch (`origin/main`, `origin/ml-training`, `origin/backup-member4-before-final-integration`, `origin/amdfe`, `origin/backend`, `origin/frontend`).
- **`git config --local --list`:** Contains **0** `filter.lfs.*` or `lfs.*` entries. (Global/system `git config` defines `filter.lfs.process = "git-lfs filter-process"`, `filter.lfs.smudge = "git-lfs smudge -- %f"`, and `filter.lfs.clean = "git-lfs clean -- %f"`, as shown by `git lfs env`, but repository-level hooks and tracking rules are absent.)

---

## 3. Current Git LFS Tracking & `.gitignore` Configuration (`Check 3`)

- **`git lfs track`:** Returns empty (`0` tracked LFS patterns).
- **`git lfs env`:**
  - `Endpoint=https://github.com/atharvnilakhe-991/AquaSense-AI.git/info/lfs (auth=none)`
  - `AccessDownload=none`, `AccessUpload=none`
  - `LfsStorageDir=C:\Users\athar\OneDrive\Desktop\EDI Project\.git\lfs` (directory not yet created)
- **`.gitignore`:** Line `18` explicitly ignores `*.joblib`, preventing all `16` `stage08_9_recovery` `.joblib` files (and `2` `data/processed/ml_baseline/*.joblib` files) from being staged in Git unless `.gitignore` is modified and `.gitattributes` LFS tracking rules are configured.

---

## 4. Combined Size & Threshold Breakdown of the 16 `.joblib` Recovery Models (`Check 4` & `Check 5`)

All `16` `.joblib` files under `models/extensions/stage08_9_recovery/` (`rf_reference_a3.joblib` across `10` `repeated_grouped_well` seeds, `5` `spatial_cluster` folds, and `1` `temporal_holdout` split) were hashed and sized on disk; full per-file rows are recorded in [`g6_git_lfs_model_manifest.csv`](file:///C:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/g6_git_lfs_model_manifest.csv):

| Metric | Exact Value |
| :--- | :--- |
| **File Count** | `16` `.joblib` files |
| **Combined Size (Bytes)** | `1,428,585,504` B |
| **Combined Size (MiB)** | `1,362.4053` MiB (`~1,428.59` MB decimal) |
| **Combined Size (GiB)** | `1.330474` GiB |
| **Smallest File** | `spatial_cluster/Cluster_3/rf_reference_a3.joblib` — `83,702,913` B (`79.8253` MiB) |
| **Largest File (`>100 MB` & `>100 MiB`)** | `temporal_holdout/Temporal_2023_2024/rf_reference_a3.joblib` — `116,417,121` B (`111.0240` MiB) |
| **Files Exceeding `100 MB` / `100 MiB`** | `1` (`temporal_holdout/Temporal_2023_2024/rf_reference_a3.joblib`) |
| **Files `50–100 MB` (`79.83–86.84 MiB`)** | `15` (`repeated_grouped_well/Seed_*` [`10`] + `spatial_cluster/Cluster_*` [`5`]) |

*(Note: All `80` `xgb_point_a3.ubj` files in the same `stage08_9_recovery` tree are `<= 1,763,443` B [`1.68` MiB] each and total `61,199,216` B [`58.36` MiB], so they do not exceed GitHub's `50 MB`/`100 MB` file limits.)*

---

## 5. GitHub Repo / Account LFS Quota Check (`Check 6`)

- **Tooling Availability (`gh auth status`):** The GitHub CLI (`gh`) is **not installed** on `PATH` or in standard Windows install directories (`C:\Program Files\GitHub CLI\gh.exe` and `%LOCALAPPDATA%\Programs\GitHub CLI\gh.exe` both absent).
- **Authenticated Quota / Billing Inspection (`gh api /user`, billing/LFS endpoints):** **Unavailable / Inaccessible** without `gh` CLI or authenticated API tooling. No credentials or tokens were queried or printed.
- **Explicit Finding:** Account plan tier, existing LFS storage consumption across `atharvnilakhe-991`, remaining LFS storage/bandwidth quota, and presence of LFS data packs **cannot be verified** in this read-only audit and are **not guessed**.

---

## 6. Remote LFS Object Existence Probe (`Check 8`)

Two read-only remote checks were performed against `origin` (`https://github.com/atharvnilakhe-991/AquaSense-AI.git`):

1. **Remote Branch Tree Inspection:** `git ls-tree -r --name-only` across `origin/main`, `origin/ml-training`, `origin/backup-member4-before-final-integration`, `origin/amdfe`, `origin/backend`, and `origin/frontend` found **0** `.gitattributes` or `.joblib` entries.
2. **Read-Only LFS Batch API (`operation: "download"`) Probe:** Sent an unauthenticated `POST` to `https://github.com/atharvnilakhe-991/AquaSense-AI.git/info/lfs/objects/batch` with all `16` SHA-256 OIDs and exact byte sizes (`NO` upload requested). The server responded `HTTP 200` and returned **`NOT_FOUND_REMOTE (code 404: Object does not exist on the server)` for `16 / 16` OIDs**.
   - **Result:** `0 / 16` recovery `.joblib` objects exist on the remote LFS server.

---

## 7. Upload Feasibility Assessment (`Check 7`)

- **Per-File Size Feasibility:** Under GitHub LFS, the `116,417,121` B (`111.0240` MiB) `temporal_holdout/Temporal_2023_2024/rf_reference_a3.joblib` file and the `15` `79.83–86.84 MiB` `.joblib` files cannot be pushed as regular Git blobs (`111.02` MiB violates GitHub's `100 MiB` / `100 MB` regular-file rejection threshold, and all `16` trigger the `50 MiB` warning), whereas all `16` individually fit within GitHub LFS per-file limits (multi-GB).
- **Configuration Blocker:** Git LFS is **not configured** in this repository (`.gitattributes` absent, `.git/hooks/` lacks `pre-push` and LFS hooks, `.git/lfs/` absent, `git lfs track` empty, and `.gitignore` still ignores `*.joblib`).
- **Quota Risk / Unknown:** Uploading all `16` objects requires **`1,428,585,504` B (`1.330474` GiB)** of fresh remote LFS storage (`0 / 16` objects are currently cached remotely). Because `gh` CLI is absent, the `atharvnilakhe-991` account's LFS storage/bandwidth quota could not be verified; if the account is on a standard `1 GiB` free LFS storage tier without additional data packs, a `1.3305 GiB` upload would exceed quota.
- **Recommended Posture (Outside This Read-Only Audit):** Keep `*.joblib` excluded in `.gitignore` for the standard Git release branch unless the repository owner explicitly confirms sufficient GitHub LFS quota/billing and authorizes configuring `.gitattributes` + local LFS hooks.

---

## 8. Integrity Verification (`Check 9`)

- **`git rev-parse HEAD`:** Unchanged at `a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20` (`main`).
- **`aquasense_dev.db` (`65,536` B):** SHA-256 unchanged at `2c93bb292171c4b4ec64c74fcf9eac75a922ea9df196701ee2b1334ad83899aa`.
- **`.gitignore` / `.gitattributes` / Working Tree / External Backups:** Unmodified (`0` existing files altered, `0` LFS objects staged or uploaded, `0` branches created/switched). Only the two requested audit deliverables (`g6_git_lfs_model_manifest.csv` and `g6_git_lfs_feasibility_report.md`) were added under `docs/research_extensions/g6_integration/`.

---

## 9. Conclusion

**LFS NOT CONFIGURED**
