# Module B — Task 14 (G3): Retrospective Open-Loop Monitoring Simulation Design

## 1. Objective & Scope
Task 14 establishes the **retrospective, open-loop monitoring simulation design** for Module B (Gate G3). It defines the 8-layer simulation architecture, four strategy interfaces (`Random`, `Stalest-First`, `Widest-Interval`, `AquaSense Priority`), decision-time information contract, outcome metrics, regime separation, and leakage controls. **No strategies are implemented or executed in Task 14.**

## 2. Source Data Feasibility
- **Dataset**: `data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv`
- **SHA-256**: `28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20` (**MATCH**)
- **Dimensions**: `3,844` rows, `31` columns, `170` wells (`2000-04-04` to `2024-05-01`).
- **Duplicate `(CSD_ID, DateMsr)`**: `18` pairs (`36` rows); original `Row_Seq` identifiers will be preserved.

## 3. Simulation Architecture (8 Layers)
1. **Historical Observation Layer**: Source observations (`3,844` rows, `170` wells).
2. **Decision-Date Layer**: Historical cutoffs `t_d` (finalized in Task 15).
3. **Eligibility Layer**: Common eligible well pool at `t_d` (finalized in Task 15).
4. **Decision-Time Feature Layer**: Strictly pre-`t_d` features (`Days_Since_Previous`, `Previous_Observation_Count`, pre-`t_d` conformal interval width). Future `Observed_WatLevel` and `Absolute_Error` are strictly prohibited.
5. **Monitoring Strategy Layer**: `Random`, `Stalest-First`, `Widest-Interval`, `AquaSense Priority` (finalized in Task 16, implemented in Tasks 17–20).
6. **Monitoring Budget Layer**: Capacity `K_d` per decision date (finalized in Task 15).
7. **Historical Outcome Evaluation Layer**: Evaluates selected wells on subsequent historical observations in `(t_d, t_d + W]`.
8. **Comparison & Reporting Layer**: Regime-separated evaluation (`Temporal_Holdout` 188, `Repeated_Grouped_Well` 7,788, `Spatial_Cluster` 3,844).

## 4. Statistical & Scientific Limitations
- Retrospective open-loop simulation cannot alter historical schedules or prove causal operational error reduction.
- Repeated observations within wells and spatial clusters are dependent; naive row-level significance tests are prohibited.
- Historical observation availability is non-random (monitoring-selection bias).

## 5. Open Decisions Deferred to Tasks 15–16
- **Task 15**: Exact decision dates `t_d`, outcome window `W`, eligibility rules, visit budgets `K_d`, and random seeds.
- **Task 16**: Final AquaSense priority scoring formula and weights.

## 6. Completion Verdicts
1. **Simulation architecture**: **PASS**
2. **Four strategy definitions**: **PASS**
3. **Decision-time feature contract**: **PASS**
4. **Outcome metric validity**: **PASS WITH LIMITATIONS** (subject to historical sampling bias)
5. **Regime-specific design**: **PASS**
6. **Leakage prevention**: **PASS**
7. **Data feasibility**: **PASS**
8. **Statistical methodology**: **PASS**
9. **Supporting artifact integrity**: **PASS** (`8/8` CSVs verified)
10. **Module A preservation**: **PASS**
11. **Overall Task 14 readiness**: **PASS** — Ready to proceed to Task 15 upon authorization.
