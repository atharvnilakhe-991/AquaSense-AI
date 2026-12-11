# Module B — Task 22 (G4): Monitoring Efficiency and Budget-Response Results

## 1. Objective & Scope
Task 22 quantifies budget-response behavior and marginal monitoring efficiency as visit capacity increases across `K = 16`, `K = 32`, and `K = 48` for:
1. **Random Selection** (`Task 17`, `30` trials/combination; non-nested across `K` due to `K`-indexed seeds)
2. **Stalest-First Selection** (`Task 18`, deterministic nested `K=16 ⊂ K=32 ⊂ K=48`)
3. **AquaSense Priority Selection** (`Task 20`, `AquaSense_Priority_v1.0`, deterministic nested `K=16 ⊂ K=32 ⊂ K=48`)

**Excluded**: `Task 19 Widest-Interval` remains `BLOCKED — INSUFFICIENT DECISION-TIME INTERVAL DATA`. This is a retrospective open-loop analysis (`2018-01-01 .. 2023-01-01`, `W = 365` days); no causal operational superiority is claimed.

## 2. Authoritative Inputs & Metric Definitions
- Source dataset: `groundwater_irregular_observation_features.csv` (`28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20`).
- Upstream selections/evaluations: Task 17 (`task17_random_selections.csv`), Task 18 (`task18_selected_wells.csv`), Task 20 (`task20_priority_selections.csv`), Task 21 (`task21_random_trial_metrics.csv`, `task21_outcome_event_reconstruction.csv`, `task21_well_level_evaluation.csv`).
- **Metric Definitions**:
  - `Evaluability_Rate_Pct = Evaluable_Selected_Wells / K * 100`
  - `Network_Event_Capture_Fraction_Pct = Unique_Events_Captured / Total_Eligible_Unique_Events * 100`
  - `Marginal_Events_Per_Added_Slot = (Events(K_high) - Events(K_low)) / (K_high - K_low)`

## 3. Overall Budget Response (Mean Across `18` Regime-Date Combinations)
| Strategy | `K` | Evaluable Wells | Evaluability (%) | Unevaluable (%) | Unique Events | Network Capture (%) | Events / Slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Random_Selection` | 16 | 10.60 | 66.26% | 33.74% | 12.59 | 9.89% | 0.787 |
| `Random_Selection` | 32 | 21.35 | 66.73% | 33.27% | 25.42 | 19.96% | 0.794 |
| `Random_Selection` | 48 | 31.83 | 66.32% | 33.68% | 37.91 | 29.77% | 0.790 |
| `Stalest_First` | 16 | 0.17 | 1.04% | 98.96% | 0.17 | 0.13% | 0.010 |
| `Stalest_First` | 32 | 0.83 | 2.60% | 97.40% | 0.83 | 0.65% | 0.026 |
| `Stalest_First` | 48 | 9.00 | 18.75% | 81.25% | 9.00 | 7.32% | 0.188 |
| `AquaSense_Priority` | 16 | 0.33 | 2.08% | 97.92% | 0.33 | 0.26% | 0.021 |
| `AquaSense_Priority` | 32 | 3.67 | 11.46% | 88.54% | 3.67 | 2.91% | 0.115 |
| `AquaSense_Priority` | 48 | 11.50 | 23.96% | 76.04% | 11.50 | 9.39% | 0.240 |

## 4. Marginal Budget Efficiency (`K16 → K32` and `K32 → K48`)
| Strategy | Transition | Added Evaluable Wells | Δ Evaluability (pp) | Added Unique Events | Δ Network Capture (pp) | Marginal Events / Added Slot |
|---|---|---:|---:|---:|---:|---:|
| `Random_Selection` | `K16_to_K32` | +10.75 | +0.47 pp | +12.83 | +10.07 pp | `0.802` |
| `Random_Selection` | `K32_to_K48` | +10.48 | -0.41 pp | +12.49 | +9.80 pp | `0.781` |
| `Stalest_First` | `K16_to_K32` | +0.67 | +1.56 pp | +0.67 | +0.52 pp | `0.042` |
| `Stalest_First` | `K32_to_K48` | +8.17 | +16.15 pp | +8.17 | +6.67 pp | `0.510` |
| `AquaSense_Priority` | `K16_to_K32` | +3.33 | +9.38 pp | +3.33 | +2.65 pp | `0.208` |
| `AquaSense_Priority` | `K32_to_K48` | +7.83 | +12.50 pp | +7.83 | +6.48 pp | `0.490` |

## 5. Key Interpretations & Limitations
1. **Increasing vs Proportional Budget Scaling**: Random selection exhibits nearly linear proportional scaling (`~0.79` events/slot) across all budgets, whereas both deterministic policies show strong increasing marginal returns once extreme dormant wells are exhausted (`AquaSense`: `0.208 → 0.490` events/slot; `Stalest-First`: `0.042 → 0.510` events/slot).
2. **AquaSense vs Stalest-First**: `AquaSense_Priority` outperforms `Stalest-First` across all three budgets (`K16`: `+1.04 pp`, `K32`: `+8.85 pp`, `K48`: `+5.21 pp`) and captures `+2.67` more events on `K16→K32`.
3. **Retrospective Sampling Bias & Non-Nesting**: Historical observation schedules are non-random (neglected/stalest wells rarely receive historical follow-up visits). Random draws across `K` are independently seeded (non-nested), and all 3 regime labels share identical `161/162` eligible pools.

## 6. Validation, Integrity & Final Verdict
- **Script**: `src/extensions/module_b_monitoring/task22_budget_response.py`
- **Outputs**: `11` CSVs + `task22_manifest.json` (`T22_MANIFEST_11_OF_11: True`); independent marginal check `rows=108, mis=0, max_d=7.105e-15`.
- **Executable Tests**: `20/20` assertions in `task22_validation_results.csv` **PASS**; Module A and Tasks `14–21` preserved unchanged.
- **Final Scientific Verdict**: **`VERIFIED — PASS WITH LIMITATIONS`**
