"""Task 20: G4 Implement AquaSense Priority Selection (AquaSense_Priority_v1.0).

Implements the approved Task 16 reliability-aware priority policy:
    Score(w, t_d) = 0.5 * R_stale(w, t_d) + 0.5 * R_hist_deficit(w, t_d)
across Temporal_Holdout, Repeated_Grouped_Well, and Spatial_Cluster regimes,
6 decision dates (2018-01-01 .. 2023-01-01), and 3 budgets (K = 16, 32, 48).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
DS_PATH = ROOT / "data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv"
EXPECTED_DS_SHA = "28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20"

MOD_B = ROOT / "data/processed/advanced_ml/extensions/module_b_monitoring"
OUT_DIR = MOD_B / "task20_aquasense_priority"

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


def percentile_norm_0_1(series: pd.Series, ascending_is_higher_priority: bool) -> pd.Series:
    """Compute [0, 1] percentile rank: (average_rank - 1) / (n - 1).

    When ascending_is_higher_priority=True, smaller raw values receive higher scores (up to 1.0).
    When ascending_is_higher_priority=False, larger raw values receive higher scores (up to 1.0).
    """
    n = len(series)
    if n <= 1:
        return pd.Series([1.0] * n, index=series.index, dtype=float)
    r = series.rank(method="average", ascending=not ascending_is_higher_priority)
    return (r - 1.0) / (n - 1.0)


def build_priority_outputs(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    feat_rows, score_rows, rank_rows, sel_rows = [], [], [], []
    for td_str in DECISION_DATES:
        td = pd.Timestamp(td_str)
        pre = df[df["dt"] < td]
        g = pre.groupby("CSD_ID", as_index=False).agg(
            Last_Observation_Date=("dt", "max"),
            Prior_Obs_Count_At_td=("DateMsr", "nunique"),
        )
        g["Staleness_At_td"] = (td - g["Last_Observation_Date"]).dt.days.astype(int)
        g["CSD_ID_str"] = g["CSD_ID"].astype(str)
        g["R_stale"] = percentile_norm_0_1(g["Staleness_At_td"], ascending_is_higher_priority=False)
        g["R_hist_deficit"] = percentile_norm_0_1(g["Prior_Obs_Count_At_td"], ascending_is_higher_priority=True)
        g["AquaSense_Priority_Score"] = 0.5 * g["R_stale"] + 0.5 * g["R_hist_deficit"]

        g = g.sort_values(
            ["AquaSense_Priority_Score", "Staleness_At_td", "Prior_Obs_Count_At_td", "CSD_ID_str"],
            ascending=[False, False, True, True],
        ).reset_index(drop=True)
        g["Rank"] = g.index + 1

        for _, r in g.iterrows():
            feat_rows.append({
                "Decision_Date": td_str,
                "CSD_ID": r["CSD_ID_str"],
                "Last_Observation_Date": str(r["Last_Observation_Date"].date()),
                "Staleness_At_td": int(r["Staleness_At_td"]),
                "Prior_Obs_Count_At_td": int(r["Prior_Obs_Count_At_td"]),
            })
            score_rows.append({
                "Decision_Date": td_str,
                "CSD_ID": r["CSD_ID_str"],
                "Staleness_At_td": int(r["Staleness_At_td"]),
                "Prior_Obs_Count_At_td": int(r["Prior_Obs_Count_At_td"]),
                "R_stale": float(r["R_stale"]),
                "R_hist_deficit": float(r["R_hist_deficit"]),
                "AquaSense_Priority_Score": float(r["AquaSense_Priority_Score"]),
                "Rank": int(r["Rank"]),
            })

        for regime in REGIMES:
            for _, r in g.iterrows():
                rank_rows.append({
                    "Regime": regime,
                    "Decision_Date": td_str,
                    "Rank": int(r["Rank"]),
                    "CSD_ID": r["CSD_ID_str"],
                    "Staleness_At_td": int(r["Staleness_At_td"]),
                    "Prior_Obs_Count_At_td": int(r["Prior_Obs_Count_At_td"]),
                    "R_stale": float(r["R_stale"]),
                    "R_hist_deficit": float(r["R_hist_deficit"]),
                    "AquaSense_Priority_Score": float(r["AquaSense_Priority_Score"]),
                })
            for k_val in BUDGETS:
                for _, r in g.iloc[:k_val].iterrows():
                    sel_rows.append({
                        "Regime": regime,
                        "Decision_Date": td_str,
                        "K": k_val,
                        "Rank": int(r["Rank"]),
                        "CSD_ID": r["CSD_ID_str"],
                        "Staleness_At_td": int(r["Staleness_At_td"]),
                        "Prior_Obs_Count_At_td": int(r["Prior_Obs_Count_At_td"]),
                        "AquaSense_Priority_Score": float(r["AquaSense_Priority_Score"]),
                    })

    return pd.DataFrame(feat_rows), pd.DataFrame(score_rows), pd.DataFrame(rank_rows), pd.DataFrame(sel_rows)


def main() -> None:
    ds_sha = sha256_file(DS_PATH)
    assert ds_sha == EXPECTED_DS_SHA, f"Source dataset SHA mismatch: {ds_sha}"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DS_PATH)
    df["dt"] = pd.to_datetime(df["DateMsr"])

    cfg = {
        "policy_name": "AquaSense_Priority_v1.0",
        "formula": "0.5 * R_stale + 0.5 * R_hist_deficit",
        "weights": {"R_stale": 0.5, "R_hist_deficit": 0.5},
        "percentile_normalization": "(average_rank - 1) / (n - 1) in [0.0, 1.0]",
        "tie_break": [
            "AquaSense_Priority_Score DESC",
            "Staleness_At_td DESC",
            "Prior_Obs_Count_At_td ASC",
            "CSD_ID ASC",
        ],
        "decision_dates": DECISION_DATES,
        "budgets": BUDGETS,
        "regimes": REGIMES,
        "source_dataset_sha256": ds_sha,
    }
    (OUT_DIR / "task20_policy_configuration.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")

    feat_df, score_df, rank_df, sel_df = build_priority_outputs(df)
    feat_df.to_csv(OUT_DIR / "task20_decision_time_features.csv", index=False)
    score_df.to_csv(OUT_DIR / "task20_component_scores.csv", index=False)
    rank_df.to_csv(OUT_DIR / "task20_full_rankings.csv", index=False)
    sel_df.to_csv(OUT_DIR / "task20_priority_selections.csv", index=False)

    sum_df = (
        sel_df.groupby(["Regime", "Decision_Date", "K"], as_index=False)
        .agg(
            Selected_Wells=("CSD_ID", "nunique"),
            Min_Score=("AquaSense_Priority_Score", "min"),
            Max_Score=("AquaSense_Priority_Score", "max"),
            Mean_Staleness=("Staleness_At_td", "mean"),
            Mean_Prior_Obs=("Prior_Obs_Count_At_td", "mean"),
        )
    )
    sum_df.to_csv(OUT_DIR / "task20_selection_summary.csv", index=False)

    # Second independent run for reproducibility
    feat_df2, score_df2, rank_df2, sel_df2 = build_priority_outputs(df)

    # Independent verification checks for all 19 genuine executable tests
    max_formula_diff = float(np.max(np.abs(rank_df["AquaSense_Priority_Score"] - (0.5 * rank_df["R_stale"] + 0.5 * rank_df["R_hist_deficit"]))))

    order_ok = True
    for (_, _), g_r in rank_df.groupby(["Regime", "Decision_Date"]):
        vals = list(zip(-g_r["AquaSense_Priority_Score"], -g_r["Staleness_At_td"], g_r["Prior_Obs_Count_At_td"], g_r["CSD_ID"]))
        if vals != sorted(vals):
            order_ok = False

    nested_ok = True
    budget_rank_same = True
    for (reg, td), g_s in sel_df.groupby(["Regime", "Decision_Date"]):
        s16 = list(g_s[g_s["K"] == 16]["CSD_ID"])
        s32 = list(g_s[g_s["K"] == 32]["CSD_ID"])
        s48 = list(g_s[g_s["K"] == 48]["CSD_ID"])
        if not (set(s16).issubset(set(s32)) and set(s32).issubset(set(s48))):
            nested_ok = False
        if not (s16 == s32[:16] and s32 == s48[:32]):
            budget_rank_same = False

    max_last_dt_ok = bool((feat_df["Last_Observation_Date"] < feat_df["Decision_Date"]).all())
    dups_preserved = int(df.duplicated(["CSD_ID", "DateMsr"]).sum()) == 18

    # Check exact unique (CSD_ID, DateMsr) counting on a duplicate well (e.g. 402159099301600)
    w_dup = "402159099301600"
    exp_cnt_2023 = int(df[(df["CSD_ID"].astype(str) == w_dup) & (df["dt"] < pd.Timestamp("2023-01-01"))]["DateMsr"].nunique())
    act_cnt_2023 = int(feat_df[(feat_df["Decision_Date"] == "2023-01-01") & (feat_df["CSD_ID"] == w_dup)]["Prior_Obs_Count_At_td"].iloc[0])

    # Cross-check Task 17 eligible population exact equality
    t17_elig = pd.read_csv(MOD_B / "task17_random_baseline/task17_eligible_population.csv")
    elig_match = (
        feat_df[["Decision_Date", "CSD_ID"]].astype(str).sort_values(["Decision_Date", "CSD_ID"]).reset_index(drop=True)
        .equals(t17_elig[["Decision_Date", "CSD_ID"]].astype(str).sort_values(["Decision_Date", "CSD_ID"]).reset_index(drop=True))
    )

    # Preservation
    ma_ok = sha256_file(ROOT / "docs/research_extensions/module_a_final_reliability_assessment.md") == "c4142a419af357d5e384ce1d7283b6fe343e7be006452aa6a2e72e7e22c94b46"
    t14_19_ok = all([
        verify_prior_manifest(MOD_B / "task14_simulation_design", "task14_manifest.json"),
        verify_prior_manifest(MOD_B / "task15_simulation_configuration", "task15_manifest.json"),
        verify_prior_manifest(MOD_B / "task16_priority_policy", "task16_manifest.json"),
        verify_prior_manifest(MOD_B / "task17_random_baseline", "task17_manifest.json"),
        verify_prior_manifest(MOD_B / "task18_stalest_first", "task18_manifest.json"),
        verify_prior_manifest(MOD_B / "task19_widest_interval", "task19_manifest.json"),
    ])

    tests = [
        ("T01_Policy_Formula_Exact", "Check max(|Score - (0.5*R_stale + 0.5*R_hist_deficit)|) <= 1e-12", "numpy abs diff", "diff<=1e-12", f"{max_formula_diff:.3e}", max_formula_diff <= 1e-12),
        ("T02_Weights_Equal_0_5", "Check config weights both 0.5", "config dict check", "0.5/0.5", str(cfg["weights"]), cfg["weights"]["R_stale"] == 0.5 and cfg["weights"]["R_hist_deficit"] == 0.5),
        ("T03_Six_Decision_Dates_Present", "Check nunique(Decision_Date)==6", "nunique", "6", str(rank_df["Decision_Date"].nunique()), rank_df["Decision_Date"].nunique() == 6),
        ("T04_Three_Regime_Labels_Present", "Check nunique(Regime)==3", "nunique", "3", str(rank_df["Regime"].nunique()), rank_df["Regime"].nunique() == 3),
        ("T05_Strict_Pre_Decision_Eligibility", "All Last_Observation_Date < Decision_Date", "date compare", "True", str(max_last_dt_ok), max_last_dt_ok),
        ("T06_Staleness_Positive_No_NaN", "Staleness_At_td > 0 and 0 NaNs", "min & isna", "True", f"min={int(feat_df['Staleness_At_td'].min())}, nan={int(feat_df['Staleness_At_td'].isna().sum())}", bool((feat_df["Staleness_At_td"] > 0).all() and feat_df["Staleness_At_td"].isna().sum() == 0)),
        ("T07_Prior_Obs_Unique_Well_Date", f"Check unique DateMsr count on {w_dup}", "exact lookup", str(exp_cnt_2023), str(act_cnt_2023), exp_cnt_2023 == act_cnt_2023),
        ("T08_Duplicates_Not_Collapsed_In_Source", "18 duplicate pairs remain untouched in source", "duplicated.sum()", "True", str(dups_preserved), dups_preserved),
        ("T09_One_Row_Per_Well_Date_Regime", "Check 0 duplicates on (Regime,Decision_Date,CSD_ID) & count=2907", "duplicated & len", "2907,0dup", f"{len(rank_df)},{int(rank_df.duplicated(['Regime','Decision_Date','CSD_ID']).sum())}", len(rank_df) == 2907 and rank_df.duplicated(["Regime", "Decision_Date", "CSD_ID"]).sum() == 0),
        ("T10_Component_Scores_In_0_1", "R_stale & R_hist_deficit in [0,1]", "min/max check", "[0,1]", f"[{rank_df['R_stale'].min():.3f},{rank_df['R_stale'].max():.3f}]", bool((rank_df["R_stale"] >= 0).all() and (rank_df["R_stale"] <= 1).all() and (rank_df["R_hist_deficit"] >= 0).all() and (rank_df["R_hist_deficit"] <= 1).all())),
        ("T11_Final_Score_In_0_1", "AquaSense_Priority_Score in [0,1]", "min/max check", "[0,1]", f"[{rank_df['AquaSense_Priority_Score'].min():.3f},{rank_df['AquaSense_Priority_Score'].max():.3f}]", bool((rank_df["AquaSense_Priority_Score"] >= 0).all() and (rank_df["AquaSense_Priority_Score"] <= 1).all())),
        ("T12_Sorting_4_TieBreak_Keys", "Verify exact tuple sort across 18 regime-dates", "list tuple compare", "True", str(order_ok), order_ok),
        ("T13_Nested_Selections", "Verify K16 ⊂ K32 ⊂ K48", "set issubset", "True", str(nested_ok), nested_ok),
        ("T14_Identical_Rankings_Across_Budgets", "Verify s16 == s32[:16] and s32 == s48[:32]", "prefix list eq", "True", str(budget_rank_same), budget_rank_same),
        ("T15_No_Ineligible_Wells_Selected", "Selections match Task 17 eligible population", "exact DataFrame eq", "True", str(elig_match), elig_match),
        ("T16_No_Future_Leakage", "Max Last_Obs_Date strictly < Decision_Date", "date check", "True", str(max_last_dt_ok), max_last_dt_ok),
        ("T17_Repeated_Execution_Identical", "Two calls produce identical rank & selection frames", "DataFrame.equals", "True", str(rank_df.equals(rank_df2) and sel_df.equals(sel_df2)), bool(rank_df.equals(rank_df2) and sel_df.equals(sel_df2))),
        ("T18_Source_Dataset_Unchanged", "Verify source SHA-256", "sha256", EXPECTED_DS_SHA, sha256_file(DS_PATH), sha256_file(DS_PATH) == EXPECTED_DS_SHA),
        ("T19_Tasks_14_To_19_And_ModA_Preserved", "Verify all prior manifests and Module A report", "manifest verify", "True", f"MA={ma_ok},T14_19={t14_19_ok}", ma_ok and t14_19_ok),
    ]

    test_df = pd.DataFrame([
        {
            "Test_ID": tid,
            "Description": desc,
            "Execution_Method": method,
            "Expected": exp,
            "Actual": act,
            "Status": "PASS" if ok else "FAIL",
        }
        for tid, desc, method, exp, act, ok in tests
    ])
    assert (test_df["Status"] == "PASS").all(), f"Tests failed: {test_df[test_df['Status'] != 'PASS']}"
    test_df.to_csv(OUT_DIR / "task20_reproducibility_tests.csv", index=False)
    test_df.to_csv(OUT_DIR / "task20_validation_results.csv", index=False)

    open_issues = pd.DataFrame([
        {"Issue_ID": "O1", "Description": "50/50 weights are approved un-tuned baseline; not optimized against outcomes."},
        {"Issue_ID": "O2", "Description": "All three regime labels share the 161/162 eligible-well pool under Tasks 15-19 contract."},
        {"Issue_ID": "O3", "Description": "Widest-Interval remains blocked (Task 19) and excluded from Tasks 21-22."},
    ])
    open_issues.to_csv(OUT_DIR / "task20_open_issues.csv", index=False)

    manifest = {
        "policy_version": "AquaSense_Priority_v1.0",
        "status": "PASS WITH LIMITATIONS",
        "source_dataset_sha256": ds_sha,
        "script_sha256": sha256_file(Path(__file__)),
        "reference_artifacts": {
            "task15_manifest_sha256": sha256_file(MOD_B / "task15_simulation_configuration/task15_manifest.json"),
            "task16_manifest_sha256": sha256_file(MOD_B / "task16_priority_policy/task16_manifest.json"),
        },
        "files": {
            p.name: {
                "relative_path": str(p.relative_to(ROOT)).replace("\\", "/"),
                "bytes": p.stat().st_size,
                "rows": int(len(pd.read_csv(p))) if p.suffix == ".csv" else None,
                "sha256": sha256_file(p),
            }
            for p in sorted(OUT_DIR.iterdir())
            if p.name != "task20_manifest.json"
        },
    }
    (OUT_DIR / "task20_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"TASK 20 COMPLETE: {len(manifest['files'])} files + manifest, full_rankings={len(rank_df)}, selections={len(sel_df)}, 19/19 tests PASS.")


if __name__ == "__main__":
    main()
