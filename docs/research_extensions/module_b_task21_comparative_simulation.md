# Module B — Task 21 (G4): Comparative Retrospective Monitoring Simulation

## 1. Research Objective & Experiment Design
Task 21 conducts a retrospective open-loop comparison of the three approved, leak-free monitoring strategies across `6` decision dates (`2018-01-01` .. `2023-01-01`), `3` regime labels (`Temporal_Holdout`, `Repeated_Grouped_Well`, `Spatial_Cluster`), `3` budgets (`K = 16, 32, 48`), and a `365`-day outcome window `(t_d, t_d + 365d]`:
- **Random Selection (Task 17)**: `1,620` trials (`30` per combination, `51,840` selected-well rows).
- **Stalest-First (Task 18)**: `54` deterministic combinations (`1,728` selected-well rows from `task18_selected_wells.csv`).
- **AquaSense Priority (Task 20)**: `54` deterministic combinations (`1,728` selected-well rows from `task20_priority_selections.csv`).
- **Excluded**: Widest-Interval (Task 19) remains `BLOCKED — INSUFFICIENT DECISION-TIME INTERVAL DATA`.

## 2. Selection Compatibility & Outcome Reconstruction
- All three strategies use identical `161/162` eligible populations per date (`0` ineligible selections, `Compatible=True`).
- Unique `(CSD_ID, DateMsr)` events are counted once per well; `18` duplicate pairs (`36` rows) in `groundwater_irregular_observation_features.csv` remain preserved without averaging.

## 3. Budget-Response & Strategy Comparison (Mean Across `6` Dates × `3` Regimes)
| Budget (`K`) | Random Eval Rate (Mean) | Stalest-First Eval Rate | AquaSense Eval Rate | AQ − Random (pp) | AQ − SF (pp) | Random Events (Mean) | SF Events | AQ Events | AQ Network Capture |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `16` | `66.26%` | `1.04%` | `2.08%` | `-64.18 pp` | `+1.04 pp` | `12.59` | `0.17` | `0.33` | `0.26%` |
| `32` | `66.73%` | `2.60%` | `11.46%` | `-55.27 pp` | `+8.85 pp` | `25.42` | `0.83` | `3.67` | `2.91%` |
| `48` | `66.32%` | `18.75%` | `23.96%` | `-42.36 pp` | `+5.21 pp` | `37.91` | `9.00` | `11.50` | `9.39%` |

### Date-Wise Highlight (`K = 32`)
- `2018-01-01`: Random `79.65%` (`25.67` events) > AquaSense `25.00%` (`8.0`) > Stalest-First `15.63%` (`5.0`).
- `2019-01-01` .. `2023-01-01`: Stalest-First captures **`0.0%` (`0.0` events)** at `K = 32` across all `5` later dates, whereas AquaSense captures `3.13%–21.88%` (`1.0–7.0` events). Random captures `53.40%–76.04%` (`18.97–33.54` events).

## 4. Scientific Interpretation & Limitations
1. **Why Both Targeted Policies Trail Random in Retrospective Capture**: Because this simulation is **open-loop** on historical records, the stalest wells (`6,460–8,286` days since prior measurement) are systematically inactive or unvisited wells in `(t_d, t_d + 365d]`. Any policy prioritizing high staleness selects wells that historically were *not* visited, lowering retrospective outcome capture relative to uniform random sampling (`~66.4%`, matching background network visit frequency).
2. **AquaSense vs Stalest-First**: Across all `3` budgets (`K = 16, 32, 48`), `AquaSense_Priority_v1.0` captures more evaluable wells (`+1.04` to `+8.85 pp`) and unique events (`+0.17` to `+2.83`) than Stalest-First because the `50%` history-deficit component partially shifts priority away from permanently dormant extreme-staleness wells.
3. **Shared-Regime & Non-Causal Constraints**: All three regime labels share the identical `161/162` eligible pools; differences in Random across regimes reflect only RNG seeds. Results do **not** prove causal error reduction or operational optimality.

## 5. Reproducibility, Integrity & Verdict
- **Script**: `src/extensions/module_b_monitoring/task21_comparative_simulation.py` (`5968ae8748647f692eae17fa467487c1fe9d8761bf742d84de0971b7322141a5`).
- **Outputs**: `data/processed/advanced_ml/extensions/module_b_monitoring/task21_comparative_simulation/` (`13` CSVs + `task21_manifest.json` SHA-256 `856e0d33d31f28ee69a58253696765fd8bb3fe59480a8ed611439fdedfaab1bb`, `T21_MANIFEST_OK=True`).
- **Validation**: `19/19` genuine executable tests **PASS** (`task21_validation_results.csv`, `task21_reproducibility_tests.csv`); Module A and Tasks `14–20` preserved (`0` modifications).
- **Final Scientific Verdict**: **`PASS WITH LIMITATIONS`** — AquaSense Priority outperforms Stalest-First on retrospective evaluability and unique event capture (`+1.04` to `+8.85 pp`), but trails Random Selection (`-42.36` to `-64.18 pp`) due to non-random historical monitoring persistence in inactive wells. Ready for **Task 22** upon explicit authorization.
