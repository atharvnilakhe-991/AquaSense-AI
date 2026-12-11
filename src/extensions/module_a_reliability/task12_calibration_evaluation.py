"""Task 12: Comprehensive Evaluation of Conformal Calibration Methods (A0-A3).

Evaluation-only script comparing A0 (Global), A1 (Staleness), A2 (History),
and A3 (Combined Staleness x History) across Temporal_Holdout,
Repeated_Grouped_Well, and Spatial_Cluster regimes.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
A0_DIR = ROOT / "data/processed/advanced_ml/extensions/module_a_reliability/task08_global_conformal"
A1_DIR = ROOT / "data/processed/advanced_ml/extensions/module_a_reliability/task09_staleness_conformal"
A2_DIR = ROOT / "data/processed/advanced_ml/extensions/module_a_reliability/task10_history_conformal"
A3_DIR = ROOT / "data/processed/advanced_ml/extensions/module_a_reliability/task11_combined_conformal"
OUT_DIR = ROOT / "data/processed/advanced_ml/extensions/module_a_reliability/task12_calibration_evaluation"
FIG_DIR = OUT_DIR / "figures"

REGIMES = ["Temporal_Holdout", "Repeated_Grouped_Well", "Spatial_Cluster"]
REGIME_FILES = {
    "Temporal_Holdout": "temporal",
    "Repeated_Grouped_Well": "repeated",
    "Spatial_Cluster": "spatial",
}
APPROACHES = [
    ("A0", A0_DIR, "task08_a0_intervals", {"SplitConf_Hist": "SplitConf_Hist", "SplitConf_Std": "SplitConf_Std", "CQR_Hist": "CQR_Hist", "CQR_Std": "CQR_Std"}),
    ("A1", A1_DIR, "task09_a1_intervals", {"SplitConf_Hist": "A1_SplitConf_Hist", "SplitConf_Std": "A1_SplitConf_Std", "CQR_Hist": "A1_CQR_Hist", "CQR_Std": "A1_CQR_Std"}),
    ("A2", A2_DIR, "task10_a2_intervals", {"SplitConf_Hist": "A2_SplitConf_Hist", "SplitConf_Std": "A2_SplitConf_Std", "CQR_Hist": "A2_CQR_Hist", "CQR_Std": "A2_CQR_Std"}),
    ("A3", A3_DIR, "task11_a3_intervals", {"SplitConf_Hist": "A3_SplitConf_Hist", "SplitConf_Std": "A3_SplitConf_Std", "CQR_Hist": "A3_CQR_Hist", "CQR_Std": "A3_CQR_Std"}),
]
METHODS = ["SplitConf_Hist", "SplitConf_Std", "CQR_Hist", "CQR_Std"]
KEYS = ["Regime", "Split_ID", "CSD_ID", "DateMsr", "Row_Seq"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def eval_interval_metrics(y: np.ndarray, lo: np.ndarray, hi: np.ndarray, lvl: int) -> dict[str, Any]:
    alpha = 0.10 if lvl == 90 else 0.05
    n = len(y)
    covered = (y >= lo) & (y <= hi)
    picp = float(np.mean(covered))
    w = hi - lo
    fin = np.isfinite(w)
    n_fin = int(fin.sum())
    n_inf = int((~fin).sum())

    lo_miss = y < lo
    hi_miss = y > hi
    lo_exc = np.maximum(lo - y, 0.0)
    hi_exc = np.maximum(y - hi, 0.0)
    tot_exc = lo_exc + hi_exc

    # Interval score on finite intervals; +inf on infinite intervals
    iscore = np.where(
        fin,
        w + (2.0 / alpha) * lo_exc + (2.0 / alpha) * hi_exc,
        np.inf,
    )
    iscore_fin = iscore[fin]

    out: dict[str, Any] = {
        "N": n,
        "Nominal": lvl / 100.0,
        "PICP": picp,
        "Coverage_Error": picp - (lvl / 100.0),
        "Coverage_Diff_pp": (picp - (lvl / 100.0)) * 100.0,
        "n_finite": n_fin,
        "n_inf": n_inf,
        "Lower_Miss_Count": int(lo_miss.sum()),
        "Upper_Miss_Count": int(hi_miss.sum()),
        "Lower_Miss_Rate": float(np.mean(lo_miss)),
        "Upper_Miss_Rate": float(np.mean(hi_miss)),
        "Mean_Exceedance": float(np.mean(tot_exc[fin])) if n_fin > 0 else np.nan,
        "Median_Exceedance": float(np.median(tot_exc[fin])) if n_fin > 0 else np.nan,
        "P90_Exceedance": float(np.percentile(tot_exc[fin], 90)) if n_fin > 0 else np.nan,
        "Mean_Interval_Score": float(np.mean(iscore_fin)) if n_fin > 0 else np.nan,
        "Median_Interval_Score": float(np.median(iscore_fin)) if n_fin > 0 else np.nan,
    }
    if n_fin > 0:
        wf = w[fin]
        out.update({
            "MPIW": float(np.mean(wf)),
            "MedWidth": float(np.median(wf)),
            "StdWidth": float(np.std(wf, ddof=1)) if n_fin > 1 else 0.0,
            "P25Width": float(np.percentile(wf, 25)),
            "P75Width": float(np.percentile(wf, 75)),
            "P90Width": float(np.percentile(wf, 90)),
            "MaxWidth": float(np.max(wf)),
        })
    else:
        out.update({k: np.nan for k in ["MPIW", "MedWidth", "StdWidth", "P25Width", "P75Width", "P90Width", "MaxWidth"]})
    return out


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Load & audit all A0-A3 interval files
    frames: dict[str, pd.DataFrame] = {}
    audit_rows = []
    for app, d, stem, _ in APPROACHES:
        parts = [pd.read_csv(d / f"{stem}_{REGIME_FILES[r]}.csv") for r in REGIMES]
        df = pd.concat(parts, ignore_index=True)
        dup = int(df.duplicated(KEYS).sum())
        frames[app] = df
        audit_rows.append({
            "Approach": app,
            "Total_Rows": len(df),
            "Temporal_Rows": int((df["Regime"] == "Temporal_Holdout").sum()),
            "Repeated_Rows": int((df["Regime"] == "Repeated_Grouped_Well").sum()),
            "Spatial_Rows": int((df["Regime"] == "Spatial_Cluster").sum()),
            "Duplicate_Keys": dup,
        })

    base = frames["A0"][KEYS + ["Observed_WatLevel", "Predicted_WatLevel", "Cohort"]].copy()
    for app in ["A1", "A2", "A3"]:
        m = base.merge(frames[app][KEYS + ["Observed_WatLevel", "Predicted_WatLevel", "Cohort"]], on=KEYS, suffixes=("_0", "_x"))
        assert len(m) == 11820, f"Alignment mismatch for {app}: {len(m)}"
        obs_mis = int((np.abs(m["Observed_WatLevel_0"] - m["Observed_WatLevel_x"]) > 1e-12).sum())
        pred_mis = int((np.abs(m["Predicted_WatLevel_0"] - m["Predicted_WatLevel_x"]) > 1e-12).sum())
        coh_mis = int((m["Cohort_0"] != m["Cohort_x"]).sum())
        assert obs_mis == 0 and pred_mis == 0 and coh_mis == 0
    pd.DataFrame(audit_rows).to_csv(OUT_DIR / "task12_input_integrity_audit.csv", index=False)

    # 2. Compute metrics by regime, split, cohort, and tail-error analysis
    reg_rows, sp_rows, coh_rows, tail_rows = [], [], [], []
    for app, _, _, pfx_map in APPROACHES:
        df = frames[app]
        for method in METHODS:
            pfx = pfx_map[method]
            for lvl in (90, 95):
                # By regime
                for regime, r_df in df.groupby("Regime"):
                    met = eval_interval_metrics(r_df["Observed_WatLevel"].to_numpy(), r_df[f"{pfx}_Lower_{lvl}"].to_numpy(), r_df[f"{pfx}_Upper_{lvl}"].to_numpy(), lvl)
                    reg_rows.append({"Approach": app, "Method": method, "Level": lvl, "Regime": regime, "Wells": int(r_df["CSD_ID"].nunique()), **met})
                    tail_rows.append({"Approach": app, "Method": method, "Level": lvl, "Regime": regime, "Lower_Miss_Count": met["Lower_Miss_Count"], "Upper_Miss_Count": met["Upper_Miss_Count"], "Lower_Miss_Rate": met["Lower_Miss_Rate"], "Upper_Miss_Rate": met["Upper_Miss_Rate"], "Mean_Exceedance": met["Mean_Exceedance"], "P90_Exceedance": met["P90_Exceedance"]})
                # By split
                for (regime, split_id), s_df in df.groupby(["Regime", "Split_ID"]):
                    met = eval_interval_metrics(s_df["Observed_WatLevel"].to_numpy(), s_df[f"{pfx}_Lower_{lvl}"].to_numpy(), s_df[f"{pfx}_Upper_{lvl}"].to_numpy(), lvl)
                    sp_rows.append({"Approach": app, "Method": method, "Level": lvl, "Regime": regime, "Split_ID": split_id, "Wells": int(s_df["CSD_ID"].nunique()), **met})
                # By cohort
                for (regime, coh), c_df in df.groupby(["Regime", "Cohort"]):
                    met = eval_interval_metrics(c_df["Observed_WatLevel"].to_numpy(), c_df[f"{pfx}_Lower_{lvl}"].to_numpy(), c_df[f"{pfx}_Upper_{lvl}"].to_numpy(), lvl)
                    coh_rows.append({"Approach": app, "Method": method, "Level": lvl, "Regime": regime, "Cohort": coh, "Wells": int(c_df["CSD_ID"].nunique()), **met})

    reg_df = pd.DataFrame(reg_rows)
    sp_df = pd.DataFrame(sp_rows)
    coh_df = pd.DataFrame(coh_rows)
    tail_df = pd.DataFrame(tail_rows)

    reg_df.to_csv(OUT_DIR / "task12_metrics_by_regime.csv", index=False)
    sp_df.to_csv(OUT_DIR / "task12_metrics_by_split.csv", index=False)
    coh_df.to_csv(OUT_DIR / "task12_metrics_by_cohort.csv", index=False)
    tail_df.to_csv(OUT_DIR / "task12_tail_error_analysis.csv", index=False)

    # 3. Conditioning-group metrics (A1: A1_Group, A2: A2_Group, A3: A3_Combined_Group)
    grp_rows = []
    for app, col in [("A1", "A1_Group"), ("A2", "A2_Group"), ("A3", "A3_Combined_Group")]:
        df = frames[app]
        pfx_map = dict(APPROACHES)[app] if False else [x[3] for x in APPROACHES if x[0] == app][0]
        for method in METHODS:
            pfx = pfx_map[method]
            for lvl in (90, 95):
                for (regime, grp), g_df in df.groupby(["Regime", col]):
                    met = eval_interval_metrics(g_df["Observed_WatLevel"].to_numpy(), g_df[f"{pfx}_Lower_{lvl}"].to_numpy(), g_df[f"{pfx}_Upper_{lvl}"].to_numpy(), lvl)
                    grp_rows.append({"Approach": app, "Method": method, "Level": lvl, "Regime": regime, "Group": grp, "Wells": int(g_df["CSD_ID"].nunique()), **met})
    pd.DataFrame(grp_rows).to_csv(OUT_DIR / "task12_metrics_by_conditioning_group.csv", index=False)

    # 4. Coverage stability across splits
    stab_df = (
        sp_df.groupby(["Approach", "Method", "Level", "Regime"])
        .agg(
            Splits=("Split_ID", "nunique"),
            Mean_PICP=("PICP", "mean"),
            Min_PICP=("PICP", "min"),
            Max_PICP=("PICP", "max"),
            Std_PICP=("PICP", "std"),
            Mean_MPIW=("MPIW", "mean"),
            Max_MPIW=("MPIW", "max"),
            Splits_Below_Nominal=("Coverage_Error", lambda s: int((s < 0).sum())),
        )
        .reset_index()
    )
    stab_df.to_csv(OUT_DIR / "task12_coverage_stability.csv", index=False)

    # 5. A0-A3 comparisons (regime-level paired deltas)
    comp_pairs = [("A1", "A0"), ("A2", "A0"), ("A3", "A0"), ("A3", "A1"), ("A3", "A2")]
    comp_rows = []
    for a_new, a_ref in comp_pairs:
        d_new = reg_df[reg_df["Approach"] == a_new]
        d_ref = reg_df[reg_df["Approach"] == a_ref]
        m = d_new.merge(d_ref, on=["Method", "Level", "Regime"], suffixes=("_new", "_ref"))
        for _, r in m.iterrows():
            comp_rows.append({
                "Comparison": f"{a_new}_vs_{a_ref}",
                "Method": r["Method"],
                "Level": r["Level"],
                "Regime": r["Regime"],
                "PICP_new": r["PICP_new"],
                "PICP_ref": r["PICP_ref"],
                "Delta_PICP_pp": (r["PICP_new"] - r["PICP_ref"]) * 100.0,
                "MPIW_new": r["MPIW_new"],
                "MPIW_ref": r["MPIW_ref"],
                "Delta_MPIW": r["MPIW_new"] - r["MPIW_ref"],
                "Rel_MPIW_Pct": ((r["MPIW_new"] - r["MPIW_ref"]) / r["MPIW_ref"] * 100.0) if pd.notna(r["MPIW_ref"]) and r["MPIW_ref"] > 0 else np.nan,
                "Delta_Interval_Score": r["Mean_Interval_Score_new"] - r["Mean_Interval_Score_ref"],
            })
    pd.DataFrame(comp_rows).to_csv(OUT_DIR / "task12_a0_a3_comparisons.csv", index=False)

    # 6. Fallback impact summary (A1, A2, A3)
    fb_rows = []
    for app, d, fname in [
        ("A1", A1_DIR, "task09_a1_fallback_audit.csv"),
        ("A2", A2_DIR, "task10_a2_fallback_audit.csv"),
        ("A3", A3_DIR, "task11_a3_fallback_audit.csv"),
    ]:
        fb = pd.read_csv(d / fname)
        col = "Fallback_Status" if "Fallback_Status" in fb.columns else fb.columns[-1]
        for k, v in fb[col].value_counts().items():
            fb_rows.append({"Approach": app, "Fallback_Status": k, "Audit_Records": int(v)})
    pd.DataFrame(fb_rows).to_csv(OUT_DIR / "task12_fallback_impact.csv", index=False)

    # 7. Method ranking (by Mean_Interval_Score and PICP_Error)
    rank_df = reg_df.copy()
    rank_df["Abs_Cov_Err"] = rank_df["Coverage_Error"].abs()
    rank_df["Rank_Interval_Score"] = rank_df.groupby(["Regime", "Level", "Method"])["Mean_Interval_Score"].rank(method="min")
    rank_df["Rank_Abs_Cov_Err"] = rank_df.groupby(["Regime", "Level", "Method"])["Abs_Cov_Err"].rank(method="min")
    rank_df.to_csv(OUT_DIR / "task12_method_ranking.csv", index=False)

    # 8. Generate key visualizations
    for lvl in (90, 95):
        sub = reg_df[(reg_df["Level"] == lvl) & (reg_df["Method"] == "SplitConf_Std")]
        piv = sub.pivot(index="Regime", columns="Approach", values="PICP")
        ax = piv.plot(kind="bar", figsize=(8, 4), ylim=(0.75, 1.0))
        ax.axhline(lvl / 100.0, color="red", linestyle="--", label=f"Nominal {lvl}%")
        ax.set_title(f"A0-A3 PICP{lvl} (SplitConf_Std)")
        ax.set_ylabel("PICP")
        plt.tight_layout()
        plt.savefig(FIG_DIR / f"fig_picp{lvl}_comparison.png", dpi=150)
        plt.close()

        piv_w = sub.pivot(index="Regime", columns="Approach", values="MPIW")
        ax = piv_w.plot(kind="bar", figsize=(8, 4))
        ax.set_title(f"A0-A3 MPIW{lvl} (SplitConf_Std)")
        ax.set_ylabel("Mean Width")
        plt.tight_layout()
        plt.savefig(FIG_DIR / f"fig_mpiw{lvl}_comparison.png", dpi=150)
        plt.close()

    # 9. Manifest
    manifest = {}
    for p in sorted(OUT_DIR.glob("*.csv")):
        manifest[p.name] = sha256_file(p)
    for p in sorted(FIG_DIR.glob("*.png")):
        manifest[f"figures/{p.name}"] = sha256_file(p)
    with open(OUT_DIR / "task12_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"TASK 12 COMPLETE: {len(manifest)} artifacts + manifest written.")


if __name__ == "__main__":
    main()
