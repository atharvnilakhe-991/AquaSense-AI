# Module B — Task 18: Stalest-First Selection

## 1. Implementation Summary
- **Script**: `src/extensions/module_b_monitoring/task18_stalest_first.py`
- **Source Dataset**: `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv` (`3,844 × 31`, `170` wells, SHA-256 `28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20`).
- **Staleness Formula**: `Staleness_At_td = (t_d - max(DateMsr < t_d)).days`.
- **Tie-Breaking**: `Staleness_At_td` descending, then `CSD_ID` ascending.
- **Dimensions**: `3` regimes × `6` dates (`2018-01-01` .. `2023-01-01`) × `3` budgets (`K = 16, 32, 48`) = `54` combinations, `1,728` selected-well records (`161/162` eligible wells per date).

## 2. Validation & Preservation (`15/15` PASS)
All `15` executable validation tests in `task18_reproducibility_tests.csv` passed (`15/15`), confirming strict `< t_d` eligibility, descending staleness order, nested budget consistency (`K=16 ⊂ K=32 ⊂ K=48`), duplicate `(CSD_ID, DateMsr)` preservation (`36` rows), and deterministic reproducibility.

## 3. Overall Verdict
- **PASS WITH LIMITATIONS** (shared `161/162` eligible-well pool across all 3 regime labels per Tasks 15–17 contract) — Ready for **Task 19** upon explicit authorization.
