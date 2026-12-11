# G6 Step 6.8 — Review 06: Original Backup Baseline Reconciliation Report

**Project:** AquaSense AI  
**Phase:** G6 Step 6.8 — Backup & Baseline Preservation Reconciliation (Strictly Read-Only on Project & Backup Files)  
**Source Manifest:** [g6_step6_8_review03_complete_preservation_manifest.csv](file:///c:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/g6_step6_8_review03_complete_preservation_manifest.csv) (`24` files)  
**Resolution Table:** [g6_step6_8_review06_backup_baseline_resolution.csv](file:///c:/Users/athar/OneDrive/Desktop/EDI%20Project/docs/research_extensions/g6_integration/g6_step6_8_review06_backup_baseline_resolution.csv)

---

## 1. Executive Summary

All `24` files listed in `g6_step6_8_review03_complete_preservation_manifest.csv` (`11` `Protected_App`, `4` `Module_A_Canonical`, `2` `Module_B_Canonical`, `2` `Test_Suite`, `5` `Step_6_8_Report`) were reconciled against:
1. `docs/research_extensions/g6_integration/g6_step2a_safety_backup_manifest.json` and `C:\Users\athar\OneDrive\Desktop\AquaSense_G6_SafetyBackups\backup_20261209_174447\` (`395` files).
2. `C:\Users\athar\OneDrive\Desktop\AquaSense_G6_SafetyBackups\step5_6_backup\` (`5` files).
3. `C:\Users\athar\OneDrive\Desktop\AquaSense_G6_SafetyBackups\index_html_pre_*.html` (`4` incremental frontend backups).
4. G6 manifests and audit specs under `docs/research_extensions/g6_integration/` (including `g6_step4_2_frontend_integration_specification.md`, `g6_step5_6_file_hash_manifest.csv`, `g6_step6_8_preservation_verification.md`, and `g6_step6_8_supplemental_preservation_manifest.csv`), corroborated with read-only Git `HEAD` (`a8bbf6dce68f85be7eb7c1e8ba32d3db64942e20`) checks for path provenance.

| `Hash_Match_Status` | Count | Breakdown by Category |
| :--- | ---: | :--- |
| **`MATCH`** | **8** | `2` `Protected_App` (`aquasense_dev.db`, `app/main.py`) + `4` `Module_A_Canonical` + `2` `Module_B_Canonical` |
| **`MISMATCH`** | **4** | `4` `Protected_App` (`index.html`, `app/database/database.py`, `app/models/models.py`, `requirements.txt`) — all authorized G6 integration modifications |
| **`BASELINE_NOT_AVAILABLE`** | **12** | `5` `Protected_App` (`app/routers/dashboard_api.py`, `app/services/data_adapter.py`, `alembic.ini`, `migrations/env.py`, `migrations/versions/0001_initial_schema.py`) + `2` `Test_Suite` + `5` `Step_6_8_Report` |
| **`AMBIGUOUS_BACKUP`** | **0** | None (all flat-named `step5_6_backup` files were unambiguously resolved by unique repo path + SHA-256 verification against CRLF Git `HEAD`) |
| **Total** | **24** | **100% reconciled** |

---

## 2. Backup & Manifest Schema Findings

### 2.1 `g6_step2a_safety_backup_manifest.json` & `backup_20261209_174447`
- **Timestamp:** `2026-12-09T12:15:10.652694+00:00`
- **Scope:** `395` files (`1,553,087,624` bytes, `0` mismatches): `src\extensions` (`16`), `data\processed\advanced_ml\extensions` (`226`), `models\extensions` (`96`), `docs\research_extensions` (`56`), and `PROJECT_REPORT.md` (`1`).
- **Path Convention & Schema:** `files[]` entries contain `rel_path` (Windows backslashes `\\`, e.g., `data\\processed\\advanced_ml\\extensions\\...`), `backup_path`, `bytes`, `sha256_orig`, `sha256_backup`, and `match`.
- **Reconciliation Impact:** Normalizing `\\` to `/` resolves all **`6 / 6` scientific artifacts** (`4` `Module_A_Canonical` + `2` `Module_B_Canonical`), which were missed by `review03`. Direct hashing of the backed-up files inside `backup_20261209_174447\` confirmed `6 / 6` exact `MATCH` against current workspace files.

### 2.2 `C:\Users\athar\OneDrive\Desktop\AquaSense_G6_SafetyBackups\step5_6_backup\`
Contains `5` files stored **flat** (without `app/` subdirectories):

| Backup File | Size (B) | LastWriteTime | SHA-256 | Resolved Workspace Path & Provenance | Status vs Current |
| :--- | ---: | :--- | :--- | :--- | :--- |
| `aquasense_dev.db` | 65,536 | `2026-10-01T00:48:37` | `2c93bb292171c4b4ec64c74fcf9eac75a922ea9df196701ee2b1334ad83899aa` | `aquasense_dev.db` (unique root file; matches `g6_step5_6_file_hash_manifest.csv`) | **`MATCH`** |
| `main.py` | 2,619 | `2026-10-02T10:45:04` | `b9ac2c31b924986c631ae87b6a0bd5e9adaa02c6b762705a918bc7afdc72e3f1` | `app/main.py` (unique `main.py` in repo; matches CRLF Git `HEAD` `a8bbf6d`) | **`MATCH`** |
| `database.py` | 2,231 | `2026-10-02T10:45:04` | `f31028d6c409dda8173436226c09e0ef622135bc7b37c699c718bfaa0a0f12cb` | `app/database/database.py` (unique `database.py` in repo; matches CRLF Git `HEAD`; modified in Step 5.6 to `2,605` B) | **`MISMATCH`** |
| `models.py` | 3,124 | `2026-10-01T00:00:24` | `c055b679bbe5dd58e787398a471513f919d89ca86d5058f3fe99adc2a2e5d99c` | `app/models/models.py` (unique `models.py` in repo; matches CRLF Git `HEAD`; modified in Step 5.6 to `3,795` B) | **`MISMATCH`** |
| `requirements.txt` | 714 | `2026-10-02T12:32:02` | `654ec54baccd433b5875a720fb189ffd229aa5193be895a30ba56df5b82b9505` | `requirements.txt` (unique root file; matches CRLF Git `HEAD`; modified in Step 5.6 to `731` B adding `alembic==1.20.1`) | **`MISMATCH`** |

### 2.3 `index.html` Baseline & `index_html_pre_*` Backups
- **Original Pre-Step-4.3 Baseline:** Recorded in `g6_step4_2_frontend_integration_specification.md` (Section 11) as `191,214` bytes, SHA-256 `96e58d8a059f24b400cad8151ecae08b3e905128eb11a77f2cb942754d8aa064` (exact CRLF equivalent of Git `HEAD:index.html` `187,322` B LF / `73811d5129e78ddc40aa3b2ad27431998a0df0dbc90754346d7932f13b090530`). Current `index.html` (`323,959` B, `301cd4bd4717445ca5948ef2eaf4836967a7e7ccf7634191896890e5be3ab73e`) is **`MISMATCH`** due to authorized Step 4.3, 4.4, 4.5, and `DEF-47-01` integrations.
- **External Incremental Snapshots in `AquaSense_G6_SafetyBackups\`:**
  - `index_html_pre_4_3_fix_backup.html`: `252,433` B (`2026-12-11 00:19:59`), SHA-256 `ee372e14f4973034532d41bfbca263ac478831c3a12d08d22c6ef6bb58c73a3d`
  - `index_html_pre_4_4_backup.html`: `239,166` B (`2026-12-11 00:36:13`), SHA-256 `36879bd31986c9fd36875ad831171f79b37a4ef84d76a013d3c426ccf51dd76a`
  - `index_html_pre_4_5_backup.html`: `294,800` B (`2026-12-11 00:52:40`), SHA-256 `7e3aee6942edd4586bf371f66e9d0b9c8acf30c87f12a03d2ee7c354112bd5fe`
  - `index_html_pre_def47_01_backup.html`: `319,007` B (`2026-12-11 00:58:59`), SHA-256 `f928f7d36c35a438710bfb494d5a24331bee4e3e5bbb29f252b8d73fd4b60980`
  - All four are intermediate post-Step-4.3 snapshots (none is the original `191,214` B baseline) and all four also mismatch current `index.html`.

---

## 3. Why `BASELINE_NOT_AVAILABLE` Applies to 12 Files

1. **Modified in Step 3.2 without external backup or pre-edit manifest (`2` files):**
   - `app/routers/dashboard_api.py` (current `4,850` B, `32ce3bb4...`) and `app/services/data_adapter.py` (current `57,106` B, `0204b07d...`) are absent from `backup_20261209_174447` and `step5_6_backup`. All G6 reports (`g6_step3_2_backend_implementation_report.md`, `g6_step4_2_frontend_integration_specification.md`, `g6_step5_6_file_hash_manifest.csv`, `g6_step6_8_preservation_verification.md`) record only their post-Step-3.2 (current) hashes. (For reference only, Git `HEAD` `a8bbf6d` holds their pre-Step-3.2 LF blobs: `2,846` B / `a188f53c6074584aebbe12fcbabe14b3cc29b8a69da55f620f44907169cd3682` for `dashboard_api.py`, and `38,833` B / `82d0665da271c0bd249812214bd7d6d8d2a5815250dc11848d9db9596ea6fbc9` for `data_adapter.py`.)
2. **Newly created during G6 (`10` files):**
   - Step 5.6 Alembic artifacts (`3`): `alembic.ini`, `migrations/env.py`, `migrations/versions/0001_initial_schema.py`.
   - Step 3.2 & Step 5.6 test suites (`2`): `app/tests/test_dashboard_api_g6.py`, `app/tests/test_database_integration_g6.py`.
   - Step 6.8 reports (`5`): `g6_step6_8_final_acceptance_report.md`, `g6_step6_8_evidence_reconciliation.csv`, `g6_step6_8_final_defect_register.md`, `g6_step6_8_preservation_verification.md`, `g6_step6_8_reviewer_decision.md`.
   - Because these `10` files did not exist before G6, only their post-creation/current hashes appear in G6 manifests (`g6_step5_6_file_hash_manifest.csv`, `g6_step6_8_supplemental_preservation_manifest.csv`), which cannot be treated as prior baselines.

---

## 4. Clarification of Prior Step 6.8 Preservation Claims & Manifest Typo

1. **Step 6.8 `11/11 MATCH` vs Original Baselines:** `g6_step6_8_preservation_verification.md` verified all `11` `Protected_App` files against `g6_step5_6_file_hash_manifest.csv` (a **post-Step-5.6** checkpoint confirming zero modifications during Step 6), not against original pre-G6 baselines. Reconciling against actual pre-edit baselines yields `2` `MATCH`, `4` `MISMATCH` (authorized G6 integration edits), and `5` `BASELINE_NOT_AVAILABLE` across the `11` `Protected_App` files.
2. **Hash Truncation Typo in `review03` & `supplemental_preservation_manifest.csv`:** Both `g6_step6_8_review03_complete_preservation_manifest.csv` (row 22) and `g6_step6_8_supplemental_preservation_manifest.csv` (row 11) recorded `g6_step6_8_evidence_reconciliation.csv` (`1,857` B) with a `63`-character truncated SHA-256 (`6139fbb414645216a034b6acb714864ba5b9b4e354ace89f1390b671f98494b`). The actual 64-character SHA-256 on disk is `6139fbb414645216a034b6acb714864ba5b9b4e354ace89f1390b671f98494b9` (corrected in `g6_step6_8_review06_backup_baseline_resolution.csv`).
