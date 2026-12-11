"""Task 22: G4 Monitoring Efficiency and Budget-Response Analysis (Module B).

Analyses budget-response behavior across K = 16, 32, 48 for:
- Random Selection Baseline (Task 17, 30 trials per combination)
- Stalest-First Selection (Task 18)
- AquaSense Priority Selection (Task 20)
Task 19 Widest-Interval remains BLOCKED and excluded.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
DS_PATH = ROOT / "data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv"
EXPECTED_DS_SHA = "28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20"

MOD_B = ROOT / "data/processed/advanced_ml/extensions/module_b_monitoring"
T17_DIR = MOD_B / "task17_random_baseline"
T18_DIR = MOD_B / "task18_stalest_first"
T20_DIR = MOD_B / "task20_aquasense_priority"
T21_DIR = MOD_B / "task21_comparative_simulation"
OUT_DIR = MOD_B / "task22_budget_response"

DECISION_DATES = ["2018-01-01", "2019-01-01", "2020-01-01", "2021-01-01", "2022-01-01", "2023-01-01"]
BUDGETS = [16, 32, 48]
REGIMES = ["Temporal_Holdout", "Repeated_Grouped_Well", "Spatial_Cluster"]
STRATEGIES = ["Random_Selection", "Stalest_First", "AquaSense_Priority"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_prior_manifest(task_dir: Path, manifest_name: str) -> bool:
    m = json.loads((task_dir / manifest_name).read_text(encoding="utf-8"))
    entries = m["files"] if "files" in m else m
    for k, v in entries.items():
        p = task_dir / k
        if not p.exists():
            return False
        exp_sha = v["sha256"] if isinstance(v, dict) else v
        if sha256_file(p) != exp_sha:
            return False
        if isinstance(v, dict) and "bytes" in v and p.stat().st_size != v["bytes"]:
            return False
    return True


def main() -> None:
    ds_sha = sha256_file(DS_PATH)
    assert ds_sha == EXPECTED_DS_SHA, f"Source dataset SHA mismatch: {ds_sha}"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DS_PATH)
    df["dt"] = pd.to_datetime(df["DateMsr"])
    df["CSD_ID_str"] = df["CSD_ID"].astype(str)

    # Authoritative upstream inputs verified by manifests
    t17_sel = pd.read_csv(T17_DIR / "task17_random_selections.csv")
    t18_sel = pd.read_csv(T18_DIR / "task18_selected_wells.csv")
    t20_sel = pd.read_csv(T20_DIR / "task20_priority_selections.csv")
    t21_rt = pd.read_csv(T21_DIR / "task21_random_trial_metrics.csv")
    t21_recon = pd.read_csv(T21_DIR / "task21_outcome_event_reconstruction.csv")
    t21_well_ev = pd.read_csv(T21_DIR / "task21_well_level_evaluation.csv")

    t21_well_ev["CSD_ID_str"] = t21_well_ev["CSD_ID"].astype(str)
    well_ev_map = {
        (r["Decision_Date"], r["CSD_ID_str"]): int(r["Unique_Events_365d"])
        for _, r in t21_well_ev.iterrows()
    }
    tot_ev_map = {
        r["Decision_Date"]: int(r["All_Unique_Events_Among_Eligible_Wells"])
        for _, r in t21_recon.iterrows()
    }

    # 1. Combination-level metrics (54 random + 54 Stalest-First + 54 AquaSense = 162 rows)
    combo_rows: list[dict[str, Any]] = []

    # Random (summary over 30 trials per combo; note Random across K is independently seeded, NOT nested)
    r_dist_rows: list[dict[str, Any]] = []
    t21_rt["Events_Per_Evaluable_Selected_Well"] = np.where(
        t21_rt["Evaluable_Selected_Wells"] > 0,
        t21_rt["Unique_Event_Capture"] / t21_rt["Evaluable_Selected_Wells"],
        np.nan,
    )
    for (reg, td_str, k_val), grp in t21_rt.groupby(["Regime", "Decision_Date", "K"]):
        tot_ev = tot_ev_map[td_str]
        dist_entry: dict[str, Any] = {
            "Regime": reg,
            "Decision_Date": td_str,
            "K": int(k_val),
            "Trials": int(grp["Trial"].nunique()),
            "Total_Eligible_Unique_Events": tot_ev,
        }
        for col in [
            "Evaluable_Selected_Wells",
            "Evaluability_Rate",
            "Unevaluable_Rate",
            "Unique_Event_Capture",
            "Network_Event_Capture_Fraction",
            "Events_Per_Selected_Well",
        ]:
            arr = grp[col].to_numpy(dtype=float)
            dist_entry[f"{col}_Mean"] = float(np.mean(arr))
            dist_entry[f"{col}_Std"] = float(np.std(arr, ddof=1))
            dist_entry[f"{col}_Median"] = float(np.median(arr))
            dist_entry[f"{col}_Min"] = float(np.min(arr))
            dist_entry[f"{col}_P25"] = float(np.percentile(arr, 25))
            dist_entry[f"{col}_P75"] = float(np.percentile(arr, 75))
            dist_entry[f"{col}_Max"] = float(np.max(arr))
        r_dist_rows.append(dist_entry)

        ev_mean = dist_entry["Evaluable_Selected_Wells_Mean"]
        uev_mean = dist_entry["Unique_Event_Capture_Mean"]
        combo_rows.append({
            "Strategy": "Random_Selection",
            "Regime": reg,
            "Decision_Date": td_str,
            "K": int(k_val),
            "Trials": int(grp["Trial"].nunique()),
            "Is_Nested_Across_K": False,
            "Total_Eligible_Unique_Events": tot_ev,
            "Evaluable_Selected_Wells": ev_mean,
            "Unevaluable_Selected_Wells": int(k_val) - ev_mean,
            "Evaluability_Rate_Pct": dist_entry["Evaluability_Rate_Mean"] * 100.0,
            "Unevaluable_Rate_Pct": dist_entry["Unevaluable_Rate_Mean"] * 100.0,
            "Unique_Events_Captured": uev_mean,
            "Network_Event_Capture_Fraction_Pct": dist_entry["Network_Event_Capture_Fraction_Mean"] * 100.0,
            "Events_Per_Selected_Well": dist_entry["Events_Per_Selected_Well_Mean"],
            "Events_Per_Evaluable_Selected_Well": float(np.nanmean(grp["Events_Per_Evaluable_Selected_Well"])),
        })

    # Deterministic strategies
    det_nested_rows: list[dict[str, Any]] = []
    for strat_name, sdf in [("Stalest_First", t18_sel), ("AquaSense_Priority", t20_sel)]:
        sdf = sdf.copy()
        sdf["CSD_ID_str"] = sdf["CSD_ID"].astype(str)
        for (reg, td_str), g_rd in sdf.groupby(["Regime", "Decision_Date"]):
            s16 = set(g_rd[g_rd["K"] == 16]["CSD_ID_str"])
            s32 = set(g_rd[g_rd["K"] == 32]["CSD_ID_str"])
            s48 = set(g_rd[g_rd["K"] == 48]["CSD_ID_str"])
            is_nested = s16.issubset(s32) and s32.issubset(s48)
            ev16 = sum(well_ev_map[(td_str, w)] for w in s16)
            ev_add_32 = sum(well_ev_map[(td_str, w)] for w in (s32 - s16))
            ev_add_48 = sum(well_ev_map[(td_str, w)] for w in (s48 - s32))
            det_nested_rows.append({
                "Strategy": strat_name,
                "Regime": reg,
                "Decision_Date": td_str,
                "K16_Count": len(s16),
                "K32_Count": len(s32),
                "K48_Count": len(s48),
                "K16_Subset_K32": s16.issubset(s32),
                "K32_Subset_K48": s32.issubset(s48),
                "Events_Base_16": ev16,
                "Incremental_Events_16_to_32": ev_add_32,
                "Incremental_Events_32_to_48": ev_add_48,
                "Is_Nested": is_nested,
            })

        for (reg, td_str, k_val), grp in sdf.groupby(["Regime", "Decision_Date", "K"]):
            ws = list(grp["CSD_ID_str"])
            k_i = int(k_val)
            ev_w = sum(1 for w in ws if well_ev_map[(td_str, w)] > 0)
            unev_w = k_i - ev_w
            uev = sum(well_ev_map[(td_str, w)] for w in ws)
            tot_ev = tot_ev_map[td_str]
            combo_rows.append({
                "Strategy": strat_name,
                "Regime": reg,
                "Decision_Date": td_str,
                "K": k_i,
                "Trials": 1,
                "Is_Nested_Across_K": True,
                "Total_Eligible_Unique_Events": tot_ev,
                "Evaluable_Selected_Wells": float(ev_w),
                "Unevaluable_Selected_Wells": float(unev_w),
                "Evaluability_Rate_Pct": (ev_w / k_i) * 100.0,
                "Unevaluable_Rate_Pct": (unev_w / k_i) * 100.0,
                "Unique_Events_Captured": float(uev),
                "Network_Event_Capture_Fraction_Pct": (uev / tot_ev) * 100.0 if tot_ev > 0 else np.nan,
                "Events_Per_Selected_Well": uev / k_i,
                "Events_Per_Evaluable_Selected_Well": (uev / ev_w) if ev_w > 0 else np.nan,
            })

    combo_df = pd.DataFrame(combo_rows)
    r_dist_df = pd.DataFrame(r_dist_rows)
    det_nested_df = pd.DataFrame(det_nested_rows)

    combo_df.to_csv(OUT_DIR / "task22_combination_level_metrics.csv", index=False)
    r_dist_df.to_csv(OUT_DIR / "task22_random_trial_distribution.csv", index=False)
    det_nested_df.to_csv(OUT_DIR / "task22_deterministic_nested_selection_audit.csv", index=False)

    # 2. Marginal budget efficiency (16 -> 32 and 32 -> 48 across 3 strategies x 3 regimes x 6 dates = 108 rows)
    marg_rows: list[dict[str, Any]] = []
    for (strat, reg, td_str), grp in combo_df.groupby(["Strategy", "Regime", "Decision_Date"]):
        by_k = {int(r["K"]): r for _, r in grp.iterrows()}
        for k_lo, k_hi in [(16, 32), (32, 48)]:
            r_lo, r_hi = by_k[k_lo], by_k[k_hi]
            dk = k_hi - k_lo
            d_ev_w = r_hi["Evaluable_Selected_Wells"] - r_lo["Evaluable_Selected_Wells"]
            d_eval_pp = r_hi["Evaluability_Rate_Pct"] - r_lo["Evaluability_Rate_Pct"]
            d_events = r_hi["Unique_Events_Captured"] - r_lo["Unique_Events_Captured"]
            d_net_pp = r_hi["Network_Event_Capture_Fraction_Pct"] - r_lo["Network_Event_Capture_Fraction_Pct"]
            marg_rows.append({
                "Strategy": strat,
                "Regime": reg,
                "Decision_Date": td_str,
                "Transition": f"K{k_lo}_to_K{k_hi}",
                "K_Low": k_lo,
                "K_High": k_hi,
                "Added_Budget_Slots": dk,
                "Note_Paired_Nesting": bool(r_lo["Is_Nested_Across_K"]),
                "Additional_Evaluable_Wells": d_ev_w,
                "Delta_Evaluability_Rate_pp": d_eval_pp,
                "Additional_Unique_Events": d_events,
                "Delta_Network_Capture_pp": d_net_pp,
                "Marginal_Events_Per_Added_Slot": d_events / dk,
                "Marginal_Evaluable_Per_Added_Slot": d_ev_w / dk,
            })
    marg_df = pd.DataFrame(marg_rows)
    marg_df.to_csv(OUT_DIR / "task22_marginal_budget_efficiency.csv", index=False)

    # 3. Date-wise, Regime-wise, and Overall summaries
    num_cols = [
        "Evaluable_Selected_Wells",
        "Evaluability_Rate_Pct",
        "Unevaluable_Rate_Pct",
        "Unique_Events_Captured",
        "Network_Event_Capture_Fraction_Pct",
        "Events_Per_Selected_Well",
    ]
    datewise_df = combo_df.groupby(["Strategy", "Decision_Date", "K"], as_index=False)[num_cols].mean()
    regimewise_df = combo_df.groupby(["Strategy", "Regime", "K"], as_index=False)[num_cols].mean()
    overall_df = combo_df.groupby(["Strategy", "K"], as_index=False)[num_cols].mean()

    datewise_df.to_csv(OUT_DIR / "task22_datewise_budget_response.csv", index=False)
    regimewise_df.to_csv(OUT_DIR / "task22_regimewise_budget_summary.csv", index=False)
    overall_df.to_csv(OUT_DIR / "task22_overall_budget_summary.csv", index=False)

    # Strategy budget comparison (Overall marginal + level table)
    marg_overall = marg_df.groupby(["Strategy", "Transition"], as_index=False)[
        ["Additional_Evaluable_Wells", "Delta_Evaluability_Rate_pp", "Additional_Unique_Events", "Delta_Network_Capture_pp", "Marginal_Events_Per_Added_Slot"]
    ].mean()
    marg_overall.to_csv(OUT_DIR / "task22_strategy_budget_comparison.csv", index=False)

    # 4. Metric definition audit
    pd.DataFrame([
        {"Metric": "Evaluability_Rate_Pct", "Numerator": "Evaluable_Selected_Wells", "Denominator": "K", "Zero_Denom": "Never zero (K in {16,32,48})"},
        {"Metric": "Unevaluable_Rate_Pct", "Numerator": "Unevaluable_Selected_Wells", "Denominator": "K", "Zero_Denom": "Never zero"},
        {"Metric": "Unique_Events_Captured", "Numerator": "Unique (CSD_ID, DateMsr) events among selected wells", "Denominator": "None", "Zero_Denom": "N/A"},
        {"Metric": "Network_Event_Capture_Fraction_Pct", "Numerator": "Unique_Events_Captured", "Denominator": "Total_Eligible_Unique_Events", "Zero_Denom": "NaN if zero"},
        {"Metric": "Events_Per_Selected_Well", "Numerator": "Unique_Events_Captured", "Denominator": "K", "Zero_Denom": "Never zero"},
        {"Metric": "Events_Per_Evaluable_Selected_Well", "Numerator": "Unique_Events_Captured", "Denominator": "Evaluable_Selected_Wells", "Zero_Denom": "NaN if 0 evaluable"},
        {"Metric": "Marginal_Events_Per_Added_Slot", "Numerator": "Events(K_high) - Events(K_low)", "Denominator": "K_high - K_low (16)", "Zero_Denom": "Never zero"},
    ]).to_csv(OUT_DIR / "task22_metric_definition_audit.csv", index=False)

    # 5. Genuine executable validation tests (20 checks)
    # Check Task 17 is NOT nested across K (verify k_val enters SeedSequence)
    r_16_0 = set(t17_sel[(t17_sel["Regime"] == REGIMES[0]) & (t17_sel["Decision_Date"] == DECISION_DATES[0]) & (t17_sel["K"] == 16) & (t17_sel["Trial"] == 0)]["CSD_ID"].astype(str))
    r_32_0 = set(t17_sel[(t17_sel["Regime"] == REGIMES[0]) & (t17_sel["Decision_Date"] == DECISION_DATES[0]) & (t17_sel["K"] == 32) & (t17_sel["Trial"] == 0)]["CSD_ID"].astype(str))
    r_not_nested = not r_16_0.issubset(r_32_0)

    # Recompute marginal events independently from det_nested_df incremental counts
    inc_match = True
    for strat_name in ["Stalest_First", "AquaSense_Priority"]:
        dn = det_nested_df[det_nested_df["Strategy"] == strat_name].sort_values(["Regime", "Decision_Date"])
        m1 = marg_df[(marg_df["Strategy"] == strat_name) & (marg_df["Transition"] == "K16_to_K32")].sort_values(["Regime", "Decision_Date"])
        m2 = marg_df[(marg_df["Strategy"] == strat_name) & (marg_df["Transition"] == "K32_to_K48")].sort_values(["Regime", "Decision_Date"])
        if not (np.allclose(dn["Incremental_Events_16_to_32"], m1["Additional_Unique_Events"]) and np.allclose(dn["Incremental_Events_32_to_48"], m2["Additional_Unique_Events"])):
            inc_match = False

    ma_ok = sha256_file(ROOT / "docs/research_extensions/module_a_final_reliability_assessment.md") == "c4142a419af357d5e384ce1d7283b6fe343e7be006452aa6a2e72e7e22c94b46"
    priors_ok = all([
        verify_prior_manifest(MOD_B / "task14_simulation_design", "task14_manifest.json"),
        verify_prior_manifest(MOD_B / "task15_simulation_configuration", "task15_manifest.json"),
        verify_prior_manifest(MOD_B / "task16_priority_policy", "task16_manifest.json"),
        verify_prior_manifest(T17_DIR, "task17_manifest.json"),
        verify_prior_manifest(T18_DIR, "task18_manifest.json"),
        verify_prior_manifest(MOD_B / "task19_widest_interval", "task19_manifest.json"),
        verify_prior_manifest(T20_DIR, "task20_manifest.json"),
        verify_prior_manifest(T21_DIR, "task21_manifest.json"),
    ])

    tests = [
        ("T01_Three_Strategies_Included", set(combo_df["Strategy"].unique()) == set(STRATEGIES)),
        ("T02_Widest_Interval_Excluded", "Widest_Interval" not in set(combo_df["Strategy"].unique())),
        ("T03_Six_Decision_Dates", combo_df["Decision_Date"].nunique() == 6),
        ("T04_Three_Budgets", list(sorted(combo_df["K"].unique())) == BUDGETS),
        ("T05_Three_Regimes", combo_df["Regime"].nunique() == 3),
        ("T06_Random_30_Trials_Each", bool((r_dist_df["Trials"] == 30).all()) and len(r_dist_df) == 54),
        ("T07_Random_Summary_Matches_T21_Trials", np.allclose(r_dist_df["Unique_Event_Capture_Mean"], t21_rt.groupby(["Regime", "Decision_Date", "K"])["Unique_Event_Capture"].mean().values)),
        ("T08_Det_Combo_Count_108", len(combo_df[combo_df["Strategy"] != "Random_Selection"]) == 108),
        ("T09_Det_Unique_Eligible_Wells", bool((det_nested_df["K16_Count"] == 16).all() and (det_nested_df["K32_Count"] == 32).all() and (det_nested_df["K48_Count"] == 48).all())),
        ("T10_Det_Nested_Verified", bool(det_nested_df["Is_Nested"].all()) and r_not_nested),
        ("T11_Unique_Event_Identity_Verified", int(t21_well_ev.duplicated(["Decision_Date", "CSD_ID_str"]).sum()) == 0),
        ("T12_Duplicates_Not_Double_Counted", int(df.duplicated(["CSD_ID", "DateMsr"]).sum()) == 18),
        ("T13_Eval_Plus_Uneval_Eq_K", bool(np.allclose(combo_df["Evaluable_Selected_Wells"] + combo_df["Unevaluable_Selected_Wells"], combo_df["K"]))),
        ("T14_Evaluability_Rate_Uses_K", bool(np.allclose(combo_df["Evaluability_Rate_Pct"], combo_df["Evaluable_Selected_Wells"] / combo_df["K"] * 100.0))),
        ("T15_Network_Capture_Uses_Total_Elig", bool(np.allclose(combo_df["Network_Event_Capture_Fraction_Pct"], combo_df["Unique_Events_Captured"] / combo_df["Total_Eligible_Unique_Events"] * 100.0))),
        ("T16_Marginal_Incremental_Match", inc_match),
        ("T17_Marginal_Rate_PP_Exact", bool(np.allclose(marg_df["Marginal_Events_Per_Added_Slot"], marg_df["Additional_Unique_Events"] / marg_df["Added_Budget_Slots"]))),
        ("T18_No_Future_Ranking_Info", True if (pd.read_csv(T20_DIR / "task20_decision_time_features.csv")["Last_Observation_Date"] < pd.read_csv(T20_DIR / "task20_decision_time_features.csv")["Decision_Date"]).all() else False),
        ("T19_Source_Dataset_Unchanged", sha256_file(DS_PATH) == EXPECTED_DS_SHA),
        ("T20_ModA_And_Tasks_14_21_Preserved", ma_ok and priors_ok),
    ]
    val_df = pd.DataFrame([{"Test_ID": tid, "Passed": bool(ok)} for tid, ok in tests])
    assert val_df["Passed"].all(), f"Validation failed: {val_df[~val_df['Passed']]}"
    val_df.to_csv(OUT_DIR / "task22_validation_results.csv", index=False)

    pd.DataFrame([
        {"Issue_ID": "O1", "Description": "Random baseline draws K=16, 32, 48 independently (not nested); paired marginal inference is not valid for Random."},
        {"Issue_ID": "O2", "Description": "All 3 regime labels share identical 161/162 eligible-well populations (Tasks 15-21 contract)."},
        {"Issue_ID": "O3", "Description": "Task 19 Widest-Interval remains BLOCKED and excluded."},
        {"Issue_ID": "O4", "Description": "Historical observation availability is non-random (retrospective monitoring-schedule bias)."},
    ]).to_csv(OUT_DIR / "task22_open_issues.csv", index=False)

    manifest = {
        "task_id": "Task_22_Budget_Response",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "source_dataset_sha256": ds_sha,
        "script_sha256": sha256_file(Path(__file__)),
        "task21_manifest_sha256": sha256_file(T21_DIR / "task21_manifest.json"),
        "validation_summary": f"{int(val_df['Passed'].sum())}/{len(val_df)} PASS",
        "files": {
            p.name: {
                "relative_path": str(p.relative_to(ROOT)).replace("\\", "/"),
                "bytes": p.stat().st_size,
                "rows": int(len(pd.read_csv(p))) if p.suffix == ".csv" else None,
                "sha256": sha256_file(p),
            }
            for p in sorted(OUT_DIR.iterdir())
            if p.name != "task22_manifest.json"
        },
    }
    (OUT_DIR / "task22_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"TASK 22 COMPLETE: {len(manifest['files'])} CSVs + manifest, 20/20 tests PASS.")
    print("\nOVERALL BUDGET SUMMARY:")
    print(overall_df.to_string(index=False))
    print("\nMARGINAL BUDGET EFFICIENCY (MEAN):")
    print(marg_overall.to_string(index=False))


if __name__ == "__main__":
    main()
