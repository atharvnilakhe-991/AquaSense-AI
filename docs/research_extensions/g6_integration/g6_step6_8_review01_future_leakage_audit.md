# G6 Step 6.8 — Review 01: Module B Future-Leakage Audit

**Project:** AquaSense AI  
**Phase:** G6 Step 6.8 — Outstanding Evidence Check (Strictly Read-Only)  
**Source Implementation:** `src/extensions/module_b_monitoring/task20_aquasense_priority.py`  
**Persisted Outputs:** `task20_full_rankings.csv`, `task20_priority_selections.csv`

---

## 1. Approved Formula & Pre-Decision Filtering Verification

**Approved Formula:**
`Score(w, t_d) = 0.5 × R_stale(w, t_d) + 0.5 × R_hist_deficit(w, t_d)`

| Check | Code / Artifact Evidence | Verified Result | Status |
| :--- | :--- | :--- | :--- |
| Strict `DateMsr < t_d` filter | `task20_aquasense_priority.py:70` (`pre = df[df["dt"] < td]`) | Only observations strictly before `td` enter `groupby("CSD_ID")` | **PASS** |
| Staleness uses `DateMsr < t_d` | `task20_aquasense_priority.py:72,75` (`Last_Observation_Date=("dt", "max")`, `(td - g["Last_Observation_Date"]).dt.days`) | Computed solely from `pre` (`dt < td`) | **PASS** |
| Prior observation count uses `DateMsr < t_d` | `task20_aquasense_priority.py:73` (`Prior_Obs_Count_At_td=("DateMsr", "nunique")`) | Unique `(CSD_ID, DateMsr)` count from `pre` (`dt < td`) | **PASS** |
| No future water levels / residuals / outcomes | `task20_aquasense_priority.py:71-79` | Only `dt` and `DateMsr` are aggregated; `Observed_WatLevel`, residuals, and post-decision outcomes are never referenced | **PASS** |
| No full-span or future-derived interval widths | `task20_aquasense_priority.py:77-79` | `R_stale` and `R_hist_deficit` are percentile-normalized within `pre` at `td` | **PASS** |
| Task 19 Widest-Interval blocked/excluded | `app/tests/test_dashboard_api_g6.py` | `test_task19_widest_interval_remains_blocked` PASSED | **PASS** |
| Persisted 50/50 formula parity | `task20_full_rankings.csv` (`2,907` rows) | Max abs diff between `AquaSense_Priority_Score` and `0.5*R_stale + 0.5*R_hist_deficit` = `1.11e-16` | **PASS** |
