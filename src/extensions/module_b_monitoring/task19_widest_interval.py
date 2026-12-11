"""Task 19: G4 Widest-Interval Selection Feasibility Audit & Blocker Verification.

Re-examines Module A (A0-A3) and Stage 08.9 persisted interval artifacts against
Task 15 approved decision dates (2018-01-01 .. 2023-01-01) and regimes
(Temporal_Holdout, Repeated_Grouped_Well, Spatial_Cluster).

Establishes via executable checks that Widest-Interval Selection is BLOCKED
by insufficient leak-free, complete decision-time interval data across all 18
(Regime, Decision_Date) combinations, and avoids creating invalid rankings.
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

A0_DIR = ROOT / "data/processed/advanced_ml/extensions/module_a_reliability/task08_global_conformal"
REC_DIR = ROOT / "data/processed/advanced_ml/extensions/module_a_reliability/stage08_9_recovery"
MOD_B = ROOT / "data/processed/advanced_ml/extensions/module_b_monitoring"
OUT_DIR = MOD_B / "task19_widest_interval"

DECISION_DATES = ["2018-01-01", "2019-01-01", "2020-01-01", "2021-01-01", "2022-01-01", "2023-01-01"]
REGIMES = ["Temporal_Holdout", "Repeated_Grouped_Well", "Spatial_Cluster"]
REGIME_FILES = {
    "Temporal_Holdout": "temporal",
    "Repeated_Grouped_Well": "repeated",
    "Spatial_Cluster": "spatial",
}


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

    # Load persisted Module A (A0 authoritative) interval and D_cal artifacts
    a0_frames = {}
    dcal_frames = {}
    for r in REGIMES:
        rf = REGIME_FILES[r]
        a0_sub = pd.read_csv(A0_DIR / f"task08_a0_intervals_{rf}.csv")
        a0_sub["dt"] = pd.to_datetime(a0_sub["DateMsr"])
        a0_frames[r] = a0_sub

        dcal_sub = pd.read_csv(REC_DIR / f"dcal_residuals_{rf}.csv")
        dcal_sub = dcal_sub[dcal_sub["Model"] == "XGBRegressor_A3"].copy()
        dcal_sub["dt"] = pd.to_datetime(dcal_sub["Date"])
        dcal_frames[r] = dcal_sub

    audit_rows = []
    for r in REGIMES:
        rf = REGIME_FILES[r]
        a0_sub = a0_frames[r]
        dcal_sub = dcal_frames[r]
        dcal_max_dt = str(dcal_sub["dt"].max().date())
        eval_min_dt = str(a0_sub["dt"].min().date())
        eval_max_dt = str(a0_sub["dt"].max().date())

        for td_str in DECISION_DATES:
            td = pd.Timestamp(td_str)
            elig_wells = set(df[df["dt"] < td]["CSD_ID"].astype(str))
            n_elig = len(elig_wells)

            # Determine if calibration/training predates t_d cleanly
            cal_predates_td = dcal_sub["dt"].max() < td

            # Check evaluation intervals strictly pre-t_d (must be strictly < t_d to be decision-time available without outcome leakage)
            pre_a0 = a0_sub[a0_sub["dt"] < td]
            pre_wells = set(pre_a0["CSD_ID"].astype(str)) & elig_wells

            if not cal_predates_td:
                # Calibration includes observations >= t_d -> post-t_d leakage for all intervals
                valid_cnt = 0
                invalid_cnt = len(pre_wells)
                missing_cnt = n_elig - len(pre_wells)
                dt_avail = f"NO (D_cal max={dcal_max_dt} >= {td_str}; Eval=[{eval_min_dt}..{eval_max_dt}])"
                status = "BLOCKED_POST_TD_LEAKAGE"
                lim = f"D_cal spans up to {dcal_max_dt} (>= {td_str}) and models were trained on full historical span; no leak-free pre-{td_str} intervals exist."
            elif len(pre_a0) == 0:
                # Temporal_Holdout 2023-01-01: D_cal <= 2022-10-31 < 2023-01-01, but ALL eval rows are 2023-04-06..2024-05-01 (> t_d)
                post_wells = set(a0_sub["CSD_ID"].astype(str)) & elig_wells
                valid_cnt = 0
                invalid_cnt = 0
                missing_cnt = n_elig
                dt_avail = f"NO (Eval intervals exist only post-{td_str}: [{eval_min_dt}..{eval_max_dt}], covering {len(post_wells)}/{n_elig} eligible wells)"
                status = "BLOCKED_FUTURE_TIMESTAMPS_AND_PARTIAL_COVERAGE"
                lim = (
                    f"Although D_cal max={dcal_max_dt} < {td_str}, Temporal_Holdout intervals have DateMsr in [{eval_min_dt}..{eval_max_dt}] (> {td_str}) "
                    f"and exist only for {len(post_wells)}/{n_elig} eligible wells ({n_elig - len(post_wells)} missing); using them leaks future observation occurrence."
                )
            else:
                valid_cnt = len(pre_wells)
                invalid_cnt = 0
                missing_cnt = n_elig - valid_cnt
                dt_avail = "PARTIAL"
                status = "BLOCKED_PARTIAL_COVERAGE"
                lim = f"Missing intervals for {missing_cnt}/{n_elig} eligible wells."

            audit_rows.append({
                "Regime": r,
                "Decision_Date": td_str,
                "Eligible_Wells": n_elig,
                "Wells_With_Valid_Intervals": valid_cnt,
                "Wells_Missing_Intervals": missing_cnt,
                "Wells_With_Invalid_Intervals": invalid_cnt,
                "Interval_Source": f"task08_a0_intervals_{rf}.csv (also A1/A2/A3)",
                "Interval_Columns": "StdConf_Lower_90/Upper_90, SplitConf_Hist/Std, CQR_Hist/Std",
                "Decision_Time_Availability": dt_avail,
                "Calibration_Provenance": f"dcal_residuals_{rf}.csv (XGBRegressor_A3, max={dcal_max_dt})",
                "Feasibility_Status": status,
                "Limitation": lim,
            })

    audit_df = pd.DataFrame(audit_rows)
    audit_df.to_csv(OUT_DIR / "task19_interval_feasibility_audit.csv", index=False)

    # Executable validation assertions verifying the blocker and preservation
    ma_final_ok = sha256_file(ROOT / "docs/research_extensions/module_a_final_reliability_assessment.md") == "c4142a419af357d5e384ce1d7283b6fe343e7be006452aa6a2e72e7e22c94b46"
    ma_t13_ok = sha256_file(ROOT / "docs/research_extensions/module_a_task13_final_verification.md") == "d8d835a5a4fe17a46eccfdab675646a552296a88633bec580ea5b4b084d81c43"
    t14_ok = verify_prior_manifest(MOD_B / "task14_simulation_design", "task14_manifest.json")
    t15_ok = verify_prior_manifest(MOD_B / "task15_simulation_configuration", "task15_manifest.json")
    t16_ok = verify_prior_manifest(MOD_B / "task16_priority_policy", "task16_manifest.json")
    t17_ok = verify_prior_manifest(MOD_B / "task17_random_baseline", "task17_manifest.json")
    t18_ok = verify_prior_manifest(MOD_B / "task18_stalest_first", "task18_manifest.json")

    tests = [
        ("T01_Source_Dataset_SHA256_Unchanged", sha256_file(DS_PATH) == EXPECTED_DS_SHA),
        ("T02_All_18_Regime_Date_Combinations_Audited", len(audit_df) == 18),
        ("T03_Zero_Leak_Free_Complete_Combinations", int((audit_df["Wells_With_Valid_Intervals"] == audit_df["Eligible_Wells"]).sum()) == 0),
        ("T04_Repeated_Spatial_Calibration_Post_td", bool(all(dcal_frames[r]["dt"].max() >= pd.Timestamp("2023-01-01") for r in ["Repeated_Grouped_Well", "Spatial_Cluster"]))),
        ("T05_Temporal_2023_Eval_Timestamps_Post_td", bool(a0_frames["Temporal_Holdout"]["dt"].min() > pd.Timestamp("2023-01-01"))),
        ("T06_Temporal_2023_Partial_Well_Overlap_Confirmed", int(len(set(a0_frames["Temporal_Holdout"]["CSD_ID"].astype(str)) & set(df[df["dt"] < pd.Timestamp("2023-01-01")]["CSD_ID"].astype(str)))) == 109),
        ("T07_No_Invalid_Rankings_Or_Selections_Created", not (OUT_DIR / "task19_full_rankings.csv").exists() and not (OUT_DIR / "task19_widest_interval_selections.csv").exists()),
        ("T08_Module_A_Final_Artifacts_Preserved", ma_final_ok and ma_t13_ok),
        ("T09_Tasks_14_To_18_Artifacts_Preserved", all([t14_ok, t15_ok, t16_ok, t17_ok, t18_ok])),
    ]
    test_df = pd.DataFrame([{"Test": n, "Passed": bool(ok)} for n, ok in tests])
    assert test_df["Passed"].all(), f"Validation test failed: {test_df[~test_df['Passed']]}"
    test_df.to_csv(OUT_DIR / "task19_reproducibility_tests.csv", index=False)
    test_df.to_csv(OUT_DIR / "task19_validation_results.csv", index=False)

    open_issues = pd.DataFrame([
        {
            "Issue_ID": "B1",
            "Severity": "BLOCKER",
            "Scope": "Repeated_Grouped_Well & Spatial_Cluster (all 6 decision dates)",
            "Description": "Models trained and calibrated over full 2000-04-04..2024-05-01 span; zero leak-free pre-t_d persisted intervals exist.",
            "Resolution_Requirement": "Time-indexed rolling model retraining & calibration strictly before each t_d (outside Task 19 no-retrain scope).",
        },
        {
            "Issue_ID": "B2",
            "Severity": "BLOCKER",
            "Scope": "Temporal_Holdout (2018-2022 decision dates)",
            "Description": "Temporal_Holdout evaluation intervals exist only in 2023-04-06..2024-05-01 and D_cal covers 2020-04-13..2022-10-31.",
            "Resolution_Requirement": "Historical rolling temporal backtest prior to 2018..2022 cutoffs (prohibited without retraining).",
        },
        {
            "Issue_ID": "B3",
            "Severity": "BLOCKER",
            "Scope": "Temporal_Holdout (2023-01-01 decision date)",
            "Description": "Persisted 2023-2024 intervals carry future observation timestamps (> 2023-01-01) and cover only 109/162 eligible wells (53 missing).",
            "Resolution_Requirement": "Generate decision-time predictions/intervals at t_d=2023-01-01 for all 162 eligible wells rather than only future-observed test rows.",
        },
    ])
    open_issues.to_csv(OUT_DIR / "task19_open_issues.csv", index=False)

    manifest = {
        "implementation_status": "BLOCKED — INSUFFICIENT DECISION-TIME INTERVAL DATA",
        "source_dataset_sha256": ds_sha,
        "feasible_combinations": 0,
        "total_combinations": 18,
        "reference_artifacts": {
            "module_a_final_report_sha256": sha256_file(ROOT / "docs/research_extensions/module_a_final_reliability_assessment.md"),
            "task14_manifest_sha256": sha256_file(MOD_B / "task14_simulation_design/task14_manifest.json"),
            "task15_manifest_sha256": sha256_file(MOD_B / "task15_simulation_configuration/task15_manifest.json"),
            "task16_manifest_sha256": sha256_file(MOD_B / "task16_priority_policy/task16_manifest.json"),
            "task17_manifest_sha256": sha256_file(MOD_B / "task17_random_baseline/task17_manifest.json"),
            "task18_manifest_sha256": sha256_file(MOD_B / "task18_stalest_first/task18_manifest.json"),
        },
        "files": {
            p.name: {
                "relative_path": str(p.relative_to(ROOT)).replace("\\", "/"),
                "bytes": p.stat().st_size,
                "rows": int(len(pd.read_csv(p))) if p.suffix == ".csv" else None,
                "sha256": sha256_file(p),
            }
            for p in sorted(OUT_DIR.iterdir())
            if p.name != "task19_manifest.json"
        },
    }
    (OUT_DIR / "task19_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"TASK 19 AUDIT COMPLETE: 0/18 feasible combinations, {len(manifest['files'])} files + manifest, 9/9 validation tests PASS.")


if __name__ == "__main__":
    main()
