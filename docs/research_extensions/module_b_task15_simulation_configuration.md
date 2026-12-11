# Module B — Task 15 (G3): Eligible Wells, Decision Cutoffs, and Visit Budgets

## 1. Source Data Verification
- **Dataset**: `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv`
- **SHA-256**: `28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20` (**MATCH**)
- **Dimensions**: `3,844` rows, `31` columns, `170` unique wells (`2000-04-04` to `2024-05-01`), `18` duplicate `(CSD_ID, DateMsr)` pairs (`36` rows).

## 2. Final Experimental Configuration
| Parameter | Final Value | Scientific Rationale |
| :--- | :--- | :--- |
| Decision-date schedule | Annual Jan-01 (non-overlapping) | Matches `338.5d` median inter-obs gap; `0` window overlap |
| Decision-date list | `2018-01-01` .. `2023-01-01` (`6` dates) | `161–162` eligible wells, `52.5%–79.5%` evaluability |
| Eligibility rule | `>= 1` valid observation strictly before `t_d` | Strictly decision-time; no future leakage |
| Outcome window `W` | `365` days: `(t_d, t_d + 365d]` | `75th` percentile inter-obs gap = `365.0` days |
| Visit budgets `K_d` | `10%, 20%, 30%` of eligible wells (`16, 32, 48`) | Proportional capacity without exceeding `n_eligible` |
| Decision unit | `(CSD_ID, DateMsr)` unique well-date | `1` well consumes at most `1` budget slot per `t_d` |
| Duplicate outcome-counting rule | `1` well-visit capture per `(CSD_ID, DateMsr)`; preserve both `Row_Seq`s; no `WatLevel` averaging | Prevents double-counting while preserving full traceability |
| Random baseline seed policy | `30` reproducible seeds (`42..71`) | Captures random-selection distribution |
| Widest-Interval feasibility | **NOT YET FEASIBLE** (excluded for `2018–2022` `t_d`) | No pre-`t_d` Module A intervals for `2018–2022` without retraining |

## 3. Final Verdicts
- **Source-data integrity / Decision-date feasibility / Eligibility-rule / Outcome-window / Budget / Duplicate-counting / Regime-specific / Leakage prevention / Reproducibility**: **PASS**
- **Historical interval availability**: **NOT YET FEASIBLE** (Widest-Interval excluded for `2018–2022` `t_d`)
- **Task 15 closure readiness & Task 16 readiness**: **PASS WITH LIMITATIONS** — Ready to proceed to **Task 16** upon explicit authorization.
