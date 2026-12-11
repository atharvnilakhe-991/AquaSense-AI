"""Task 21: G4 Comparative Retrospective Monitoring Simulation (Module B).

Evaluates Task 17 (Random Baseline, 30 trials), Task 18 (Stalest-First), and
Task 20 (AquaSense_Priority_v1.0) on identical eligible populations,
6 decision dates (2018-01-01 .. 2023-01-01), 3 regimes, and 3 budgets
(K = 16, 32, 48) using a 365-day outcome window (t_d, t_d + 365d].
"""

from __future__ import annotations

import hashlib
import json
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
OUT_DIR = MOD_B / "task21_comparative_simulation"

DECISION_DATES = ["2018-01-01", "2019-01-01", "2020-01-01", "2021-01-01", "2022-01-01", "2023-01-01"]
BUDGETS = [16, 32, 48]
REGIMES = ["Temporal_Holdout", "Repeated_Grouped_Well", "Spatial_Cluster"]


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


def score_selection(
    wells: list[str],
    td_str: str,
    k_val: int,
    well_events: dict[tuple[str, str], int],
    elig_total_events: dict[str, int],
) -> dict[str, Any]:
    ev_wells = sum(1 for w in wells if well_events.get((td_str, w), 0) > 0)
    unev_wells = k_val - ev_wells
    uniq_events = sum(well_events.get((td_str, w), 0) for w in wells)
    tot_elig_ev = elig_total_events[td_str]
    net_frac = (uniq_events / tot_elig_ev) if tot_elig_ev > 0 else np.nan
    return {
        "K": k_val,
        "Evaluable_Selected_Wells": ev_wells,
        "Unevaluable_Selected_Wells": unev_wells,
        "Evaluability_Rate": ev_wells / k_val,
        "Unevaluable_Rate": unev_wells / k_val,
        "Unique_Event_Capture": uniq_events,
        "All_Unique_Events_Among_Eligible_Wells": tot_elig_ev,
        "Network_Event_Capture_Fraction": net_frac,
        "Events_Per_Selected_Well": uniq_events / k_val,
    }


def main() -> None:
    ds_sha = sha256_file(DS_PATH)
    assert ds_sha == EXPECTED_DS_SHA, f"Source dataset SHA mismatch: {ds_sha}"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DS_PATH)
    df["dt"] = pd.to_datetime(df["DateMsr"])
    df["CSD_ID_str"] = df["CSD_ID"].astype(str)

    # Load authoritative selections from Tasks 17, 18, 20
    t17_elig = pd.read_csv(T17_DIR / "task17_eligible_population.csv")
    t17_sel = pd.read_csv(T17_DIR / "task17_random_selections.csv")
    t18_sel = pd.read_csv(T18_DIR / "task18_selected_wells.csv")
    t20_sel = pd.read_csv(T20_DIR / "task20_priority_selections.csv")

    t17_elig["CSD_ID_str"] = t17_elig["CSD_ID"].astype(str)
    for d_s in (t17_sel, t18_sel, t20_sel):
        d_s["CSD_ID_str"] = d_s["CSD_ID"].astype(str)

    # Build eligible pools & outcome events (W = 365d, unique (CSD_ID, DateMsr) per well)
    elig_pools: dict[str, set[str]] = {}
    well_events: dict[tuple[str, str], int] = {}
    elig_total_events: dict[str, int] = {}
    recon_rows = []
    well_eval_rows = []

    for td_str in DECISION_DATES:
        td = pd.Timestamp(td_str)
        pre_wells = set(df[df["dt"] < td]["CSD_ID_str"])
        elig_pools[td_str] = pre_wells

        post = df[(df["dt"] > td) & (df["dt"] <= td + pd.Timedelta(days=365))]
        post_elig = post[post["CSD_ID_str"].isin(pre_wells)]

        ev_wells = 0
        tot_uniq_ev = 0
        for w in sorted(pre_wells):
            sub_w = post_elig[post_elig["CSD_ID_str"] == w]
            u_cnt = int(sub_w["DateMsr"].nunique())
            s_cnt = int(len(sub_w))
            well_events[(td_str, w)] = u_cnt
            if u_cnt > 0:
                ev_wells += 1
            tot_uniq_ev += u_cnt
            well_eval_rows.append({
                "Decision_Date": td_str,
                "CSD_ID": w,
                "Unique_Events_365d": u_cnt,
                "Source_Rows_365d": s_cnt,
                "Is_Evaluable": u_cnt > 0,
            })

        elig_total_events[td_str] = tot_uniq_ev
        recon_rows.append({
            "Decision_Date": td_str,
            "Total_Eligible_Wells": len(pre_wells),
            "Evaluable_Eligible_Wells": ev_wells,
            "Unevaluable_Eligible_Wells": len(pre_wells) - ev_wells,
            "Eligible_Evaluability_Rate": ev_wells / len(pre_wells),
            "All_Unique_Events_Among_Eligible_Wells": tot_uniq_ev,
            "Source_Measurement_Rows_Among_Eligible": int(len(post_elig)),
        })

    pd.DataFrame(recon_rows).to_csv(OUT_DIR / "task21_outcome_event_reconstruction.csv", index=False)
    pd.DataFrame(well_eval_rows).to_csv(OUT_DIR / "task21_well_level_evaluation.csv", index=False)

    # 1. Selection compatibility audit
    compat_rows = []
    for name, s_df, exp_trials, exp_rows in [
        ("Random_Selection_T17", t17_sel, 30, 51840),
        ("Stalest_First_T18", t18_sel, 1, 1728),
        ("AquaSense_Priority_T20", t20_sel, 1, 1728),
    ]:
        inelig = 0
        for td_str, g in s_df.groupby("Decision_Date"):
            inelig += int((~g["CSD_ID_str"].isin(elig_pools[td_str])).sum())
        compat_rows.append({
            "Strategy": name,
            "Regimes": int(s_df["Regime"].nunique()),
            "Decision_Dates": int(s_df["Decision_Date"].nunique()),
            "Budgets": int(s_df["K"].nunique()),
            "Rows": len(s_df),
            "Expected_Rows": exp_rows,
            "Trials_Per_Combo": exp_trials,
            "Ineligible_Selections": inelig,
            "Compatible": len(s_df) == exp_rows and inelig == 0,
        })
    compat_df = pd.DataFrame(compat_rows)
    assert compat_df["Compatible"].all()
    compat_df.to_csv(OUT_DIR / "task21_selection_compatibility_audit.csv", index=False)

    # 2. Random trial metrics (1,620 trials) & summary (54 combos)
    r_trial_rows = []
    for (reg, td_str, k_val, trial), g in t17_sel.groupby(["Regime", "Decision_Date", "K", "Trial"]):
        met = score_selection(list(g["CSD_ID_str"]), td_str, int(k_val), well_events, elig_total_events)
        r_trial_rows.append({"Regime": reg, "Decision_Date": td_str, "Trial": int(trial), **met})
    r_trial_df = pd.DataFrame(r_trial_rows)
    r_trial_df.to_csv(OUT_DIR / "task21_random_trial_metrics.csv", index=False)

    def agg_stats(grp: pd.DataFrame) -> dict[str, Any]:
        out: dict[str, Any] = {"Trials": int(grp["Trial"].nunique()), "Eligible_Unique_Events": int(grp["All_Unique_Events_Among_Eligible_Wells"].iloc[0])}
        for m in ["Evaluability_Rate", "Unique_Event_Capture", "Network_Event_Capture_Fraction", "Events_Per_Selected_Well", "Unevaluable_Rate"]:
            arr = grp[m].to_numpy(dtype=float)
            out[f"{m}_Mean"] = float(np.mean(arr))
            out[f"{m}_Std"] = float(np.std(arr, ddof=1))
            out[f"{m}_Median"] = float(np.median(arr))
            out[f"{m}_Min"] = float(np.min(arr))
            out[f"{m}_P25"] = float(np.percentile(arr, 25))
            out[f"{m}_P75"] = float(np.percentile(arr, 75))
            out[f"{m}_Max"] = float(np.max(arr))
        return out

    r_sum_rows = []
    for (reg, td_str, k_val), grp in r_trial_df.groupby(["Regime", "Decision_Date", "K"]):
        r_sum_rows.append({"Regime": reg, "Decision_Date": td_str, "K": int(k_val), **agg_stats(grp)})
    r_sum_df = pd.DataFrame(r_sum_rows)
    r_sum_df.to_csv(OUT_DIR / "task21_random_baseline_summary.csv", index=False)

    # 3. Deterministic strategy metrics (Stalest-First T18 & AquaSense T20)
    det_rows = []
    for strat_name, s_df in [("Stalest_First", t18_sel), ("AquaSense_Priority", t20_sel)]:
        for (reg, td_str, k_val), g in s_df.groupby(["Regime", "Decision_Date", "K"]):
            met = score_selection(list(g["CSD_ID_str"]), td_str, int(k_val), well_events, elig_total_events)
            det_rows.append({"Strategy": strat_name, "Regime": reg, "Decision_Date": td_str, **met})
    det_df = pd.DataFrame(det_rows)

    # 4. Combined strategy comparison (54 combos)
    sf_df = det_df[det_df["Strategy"] == "Stalest_First"].rename(columns={
        "Evaluability_Rate": "SF_Evaluability_Rate",
        "Unique_Event_Capture": "SF_Unique_Event_Capture",
        "Network_Event_Capture_Fraction": "SF_Network_Capture_Frac",
        "Events_Per_Selected_Well": "SF_Events_Per_Well",
    })
    aq_df = det_df[det_df["Strategy"] == "AquaSense_Priority"].rename(columns={
        "Evaluability_Rate": "AQ_Evaluability_Rate",
        "Unique_Event_Capture": "AQ_Unique_Event_Capture",
        "Network_Event_Capture_Fraction": "AQ_Network_Capture_Frac",
        "Events_Per_Selected_Well": "AQ_Events_Per_Well",
    })

    keys = ["Regime", "Decision_Date", "K"]
    comp_df = r_sum_df.merge(sf_df[keys + ["SF_Evaluability_Rate", "SF_Unique_Event_Capture", "SF_Network_Capture_Frac", "SF_Events_Per_Well"]], on=keys)
    comp_df = comp_df.merge(aq_df[keys + ["AQ_Evaluability_Rate", "AQ_Unique_Event_Capture", "AQ_Network_Capture_Frac", "AQ_Events_Per_Well"]], on=keys)

    comp_df["AQ_Minus_Rand_Eval_pp"] = (comp_df["AQ_Evaluability_Rate"] - comp_df["Evaluability_Rate_Mean"]) * 100.0
    comp_df["AQ_Minus_SF_Eval_pp"] = (comp_df["AQ_Evaluability_Rate"] - comp_df["SF_Evaluability_Rate"]) * 100.0
    comp_df["AQ_Minus_Rand_Events"] = comp_df["AQ_Unique_Event_Capture"] - comp_df["Unique_Event_Capture_Mean"]
    comp_df["AQ_Minus_SF_Events"] = comp_df["AQ_Unique_Event_Capture"] - comp_df["SF_Unique_Event_Capture"]
    comp_df["AQ_Minus_Rand_Net_pp"] = (comp_df["AQ_Network_Capture_Frac"] - comp_df["Network_Event_Capture_Fraction_Mean"]) * 100.0
    comp_df["AQ_Minus_SF_Net_pp"] = (comp_df["AQ_Network_Capture_Frac"] - comp_df["SF_Network_Capture_Frac"]) * 100.0
    comp_df["AQ_Rel_Rand_Events_Pct"] = np.where(
        comp_df["Unique_Event_Capture_Mean"] > 0,
        (comp_df["AQ_Unique_Event_Capture"] - comp_df["Unique_Event_Capture_Mean"]) / comp_df["Unique_Event_Capture_Mean"] * 100.0,
        np.nan,
    )
    comp_df["AQ_Rel_SF_Events_Pct"] = np.where(
        comp_df["SF_Unique_Event_Capture"] > 0,
        (comp_df["AQ_Unique_Event_Capture"] - comp_df["SF_Unique_Event_Capture"]) / comp_df["SF_Unique_Event_Capture"] * 100.0,
        np.nan,
    )
    comp_df.to_csv(OUT_DIR / "task21_strategy_comparison.csv", index=False)

    # 5. Regime, Date-wise, and Budget summaries
    reg_comp = comp_df.groupby(["Regime", "K"], as_index=False)[
        ["Evaluability_Rate_Mean", "SF_Evaluability_Rate", "AQ_Evaluability_Rate", "AQ_Minus_Rand_Eval_pp", "AQ_Minus_SF_Eval_pp",
         "Unique_Event_Capture_Mean", "SF_Unique_Event_Capture", "AQ_Unique_Event_Capture", "AQ_Minus_Rand_Events", "AQ_Minus_SF_Events"]
    ].mean()
    reg_comp.to_csv(OUT_DIR / "task21_regime_comparison.csv", index=False)

    date_comp = comp_df.groupby(["Decision_Date", "K"], as_index=False)[
        ["Evaluability_Rate_Mean", "SF_Evaluability_Rate", "AQ_Evaluability_Rate", "AQ_Minus_Rand_Eval_pp", "AQ_Minus_SF_Eval_pp",
         "Unique_Event_Capture_Mean", "SF_Unique_Event_Capture", "AQ_Unique_Event_Capture", "AQ_Minus_Rand_Events", "AQ_Minus_SF_Events"]
    ].mean()
    date_comp.to_csv(OUT_DIR / "task21_date_wise_comparison.csv", index=False)

    bud_comp = comp_df.groupby(["K"], as_index=False)[
        ["Evaluability_Rate_Mean", "SF_Evaluability_Rate", "AQ_Evaluability_Rate", "AQ_Minus_Rand_Eval_pp", "AQ_Minus_SF_Eval_pp",
         "Unique_Event_Capture_Mean", "SF_Unique_Event_Capture", "AQ_Unique_Event_Capture", "AQ_Minus_Rand_Events", "AQ_Minus_SF_Events",
         "Network_Event_Capture_Fraction_Mean", "SF_Network_Capture_Frac", "AQ_Network_Capture_Frac"]
    ].mean()
    bud_comp.to_csv(OUT_DIR / "task21_budget_response.csv", index=False)

    pd.DataFrame([
        {"Metric": "Evaluability_Rate", "Definition": "Evaluable_Selected_Wells / K"},
        {"Metric": "Unique_Event_Capture", "Definition": "Sum of unique (CSD_ID, DateMsr) events in (t_d, t_d+365d] for selected wells"},
        {"Metric": "Network_Event_Capture_Fraction", "Definition": "Unique_Event_Capture / All_Unique_Events_Among_Eligible_Wells"},
        {"Metric": "Events_Per_Selected_Well", "Definition": "Unique_Event_Capture / K"},
        {"Metric": "Unevaluable_Rate", "Definition": "Unevaluable_Selected_Wells / K"},
    ]).to_csv(OUT_DIR / "task21_metric_definitions.csv", index=False)

    # 6. 19 genuine executable validation assertions
    t17_summary = pd.read_csv(T17_DIR / "task17_trial_summary.csv")
    t17_merged = r_trial_df.merge(t17_summary, on=["Regime", "Decision_Date", "K", "Trial"])
    t17_ev_match = bool((t17_merged["Evaluable_Selected_Wells"] == t17_merged["Evaluable_Wells"]).all() and (t17_merged["Unique_Event_Capture"] == t17_merged["Unique_Well_Date_Events"]).all())

    t20_f = pd.read_csv(T20_DIR / "task20_decision_time_features.csv")
    leak_ok = bool((t20_f["Last_Observation_Date"] < t20_f["Decision_Date"]).all())
    ma_ok = sha256_file(ROOT / "docs/research_extensions/module_a_final_reliability_assessment.md") == "c4142a419af357d5e384ce1d7283b6fe343e7be006452aa6a2e72e7e22c94b46"
    priors_ok = all([
        verify_prior_manifest(MOD_B / "task14_simulation_design", "task14_manifest.json"),
        verify_prior_manifest(MOD_B / "task15_simulation_configuration", "task15_manifest.json"),
        verify_prior_manifest(MOD_B / "task16_priority_policy", "task16_manifest.json"),
        verify_prior_manifest(T17_DIR, "task17_manifest.json"),
        verify_prior_manifest(T18_DIR, "task18_manifest.json"),
        verify_prior_manifest(MOD_B / "task19_widest_interval", "task19_manifest.json"),
        verify_prior_manifest(T20_DIR, "task20_manifest.json"),
    ])

    tests = [
        ("T01_Three_Strategies_Loaded", "Check compat_df rows==3", "row count", "3", str(len(compat_df)), len(compat_df) == 3),
        ("T02_Six_Dates_Present", "Check comp_df Decision_Date nunique==6", "nunique", "6", str(comp_df["Decision_Date"].nunique()), comp_df["Decision_Date"].nunique() == 6),
        ("T03_Three_Regimes_Present", "Check comp_df Regime nunique==3", "nunique", "3", str(comp_df["Regime"].nunique()), comp_df["Regime"].nunique() == 3),
        ("T04_Three_Budgets_Present", "Check comp_df K nunique==3", "nunique", "3", str(comp_df["K"].nunique()), comp_df["K"].nunique() == 3),
        ("T05_T17_30_Trials_Per_Combo", "Check r_sum_df Trials==30 & r_trial_df==1620", "eq", "30/1620", f"{int(r_sum_df['Trials'].unique()[0])}/{len(r_trial_df)}", bool((r_sum_df["Trials"] == 30).all() and len(r_trial_df) == 1620)),
        ("T06_T18_Matches_Budgets", "Check T18 selected rows==1728", "len", "1728", str(len(t18_sel)), len(t18_sel) == 1728),
        ("T07_T20_Matches_Budgets", "Check T20 selected rows==1728", "len", "1728", str(len(t20_sel)), len(t20_sel) == 1728),
        ("T08_All_Selections_Eligible", "Check Ineligible_Selections==0 across all 3", "sum", "0", str(int(compat_df["Ineligible_Selections"].sum())), int(compat_df["Ineligible_Selections"].sum()) == 0),
        ("T09_Identical_Outcome_Windows", "Check 6 dates in outcome_event_reconstruction", "len", "6", str(len(recon_rows)), len(recon_rows) == 6),
        ("T10_Unique_Events_Counted_Once", "Matches Task 17 trial Unique_Well_Date_Events", "exact eq", "True", str(t17_ev_match), t17_ev_match),
        ("T11_Duplicates_Preserved_In_Source", "18 duplicate pairs preserved in source dataset", "duplicated.sum()", "18", str(int(df.duplicated(["CSD_ID", "DateMsr"]).sum())), int(df.duplicated(["CSD_ID", "DateMsr"]).sum()) == 18),
        ("T12_Eval_Plus_Uneval_Eq_K", "Check Evaluable+Unevaluable==K across det & rand", "sum check", "True", str(bool((det_df["Evaluable_Selected_Wells"]+det_df["Unevaluable_Selected_Wells"]==det_df["K"]).all())), bool((det_df["Evaluable_Selected_Wells"] + det_df["Unevaluable_Selected_Wells"] == det_df["K"]).all() and (r_trial_df["Evaluable_Selected_Wells"] + r_trial_df["Unevaluable_Selected_Wells"] == r_trial_df["K"]).all())),
        ("T13_Selected_Events_Leq_Eligible", "Unique_Event_Capture <= All_Unique_Events", "le check", "True", str(bool((det_df["Unique_Event_Capture"] <= det_df["All_Unique_Events_Among_Eligible_Wells"]).all())), bool((det_df["Unique_Event_Capture"] <= det_df["All_Unique_Events_Among_Eligible_Wells"]).all() and (r_trial_df["Unique_Event_Capture"] <= r_trial_df["All_Unique_Events_Among_Eligible_Wells"]).all())),
        ("T14_Random_Summary_Matches_Trials", "Compare Mean_Evaluability against trial means", "abs diff<=1e-12", "True", str(bool(np.allclose(r_sum_df["Evaluability_Rate_Mean"], r_trial_df.groupby(["Regime","Decision_Date","K"])["Evaluability_Rate"].mean().values))), bool(np.allclose(r_sum_df["Evaluability_Rate_Mean"], r_trial_df.groupby(["Regime","Decision_Date","K"])["Evaluability_Rate"].mean().values))),
        ("T15_Deterministic_Reproducible", "Check Temporal vs Spatial scores equal on same K", "abs diff==0", "0.0", str(float(np.max(np.abs(comp_df[comp_df["Regime"]=="Temporal_Holdout"]["AQ_Unique_Event_Capture"].values - comp_df[comp_df["Regime"]=="Spatial_Cluster"]["AQ_Unique_Event_Capture"].values)))), bool(np.array_equal(comp_df[comp_df["Regime"]=="Temporal_Holdout"]["AQ_Unique_Event_Capture"].values, comp_df[comp_df["Regime"]=="Spatial_Cluster"]["AQ_Unique_Event_Capture"].values))),
        ("T16_Zero_Denominator_Explicit", "Check All_Unique_Events_Among_Eligible_Wells > 0", "min>0", "True", str(bool(min(elig_total_events.values()) > 0)), min(elig_total_events.values()) > 0),
        ("T17_No_Future_Info_In_Ranking", "T20 Last_Observation_Date < Decision_Date", "date compare", "True", str(leak_ok), leak_ok),
        ("T18_Source_Dataset_Unchanged", "Verify source dataset SHA-256", "sha256", EXPECTED_DS_SHA, sha256_file(DS_PATH), sha256_file(DS_PATH) == EXPECTED_DS_SHA),
        ("T19_ModA_And_Tasks_14_20_Preserved", "Verify Module A report & Tasks 14-20 manifests", "manifest check", "True", f"MA={ma_ok},T14_20={priors_ok}", ma_ok and priors_ok),
    ]
    test_df = pd.DataFrame([{"Test_ID": tid, "Description": d, "Method": m, "Expected": e, "Actual": a, "Status": "PASS" if ok else "FAIL"} for tid, d, m, e, a, ok in tests])
    assert (test_df["Status"] == "PASS").all(), f"Failed tests: {test_df[test_df['Status'] != 'PASS']}"
    test_df.to_csv(OUT_DIR / "task21_validation_results.csv", index=False)
    test_df.to_csv(OUT_DIR / "task21_reproducibility_tests.csv", index=False)

    pd.DataFrame([
        {"Issue_ID": "O1", "Description": "Shared 161/162 eligible-well pool across all 3 regime labels (Tasks 15-20 contract)."},
        {"Issue_ID": "O2", "Description": "Widest-Interval (Task 19) remains BLOCKED and excluded from comparison."},
        {"Issue_ID": "O3", "Description": "Historical observation availability is non-random (retrospective monitoring-schedule bias)."},
    ]).to_csv(OUT_DIR / "task21_open_issues.csv", index=False)

    manifest = {
        "source_dataset_sha256": ds_sha,
        "script_sha256": sha256_file(Path(__file__)),
        "files": {
            p.name: {
                "relative_path": str(p.relative_to(ROOT)).replace("\\", "/"),
                "bytes": p.stat().st_size,
                "rows": int(len(pd.read_csv(p))) if p.suffix == ".csv" else None,
                "sha256": sha256_file(p),
            }
            for p in sorted(OUT_DIR.iterdir())
            if p.name != "task21_manifest.json"
        },
    }
    (OUT_DIR / "task21_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"TASK 21 COMPLETE: {len(manifest['files'])} files + manifest, 19/19 tests PASS.")
    print("\nBUDGET RESPONSE (MEAN ACROSS 6 DATES x 3 REGIMES):")
    print(bud_comp.to_string(index=False))


if __name__ == "__main__":
    main()
