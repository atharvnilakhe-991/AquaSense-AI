"""Phase 1 Module A — Task 5: Reproducible Staleness Distribution, Error, and Uncertainty Analysis.

Analyzes the three Grade A Stage 08.9 persisted interval files strictly separately
(Temporal, Repeated Grouped-Well, and Spatial Cluster) without pooling across regimes,
without inferring the missing Model identifier, without modifying any frozen baseline
artifact, and without setting final reliability thresholds (reserved for Task 7).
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
    / "task05_staleness_analysis"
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

BIN_SPECS: list[tuple[str, float, float]] = [
    ("<=180d", -np.inf, 180.0),
    ("(180, 365.25]d", 180.0, 365.25),
    ("(365.25, 730.5]d", 365.25, 730.5),
    ("(730.5, 1095.75]d", 730.5, 1095.75),
    (">1095.75d", 1095.75, np.inf),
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


def verify_and_load_inputs() -> tuple[dict[str, pd.DataFrame], dict[str, dict[str, Any]]]:
    """Verify frozen input SHA-256 hashes and row counts before reading into memory."""
    frames: dict[str, pd.DataFrame] = {}
    audit: dict[str, dict[str, Any]] = {}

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

        # Normalize key columns cleanly in memory without mutating disk files.
        df["CSD_ID"] = df["CSD_ID"].astype(str)
        df["Signed_Error"] = df["Predicted_WatLevel"] - df["Observed_WatLevel"]
        frames[regime] = df
        audit[regime] = {
            "relative_path": path.relative_to(REPO_ROOT).as_posix(),
            "bytes": path.stat().st_size,
            "rows": int(len(df)),
            "cols": int(df.shape[1]),
            "expected_sha256": spec["expected_sha256"],
            "verified_sha256": actual_sha,
            "sha256_match": True,
        }

    return frames, audit


def assign_staleness_bin(df: pd.DataFrame) -> pd.Series:
    """Assign each row to an interpretable monitoring-cadence staleness bin or Cold_Start (NaN)."""
    bins = pd.Series("Unassigned", index=df.index, dtype="object")
    cold_mask = df["Warm_Cold_Status"] == "Cold_Start"
    warm_mask = df["Warm_Cold_Status"] == "Warm_Start"

    if not df.loc[cold_mask, "Days_Since_Previous"].isna().all():
        raise ValueError("Found non-NaN Days_Since_Previous on Cold_Start row.")
    if df.loc[warm_mask, "Days_Since_Previous"].isna().any():
        raise ValueError("Found NaN Days_Since_Previous on Warm_Start row.")

    bins.loc[cold_mask] = "Cold_Start (NaN)"
    days = df["Days_Since_Previous"]
    for label, lower, upper in BIN_SPECS:
        if np.isneginf(lower):
            mask = warm_mask & (days <= upper)
        elif np.isposinf(upper):
            mask = warm_mask & (days > lower)
        else:
            mask = warm_mask & (days > lower) & (days <= upper)
        bins.loc[mask] = label

    if (bins == "Unassigned").any():
        raise ValueError("Some rows could not be assigned to a staleness bin.")
    return bins


def summarize_distribution(regime: str, df: pd.DataFrame) -> dict[str, Any]:
    """Compute Section A staleness distribution summary for a single regime."""
    warm = df[df["Warm_Cold_Status"] == "Warm_Start"]
    cold = df[df["Warm_Cold_Status"] == "Cold_Start"]
    days = warm["Days_Since_Previous"].dropna()

    pcts = np.percentile(days, [5, 10, 25, 50, 75, 90, 95, 99])
    return {
        "Regime": regime,
        "Total_Rows": int(len(df)),
        "Warm_Start_Rows": int(len(warm)),
        "Cold_Start_Rows": int(len(cold)),
        "Unique_Wells_Total": int(df["CSD_ID"].nunique()),
        "Unique_Wells_Warm": int(warm["CSD_ID"].nunique()),
        "Unique_Wells_Cold": int(cold["CSD_ID"].nunique()),
        "Num_Splits": int(df["Split_ID"].nunique()),
        "Long_Gap_Flag_1_Count": int((df["Long_Gap_Flag"] == 1).sum()),
        "Very_Long_Gap_Flag_1_Count": int((df["Very_Long_Gap_Flag"] == 1).sum()),
        "Days_LE_Zero_Count": int((days <= 0).sum()),
        "Days_Count": int(len(days)),
        "Days_Mean": float(days.mean()),
        "Days_Median": float(days.median()),
        "Days_Std": float(days.std(ddof=1)),
        "Days_Min": float(days.min()),
        "Days_P5": float(pcts[0]),
        "Days_P10": float(pcts[1]),
        "Days_P25": float(pcts[2]),
        "Days_P50": float(pcts[3]),
        "Days_P75": float(pcts[4]),
        "Days_P90": float(pcts[5]),
        "Days_P95": float(pcts[6]),
        "Days_P99": float(pcts[7]),
        "Days_Max": float(days.max()),
    }


def compute_error_metrics(sub: pd.DataFrame) -> dict[str, Any]:
    """Compute Section B prediction error metrics for a subset."""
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
    """Compute Section C interval width and empirical coverage metrics for a subset."""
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
        "CQR_PICP_90": float(sub["CQR_Covered_90"].astype(float).mean()),
        "CQR_PICP_95": float(sub["CQR_Covered_95"].astype(float).mean()),
        "Conformal_PICP_90": float(sub["Covered_90"].astype(float).mean()),
        "Conformal_PICP_95": float(sub["Covered_95"].astype(float).mean()),
    }


def safe_spearman(x: pd.Series, y: pd.Series) -> tuple[float, float]:
    """Compute Spearman rank correlation safely, treating near-constant arrays (ULP jitter) as constant."""
    x_arr = x.to_numpy(dtype=float)
    y_arr = y.to_numpy(dtype=float)
    if len(x_arr) < 3 or np.ptp(x_arr) <= 1e-9 or np.ptp(y_arr) <= 1e-9:
        return float("nan"), float("nan")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = stats.spearmanr(x_arr, y_arr)
    return float(res.statistic), float(res.pvalue)


def compute_spearman_tables(
    frames: dict[str, pd.DataFrame],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compute within-regime and per-split Spearman correlations on Warm_Start rows."""
    regime_rows: list[dict[str, Any]] = []
    split_rows: list[dict[str, Any]] = []

    for regime, df in frames.items():
        warm = df[df["Warm_Cold_Status"] == "Warm_Start"].copy()
        splits = sorted(warm["Split_ID"].unique().tolist())

        for target in CORRELATION_TARGETS:
            rho_all, p_all = safe_spearman(warm["Days_Since_Previous"], warm[target])
            per_split_rhos: list[float] = []
            per_split_ns: list[int] = []

            for split_id in splits:
                sub = warm[warm["Split_ID"] == split_id]
                rho_s, p_s = safe_spearman(sub["Days_Since_Previous"], sub[target])
                per_split_ns.append(int(len(sub)))
                if not np.isnan(rho_s):
                    per_split_rhos.append(rho_s)
                split_rows.append(
                    {
                        "Regime": regime,
                        "Split_ID": split_id,
                        "Target_Metric": target,
                        "n_warm": int(len(sub)),
                        "n_unique_wells": int(sub["CSD_ID"].nunique()),
                        "Spearman_Rho": rho_s,
                        "P_Value": p_s,
                    }
                )

            regime_rows.append(
                {
                    "Regime": regime,
                    "Target_Metric": target,
                    "n_warm": int(len(warm)),
                    "n_unique_wells": int(warm["CSD_ID"].nunique()),
                    "Num_Splits": int(len(splits)),
                    "Spearman_Rho": rho_all,
                    "P_Value": p_all,
                    "Split_Rho_Mean": float(np.mean(per_split_rhos)) if per_split_rhos else np.nan,
                    "Split_Rho_Std": float(np.std(per_split_rhos, ddof=1)) if len(per_split_rhos) > 1 else np.nan,
                    "Split_Rho_Min": float(np.min(per_split_rhos)) if per_split_rhos else np.nan,
                    "Split_Rho_Max": float(np.max(per_split_rhos)) if per_split_rhos else np.nan,
                    "Split_Warm_N_Min": int(min(per_split_ns)),
                    "Split_Warm_N_Max": int(max(per_split_ns)),
                }
            )

    return pd.DataFrame(regime_rows), pd.DataFrame(split_rows)


def plot_staleness_distributions(frames: dict[str, pd.DataFrame], out_path: Path) -> None:
    """Create 3-panel distribution figure of Days_Since_Previous across regimes."""
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.6), sharey=False)
    colors = {"Temporal": "#1f77b4", "Repeated": "#2ca02c", "Spatial": "#d95f02"}
    thresholds = [(180.0, "180d", 0.96), (365.25, "1y", 0.84), (730.5, "2y", 0.96), (1095.75, "3y", 0.84)]

    for ax, (regime, df) in zip(axes, frames.items()):
        days = df.loc[df["Warm_Cold_Status"] == "Warm_Start", "Days_Since_Previous"].dropna()
        # Focus x-axis on <=1,500d while annotating tail count >1,500d cleanly
        clipped = days[days <= 1500.0]
        tail_n = int((days > 1500.0).sum())
        ax.hist(clipped, bins=np.linspace(0, 1500, 31), color=colors[regime], alpha=0.82, edgecolor="white")
        ymax = ax.get_ylim()[1]
        ax.set_ylim(0, ymax * 1.15)
        for xval, label, yfrac in thresholds:
            ax.axvline(xval, color="#333333", linestyle="--", linewidth=0.9, alpha=0.75)
            ax.text(
                xval + 14,
                ax.get_ylim()[1] * yfrac,
                label,
                va="top",
                ha="left",
                fontsize=8,
                fontweight="bold",
                color="#222222",
            )
        tail_note = f"; >1500d: n={tail_n}, max={int(days.max())}d" if tail_n > 0 else f"; max={int(days.max())}d"
        ax.set_title(
            f"{regime} (Warm N={len(days):,}, Cold N={(df['Warm_Cold_Status']=='Cold_Start').sum()}{tail_note})",
            fontsize=9.6,
            fontweight="bold",
        )
        ax.set_xlim(0, 1520)
        ax.set_xlabel("Days_Since_Previous (days, clipped at 1,500d)", fontsize=9.2)
        ax.set_ylabel("Observation Count", fontsize=9.5)
        ax.grid(axis="y", linestyle=":", alpha=0.5)

    fig.suptitle(
        "Stage 08.9 Warm-Start Observation Staleness Distribution by Evaluation Regime",
        fontsize=12,
        fontweight="bold",
        y=1.02,
    )
    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_error_vs_staleness(error_df: pd.DataFrame, out_path: Path) -> None:
    """Plot MAE and P90_AE across staleness bins and Cold_Start separately per regime."""
    ordered_bins = [spec[0] for spec in BIN_SPECS] + ["Cold_Start (NaN)"]
    short_labels = ["<=180d", "(180,365d]", "(1y,2y]", "(2y,3y]", ">3y", "Cold (NaN)"]
    regimes = ["Temporal", "Repeated", "Spatial"]

    fig, axes = plt.subplots(2, 3, figsize=(15.5, 7.6), sharex=True)
    for col_idx, regime in enumerate(regimes):
        sub = (
            error_df[
                (error_df["Regime"] == regime)
                & (error_df["Staleness_Bin"].isin(ordered_bins))
            ]
            .drop_duplicates(subset=["Staleness_Bin"])
            .set_index("Staleness_Bin")
            .reindex(ordered_bins)
        )
        x = np.arange(len(ordered_bins))
        bar_colors = ["#2b8cbe"] * 5 + ["#e34a33"]

        for row_idx, (metric, ylabel) in enumerate([("MAE", "MAE (ft)"), ("P90_AE", "P90 Absolute Error (ft)")]):
            ax = axes[row_idx, col_idx]
            vals = sub[metric].to_numpy(dtype=float)
            ns = sub["n"].fillna(0).astype(int).to_numpy()
            bars = ax.bar(x, np.nan_to_num(vals, nan=0.0), color=bar_colors, edgecolor="black", linewidth=0.5)
            for idx_b, (bar, val, n_obs) in enumerate(zip(bars, vals, ns)):
                if n_obs == 0 or np.isnan(val):
                    ax.text(bar.get_x() + bar.get_width() / 2, 0.2, "n=0", ha="center", va="bottom", fontsize=7.5)
                else:
                    flag = "*" if n_obs < LOW_SAMPLE_THRESHOLD else ""
                    ax.text(
                        bar.get_x() + bar.get_width() / 2,
                        val,
                        f"{val:.2f}\n(n={n_obs}{flag})",
                        ha="center",
                        va="bottom",
                        fontsize=7.2,
                    )
            ax.set_ylabel(ylabel if col_idx == 0 else "", fontsize=9.5)
            ax.grid(axis="y", linestyle=":", alpha=0.5)
            ax.set_ylim(0, max(1.0, np.nanmax(vals) * 1.28) if not np.all(np.isnan(vals)) else 1.0)
            if row_idx == 0:
                ax.set_title(f"{regime} Regime", fontsize=11, fontweight="bold")
            if row_idx == 1:
                ax.set_xticks(x)
                ax.set_xticklabels(short_labels, rotation=22, ha="right", fontsize=8.5)

    fig.suptitle(
        "Prediction Error (MAE & P90_AE) Across Staleness Bins (* indicates n < 30 low sample)",
        fontsize=12,
        fontweight="bold",
        y=1.01,
    )
    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_uncertainty_vs_staleness(unc_df: pd.DataFrame, out_path: Path) -> None:
    """Plot CQR 90% width and empirical coverage vs nominal 0.90 across staleness bins."""
    ordered_bins = [spec[0] for spec in BIN_SPECS] + ["Cold_Start (NaN)"]
    short_labels = ["<=180d", "(180,365d]", "(1y,2y]", "(2y,3y]", ">3y", "Cold (NaN)"]
    regimes = ["Temporal", "Repeated", "Spatial"]

    fig, axes = plt.subplots(2, 3, figsize=(15.5, 7.6), sharex=True)
    for col_idx, regime in enumerate(regimes):
        sub = (
            unc_df[
                (unc_df["Regime"] == regime)
                & (unc_df["Staleness_Bin"].isin(ordered_bins))
            ]
            .drop_duplicates(subset=["Staleness_Bin"])
            .set_index("Staleness_Bin")
            .reindex(ordered_bins)
        )
        x = np.arange(len(ordered_bins))
        ns = sub["n"].fillna(0).astype(int).to_numpy()

        # Top: CQR 90% Mean Width vs Split Conformal 90% Mean Width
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
                    f"{val:.1f}\n(n={n_obs}{flag})",
                    (xi, val),
                    textcoords="offset points",
                    xytext=(0, y_off),
                    ha="center",
                    fontsize=7.0,
                )
        ymax_w = max(np.nanmax(w_cqr), np.nanmax(w_conf))
        ymin_w = min(np.nanmin(w_cqr), np.nanmin(w_conf))
        ax_w.set_ylim(max(0.0, ymin_w - 8.0), ymax_w * 1.18)
        ax_w.set_title(f"{regime} Regime", fontsize=11, fontweight="bold")
        ax_w.set_ylabel("Mean 90% Width (ft)" if col_idx == 0 else "", fontsize=9.5)
        ax_w.grid(True, linestyle=":", alpha=0.5)
        if col_idx == 0:
            ax_w.legend(fontsize=8, loc="upper left")

        # Bottom: Empirical 90% Coverage (CQR vs Split Conformal) vs 0.90 Nominal
        ax_c = axes[1, col_idx]
        c_cqr = sub["CQR_PICP_90"].to_numpy(dtype=float)
        c_conf = sub["Conformal_PICP_90"].to_numpy(dtype=float)
        ax_c.plot(x, c_cqr, marker="o", linewidth=2, color="#1b9e77", label="CQR 90% PICP")
        ax_c.plot(x, c_conf, marker="s", linestyle="--", linewidth=1.6, color="#7570b3", label="Conformal 90% PICP")
        ax_c.axhline(0.90, color="#d95f02", linestyle="-.", linewidth=1.3, label="Nominal 0.90")
        ax_c.set_ylim(0.0, 1.08)
        ax_c.set_ylabel("Empirical 90% Coverage" if col_idx == 0 else "", fontsize=9.5)
        ax_c.set_xticks(x)
        ax_c.set_xticklabels(short_labels, rotation=22, ha="right", fontsize=8.5)
        ax_c.grid(True, linestyle=":", alpha=0.5)
        if col_idx == 0:
            ax_c.legend(fontsize=8, loc="lower left")

    fig.suptitle(
        "CQR & Split-Conformal 90% Interval Width and Coverage Across Staleness Bins (* indicates n < 30)",
        fontsize=12,
        fontweight="bold",
        y=1.01,
    )
    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    frames, input_audit = verify_and_load_inputs()

    dist_rows: list[dict[str, Any]] = []
    err_rows: list[dict[str, Any]] = []
    unc_rows: list[dict[str, Any]] = []

    ordered_groups = (
        [("Cohort_Summary", "Overall_Warm_Start")]
        + [("Staleness_Bin", spec[0]) for spec in BIN_SPECS]
        + [("Cold_Start_Cohort", "Cold_Start (NaN)")]
    )

    for regime, df in frames.items():
        df["Staleness_Bin"] = assign_staleness_bin(df)
        dist_rows.append(summarize_distribution(regime, df))

        for group_type, label in ordered_groups:
            if label == "Overall_Warm_Start":
                sub = df[df["Warm_Cold_Status"] == "Warm_Start"]
            else:
                sub = df[df["Staleness_Bin"] == label]

            err_rec = {"Regime": regime, "Group_Type": group_type, "Staleness_Bin": label}
            err_rec.update(compute_error_metrics(sub))
            err_rows.append(err_rec)

            unc_rec = {"Regime": regime, "Group_Type": group_type, "Staleness_Bin": label}
            unc_rec.update(compute_uncertainty_metrics(sub))
            unc_rows.append(unc_rec)

    dist_df = pd.DataFrame(dist_rows)
    err_df = pd.DataFrame(err_rows)
    unc_df = pd.DataFrame(unc_rows)
    corr_df, corr_split_df = compute_spearman_tables(frames)

    # Save tabular outputs
    csv_specs: list[tuple[str, pd.DataFrame]] = [
        ("staleness_distribution_summary.csv", dist_df),
        ("staleness_error_by_bin.csv", err_df),
        ("staleness_uncertainty_by_bin.csv", unc_df),
        ("staleness_spearman_correlations.csv", corr_df),
        ("staleness_spearman_by_split.csv", corr_split_df),
    ]
    for fname, df_out in csv_specs:
        df_out.to_csv(OUTPUT_DIR / fname, index=False)

    # Save visualizations
    fig_names = [
        "fig1_staleness_distribution.png",
        "fig2_error_vs_staleness_bins.png",
        "fig3_uncertainty_coverage_vs_staleness.png",
    ]
    plot_staleness_distributions(frames, OUTPUT_DIR / fig_names[0])
    plot_error_vs_staleness(err_df, OUTPUT_DIR / fig_names[1])
    plot_uncertainty_vs_staleness(unc_df, OUTPUT_DIR / fig_names[2])

    # Verify inputs unchanged and emit manifest.json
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

    # Re-verify input hashes post-analysis
    for regime, spec in EXPECTED_INPUTS.items():
        if compute_sha256(spec["path"]) != spec["expected_sha256"]:
            raise RuntimeError(f"Post-run SHA-256 check failed for {spec['path']}")

    import matplotlib as mpl
    import scipy as sp

    manifest = {
        "task_id": "phase1_module_a_task05_staleness_analysis",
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
            "regimes_analyzed_strictly_separately": ["Temporal", "Repeated", "Spatial"],
            "pooled_11820_rows": False,
            "low_sample_flag_threshold": LOW_SAMPLE_THRESHOLD,
            "model_attribution_note": (
                "Model identifier column is absent in persisted 08.9 interval CSVs "
                "and is intentionally not inferred."
            ),
            "final_reliability_thresholds_defined": False,
        },
        "inputs": input_audit,
        "outputs": output_manifest,
    }
    manifest_path = OUTPUT_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Completed Task 5 staleness analysis. Outputs written to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
