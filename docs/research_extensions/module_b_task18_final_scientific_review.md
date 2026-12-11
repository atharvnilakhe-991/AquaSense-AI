# Module B — Task 18: Final Scientific Verification (Read-Only)

## 1. Independent Staleness & Ranking Verification
- **Implementation**: `src/extensions/module_b_monitoring/task18_stalest_first.py` (`build_rankings`, lines `34–69`).
- **Staleness Formula**: `Staleness_At_td = (t_d - max(DateMsr < t_d)).days`, strictly `< t_d`.
- **Independent Reconstruction**: All `6` decision dates (`2018-01-01` .. `2023-01-01`) independently reconstructed and compared against `task18_full_rankings.csv` (`2,907` rows = `3 × (161×3 + 162×3)`): **`0` mismatches** (`INDEP_RANK_MISMATCHES: 0`).
- **Tie-Breaking**: `Staleness_At_td DESC, CSD_ID ASC` verified deterministic across all dates and regimes.

## 2. Selection Counts, Nested Budgets & Regime Contract
- **Dimensions**: `3` regimes × `6` dates × `3` budgets (`K = 16, 32, 48`) = `54` combinations, `1,728` selected-well records (`6 × 3 × (16+32+48)`).
- **Nested Budgets**: `K=16 ⊂ K=32 ⊂ K=48` verified for all `18` `(Regime, Decision_Date)` pairs.
- **Regime Contract**: Identical `161/162` eligible-well pools across all `3` regime labels per Tasks 15–17 contract (documented as a limitation).

## 3. Duplicate Handling, Leakage & Reproducibility Tests (`15/15` PASS)
- `18` duplicate `(CSD_ID, DateMsr)` pairs (`36` rows) preserved in `task18_duplicate_handling_audit.csv` without averaging `WatLevel`.
- Ranking uses only `CSD_ID` and `DateMsr < t_d` (no `WatLevel`, `Absolute_Error`, `Prior_Obs_Count_At_td`, or Task 16 scores).
- All `15` executable assertions in `task18_reproducibility_tests.csv` are genuine programmatic checks (`0` hard-coded `True` literals) and passed (`15/15`).

## 4. Manifest & Preservation
- `task18_manifest.json` (`0ba4d69211db4d80fb60a01de690f6568ae3f0cf40da5d549749e08f4ce35f37`): `9/9` files verified (`T18_MANIFEST_9_OF_9: True`).
- Module A (`MA1=True`, `MA2=True`), source dataset (`SRC=True`), and Tasks 14–17 remain unchanged.

## 5. Final Verdict
- **VERIFIED — PASS WITH LIMITATIONS** (shared `161/162` eligible-well pool across all `3` regime labels per Tasks 15–17 contract) — Ready for **Task 19** upon explicit authorization.
