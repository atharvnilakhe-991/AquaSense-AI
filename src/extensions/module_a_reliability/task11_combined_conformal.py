"""Task 11: A3 Combined Conditional Conformal Calibration (Staleness x History).

Implements A3 (Staleness_Group x History_Group) across Temporal_Holdout,
Repeated_Grouped_Well, and Spatial_Cluster regimes using persisted Stage 08.9
recovery artifacts and approved Task 7/8/9/10 conventions.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
REC_DIR = ROOT / "data/processed/advanced_ml/extensions/module_a_reliability/stage08_9_recovery"
A0_DIR = ROOT / "data/processed/advanced_ml/extensions/module_a_reliability/task08_global_conformal"
A1_DIR = ROOT / "data/processed/advanced_ml/extensions/module_a_reliability/task09_staleness_conformal"
A2_DIR = ROOT / "data/processed/advanced_ml/extensions/module_a_reliability/task10_history_conformal"
OUT_DIR = ROOT / "data/processed/advanced_ml/extensions/module_a_reliability/task11_combined_conformal"

MIN_ROWS = 30
MIN_WELLS = 15
PREF_ROWS = 50
PREF_WELLS = 25

STALENESS_ORDER = ["<=180d", "(180,730.5]d", ">730.5d"]
HISTORY_ORDER = ["1-5", "6-20", ">20"]
REGIMES = ["Temporal_Holdout", "Repeated_Grouped_Well", "Spatial_Cluster"]
REGIME_FILES = {
    "Temporal_Holdout": "temporal",
    "Repeated_Grouped_Well": "repeated",
    "Spatial_Cluster": "spatial",
}
METHODS = [
    ("SplitConf_Historical", "A3_SplitConf_Hist", "historical"),
    ("SplitConf_Standard", "A3_SplitConf_Std", "standard"),
    ("CQR_Historical", "A3_CQR_Hist", "historical"),
    ("CQR_Standard", "A3_CQR_Std", "standard"),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def assign_staleness_group(cohort: pd.Series, days: pd.Series) -> pd.Series:
    out = pd.Series(index=cohort.index, dtype="object")
    is_cold = (cohort == "Cold_Start") | days.isna()
    out[is_cold] = "Cold_Start"
    warm = ~is_cold
    d = days[warm]
    out[warm & (d <= 180.0)] = "<=180d"
    out[warm & (d > 180.0) & (d <= 730.5)] = "(180,730.5]d"
    out[warm & (d > 730.5)] = ">730.5d"
    return out


def assign_history_group(cohort: pd.Series, cnt: pd.Series) -> pd.Series:
    out = pd.Series(index=cohort.index, dtype="object")
    is_cold = (cohort == "Cold_Start") | (cnt == 0)
    out[is_cold] = "0 (Cold_Start)"
    warm = ~is_cold
    c = cnt[warm]
    out[warm & (c >= 1) & (c <= 5)] = "1-5"
    out[warm & (c >= 6) & (c <= 20)] = "6-20"
    out[warm & (c > 20)] = ">20"
    return out


def classify_reliability(n_rows: int, n_wells: int) -> str:
    if n_rows >= PREF_ROWS and n_wells >= PREF_WELLS:
        return "Preferred"
    if n_rows >= MIN_ROWS and n_wells >= MIN_WELLS:
        return "Acceptable"
    return "Below_Minimum"


def conformal_quantile(scores: np.ndarray, alpha: float, mode: str) -> tuple[float, float, int, bool]:
    n = len(scores)
    if n == 0:
        return np.nan, np.nan, 0, True
    k = int(math.ceil((n + 1) * (1.0 - alpha)))
    if mode == "historical":
        q_level = min(1.0, k / n)
        q_val = float(np.quantile(scores, q_level, method="higher"))
        return q_val, q_level, k, False
    # standard
    if k > n:
        return np.inf, np.nan, k, True
    q_level = k / n
    q_val = float(np.quantile(scores, q_level, method="higher"))
    return q_val, q_level, k, False


def select_warm_fallback(
    cal_df: pd.DataFrame, s_grp: str, h_grp: str
) -> tuple[pd.DataFrame, str, str]:
    """Select calibration subset for a warm combined group using the approved hierarchy."""
    # 1. Exact combined group
    sub = cal_df[(cal_df["S_Grp"] == s_grp) & (cal_df["H_Grp"] == h_grp)]
    if len(sub) >= MIN_ROWS and sub["CSD_ID"].nunique() >= MIN_WELLS:
        return sub, f"{s_grp} x {h_grp}", "Exact_Combined"

    # 2. Merge adjacent staleness groups while retaining same history group
    s_idx = STALENESS_ORDER.index(s_grp)
    adj_s_sets = []
    if s_idx == 0:
        adj_s_sets.append(["<=180d", "(180,730.5]d"])
    elif s_idx == 1:
        adj_s_sets.append(["<=180d", "(180,730.5]d"])
        adj_s_sets.append(["(180,730.5]d", ">730.5d"])
    else:
        adj_s_sets.append(["(180,730.5]d", ">730.5d"])
    adj_s_sets.append(STALENESS_ORDER)  # all warm staleness (A2 history group)

    for s_set in adj_s_sets:
        cand = cal_df[(cal_df["S_Grp"].isin(s_set)) & (cal_df["H_Grp"] == h_grp)]
        if len(cand) >= MIN_ROWS and cand["CSD_ID"].nunique() >= MIN_WELLS:
            label = "+".join(s_set) if len(s_set) < 3 else "All_Warm_Staleness"
            status = "Merge_Adjacent_Staleness" if len(s_set) < 3 else "Fallback_History_Group_A2"
            return cand, f"{label} x {h_grp}", status

    # 3. Merge adjacent history groups while retaining permitted staleness scope
    h_idx = HISTORY_ORDER.index(h_grp)
    adj_h_sets = []
    if h_idx == 0:
        adj_h_sets.append(["1-5", "6-20"])
    elif h_idx == 1:
        adj_h_sets.append(["1-5", "6-20"])
        adj_h_sets.append(["6-20", ">20"])
    else:
        adj_h_sets.append(["6-20", ">20"])

    for s_set in adj_s_sets:
        for h_set in adj_h_sets:
            cand = cal_df[(cal_df["S_Grp"].isin(s_set)) & (cal_df["H_Grp"].isin(h_set))]
            if len(cand) >= MIN_ROWS and cand["CSD_ID"].nunique() >= MIN_WELLS:
                s_lbl = "+".join(s_set) if len(s_set) < 3 else "All_Warm_Staleness"
                h_lbl = "+".join(h_set)
                return cand, f"{s_lbl} x {h_lbl}", "Merge_Adjacent_History"

    # 4. Same-regime, same-split Warm_Start fallback
    cand = cal_df[cal_df["Cohort"] == "Warm_Start"]
    return cand, "Warm_Start_Split", "Fallback_Warm_Start"


def select_cold_fallback(cal_df: pd.DataFrame, mode: str) -> tuple[pd.DataFrame, str, str]:
    sub = cal_df[cal_df["Cohort"] == "Cold_Start"]
    if len(sub) >= MIN_ROWS and sub["CSD_ID"].nunique() >= MIN_WELLS:
        return sub, "Cold_Start x 0 (Cold_Start)", "Exact_Combined"
    if mode == "historical":
        return cal_df, "All_Calibration_Split (Warm+Cold)", "Fallback_All_Calibration_Historical"
    return sub, "Cold_Start x 0 (Cold_Start)", "Cold_Start_Preserved_Below_Min"


def compute_metrics(df: pd.DataFrame, pfx: str) -> dict[str, Any]:
    y = df["Observed_WatLevel"].to_numpy()
    yhat = df["Predicted_WatLevel"].to_numpy()
    n = len(df)
    mae = float(np.mean(np.abs(y - yhat)))
    rmse = float(np.sqrt(np.mean((y - yhat) ** 2)))
    ss_res = float(np.sum((y - yhat) ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else np.nan
    out: dict[str, Any] = {
        "Eval_N": n,
        "Eval_Wells": int(df["CSD_ID"].nunique()),
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2,
    }
    for lvl in (90, 95):
        lo = df[f"{pfx}_Lower_{lvl}"].to_numpy()
        hi = df[f"{pfx}_Upper_{lvl}"].to_numpy()
        w = hi - lo
        fin = np.isfinite(w)
        picp = float(np.mean((y >= lo) & (y <= hi)))
        out[f"PICP_{lvl}"] = picp
        out[f"Coverage_Gap_{lvl}"] = picp - (lvl / 100.0)
        out[f"n_inf_{lvl}"] = int((~fin).sum())
        out[f"n_finite_{lvl}"] = int(fin.sum())
        if fin.any():
            wf = w[fin]
            out[f"MPIW_{lvl}"] = float(np.mean(wf))
            out[f"MedWidth_{lvl}"] = float(np.median(wf))
            out[f"MinWidth_{lvl}"] = float(np.min(wf))
            out[f"MaxWidth_{lvl}"] = float(np.max(wf))
        else:
            out[f"MPIW_{lvl}"] = np.nan
            out[f"MedWidth_{lvl}"] = np.nan
            out[f"MinWidth_{lvl}"] = np.nan
            out[f"MaxWidth_{lvl}"] = np.nan
    return out


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Load D_cal residuals and CQR scores (XGBRegressor_A3 only)
    dcal_res = pd.concat(
        [pd.read_csv(REC_DIR / f"dcal_residuals_{REGIME_FILES[r]}.csv") for r in REGIMES],
        ignore_index=True,
    )
    dcal_res = dcal_res[dcal_res["Model"] == "XGBRegressor_A3"].copy()

    dcal_cqr = pd.concat(
        [pd.read_csv(REC_DIR / f"dcal_cqr_scores_{REGIME_FILES[r]}.csv") for r in REGIMES],
        ignore_index=True,
    )

    dcal_res["S_Grp"] = assign_staleness_group(dcal_res["Cohort"], dcal_res["Staleness_Days"])
    dcal_res["H_Grp"] = assign_history_group(dcal_res["Cohort"], dcal_res["Previous_Observation_Count"])
    dcal_res["A3_Combined_Group"] = dcal_res["S_Grp"] + " x " + dcal_res["H_Grp"]

    cqr_keys = ["Regime", "Split_ID", "CSD_ID", "Row_Seq"]
    dcal_cqr = dcal_cqr.merge(
        dcal_res[cqr_keys + ["S_Grp", "H_Grp", "A3_Combined_Group"]],
        on=cqr_keys,
        how="inner",
    )
    assert len(dcal_res) == 9928 and len(dcal_cqr) == 9928

    # 2. Load D_test from A0, A1, A2
    a0 = pd.concat([pd.read_csv(A0_DIR / f"task08_a0_intervals_{REGIME_FILES[r]}.csv") for r in REGIMES], ignore_index=True)
    a1 = pd.concat([pd.read_csv(A1_DIR / f"task09_a1_intervals_{REGIME_FILES[r]}.csv") for r in REGIMES], ignore_index=True)
    a2 = pd.concat([pd.read_csv(A2_DIR / f"task10_a2_intervals_{REGIME_FILES[r]}.csv") for r in REGIMES], ignore_index=True)

    eval_df = a2.copy()
    eval_df["S_Grp"] = assign_staleness_group(eval_df["Cohort"], eval_df["Days_Since_Previous"])
    eval_df["H_Grp"] = assign_history_group(eval_df["Cohort"], eval_df["Previous_Observation_Count"])
    eval_df["A3_Combined_Group"] = eval_df["S_Grp"] + " x " + eval_df["H_Grp"]
    assert len(eval_df) == 11820

    # 3. Group definitions & sizes
    comb_groups = sorted(eval_df["A3_Combined_Group"].unique())
    pd.DataFrame({"A3_Combined_Group": comb_groups}).to_csv(OUT_DIR / "task11_a3_group_definitions.csv", index=False)

    cal_sizes = (
        dcal_res.groupby(["Regime", "S_Grp", "H_Grp", "A3_Combined_Group"])
        .agg(Cal_Rows=("CSD_ID", "size"), Cal_Wells=("CSD_ID", "nunique"))
        .reset_index()
    )
    cal_sizes["Reliability"] = [classify_reliability(r, w) for r, w in zip(cal_sizes["Cal_Rows"], cal_sizes["Cal_Wells"])]
    cal_sizes.to_csv(OUT_DIR / "task11_a3_calibration_group_sizes.csv", index=False)

    eval_sizes = (
        eval_df.groupby(["Regime", "S_Grp", "H_Grp", "A3_Combined_Group"])
        .agg(Eval_Rows=("CSD_ID", "size"), Eval_Wells=("CSD_ID", "nunique"))
        .reset_index()
    )
    eval_sizes.to_csv(OUT_DIR / "task11_a3_evaluation_group_sizes.csv", index=False)

    split_sizes = (
        dcal_res.groupby(["Regime", "Split_ID", "S_Grp", "H_Grp", "A3_Combined_Group"])
        .agg(Cal_Rows=("CSD_ID", "size"), Cal_Wells=("CSD_ID", "nunique"))
        .reset_index()
    )
    split_sizes["Reliability"] = [classify_reliability(r, w) for r, w in zip(split_sizes["Cal_Rows"], split_sizes["Cal_Wells"])]
    split_sizes.to_csv(OUT_DIR / "task11_a3_per_split_group_sizes.csv", index=False)

    # 4. Calibration quantiles & fallback audit
    q_rows = []
    fb_rows = []
    splits = eval_df[["Regime", "Split_ID"]].drop_duplicates().to_records(index=False)

    for regime, split_id in splits:
        cal_r = dcal_res[(dcal_res["Regime"] == regime) & (dcal_res["Split_ID"] == split_id)]
        cal_c = dcal_cqr[(dcal_cqr["Regime"] == regime) & (dcal_cqr["Split_ID"] == split_id)]
        ev_sp = eval_df[(eval_df["Regime"] == regime) & (eval_df["Split_ID"] == split_id)]
        present_groups = sorted(ev_sp["A3_Combined_Group"].unique())

        for grp in present_groups:
            s_grp, h_grp = grp.split(" x ")
            orig_sub = cal_r[cal_r["A3_Combined_Group"] == grp]
            orig_n = len(orig_sub)
            orig_w = int(orig_sub["CSD_ID"].nunique())
            orig_rel = classify_reliability(orig_n, orig_w)

            for method_name, pfx, mode in METHODS:
                cal_src = cal_r if "SplitConf" in method_name else cal_c
                if s_grp == "Cold_Start":
                    fb_df, src_lbl, fb_status = select_cold_fallback(cal_src, mode)
                else:
                    fb_df, src_lbl, fb_status = select_warm_fallback(cal_src, s_grp, h_grp)

                fb_n = len(fb_df)
                fb_w = int(fb_df["CSD_ID"].nunique())
                fb_rel = classify_reliability(fb_n, fb_w)

                fb_rows.append({
                    "Regime": regime,
                    "Split_ID": split_id,
                    "Method": method_name,
                    "Original_Group": grp,
                    "Original_Cal_Rows": orig_n,
                    "Original_Unique_Wells": orig_w,
                    "Original_Reliability": orig_rel,
                    "Actual_Source_Group": src_lbl,
                    "Fallback_Status": fb_status,
                    "Fallback_Cal_Rows": fb_n,
                    "Fallback_Unique_Wells": fb_w,
                    "Fallback_Reliability": fb_rel,
                })

                for lvl, alpha in [(90, 0.10), (95, 0.05)]:
                    if "SplitConf" in method_name:
                        scores = fb_df["Calibration_Residual"].to_numpy()
                    else:
                        sc_col = "E90_Score" if lvl == 90 else "E95_Score"
                        scores = fb_df[sc_col].to_numpy()
                    q_val, q_lvl, k, is_inf = conformal_quantile(scores, alpha, mode)
                    q_rows.append({
                        "Regime": regime,
                        "Split_ID": split_id,
                        "Model": "XGBRegressor_A3",
                        "Method": method_name,
                        "Coverage_Level": lvl,
                        "Alpha": alpha,
                        "Original_Group": grp,
                        "Actual_Source_Group": src_lbl,
                        "Fallback_Status": fb_status,
                        "Calibration_Row_Count": fb_n,
                        "Unique_Well_Count": fb_w,
                        "Reliability_Classification": fb_rel,
                        "q_level": q_lvl,
                        "k": k,
                        "Quantile": np.nan if is_inf else q_val,
                        "Is_Inf": is_inf,
                    })

    q_df = pd.DataFrame(q_rows)
    q_df.to_csv(OUT_DIR / "task11_a3_calibration_quantiles.csv", index=False)
    pd.DataFrame(fb_rows).drop_duplicates().to_csv(OUT_DIR / "task11_a3_fallback_audit.csv", index=False)

    # 5. Construct A3 intervals
    for method_name, pfx, _ in METHODS:
        for lvl in (90, 95):
            sub_q = q_df[(q_df["Method"] == method_name) & (q_df["Coverage_Level"] == lvl)][
                ["Regime", "Split_ID", "Original_Group", "Quantile", "Is_Inf"]
            ].rename(columns={"Original_Group": "A3_Combined_Group"})
            m = eval_df[["Regime", "Split_ID", "A3_Combined_Group"]].merge(
                sub_q, on=["Regime", "Split_ID", "A3_Combined_Group"], how="left"
            )
            q_arr = m["Quantile"].to_numpy()
            inf_arr = m["Is_Inf"].to_numpy()
            if "SplitConf" in method_name:
                yhat = eval_df["Predicted_WatLevel"].to_numpy()
                lo = np.where(inf_arr, -np.inf, yhat - q_arr)
                hi = np.where(inf_arr, np.inf, yhat + q_arr)
            else:
                qlo = eval_df[f"CQR_Lo{lvl}_Raw"].to_numpy()
                qhi = eval_df[f"CQR_Hi{lvl}_Raw"].to_numpy()
                lo = np.where(inf_arr, -np.inf, qlo - q_arr)
                hi = np.where(inf_arr, np.inf, qhi + q_arr)
            eval_df[f"{pfx}_Lower_{lvl}"] = lo
            eval_df[f"{pfx}_Upper_{lvl}"] = hi

    for r in REGIMES:
        eval_df[eval_df["Regime"] == r].to_csv(
            OUT_DIR / f"task11_a3_intervals_{REGIME_FILES[r]}.csv", index=False
        )

    # 6. Metrics by split and regime
    ms_rows = []
    for (regime, split_id), sp_df in eval_df.groupby(["Regime", "Split_ID"]):
        cohorts = ["ALL", "Warm_Start", "Cold_Start"] + sorted(sp_df["A3_Combined_Group"].unique())
        for coh in cohorts:
            sub = sp_df if coh == "ALL" else (sp_df[sp_df["Cohort"] == coh] if coh in ("Warm_Start", "Cold_Start") else sp_df[sp_df["A3_Combined_Group"] == coh])
            if len(sub) == 0:
                continue
            for method_name, pfx, _ in METHODS:
                met = compute_metrics(sub, pfx)
                ms_rows.append({"Regime": regime, "Split_ID": split_id, "Cohort": coh, "Method": method_name, **met})
    ms_df = pd.DataFrame(ms_rows)
    ms_df.to_csv(OUT_DIR / "task11_a3_metrics_by_split.csv", index=False)

    mr_rows = []
    for regime, r_df in eval_df.groupby("Regime"):
        cohorts = ["ALL", "Warm_Start", "Cold_Start"] + sorted(r_df["A3_Combined_Group"].unique())
        for coh in cohorts:
            sub = r_df if coh == "ALL" else (r_df[r_df["Cohort"] == coh] if coh in ("Warm_Start", "Cold_Start") else r_df[r_df["A3_Combined_Group"] == coh])
            if len(sub) == 0:
                continue
            for method_name, pfx, _ in METHODS:
                met = compute_metrics(sub, pfx)
                mr_rows.append({"Regime": regime, "Cohort": coh, "Method": method_name, **met})
    mr_df = pd.DataFrame(mr_rows)
    mr_df.to_csv(OUT_DIR / "task11_a3_metrics_by_regime_group.csv", index=False)

    # 7. Comparisons vs A0, A1, A2 (regime ALL / Warm_Start / Cold_Start)
    for ref_name, ref_df, pfx_map in [
        ("A0", a0, [("SplitConf_Historical", "SplitConf_Hist"), ("SplitConf_Standard", "SplitConf_Std"), ("CQR_Historical", "CQR_Hist"), ("CQR_Standard", "CQR_Std")]),
        ("A1", a1, [("SplitConf_Historical", "A1_SplitConf_Hist"), ("SplitConf_Standard", "A1_SplitConf_Std"), ("CQR_Historical", "A1_CQR_Hist"), ("CQR_Standard", "A1_CQR_Std")]),
        ("A2", a2, [("SplitConf_Historical", "A2_SplitConf_Hist"), ("SplitConf_Standard", "A2_SplitConf_Std"), ("CQR_Historical", "A2_CQR_Hist"), ("CQR_Standard", "A2_CQR_Std")]),
    ]:
        ref_rows = []
        for regime, r_df in ref_df.groupby("Regime"):
            for coh in ["ALL", "Warm_Start", "Cold_Start"]:
                sub = r_df if coh == "ALL" else r_df[r_df["Cohort"] == coh]
                for m_name, pfx in pfx_map:
                    ref_rows.append({"Regime": regime, "Cohort": coh, "Method": m_name, **compute_metrics(sub, pfx)})
        ref_mr = pd.DataFrame(ref_rows)
        comp = mr_df[mr_df["Cohort"].isin(["ALL", "Warm_Start", "Cold_Start"])].merge(
            ref_mr,
            on=["Regime", "Cohort", "Method"],
            suffixes=("_A3", f"_{ref_name}"),
        )
        for m in ["PICP_90", "PICP_95", "MPIW_90", "MPIW_95"]:
            comp[f"Delta_{m}"] = comp[f"{m}_A3"] - comp[f"{m}_{ref_name}"]
        comp.to_csv(OUT_DIR / f"task11_a3_vs_{ref_name.lower()}_comparison_regime.csv", index=False)

    # 8. Manifest
    manifest = {}
    for p in sorted(OUT_DIR.glob("*.csv")):
        manifest[p.name] = sha256_file(p)
    with open(OUT_DIR / "task11_a3_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"TASK 11 COMPLETE: {len(manifest)} CSVs + manifest written.")


if __name__ == "__main__":
    main()
