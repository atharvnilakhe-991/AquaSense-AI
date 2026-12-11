# Phase 1, Module A — Task 5: Independent Final Verification Report

**Audit Date**: 2026-12-07  
**Outcome**: **PASS**  
**Scope**: Independent read-only audit of `src/extensions/module_a_reliability/task05_staleness_analysis.py`, `data/processed/advanced_ml/extensions/module_a_reliability/task05_staleness_analysis/`, and `docs/research_extensions/module_a_task05_staleness_analysis.md` against the three Grade A Stage `08.9` interval files.

---

## 1. Audit Scope and Verification Methodology

This verification was conducted strictly read-only without training models, re-running baseline scripts, regenerating predictions, reconstructing `D_cal` residuals, or modifying any frozen baseline artifact. All numerical checks were performed independently in memory via `.venv\Scripts\python.exe` directly against the three persisted Grade A Stage `08.9` interval CSVs and compared cell-by-cell against the generated Task 5 CSV outputs and `manifest.json`.

---

## 2. Project Structure Verification

- **Analysis Script**: `src/extensions/module_a_reliability/task05_staleness_analysis.py` — **Present** (`630` lines).
- **Documentation**: `docs/research_extensions/module_a_task05_staleness_analysis.md` — **Present** (`142` lines).
- **Generated Outputs (`data/processed/advanced_ml/extensions/module_a_reliability/task05_staleness_analysis/`)**: All **9** expected files are present, with zero missing, unexpected, or duplicate files:
  1. `staleness_distribution_summary.csv` (`775` B)
  2. `staleness_error_by_bin.csv` (`3,930` B)
  3. `staleness_uncertainty_by_bin.csv` (`5,709` B)
  4. `staleness_spearman_correlations.csv` (`2,140` B)
  5. `staleness_spearman_by_split.csv` (`5,761` B)
  6. `fig1_staleness_distribution.png` (`176,762` B)
  7. `fig2_error_vs_staleness_bins.png` (`262,637` B)
  8. `fig3_uncertainty_coverage_vs_staleness.png` (`346,631` B)
  9. `manifest.json` (`4,777` B)

---

## 3. Original Input Integrity

All three Grade A Stage `08.9` input files were independently hashed and inspected:

| Regime | Relative Path | Rows | Warm / Cold | `POC==0` | `Cold NaN` / `Warm NaN` | SHA-256 Match |
|---|---|---:|---:|---:|---:| :---: |
| **Temporal** | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_temporal.csv` | `188` | `180` / `8` | `8` | `8` / `0` | **PASS** (`a25ba4c7...81548dff`) |
| **Repeated** | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_repeated.csv` | `7,788` | `7,448` / `340` | `340` | `340` / `0` | **PASS** (`4d96b4f5...c7a5a2ba4`) |
| **Spatial** | `data/processed/advanced_ml/uncertainty/intervals/prediction_intervals_spatial.csv` | `3,844` | `3,674` / `170` | `170` | `170` / `0` | **PASS** (`ea5743f7...93e9b67b5`) |

---

## 4. Script Implementation Audit

Full inspection of `src/extensions/module_a_reliability/task05_staleness_analysis.py` (`L1–630`) confirmed:
- **A. Warm/Cold Classification (`L123–147`)**: Asserts `Cold_Start` has `Days_Since_Previous` all `NaN` and `Warm_Start` has zero `NaN`s; zero unassigned rows.
- **B. Staleness Bins (`L57–63`, `L135–143`)**: Exact boundaries `<=180d`, `(180, 365.25]d`, `(365.25, 730.5]d`, `(730.5, 1095.75]d`, `>1095.75d`, plus `Cold_Start (NaN)`. Boundary observations at `180.0` (`Temporal=0`, `Repeated=46`, `Spatial=26`; `0` at `365.25`, `730.5`, `1095.75`) are cleanly assigned to `<=180d`.
- **C. Prediction Error Calculations (`L186–216`)**: `MAE`, `RMSE`, `MedAE`, `P90_AE`, `P95_AE`, `Error_Std` (`ddof=1` on `Predicted_WatLevel - Observed_WatLevel`), and `Abs_Error_Std` (`ddof=1`) are computed accurately with `n == 0` / `n <= 1` guards.
- **D. Prediction Interval Calculations (`L219–257`)**: Independent bound checks (`Lower <= Observed_WatLevel <= Upper`) across all `11,820` rows yielded `0` mismatches against persisted `Covered_90`, `Covered_95`, `CQR_Covered_90`, and `CQR_Covered_95` booleans (`cov_diffs = (0, 0, 0, 0)`).

---

## 5. Independent Calculation Results

An independent in-memory Python verification script recalculated distribution statistics, bin-level error metrics, CQR/conformal widths and empirical coverage, and Spearman correlations directly from the 3 input CSVs and compared them against the generated CSVs:
- **Total Comparisons Performed**: **`369`**
- **Exact Matches (`<= 1e-12`)**: **`369 / 369`**
- **Maximum Absolute Numerical Difference**: **`4.086e-14`** (floating-point rounding only)
- **Discrepancies**: **None**

---

## 6. Statistical Methodology Verification

- Temporal (`188`), Repeated (`7,788`), and Spatial (`3,844`) are analyzed strictly separately (never pooled as `11,820` independent observations).
- Repeated-seed (`10` seeds) and spatial-fold (`5` clusters) dependence is explicitly acknowledged; per-seed and per-cluster Spearman ranges are computed in `staleness_spearman_by_split.csv`.
- Low-sample groups (`n < 30`) are flagged (`Low_Sample_Flag = True`).

---

## 7. Data Leakage Assessment

- `Absolute_Error` and `Observed_WatLevel` are used exclusively for outcome evaluation, never to construct staleness bins or explanatory variables.
- No missing `Model` identifier is inferred, and no Grade B, C, or D artifact is introduced.

---

## 8. Documentation Consistency

Full inspection of `docs/research_extensions/module_a_task05_staleness_analysis.md` (`L1–142`) confirmed:
- Pooled Repeated and Spatial Spearman correlations are explicitly labeled **descriptive only**, with conventional pooled $p$-values excluded as inferential evidence.
- Per-seed (`[-0.1157, +0.0706]`) and per-cluster (`[-0.0622, +0.0535]`) correlation ranges match `staleness_spearman_correlations.csv`.
- `Warm_Start` vs. `Cold_Start` differences are framed as **descriptive cohort differences** (not causal).
- Staleness alone is not claimed sufficient; `Task 6` is scoped strictly to analyzing `Previous_Observation_Count` against prediction errors and uncertainty.

---

## 9. Output Manifest Verification

All **8** generated output files (5 CSVs + 3 PNGs) listed in `manifest.json` were independently hashed on disk: **`8 / 8` SHA-256 hashes match (`MANIFEST_OK = True`)**. No original Grade A input is listed as a generated output.

---

## 10. Git Workspace and Frozen Baseline Integrity

- `git status --short` and `git diff --stat` confirm **zero** frozen baseline files (`src/01`–`08_10*`, `ml/`, `data/processed/advanced_ml/uncertainty/`, etc.) were modified.
- Pre-existing workspace state (`?? PROJECT_REPORT.md`, `M node_modules/.vite/deps/_metadata.json`, `M node_modules/.vite/deps/package.json`) remains untouched.
- Task 5 additions are isolated to `src/extensions/module_a_reliability/`, `data/processed/advanced_ml/extensions/module_a_reliability/task05_staleness_analysis/`, and `docs/research_extensions/`.

---

## 11. Discrepancies and Unresolved Concerns

None.

---

## 12. Final Recommendation

**PASS** — All structural, cryptographic, computational, statistical, leakage, and documentation checks passed. Phase 1 — Module A — Task 5 is ready for approval. Do not begin Task 6 until explicit approval is granted.

---

## 13. Evidence Clarification Audit

### 13.1 Explanation of Earlier Verification Runs
1. **Run 1 (Exit Code 1)**: Inline `.venv\Scripts\python.exe -c "..."` failed at `File "<string>", line 120` with `SyntaxError: unterminated string literal (detected at line 120)` due to PowerShell double-quote escaping on `man["outputs"]`. **Cause**: verification-script quoting defect (not an implementation defect).
2. **Run 2 (Exit Code 1)**: Same inline script fixed quoting, verified all 3 input SHA-256s, row/Warm/Cold counts, `cov_diffs=(0,0,0,0)`, and boundary counts, then failed at line 112 with `AttributeError: 'list' object has no attribute 'items'` because `manifest.json["outputs"]` is a JSON list of dicts rather than a dict. **Cause**: verification-script schema assumption (not an implementation defect).
3. **Run 3 (Exit Code 0)**: Updated `manifest.json` iteration to `for item in outs: sha256(root/item['relative_path']) == item['sha256']`; completed cleanly with `COMPARISONS=369, EXACT_MATCHES=369, MAX_ABS_DIFF=4.086e-14, MANIFEST_OK=True, MANIFEST_COUNT=8`.
4. **Follow-up Per-Split Spearman Check (Exit Code 0)**: Independently verified all `80` rows of `staleness_spearman_by_split.csv` (`SPLIT_SPEARMAN_CMPS=80, MAX_DIFF=9.714e-17`).

### 13.2 Complete 369-Comparison Breakdown (+ 80 Per-Split Spearman)

| Group | CSV Verified | Metrics Independently Recalculated | Comparisons | Max Abs Diff | Result |
|---|---|---|---:|---:| :---: |
| **Staleness Distribution** | `staleness_distribution_summary.csv` (3 rows: Temporal, Repeated, Spatial) | `Days_Mean`, `Days_Median`, `Days_Std` (`ddof=1`), `Days_Min`, `Days_Max`, `P5`, `P10`, `P25`, `P50`, `P75`, `P90`, `P95`, `P99` (13 stats x 3 regimes) | `39` | `<= 4.086e-14` | **PASS** |
| **Error Metrics by Bin** | `staleness_error_by_bin.csv` (21 rows: 3 regimes x 7 cohorts/bins) | `n`, `MAE`, `RMSE`, `MedAE`, `P90_AE`, `P95_AE`, `Error_Std` (`ddof=1`) (7 stats x 21 rows) | `147` | `<= 4.086e-14` | **PASS** |
| **Uncertainty & Coverage by Bin** | `staleness_uncertainty_by_bin.csv` (21 rows: 3 regimes x 7 cohorts/bins) | `CQR_Width_90_Mean`, `CQR_Width_95_Mean`, `Conformal_Width_90_Mean`, `Conformal_Width_95_Mean`, `CQR_PICP_90`, `CQR_PICP_95`, `Conformal_PICP_90`, `Conformal_PICP_95` (8 stats x 21 rows) | `168` | `<= 4.086e-14` | **PASS** |
| **Regime Spearman** | `staleness_spearman_correlations.csv` (15 rows: 3 regimes x 5 targets) | `Spearman_Rho` on `Warm_Start` rows (1 stat x 15 rows) | `15` | `<= 4.086e-14` | **PASS** |
| **Total (Run 3)** | **4 CSVs** | **All 369 cells** | **`369`** | **`4.086e-14`** | **PASS** |
| **Per-Split Spearman** | `staleness_spearman_by_split.csv` (80 rows: 16 splits x 5 targets) | `Spearman_Rho` per `Split_ID` (10 seeds + 5 clusters + 1 temporal) | `80` | `9.714e-17` | **PASS** |

- **`cov_diffs = (0, 0, 0, 0)`**: Independently checked `(Observed_WatLevel >= Lower) & (Observed_WatLevel <= Upper)` against persisted `Covered_90`, `Covered_95`, `CQR_Covered_90`, `CQR_Covered_95` across all `11,820` rows (`188 + 7,788 + 3,844`), confirming `0` discrepancies. Empirical coverage in `staleness_uncertainty_by_bin.csv` was recalculated directly from the lower/upper bounds and `Observed_WatLevel`.
- **Items checked by code inspection rather than the 369-cell loop**: `Low_Sample_Flag` (`n < 30`), `n_unique_wells`, `Abs_Error_Std`, and median interval widths (`*_Median`) were verified by direct code inspection of `task05_staleness_analysis.py` (`L207–215, L243–252`).

### 13.3 Untracked & Modified Git Files Audit
- **Pre-existing (Not Task 5)**: `M node_modules/.vite/deps/_metadata.json`, `M node_modules/.vite/deps/package.json`, `?? PROJECT_REPORT.md`, `?? docs/research_extensions/G0_task{1,2,3,4}_*.md`.
- **Newly Created During Task 5**:
  - `src/extensions/module_a_reliability/task05_staleness_analysis.py` (Python script)
  - `data/processed/advanced_ml/extensions/module_a_reliability/task05_staleness_analysis/{staleness_distribution_summary.csv, staleness_error_by_bin.csv, staleness_uncertainty_by_bin.csv, staleness_spearman_correlations.csv, staleness_spearman_by_split.csv, fig1_staleness_distribution.png, fig2_error_vs_staleness_bins.png, fig3_uncertainty_coverage_vs_staleness.png, manifest.json}` (9 files: 5 CSVs, 3 PNGs, 1 JSON manifest)
  - `docs/research_extensions/module_a_task05_staleness_analysis.md` (Task 5 report)
  - `docs/research_extensions/module_a_task05_final_verification.md` (this verification report)
- **Frozen Baseline Protection**: `git diff --name-status` shows zero modifications to `src/01`–`08_10*`, `ml/`, `data/processed/advanced_ml/uncertainty/`, `models/`, or any existing baseline dataset/config/script; all 3 Grade A input CSV SHA-256s match identically.
