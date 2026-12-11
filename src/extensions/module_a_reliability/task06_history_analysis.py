"""Phase 1 Module A — Task 6: Reproducible Observation-History (Previous_Observation_Count) Analysis.

Analyzes the three Grade A Stage 08.9 persisted interval files strictly separately
(Temporal, Repeated Grouped-Well, and Spatial Cluster) using Previous_Observation_Count
as the sole primary explanatory variable. Never pools 11,820 rows as independent,
never infers the missing Model identifier, never reconstructs D_cal residuals,
and reports Repeated/Spatial correlations as descriptive only.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys
import warnings
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats


REPO_ROOT = Path(__file__).resolve().parents[3]
INPUT_DIR = REPO_ROOT / "data" / "processed" / "advanced_ml" / "uncertainty" / "intervals"
OUTPUT_DIR = (
    REPO_ROOT
    / "data"
    / "processed"
    / "advanced_ml"
    / "extensions"
    / "module_a_reliability"
    / "task06_history_analysis"
)

EXPECTED_INPUTS: dict[str, dict[str, Any]] = {
    "Temporal": {
        "path": INPUT_DIR / "prediction_intervals_temporal.csv",
        "expected_rows": 188,
        "expected_sha256": "a25ba4c79d180a1dc161744b97b2cdddeaeac05fec1490d641aa176781548dff",
    },
    "Repeated": {
        "path": INPUT_DIR / "prediction_intervals_repeated.csv",
        "expected_rows": 7788,
        "expected_sha256": "4d96b4f5688dee48488611227bc6bb4ea7b1575db7f45501e7a1040c7a5a2ba4",
    },
    "Spatial": {
        "path": INPUT_DIR / "prediction_intervals_spatial.csv",
        "expected_rows": 3844,
        "expected_sha256": "ea5743f7e84f3c25d66e2eae323dcad877b38d37c8928148674fb2f93e9b67b5",
    },
}

COUNT_GROUPS: list[tuple[str, int, int | None]] = [
    ("0 (Cold_Start)", 0, 0),
    ("1 (Single_Prior)", 1, 1),
    ("2-5", 2, 5),
    ("6-10", 6, 10),
    ("11-15", 11, 15),
    ("16-20", 16, 20),
    ("21-30", 21, 30),
    (">30", 31, None),
]

LOW_SAMPLE_THRESHOLD = 30
CORRELATION_TARGETS = [
    "Absolute_Error",
    "CQR_Interval_Width_90",
    "CQR_Interval_Width_95",
    "Interval_Width_90",
    "Interval_Width_95",
]


def compute_sha256(path: Path) -> str:
    """Compute SHA-256 hex digest of a file."""
    hasher = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def verify_and_load_inputs() -> tuple[dict[str, pd.DataFrame], dict[str, dict[str, Any]], dict[str, Any]]:
    """Verify frozen input SHA-256s, schemas, Warm/Cold mapping, and bound-derived coverage."""
    frames: dict[str, pd.DataFrame] = {}
    audit: dict[str, dict[str, Any]] = {}
    integrity_checks: dict[str, Any] = {}

    for regime, spec in EXPECTED_INPUTS.items():
        path: Path = spec["path"]
        if not path.exists():
            raise FileNotFoundError(f"Required input file missing: {path}")

        actual_sha = compute_sha256(path)
        if actual_sha != spec["expected_sha256"]:
            raise ValueError(
                f"SHA-256 mismatch for {path}: expected {spec['expected_sha256']}, got {actual_sha}"
            )

        df = pd.read_csv(path)
        if len(df) != spec["expected_rows"]:
            raise ValueError(
                f"Row count mismatch for {path}: expected {spec['expected_rows']}, got {len(df)}"
            )

        df["CSD_ID"] = df["CSD_ID"].astype(str)
        df["Signed_Error"] = df["Predicted_WatLevel"] - df["Observed_WatLevel"]

        # Verify strict Warm/Cold mapping against Previous_Observation_Count
        cold_mismatch = int(((df["Warm_Cold_Status"] == "Cold_Start") != (df["Previous_Observation_Count"] == 0)).sum())
        warm_mismatch = int(((df["Warm_Cold_Status"] == "Warm_Start") != (df["Previous_Observation_Count"] > 0)).sum())
        if cold_mismatch != 0 or warm_mismatch != 0:
            raise ValueError(f"Warm/Cold status mismatch in {regime}: cold={cold_mismatch}, warm={warm_mismatch}")

        # Compute empirical coverage directly from Observed_WatLevel & inclusive [Lower, Upper] bounds
        y = df["Observed_WatLevel"]
        df["Calc_Conformal_Covered_90"] = (y >= df["Lower_90"]) & (y <= df["Upper_90"])
        df["Calc_Conformal_Covered_95"] = (y >= df["Lower_95"]) & (y <= df["Upper_95"])
        df["Calc_CQR_Covered_90"] = (y >= df["CQR_Lower_90"]) & (y <= df["CQR_Upper_90"])
        df["Calc_CQR_Covered_95"] = (y >= df["CQR_Lower_95"]) & (y <= df["CQR_Upper_95"])

        cov_mismatches = {
            "Covered_90": int((df["Calc_Conformal_Covered_90"] != df["Covered_90"].astype(bool)).sum()),
            "Covered_95": int((df["Calc_Conformal_Covered_95"] != df["Covered_95"].astype(bool)).sum()),
            "CQR_Covered_90": int((df["Calc_CQR_Covered_90"] != df["CQR_Covered_90"].astype(bool)).sum()),
            "CQR_Covered_95": int((df["Calc_CQR_Covered_95"] != df["CQR_Covered_95"].astype(bool)).sum()),
        }
        width_max_diffs = {
            "Interval_Width_90": float((df["Interval_Width_90"] - (df["Upper_90"] - df["Lower_90"])).abs().max()),
            "Interval_Width_95": float((df["Interval_Width_95"] - (df["Upper_95"] - df["Lower_95"])).abs().max()),
            "CQR_Interval_Width_90": float((df["CQR_Interval_Width_90"] - (df["CQR_Upper_90"] - df["CQR_Lower_90"])).abs().max()),
            "CQR_Interval_Width_95": float((df["CQR_Interval_Width_95"] - (df["CQR_Upper_95"] - df["CQR_Lower_95"])).abs().max()),
        }

        frames[regime] = df
        audit[regime] = {
            "relative_path": path.relative_to(REPO_ROOT).as_posix(),
            "bytes": int(path.stat().st_size),
            "rows": int(len(df)),
            "cols": int(df.shape[1]),
            "expected_sha256": spec["expected_sha256"],
            "verified_sha256": actual_sha,
            "sha256_match": True,
        }
        integrity_checks[regime] = {
            "warm_cold_mapping_mismatches": 0,
            "bound_vs_boolean_coverage_mismatches": cov_mismatches,
            "max_width_bound_abs_diff": width_max_diffs,
        }

    return frames, audit, integrity_checks


def assign_count_group(df: pd.DataFrame) -> pd.Series:
    """Assign each row to its distribution-driven Previous_Observation_Count group."""
    groups = pd.Series("Unassigned", index=df.index, dtype="object")
    cnt = df["Previous_Observation_Count"]
    for label, lo, hi in COUNT_GROUPS:
        if hi is None:
            mask = cnt >= lo
        else:
            mask = (cnt >= lo) & (cnt <= hi)
        groups.loc[mask] = label
    if (groups == "Unassigned").any():
        raise ValueError("Unassigned Previous_Observation_Count rows detected.")
    return groups


def summarize_distribution(regime: str, cohort: str, sub: pd.DataFrame) -> dict[str, Any]:
    """Compute distribution statistics of Previous_Observation_Count for a regime and cohort."""
    vals = sub["Previous_Observation_Count"]
    missing_cnt = int(vals.isna().sum())
    non_null = vals.dropna().to_numpy(dtype=float)
    pcts = np.percentile(non_null, [25, 75, 90, 95])
    return {
        "Regime": regime,
        "Cohort": cohort,
        "rows": int(len(sub)),
        "unique_wells": int(sub["CSD_ID"].nunique()),
        "min": int(np.min(non_null)),
        "max": int(np.max(non_null)),
        "mean": float(np.mean(non_null)),
        "median": float(np.median(non_null)),
        "std": float(np.std(non_null, ddof=1)) if len(non_null) > 1 else np.nan,
        "P25": float(pcts[0]),
        "P75": float(pcts[1]),
        "P90": float(pcts[2]),
        "P95": float(pcts[3]),
        "missing_count": missing_cnt,
        "zero_history_count": int((vals == 0).sum()),
    }


def compute_error_metrics(sub: pd.DataFrame) -> dict[str, Any]:
    """Compute point-prediction error metrics for a subset."""
    n = int(len(sub))
    if n == 0:
        return {
            "n": 0,
            "n_unique_wells": 0,
            "Low_Sample_Flag": True,
            "MAE": np.nan,
            "RMSE": np.nan,
            "MedAE": np.nan,
            "P90_AE": np.nan,
            "P95_AE": np.nan,
            "Error_Std": np.nan,
            "Abs_Error_Std": np.nan,
        }
    abs_err = sub["Absolute_Error"].to_numpy(dtype=float)
    signed_err = sub["Signed_Error"].to_numpy(dtype=float)
    return {
        "n": n,
        "n_unique_wells": int(sub["CSD_ID"].nunique()),
        "Low_Sample_Flag": bool(n < LOW_SAMPLE_THRESHOLD),
        "MAE": float(np.mean(abs_err)),
        "RMSE": float(np.sqrt(np.mean(signed_err ** 2))),
        "MedAE": float(np.median(abs_err)),
        "P90_AE": float(np.percentile(abs_err, 90)),
        "P95_AE": float(np.percentile(abs_err, 95)),
        "Error_Std": float(np.std(signed_err, ddof=1)) if n > 1 else np.nan,
        "Abs_Error_Std": float(np.std(abs_err, ddof=1)) if n > 1 else np.nan,
    }


def compute_uncertainty_metrics(sub: pd.DataFrame) -> dict[str, Any]:
    """Compute interval widths and direct bound-derived empirical coverage metrics."""
    n = int(len(sub))
    if n == 0:
        return {
            "n": 0,
            "n_unique_wells": 0,
            "Low_Sample_Flag": True,
            "CQR_Width_90_Mean": np.nan,
            "CQR_Width_90_Median": np.nan,
            "CQR_Width_95_Mean": np.nan,
            "CQR_Width_95_Median": np.nan,
            "Conformal_Width_90_Mean": np.nan,
            "Conformal_Width_90_Median": np.nan,
            "Conformal_Width_95_Mean": np.nan,
            "Conformal_Width_95_Median": np.nan,
            "CQR_PICP_90": np.nan,
            "CQR_PICP_95": np.nan,
            "Conformal_PICP_90": np.nan,
            "Conformal_PICP_95": np.nan,
        }
    return {
        "n": n,
        "n_unique_wells": int(sub["CSD_ID"].nunique()),
        "Low_Sample_Flag": bool(n < LOW_SAMPLE_THRESHOLD),
        "CQR_Width_90_Mean": float(sub["CQR_Interval_Width_90"].mean()),
        "CQR_Width_90_Median": float(sub["CQR_Interval_Width_90"].median()),
        "CQR_Width_95_Mean": float(sub["CQR_Interval_Width_95"].mean()),
        "CQR_Width_95_Median": float(sub["CQR_Interval_Width_95"].median()),
        "Conformal_Width_90_Mean": float(sub["Interval_Width_90"].mean()),
        "Conformal_Width_90_Median": float(sub["Interval_Width_90"].median()),
        "Conformal_Width_95_Mean": float(sub["Interval_Width_95"].mean()),
        "Conformal_Width_95_Median": float(sub["Interval_Width_95"].median()),
        "CQR_PICP_90": float(sub["Calc_CQR_Covered_90"].astype(float).mean()),
        "CQR_PICP_95": float(sub["Calc_CQR_Covered_95"].astype(float).mean()),
        "Conformal_PICP_90": float(sub["Calc_Conformal_Covered_90"].astype(float).mean()),
        "Conformal_PICP_95": float(sub["Calc_Conformal_Covered_95"].astype(float).mean()),
    }


def safe_spearman_rho(x: pd.Series, y: pd.Series) -> float:
    """Compute Spearman rank correlation safely, treating near-constant arrays as NaN."""
    x_arr = x.to_numpy(dtype=float)
    y_arr = y.to_numpy(dtype=float)
    if len(x_arr) < 3 or float(np.max(x_arr) - np.min(x_arr)) <= 1e-9 or float(np.max(y_arr) - np.min(y_arr)) <= 1e-9:
        return float("nan")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = stats.spearmanr(x_arr, y_arr)
    return float(res.statistic)


def compute_spearman_tables(frames: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compute descriptive regime-level and per-split Spearman correlations."""
    regime_rows: list[dict[str, Any]] = []
    split_rows: list[dict[str, Any]] = []

    for regime, df in frames.items():
        splits = sorted(df["Split_ID"].unique().tolist())
        is_dependent = regime in ("Repeated", "Spatial")

        for cohort_scope, mask in [
            ("Warm_Start", df["Previous_Observation_Count"] > 0),
            ("Overall", pd.Series(True, index=df.index)),
        ]:
            cdf = df[mask]
            for target in CORRELATION_TARGETS:
                rho_all = safe_spearman_rho(cdf["Previous_Observation_Count"], cdf[target])
                split_rhos: list[float] = []
                split_ns: list[int] = []

                for split_id in splits:
                    sub = cdf[cdf["Split_ID"] == split_id]
                    rho_s = safe_spearman_rho(sub["Previous_Observation_Count"], sub[target])
                    split_ns.append(int(len(sub)))
                    if not np.isnan(rho_s):
                        split_rhos.append(rho_s)
                    split_rows.append(
                        {
                            "Regime": regime,
                            "Cohort_Scope": cohort_scope,
                            "Split_ID": split_id,
                            "Target_Metric": target,
                            "n": int(len(sub)),
                            "n_unique_wells": int(sub["CSD_ID"].nunique()),
                            "Spearman_Rho": rho_s,
                        }
                    )

                regime_rows.append(
                    {
                        "Regime": regime,
                        "Cohort_Scope": cohort_scope,
                        "Target_Metric": target,
                        "n": int(len(cdf)),
                        "n_unique_wells": int(cdf["CSD_ID"].nunique()),
                        "Num_Splits": int(len(splits)),
                        "Inference_Note": "Descriptive_Only_Non_Independent" if is_dependent else "Single_Holdout_Descriptive",
                        "Spearman_Rho": rho_all,
                        "Split_Rho_Mean": float(np.mean(split_rhos)) if split_rhos else np.nan,
                        "Split_Rho_Std": float(np.std(split_rhos, ddof=1)) if len(split_rhos) > 1 else np.nan,
                        "Split_Rho_Min": float(np.min(split_rhos)) if split_rhos else np.nan,
                        "Split_Rho_Max": float(np.max(split_rhos)) if split_rhos else np.nan,
                        "Split_N_Min": int(min(split_ns)),
                        "Split_N_Max": int(max(split_ns)),
                    }
                )

    return pd.DataFrame(regime_rows), pd.DataFrame(split_rows)


def compute_well_level_sensitivity(frames: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Aggregate metrics to unique wells within each regime & cohort to check well-level sensitivity."""
    rows: list[dict[str, Any]] = []
    for regime, df in frames.items():
        for cohort, mask in [
            ("Overall", pd.Series(True, index=df.index)),
            ("Warm_Start", df["Previous_Observation_Count"] > 0),
            ("Cold_Start", df["Previous_Observation_Count"] == 0),
        ]:
            sub = df[mask]
            well_agg = sub.groupby("CSD_ID", as_index=False).agg(
                Row_Count=("Previous_Observation_Count", "count"),
                Mean_Prev_Obs_Count=("Previous_Observation_Count", "mean"),
                Mean_Abs_Error=("Absolute_Error", "mean"),
                Mean_CQR_Width_90=("CQR_Interval_Width_90", "mean"),
                Mean_CQR_PICP_90=("Calc_CQR_Covered_90", "mean"),
                Mean_Conformal_PICP_90=("Calc_Conformal_Covered_90", "mean"),
            )
            total_rows = int(len(sub))
            top5_share = float(well_agg["Row_Count"].nlargest(5).sum() / total_rows) if total_rows > 0 else np.nan

            rows.append(
                {
                    "Regime": regime,
                    "Cohort": cohort,
                    "n_rows": total_rows,
                    "n_unique_wells": int(len(well_agg)),
                    "Mean_Rows_Per_Well": float(well_agg["Row_Count"].mean()),
                    "Median_Rows_Per_Well": float(well_agg["Row_Count"].median()),
                    "Max_Rows_Single_Well": int(well_agg["Row_Count"].max()),
                    "Top_5_Wells_Row_Share": top5_share,
                    "Well_Mean_Prev_Obs_Count": float(well_agg["Mean_Prev_Obs_Count"].mean()),
                    "Well_Mean_MAE": float(well_agg["Mean_Abs_Error"].mean()),
                    "Well_Mean_CQR_Width_90": float(well_agg["Mean_CQR_Width_90"].mean()),
                    "Well_Mean_CQR_PICP_90": float(well_agg["Mean_CQR_PICP_90"].mean()),
                    "Well_Mean_Conformal_PICP_90": float(well_agg["Mean_Conformal_PICP_90"].mean()),
                    "Well_Level_Rho_Abs_Error": safe_spearman_rho(
                        well_agg["Mean_Prev_Obs_Count"], well_agg["Mean_Abs_Error"]
                    ),
                    "Well_Level_Rho_CQR_Width_90": safe_spearman_rho(
                        well_agg["Mean_Prev_Obs_Count"], well_agg["Mean_CQR_Width_90"]
                    ),
                    "Well_Level_Rho_CQR_PICP_90": safe_spearman_rho(
                        well_agg["Mean_Prev_Obs_Count"], well_agg["Mean_CQR_PICP_90"]
                    ),
                }
            )
    return pd.DataFrame(rows)


def plot_obs_count_distribution(frames: dict[str, pd.DataFrame], out_path: Path) -> None:
    """Plot Previous_Observation_Count distribution separately for each regime."""
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.6), sharey=False)
    colors = {"Temporal": "#1f77b4", "Repeated": "#2ca02c", "Spatial": "#d95f02"}

    for ax, (regime, df) in zip(axes, frames.items()):
        warm = df.loc[df["Previous_Observation_Count"] > 0, "Previous_Observation_Count"]
        cold_n = int((df["Previous_Observation_Count"] == 0).sum())
        bins = np.arange(0.5, 47.5, 1.0)
        ax.hist(warm, bins=bins, color=colors[regime], alpha=0.82, edgecolor="white", label="Warm_Start (>0)")
        ax.bar(0, cold_n, width=0.85, color="#e34a33", edgecolor="black", linewidth=0.6, label=f"Cold_Start (0, n={cold_n})")

        med = float(df["Previous_Observation_Count"].median())
        p25 = float(np.percentile(df["Previous_Observation_Count"], 25))
        p75 = float(np.percentile(df["Previous_Observation_Count"], 75))
        ax.axvline(med, color="#111111", linestyle="--", linewidth=1.3, label=f"Median={med:.0f} (IQR {p25:.0f}-{p75:.0f})")

        ax.set_title(
            f"{regime} (N={len(df):,}, Wells={df['CSD_ID'].nunique()})",
            fontsize=10.5,
            fontweight="bold",
        )
        ax.set_xlabel("Previous_Observation_Count (count)", fontsize=9.5)
        ax.set_ylabel("Observation Count", fontsize=9.5)
        ax.set_xlim(-1.5, 47)
        ax.grid(axis="y", linestyle=":", alpha=0.5)
        ax.legend(fontsize=7.8, loc="upper right")

    fig.suptitle(
        "Stage 08.9 Previous_Observation_Count Distribution by Validation Regime",
        fontsize=12,
        fontweight="bold",
        y=1.02,
    )
    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_error_vs_obs_count(err_df: pd.DataFrame, out_path: Path) -> None:
    """Plot MAE and P90_AE across Previous_Observation_Count groups per regime."""
    ordered_groups = [g[0] for g in COUNT_GROUPS]
    short_labels = ["0 (Cold)", "1 (Prior1)", "2-5", "6-10", "11-15", "16-20", "21-30", ">30"]
    regimes = ["Temporal", "Repeated", "Spatial"]

    fig, axes = plt.subplots(2, 3, figsize=(16.5, 7.8), sharex=True)
    for col_idx, regime in enumerate(regimes):
        sub = (
            err_df[(err_df["Regime"] == regime) & (err_df["Group_Type"] == "Count_Group")]
            .set_index("Count_Group")
            .reindex(ordered_groups)
        )
        x = np.arange(len(ordered_groups))
        bar_colors = ["#e34a33", "#fd8d3c"] + ["#2b8cbe"] * 6

        for row_idx, (metric, ylabel) in enumerate([("MAE", "MAE (ft)"), ("P90_AE", "P90 Absolute Error (ft)")]):
            ax = axes[row_idx, col_idx]
            vals = sub[metric].to_numpy(dtype=float)
            ns = sub["n"].fillna(0).astype(int).to_numpy()
            bars = ax.bar(x, np.nan_to_num(vals, nan=0.0), color=bar_colors, edgecolor="black", linewidth=0.5)
            for bar, val, n_obs in zip(bars, vals, ns):
                if n_obs == 0 or np.isnan(val):
                    ax.text(bar.get_x() + bar.get_width() / 2, 0.2, "n=0", ha="center", va="bottom", fontsize=7.0)
                else:
                    flag = "*" if n_obs < LOW_SAMPLE_THRESHOLD else ""
                    ax.text(
                        bar.get_x() + bar.get_width() / 2,
                        val,
                        f"{val:.2f}\n({n_obs}{flag})",
                        ha="center",
                        va="bottom",
                        fontsize=6.8,
                    )
            ax.set_ylabel(ylabel if col_idx == 0 else "", fontsize=9.5)
            ax.set_ylim(0, max(1.0, np.nanmax(vals) * 1.28) if not np.all(np.isnan(vals)) else 1.0)
            ax.grid(axis="y", linestyle=":", alpha=0.5)
            if row_idx == 0:
                ax.set_title(f"{regime} Regime", fontsize=11, fontweight="bold")
            if row_idx == 1:
                ax.set_xticks(x)
                ax.set_xticklabels(short_labels, rotation=28, ha="right", fontsize=8.3)

    fig.suptitle(
        "Prediction Error (MAE & P90_AE) Across Previous_Observation_Count Groups (* indicates n < 30)",
        fontsize=12,
        fontweight="bold",
        y=1.01,
    )
    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_uncertainty_coverage_vs_obs_count(unc_df: pd.DataFrame, out_path: Path) -> None:
    """Plot 90% CQR/Conformal interval widths and empirical coverage across count groups."""
    ordered_groups = [g[0] for g in COUNT_GROUPS]
    short_labels = ["0 (Cold)", "1 (Prior1)", "2-5", "6-10", "11-15", "16-20", "21-30", ">30"]
    regimes = ["Temporal", "Repeated", "Spatial"]

    fig, axes = plt.subplots(2, 3, figsize=(16.5, 7.8), sharex=True)
    for col_idx, regime in enumerate(regimes):
        sub = (
            unc_df[(unc_df["Regime"] == regime) & (unc_df["Group_Type"] == "Count_Group")]
            .set_index("Count_Group")
            .reindex(ordered_groups)
        )
        x = np.arange(len(ordered_groups))
        ns = sub["n"].fillna(0).astype(int).to_numpy()

        ax_w = axes[0, col_idx]
        w_cqr = sub["CQR_Width_90_Mean"].to_numpy(dtype=float)
        w_conf = sub["Conformal_Width_90_Mean"].to_numpy(dtype=float)
        ax_w.plot(x, w_cqr, marker="o", linewidth=2, color="#1b9e77", label="CQR 90% Mean Width")
        ax_w.plot(x, w_conf, marker="s", linestyle="--", linewidth=1.6, color="#7570b3", label="Conformal 90% Mean Width")
        for idx_p, (xi, val, n_obs) in enumerate(zip(x, w_cqr, ns)):
            if n_obs > 0 and not np.isnan(val):
                flag = "*" if n_obs < LOW_SAMPLE_THRESHOLD else ""
                y_off = 5 if idx_p % 2 == 0 else -17
                ax_w.annotate(
                    f"{val:.1f}\n({n_obs}{flag})",
                    (xi, val),
                    textcoords="offset points",
                    xytext=(0, y_off),
                    ha="center",
                    fontsize=6.8,
                )
        ymax_w = max(np.nanmax(w_cqr), np.nanmax(w_conf))
        ymin_w = min(np.nanmin(w_cqr), np.nanmin(w_conf))
        ax_w.set_ylim(max(0.0, ymin_w - 8.0), ymax_w * 1.18)
        ax_w.set_title(f"{regime} Regime", fontsize=11, fontweight="bold")
        ax_w.set_ylabel("Mean 90% Width (ft)" if col_idx == 0 else "", fontsize=9.5)
        ax_w.grid(True, linestyle=":", alpha=0.5)
        if col_idx == 0:
            ax_w.legend(fontsize=8, loc="upper right")

        ax_c = axes[1, col_idx]
        c_cqr = sub["CQR_PICP_90"].to_numpy(dtype=float)
        c_conf = sub["Conformal_PICP_90"].to_numpy(dtype=float)
        ax_c.plot(x, c_cqr, marker="o", linewidth=2, color="#1b9e77", label="CQR 90% PICP")
        ax_c.plot(x, c_conf, marker="s", linestyle="--", linewidth=1.6, color="#7570b3", label="Conformal 90% PICP")
        ax_c.axhline(0.90, color="#d95f02", linestyle="-.", linewidth=1.3, label="Nominal 0.90")
        ax_c.set_ylim(0.0, 1.08)
        ax_c.set_ylabel("Empirical 90% Coverage" if col_idx == 0 else "", fontsize=9.5)
        ax_c.set_xticks(x)
        ax_c.set_xticklabels(short_labels, rotation=28, ha="right", fontsize=8.3)
        ax_c.grid(True, linestyle=":", alpha=0.5)
        if col_idx == 0:
            ax_c.legend(fontsize=8, loc="lower left")

    fig.suptitle(
        "CQR & Split-Conformal 90% Width and Empirical Coverage Across Previous_Observation_Count Groups (* indicates n < 30)",
        fontsize=11.8,
        fontweight="bold",
        y=1.01,
    )
    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_warm_vs_cold_comparison(err_df: pd.DataFrame, unc_df: pd.DataFrame, out_path: Path) -> None:
    """Compare Cold_Start (0), Single_Prior (1), and Warm_Start (>=1) per regime."""
    regimes = ["Temporal", "Repeated", "Spatial"]
    cohorts = ["Cold_Start (0)", "1 (Single_Prior)", "Warm_Start"]
    cohort_labels = ["Cold_Start (0)", "Single_Prior (1)", "Warm_Start (>=1)"]
    colors = ["#e34a33", "#fd8d3c", "#2b8cbe"]

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 8.2))
    panels = [
        (axes[0, 0], err_df, "MAE", "MAE (ft)", "Mean Absolute Error (ft)"),
        (axes[0, 1], err_df, "P90_AE", "P90 Absolute Error (ft)", "90th Percentile Absolute Error (ft)"),
        (axes[1, 0], unc_df, "CQR_Width_90_Mean", "Mean Width (ft)", "CQR 90% Mean Interval Width (ft)"),
        (axes[1, 1], unc_df, "CQR_PICP_90", "Empirical Coverage", "CQR 90% Empirical Coverage (vs 0.90)"),
    ]

    x = np.arange(len(regimes))
    width = 0.25

    for ax, src_df, col_name, ylabel, title in panels:
        max_val = 0.0
        for idx_c, (coh, lbl, clr) in enumerate(zip(cohorts, cohort_labels, colors)):
            vals = []
            ns = []
            for reg in regimes:
                row = src_df[(src_df["Regime"] == reg) & (src_df["Count_Group"] == coh)].iloc[0]
                vals.append(float(row[col_name]))
                ns.append(int(row["n"]))
            max_val = max(max_val, float(np.nanmax(vals)))
            bars = ax.bar(x + (idx_c - 1) * width, vals, width=width, color=clr, edgecolor="black", linewidth=0.5, label=lbl)
            for bar, v, n_obs in zip(bars, vals, ns):
                flag = "*" if n_obs < LOW_SAMPLE_THRESHOLD else ""
                fmt = f"{v:.3f}\n({n_obs}{flag})" if col_name == "CQR_PICP_90" else f"{v:.2f}\n({n_obs}{flag})"
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    v,
                    fmt,
                    ha="center",
                    va="bottom",
                    fontsize=6.9,
                )

        if col_name == "CQR_PICP_90":
            ax.axhline(0.90, color="#111111", linestyle="--", linewidth=1.2, label="Nominal 0.90")
            ax.set_ylim(0.0, 1.18)
        else:
            ax.set_ylim(0.0, max_val * 1.25)
        ax.set_xticks(x)
        ax.set_xticklabels(regimes, fontsize=9.8, fontweight="bold")
        ax.set_ylabel(ylabel, fontsize=9.5)
        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.grid(axis="y", linestyle=":", alpha=0.5)
        ax.legend(fontsize=8.0, loc="upper left" if col_name != "CQR_PICP_90" else "lower left")

    fig.suptitle(
        "Descriptive Comparison: Cold_Start (0) vs Single_Prior (1) vs Warm_Start (>=1) (* indicates n < 30)",
        fontsize=12,
        fontweight="bold",
        y=1.01,
    )
    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    frames, input_audit, integrity_checks = verify_and_load_inputs()

    dist_rows: list[dict[str, Any]] = []
    err_rows: list[dict[str, Any]] = []
    unc_rows: list[dict[str, Any]] = []
    exact_rows: list[dict[str, Any]] = []

    for regime, df in frames.items():
        df["Count_Group"] = assign_count_group(df)

        # 1. Distribution summary per regime & cohort
        for cohort, mask in [
            ("Overall", pd.Series(True, index=df.index)),
            ("Warm_Start", df["Previous_Observation_Count"] > 0),
            ("Cold_Start", df["Previous_Observation_Count"] == 0),
        ]:
            dist_rows.append(summarize_distribution(regime, cohort, df[mask]))

        # 2. Cohort summaries + Count_Group summaries
        group_specs: list[tuple[str, str, pd.Series]] = [
            ("Cohort_Summary", "Overall", pd.Series(True, index=df.index)),
            ("Cohort_Summary", "Warm_Start", df["Previous_Observation_Count"] > 0),
            ("Cohort_Summary", "Cold_Start (0)", df["Previous_Observation_Count"] == 0),
        ] + [
            ("Count_Group", label, df["Count_Group"] == label)
            for label, _, _ in COUNT_GROUPS
        ]

        for group_type, label, mask in group_specs:
            sub = df[mask]
            e_rec = {"Regime": regime, "Group_Type": group_type, "Count_Group": label}
            e_rec.update(compute_error_metrics(sub))
            err_rows.append(e_rec)

            u_rec = {"Regime": regime, "Group_Type": group_type, "Count_Group": label}
            u_rec.update(compute_uncertainty_metrics(sub))
            unc_rows.append(u_rec)

        # 3. Exact Previous_Observation_Count values table
        for exact_val in sorted(df["Previous_Observation_Count"].unique().tolist()):
            sub = df[df["Previous_Observation_Count"] == exact_val]
            e_m = compute_error_metrics(sub)
            u_m = compute_uncertainty_metrics(sub)
            rec: dict[str, Any] = {
                "Regime": regime,
                "Previous_Observation_Count": int(exact_val),
                "Cohort": "Cold_Start" if exact_val == 0 else "Warm_Start",
            }
            rec.update(e_m)
            for k, v in u_m.items():
                if k not in ("n", "n_unique_wells", "Low_Sample_Flag"):
                    rec[k] = v
            exact_rows.append(rec)

    dist_df = pd.DataFrame(dist_rows)
    err_df = pd.DataFrame(err_rows)
    unc_df = pd.DataFrame(unc_rows)
    exact_df = pd.DataFrame(exact_rows)
    corr_df, corr_split_df = compute_spearman_tables(frames)
    well_df = compute_well_level_sensitivity(frames)

    csv_specs: list[tuple[str, pd.DataFrame]] = [
        ("history_distribution_summary.csv", dist_df),
        ("history_error_by_count_group.csv", err_df),
        ("history_uncertainty_by_count_group.csv", unc_df),
        ("history_metrics_exact_counts.csv", exact_df),
        ("history_spearman_correlations.csv", corr_df),
        ("history_spearman_by_split.csv", corr_split_df),
        ("history_well_level_sensitivity.csv", well_df),
    ]
    for fname, df_out in csv_specs:
        df_out.to_csv(OUTPUT_DIR / fname, index=False)

    fig_names = [
        "fig1_obs_count_distribution.png",
        "fig2_error_vs_obs_count.png",
        "fig3_uncertainty_coverage_vs_obs_count.png",
        "fig4_warm_vs_cold_comparison.png",
    ]
    plot_obs_count_distribution(frames, OUTPUT_DIR / fig_names[0])
    plot_error_vs_obs_count(err_df, OUTPUT_DIR / fig_names[1])
    plot_uncertainty_coverage_vs_obs_count(unc_df, OUTPUT_DIR / fig_names[2])
    plot_warm_vs_cold_comparison(err_df, unc_df, OUTPUT_DIR / fig_names[3])

    # Re-verify input hashes post-run and emit manifest.json
    for regime, spec in EXPECTED_INPUTS.items():
        if compute_sha256(spec["path"]) != spec["expected_sha256"]:
            raise RuntimeError(f"Post-run SHA-256 verification failed for {spec['path']}")

    output_manifest: list[dict[str, Any]] = []
    for fname, df_out in csv_specs:
        fpath = OUTPUT_DIR / fname
        output_manifest.append(
            {
                "relative_path": fpath.relative_to(REPO_ROOT).as_posix(),
                "type": "csv",
                "rows": int(len(df_out)),
                "cols": int(df_out.shape[1]),
                "bytes": int(fpath.stat().st_size),
                "sha256": compute_sha256(fpath),
            }
        )
    for fname in fig_names:
        fpath = OUTPUT_DIR / fname
        output_manifest.append(
            {
                "relative_path": fpath.relative_to(REPO_ROOT).as_posix(),
                "type": "png",
                "rows": None,
                "cols": None,
                "bytes": int(fpath.stat().st_size),
                "sha256": compute_sha256(fpath),
            }
        )

    import matplotlib as mpl
    import scipy as sp

    manifest = {
        "task_id": "phase1_module_a_task06_history_analysis",
        "created_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "script": Path(__file__).relative_to(REPO_ROOT).as_posix(),
        "python_executable": sys.executable,
        "python_version": sys.version.split()[0],
        "package_versions": {
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scipy": sp.__version__,
            "matplotlib": mpl.__version__,
        },
        "methodological_boundaries": {
            "primary_explanatory_variable": "Previous_Observation_Count",
            "regimes_analyzed_strictly_separately": ["Temporal", "Repeated", "Spatial"],
            "pooled_11820_rows": False,
            "pooled_correlations_descriptive_only": True,
            "low_sample_flag_threshold": LOW_SAMPLE_THRESHOLD,
            "model_attribution_note": (
                "Model identifier column is absent in persisted 08.9 interval CSVs "
                "and is intentionally not inferred."
            ),
            "causal_claims": False,
            "final_reliability_thresholds_defined": False,
        },
        "inputs": input_audit,
        "integrity_checks": integrity_checks,
        "outputs": output_manifest,
    }
    (OUTPUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Completed Task 6 observation-history analysis. Outputs written to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
