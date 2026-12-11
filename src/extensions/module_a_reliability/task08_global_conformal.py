"""Phase 1 Module A — Task 8: Global Conformal Baseline (A0).

Implements the unstratified / Warm-vs-Cold global baseline (A0) strictly from
the recovered Stage 08.9 calibration residuals, CQR scores, and test intervals
under `data/processed/advanced_ml/extensions/module_a_reliability/stage08_9_recovery/`.

Strict Scope & Integrity:
- A0 only (no A1/A2/A3 stratification, no model retraining, no new predictions).
- Calibrated model is strictly `XGBRegressor_A3` (never attribute `RF_A3`).
- Keeps Temporal_Holdout, Repeated_Grouped_Well, and Spatial_Cluster strictly separate.
- Evaluates BOTH Historical 08.9 capped quantiles (with n_cal_cold < 15 pooled fallback)
  and Standard Split-Conformal order statistics (+inf preserved when k > n, no fallback)
  for Split Conformal (Warm_Start vs Cold_Start) and unstratified CQR.
- Applies Task 7 sample-size classifications (`Preferred`, `Acceptable`, `Below_Minimum`
  and Cold-specific `Cold_Dedicated_Eligible`, `Cold_Constrained_95_Tie`, `Cold_Pooled_Fallback`).
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import platform
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import r2_score


REPO_ROOT = Path(__file__).resolve().parents[3]
RECOVERY_DIR = (
    REPO_ROOT
    / "data"
    / "processed"
    / "advanced_ml"
    / "extensions"
    / "module_a_reliability"
    / "stage08_9_recovery"
)
OUTPUT_DIR = (
    REPO_ROOT
    / "data"
    / "processed"
    / "advanced_ml"
    / "extensions"
    / "module_a_reliability"
    / "task08_global_conformal"
)

MODEL_NAME = "XGBRegressor_A3"

# Exact input specifications from verified stage08_9_recovery/manifest.json
INPUT_SPECS: dict[str, dict[str, Any]] = {
    "dcal_residuals_temporal": {
        "path": RECOVERY_DIR / "dcal_residuals_temporal.csv",
        "rows": 409,
        "sha256": "3428a4c3f2a46126b76065890d1a49d66f1cb0fa10961e05840d24a637d4439f",
    },
    "dcal_residuals_repeated": {
        "path": RECOVERY_DIR / "dcal_residuals_repeated.csv",
        "rows": 6247,
        "sha256": "60b9463358ec0f3fca7506f5dc3a95fc9da3fcbfef4eaca09e69bd73c891ccd3",
    },
    "dcal_residuals_spatial": {
        "path": RECOVERY_DIR / "dcal_residuals_spatial.csv",
        "rows": 3272,
        "sha256": "75efe5ca8e63478f98de50e794f03db886a6c3a2383245e93b5d482527bc8764",
    },
    "dcal_cqr_scores_temporal": {
        "path": RECOVERY_DIR / "dcal_cqr_scores_temporal.csv",
        "rows": 409,
        "sha256": "8e0e0c828fdeb038d6b05118d305e6beb5b8abef1ead16d90d6bf81f1ea9146c",
    },
    "dcal_cqr_scores_repeated": {
        "path": RECOVERY_DIR / "dcal_cqr_scores_repeated.csv",
        "rows": 6247,
        "sha256": "eaaca87f8fd8c672b6b9e856e585d00e7d8c0267273b9039eb087206d1a3d930",
    },
    "dcal_cqr_scores_spatial": {
        "path": RECOVERY_DIR / "dcal_cqr_scores_spatial.csv",
        "rows": 3272,
        "sha256": "0b3f640ee2c9a34c44af9f259d5240c030709d18634704f2104a90666a24d4d1",
    },
    "prediction_intervals_temporal": {
        "path": RECOVERY_DIR / "prediction_intervals_temporal.csv",
        "rows": 188,
        "sha256": "58342b2becc8fe1be9f812597aa61e0d45ddb35230682c17102322d18281ae1a",
    },
    "prediction_intervals_repeated": {
        "path": RECOVERY_DIR / "prediction_intervals_repeated.csv",
        "rows": 7788,
        "sha256": "07184e45a1ad9f3eecde0b2d6fd1f2dfcb79ff6409df14cbaefe1d33b2d3f4bb",
    },
    "prediction_intervals_spatial": {
        "path": RECOVERY_DIR / "prediction_intervals_spatial.csv",
        "rows": 3844,
        "sha256": "345ed3aa90a84de894ff960414ad0e6fc38455e4d3c4a588ac0d45116d8c922d",
    },
}

REGIME_SPECS: list[tuple[str, str, str, str, str]] = [
    (
        "Temporal_Holdout",
        "temporal",
        "dcal_residuals_temporal",
        "dcal_cqr_scores_temporal",
        "prediction_intervals_temporal",
    ),
    (
        "Repeated_Grouped_Well",
        "repeated",
        "dcal_residuals_repeated",
        "dcal_cqr_scores_repeated",
        "prediction_intervals_repeated",
    ),
    (
        "Spatial_Cluster",
        "spatial",
        "dcal_residuals_spatial",
        "dcal_cqr_scores_spatial",
        "prediction_intervals_spatial",
    ),
]

# Task 7 sample-size policy constants
MIN_ROWS_WARM = 30
MIN_WELLS_WARM = 15
PREF_ROWS_WARM = 50
PREF_WELLS_WARM = 25
COLD_DEDICATED_MIN = 30
COLD_CONSTRAINED_MIN = 15  # Matches Stage 08.9 n_cold >= 15 pooled fallback threshold

METHODS: list[tuple[str, str]] = [
    ("SplitConf_Historical", "SplitConf_Hist"),
    ("SplitConf_Standard", "SplitConf_Std"),
    ("CQR_Historical", "CQR_Hist"),
    ("CQR_Standard", "CQR_Std"),
]


def compute_sha256(path: Path) -> str:
    """Compute SHA-256 hex digest of a file."""
    hasher = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def verify_and_load_inputs() -> tuple[dict[str, pd.DataFrame], dict[str, dict[str, Any]]]:
    """Verify all 9 recovered Stage 08.9 CSVs by SHA-256, row count, and schema."""
    frames: dict[str, pd.DataFrame] = {}
    audit: dict[str, dict[str, Any]] = {}

    for key, spec in INPUT_SPECS.items():
        path: Path = spec["path"]
        if not path.exists():
            raise FileNotFoundError(f"Missing required input: {path}")
        actual_sha = compute_sha256(path)
        if actual_sha != spec["sha256"]:
            raise ValueError(f"SHA-256 mismatch for {path}: expected {spec['sha256']}, got {actual_sha}")

        df = pd.read_csv(path)
        if len(df) != spec["rows"]:
            raise ValueError(f"Row count mismatch for {path}: expected {spec['rows']}, got {len(df)}")

        df["CSD_ID"] = df["CSD_ID"].astype(str)
        if "Model" in df.columns:
            models = df["Model"].unique().tolist()
            if models != [MODEL_NAME]:
                raise ValueError(f"Unexpected Model values in {key}: {models} (expected [{MODEL_NAME}])")

        if key.startswith("dcal_residuals_"):
            resid_diff = float(np.max(np.abs(np.abs(df["Observed_WatLevel"] - df["Predicted_WatLevel"]) - df["Calibration_Residual"])))
            if resid_diff > 1e-12:
                raise ValueError(f"Residual consistency check failed in {key}: max_diff={resid_diff}")
            cohort_bad = int(((df["Cohort"] == "Cold_Start") != (df["Previous_Observation_Count"] == 0)).sum())
            if cohort_bad != 0:
                raise ValueError(f"Cohort vs Previous_Observation_Count mismatch in {key}: {cohort_bad}")

        if key.startswith("prediction_intervals_"):
            cohort_bad = int(((df["Warm_Cold_Status"] == "Cold_Start") != (df["Previous_Observation_Count"] == 0)).sum())
            if cohort_bad != 0:
                raise ValueError(f"Warm_Cold_Status vs Previous_Observation_Count mismatch in {key}: {cohort_bad}")

        frames[key] = df
        audit[key] = {
            "relative_path": path.relative_to(REPO_ROOT).as_posix(),
            "rows": int(len(df)),
            "cols": int(df.shape[1]),
            "bytes": int(path.stat().st_size),
            "sha256": actual_sha,
            "verified_pre_run": True,
        }

    return frames, audit


def classify_task7_tier(n_rows: int, n_wells: int) -> str:
    """Classify sample size using Task 7 Preferred / Acceptable / Below_Minimum thresholds."""
    if n_rows >= PREF_ROWS_WARM and n_wells >= PREF_WELLS_WARM:
        return "Preferred"
    if n_rows >= MIN_ROWS_WARM and n_wells >= MIN_WELLS_WARM:
        return "Acceptable"
    return "Below_Minimum"


def classify_task7_cold_policy(cohort: str, n_rows: int, n_wells: int) -> str:
    """Classify Cold_Start under Task 7 cold rules, otherwise Warm Preferred/Acceptable/Below_Minimum."""
    if cohort == "Cold_Start":
        if n_rows >= COLD_DEDICATED_MIN and n_wells >= COLD_DEDICATED_MIN:
            return "Cold_Dedicated_Eligible"
        if n_rows >= COLD_CONSTRAINED_MIN:
            return "Cold_Constrained_95_Tie"
        return "Cold_Pooled_Fallback"
    return classify_task7_tier(n_rows, n_wells)


def compute_historical_quantile(scores: np.ndarray, alpha: float) -> tuple[float, float]:
    """Exact Stage 08.9 capped conformal quantile: q_level=min(1.0, ceil((n+1)*(1-alpha))/n), method='higher'."""
    scores = np.asarray(scores, dtype=float)
    n = len(scores)
    if n == 0:
        return float("nan"), float("nan")
    q_level = float(min(1.0, np.ceil((n + 1) * (1.0 - alpha)) / n))
    return float(np.quantile(scores, q_level, method="higher")), q_level


def compute_standard_quantile(scores: np.ndarray, alpha: float) -> tuple[float, int]:
    """Standard split-conformal order statistic: k=ceil((n+1)*(1-alpha)); +inf when k > n."""
    scores = np.asarray(scores, dtype=float)
    n = len(scores)
    k = int(np.ceil((n + 1) * (1.0 - alpha)))
    if n == 0 or k > n or k < 1:
        return float("inf"), k
    sorted_scores = np.sort(scores)
    return float(sorted_scores[k - 1]), k


def compute_interval_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    lower_90: np.ndarray,
    upper_90: np.ndarray,
    lower_95: np.ndarray,
    upper_95: np.ndarray,
) -> dict[str, Any]:
    """Compute point and interval metrics preserving +inf explicitly."""
    err = y_pred - y_true
    abs_err = np.abs(err)

    def _for_level(lo: np.ndarray, hi: np.ndarray, nominal: float) -> dict[str, Any]:
        cov = (y_true >= lo) & (y_true <= hi)
        widths = hi - lo
        inf_mask = np.isinf(widths)
        n_inf = int(np.sum(inf_mask))
        n_fin = int(np.sum(np.isfinite(widths)))
        picp = float(np.mean(cov))
        return {
            "picp": picp,
            "gap": picp - nominal,
            "mpiw": float(np.inf) if n_inf > 0 else float(np.mean(widths)),
            "med_width": float(np.median(widths)),
            "min_width": float(np.min(widths)),
            "max_width": float(np.max(widths)),
            "n_inf": n_inf,
            "n_finite": n_fin,
        }

    m90 = _for_level(lower_90, upper_90, 0.90)
    m95 = _for_level(lower_95, upper_95, 0.95)
    return {
        "MAE": float(np.mean(abs_err)),
        "RMSE": float(np.sqrt(np.mean(err ** 2))),
        "R2": float(r2_score(y_true, y_pred)) if len(y_true) > 1 else float("nan"),
        "PICP_90": m90["picp"],
        "Coverage_Gap_90": m90["gap"],
        "MPIW_90": m90["mpiw"],
        "MedWidth_90": m90["med_width"],
        "MinWidth_90": m90["min_width"],
        "MaxWidth_90": m90["max_width"],
        "n_inf_90": m90["n_inf"],
        "n_finite_90": m90["n_finite"],
        "PICP_95": m95["picp"],
        "Coverage_Gap_95": m95["gap"],
        "MPIW_95": m95["mpiw"],
        "MedWidth_95": m95["med_width"],
        "MinWidth_95": m95["min_width"],
        "MaxWidth_95": m95["max_width"],
        "n_inf_95": m95["n_inf"],
        "n_finite_95": m95["n_finite"],
    }


def main() -> None:
    t0 = time.perf_counter()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    frames, input_audit = verify_and_load_inputs()

    group_size_rows: list[dict[str, Any]] = []
    hist_quant_rows: list[dict[str, Any]] = []
    std_quant_rows: list[dict[str, Any]] = []
    cqr_quant_rows: list[dict[str, Any]] = []
    split_metric_rows: list[dict[str, Any]] = []
    regime_metric_rows: list[dict[str, Any]] = []
    warm_cold_rows: list[dict[str, Any]] = []
    method_comp_rows: list[dict[str, Any]] = []
    parity_checks: dict[str, float] = {}

    interval_outputs: dict[str, Path] = {}
    regime_eval_frames: dict[str, pd.DataFrame] = {}

    for regime, regime_slug, res_key, cqr_key, pred_key in REGIME_SPECS:
        df_res_all = frames[res_key].copy()
        df_cqr_all = frames[cqr_key].copy()
        df_eval_all = frames[pred_key].copy()

        # Preserve exact split ordering from df_eval_all
        splits = list(dict.fromkeys(df_eval_all["Split_ID"].tolist()))
        regime_split_eval_parts: list[pd.DataFrame] = []

        # Track per-(Split_ID, Cohort) calibration metadata for split-level metric attribution
        cal_lookup: dict[tuple[str, str], dict[str, Any]] = {}

        for split_id in splits:
            res_sp = df_res_all[df_res_all["Split_ID"] == split_id].copy()
            cqr_sp = df_cqr_all[df_cqr_all["Split_ID"] == split_id].copy()
            eval_sp = df_eval_all[df_eval_all["Split_ID"] == split_id].copy()

            if len(res_sp) == 0 or len(cqr_sp) == 0 or len(eval_sp) == 0:
                raise ValueError(f"Empty split partition for {regime} / {split_id}")

            # Verify 1-to-1 calibration row alignment between residuals and CQR scores
            if set(res_sp["Row_Seq"].tolist()) != set(cqr_sp["Row_Seq"].tolist()):
                raise ValueError(f"Row_Seq mismatch between D_cal residuals and CQR scores in {regime}/{split_id}")

            res_pooled = res_sp["Calibration_Residual"].to_numpy(dtype=float)
            e90 = cqr_sp["E90_Score"].to_numpy(dtype=float)
            e95 = cqr_sp["E95_Score"].to_numpy(dtype=float)

            n_cal_total = int(len(res_sp))
            w_cal_total = int(res_sp["CSD_ID"].nunique())
            n_eval_total = int(len(eval_sp))
            w_eval_total = int(eval_sp["CSD_ID"].nunique())

            # Unstratified CQR quantiles for this split
            cqr_q90_hist, cqr_qlvl90 = compute_historical_quantile(e90, 0.10)
            cqr_q95_hist, cqr_qlvl95 = compute_historical_quantile(e95, 0.05)
            cqr_q90_std, cqr_k90 = compute_standard_quantile(e90, 0.10)
            cqr_q95_std, cqr_k95 = compute_standard_quantile(e95, 0.05)

            cqr_quant_rows.append(
                {
                    "Regime": regime,
                    "Split_ID": split_id,
                    "Model": MODEL_NAME,
                    "Calibration_Scope": "Unstratified_Global",
                    "Cal_N": n_cal_total,
                    "Cal_Wells": w_cal_total,
                    "Task7_Cal_Tier": classify_task7_tier(n_cal_total, w_cal_total),
                    "q_level_90_Hist": cqr_qlvl90,
                    "CQR_Q90_Adj_Hist": cqr_q90_hist,
                    "q_level_95_Hist": cqr_qlvl95,
                    "CQR_Q95_Adj_Hist": cqr_q95_hist,
                    "k90_Std": cqr_k90,
                    "CQR_Q90_Adj_Std": cqr_q90_std,
                    "Is_Inf_90_Std": bool(np.isinf(cqr_q90_std)),
                    "k95_Std": cqr_k95,
                    "CQR_Q95_Adj_Std": cqr_q95_std,
                    "Is_Inf_95_Std": bool(np.isinf(cqr_q95_std)),
                }
            )

            cal_lookup[(split_id, "Overall")] = {
                "Cal_N": n_cal_total,
                "Cal_Wells": w_cal_total,
                "Task7_Cal_Tier": classify_task7_tier(n_cal_total, w_cal_total),
                "Task7_Cal_Cold_Policy": classify_task7_tier(n_cal_total, w_cal_total),
            }

            # Split Conformal: Warm_Start and Cold_Start calibrated separately
            cohort_q_hist: dict[str, tuple[float, float]] = {}
            cohort_q_std: dict[str, tuple[float, float]] = {}
            cohort_cal_stats: dict[str, dict[str, Any]] = {}

            for cohort in ["Warm_Start", "Cold_Start"]:
                cal_c = res_sp[res_sp["Cohort"] == cohort]
                eval_c = eval_sp[eval_sp["Warm_Cold_Status"] == cohort]

                n_cal_c = int(len(cal_c))
                w_cal_c = int(cal_c["CSD_ID"].nunique())
                n_eval_c = int(len(eval_c))
                w_eval_c = int(eval_c["CSD_ID"].nunique())

                cal_scores_c = cal_c["Calibration_Residual"].to_numpy(dtype=float)

                # Historical 08.9 (n_cal_cold < 15 falls back to pooled split calibration residuals)
                cold_fallback = cohort == "Cold_Start" and n_cal_c < COLD_CONSTRAINED_MIN
                hist_scores = res_pooled if cold_fallback else cal_scores_c
                q90_h, qlvl90_h = compute_historical_quantile(hist_scores, 0.10)
                q95_h, qlvl95_h = compute_historical_quantile(hist_scores, 0.05)

                # Standard Split-Conformal (NO silent fallback; +inf when k > n)
                q90_s, k90_s = compute_standard_quantile(cal_scores_c, 0.10)
                q95_s, k95_s = compute_standard_quantile(cal_scores_c, 0.05)

                cohort_q_hist[cohort] = (q90_h, q95_h)
                cohort_q_std[cohort] = (q90_s, q95_s)

                cal_tier = classify_task7_tier(n_cal_c, w_cal_c)
                cal_cold_pol = classify_task7_cold_policy(cohort, n_cal_c, w_cal_c)
                eval_tier = classify_task7_tier(n_eval_c, w_eval_c)
                eval_cold_pol = classify_task7_cold_policy(cohort, n_eval_c, w_eval_c)

                cohort_cal_stats[cohort] = {
                    "Cal_N": n_cal_c,
                    "Cal_Wells": w_cal_c,
                    "Effective_Cal_N_Hist": int(len(hist_scores)),
                    "Cold_Fallback_Triggered": cold_fallback,
                    "q90_h": q90_h,
                    "q95_h": q95_h,
                    "q90_s": q90_s,
                    "q95_s": q95_s,
                    "k90_s": k90_s,
                    "k95_s": k95_s,
                    "Task7_Cal_Tier": cal_tier,
                    "Task7_Cal_Cold_Policy": cal_cold_pol,
                }
                cal_lookup[(split_id, cohort)] = {
                    "Cal_N": n_cal_c,
                    "Cal_Wells": w_cal_c,
                    "Task7_Cal_Tier": cal_tier,
                    "Task7_Cal_Cold_Policy": cal_cold_pol,
                }

                group_size_rows.append(
                    {
                        "Regime": regime,
                        "Split_ID": split_id,
                        "Cohort": cohort,
                        "Model": MODEL_NAME,
                        "Cal_N": n_cal_c,
                        "Cal_Wells": w_cal_c,
                        "Task7_Cal_Tier": cal_tier,
                        "Task7_Cal_Cold_Policy": cal_cold_pol,
                        "Eval_N": n_eval_c,
                        "Eval_Wells": w_eval_c,
                        "Task7_Eval_Tier": eval_tier,
                        "Task7_Eval_Cold_Policy": eval_cold_pol,
                    }
                )

                hist_quant_rows.append(
                    {
                        "Regime": regime,
                        "Split_ID": split_id,
                        "Cohort": cohort,
                        "Model": MODEL_NAME,
                        "Cal_N": n_cal_c,
                        "Cal_Wells": w_cal_c,
                        "Effective_Cal_N": int(len(hist_scores)),
                        "Cold_Fallback_Triggered": cold_fallback,
                        "q_level_90": qlvl90_h,
                        "Q90_Hist": q90_h,
                        "q_level_95": qlvl95_h,
                        "Q95_Hist": q95_h,
                        "Cal_MAE": float(np.mean(cal_scores_c)) if n_cal_c > 0 else float("nan"),
                        "Task7_Cal_Tier": cal_tier,
                        "Task7_Cal_Cold_Policy": cal_cold_pol,
                    }
                )

                std_quant_rows.append(
                    {
                        "Regime": regime,
                        "Split_ID": split_id,
                        "Cohort": cohort,
                        "Model": MODEL_NAME,
                        "Cal_N": n_cal_c,
                        "Cal_Wells": w_cal_c,
                        "k90": k90_s,
                        "Q90_Std": q90_s,
                        "Is_Inf_90": bool(np.isinf(q90_s)),
                        "k95": k95_s,
                        "Q95_Std": q95_s,
                        "Is_Inf_95": bool(np.isinf(q95_s)),
                        "Cal_MAE": float(np.mean(cal_scores_c)) if n_cal_c > 0 else float("nan"),
                        "Task7_Cal_Tier": cal_tier,
                        "Task7_Cal_Cold_Policy": cal_cold_pol,
                    }
                )

            # Overall split row in group sizes
            group_size_rows.append(
                {
                    "Regime": regime,
                    "Split_ID": split_id,
                    "Cohort": "Overall",
                    "Model": MODEL_NAME,
                    "Cal_N": n_cal_total,
                    "Cal_Wells": w_cal_total,
                    "Task7_Cal_Tier": classify_task7_tier(n_cal_total, w_cal_total),
                    "Task7_Cal_Cold_Policy": classify_task7_tier(n_cal_total, w_cal_total),
                    "Eval_N": n_eval_total,
                    "Eval_Wells": w_eval_total,
                    "Task7_Eval_Tier": classify_task7_tier(n_eval_total, w_eval_total),
                    "Task7_Eval_Cold_Policy": classify_task7_tier(n_eval_total, w_eval_total),
                }
            )

            # Apply A0 intervals on evaluation rows for this split
            y_pred = eval_sp["Predicted_WatLevel"].to_numpy(dtype=float)
            y_true = eval_sp["Observed_WatLevel"].to_numpy(dtype=float)
            is_warm = (eval_sp["Warm_Cold_Status"] == "Warm_Start").to_numpy()

            q90_h_vec = np.where(is_warm, cohort_q_hist["Warm_Start"][0], cohort_q_hist["Cold_Start"][0])
            q95_h_vec = np.where(is_warm, cohort_q_hist["Warm_Start"][1], cohort_q_hist["Cold_Start"][1])
            q90_s_vec = np.where(is_warm, cohort_q_std["Warm_Start"][0], cohort_q_std["Cold_Start"][0])
            q95_s_vec = np.where(is_warm, cohort_q_std["Warm_Start"][1], cohort_q_std["Cold_Start"][1])

            # Recover uncalibrated CQR bounds strictly from post-adj Stage 08.9 bounds
            cqr_lo90_raw = eval_sp["CQR_Lower_90"].to_numpy(dtype=float) + cqr_q90_hist
            cqr_hi90_raw = eval_sp["CQR_Upper_90"].to_numpy(dtype=float) - cqr_q90_hist
            cqr_lo95_raw = eval_sp["CQR_Lower_95"].to_numpy(dtype=float) + cqr_q95_hist
            cqr_hi95_raw = eval_sp["CQR_Upper_95"].to_numpy(dtype=float) - cqr_q95_hist

            # Construct all 4 interval families
            out_sp = pd.DataFrame(
                {
                    "Regime": eval_sp["Regime"].to_numpy(),
                    "Split_ID": eval_sp["Split_ID"].to_numpy(),
                    "Model": eval_sp["Model"].to_numpy(),
                    "CSD_ID": eval_sp["CSD_ID"].to_numpy(),
                    "DateMsr": eval_sp["DateMsr"].to_numpy(),
                    "Row_Seq": eval_sp["Row_Seq"].to_numpy(dtype=int),
                    "Cohort": eval_sp["Warm_Cold_Status"].to_numpy(),
                    "Previous_Observation_Count": eval_sp["Previous_Observation_Count"].to_numpy(dtype=int),
                    "Days_Since_Previous": eval_sp["Days_Since_Previous"].to_numpy(dtype=float),
                    "Observed_WatLevel": y_true,
                    "Predicted_WatLevel": y_pred,
                    "Absolute_Error": np.abs(y_pred - y_true),
                    "CQR_Lo90_Raw": cqr_lo90_raw,
                    "CQR_Hi90_Raw": cqr_hi90_raw,
                    "CQR_Lo95_Raw": cqr_lo95_raw,
                    "CQR_Hi95_Raw": cqr_hi95_raw,
                    # 1. SplitConf_Historical
                    "SplitConf_Hist_Lower_90": y_pred - q90_h_vec,
                    "SplitConf_Hist_Upper_90": y_pred + q90_h_vec,
                    "SplitConf_Hist_Width_90": 2.0 * q90_h_vec,
                    "SplitConf_Hist_Covered_90": ((y_true >= (y_pred - q90_h_vec)) & (y_true <= (y_pred + q90_h_vec))).astype(int),
                    "SplitConf_Hist_Lower_95": y_pred - q95_h_vec,
                    "SplitConf_Hist_Upper_95": y_pred + q95_h_vec,
                    "SplitConf_Hist_Width_95": 2.0 * q95_h_vec,
                    "SplitConf_Hist_Covered_95": ((y_true >= (y_pred - q95_h_vec)) & (y_true <= (y_pred + q95_h_vec))).astype(int),
                    # 2. SplitConf_Standard
                    "SplitConf_Std_Lower_90": y_pred - q90_s_vec,
                    "SplitConf_Std_Upper_90": y_pred + q90_s_vec,
                    "SplitConf_Std_Width_90": 2.0 * q90_s_vec,
                    "SplitConf_Std_Covered_90": ((y_true >= (y_pred - q90_s_vec)) & (y_true <= (y_pred + q90_s_vec))).astype(int),
                    "SplitConf_Std_Lower_95": y_pred - q95_s_vec,
                    "SplitConf_Std_Upper_95": y_pred + q95_s_vec,
                    "SplitConf_Std_Width_95": 2.0 * q95_s_vec,
                    "SplitConf_Std_Covered_95": ((y_true >= (y_pred - q95_s_vec)) & (y_true <= (y_pred + q95_s_vec))).astype(int),
                    # 3. CQR_Historical
                    "CQR_Hist_Lower_90": cqr_lo90_raw - cqr_q90_hist,
                    "CQR_Hist_Upper_90": cqr_hi90_raw + cqr_q90_hist,
                    "CQR_Hist_Width_90": (cqr_hi90_raw + cqr_q90_hist) - (cqr_lo90_raw - cqr_q90_hist),
                    "CQR_Hist_Covered_90": ((y_true >= (cqr_lo90_raw - cqr_q90_hist)) & (y_true <= (cqr_hi90_raw + cqr_q90_hist))).astype(int),
                    "CQR_Hist_Lower_95": cqr_lo95_raw - cqr_q95_hist,
                    "CQR_Hist_Upper_95": cqr_hi95_raw + cqr_q95_hist,
                    "CQR_Hist_Width_95": (cqr_hi95_raw + cqr_q95_hist) - (cqr_lo95_raw - cqr_q95_hist),
                    "CQR_Hist_Covered_95": ((y_true >= (cqr_lo95_raw - cqr_q95_hist)) & (y_true <= (cqr_hi95_raw + cqr_q95_hist))).astype(int),
                    # 4. CQR_Standard
                    "CQR_Std_Lower_90": cqr_lo90_raw - cqr_q90_std,
                    "CQR_Std_Upper_90": cqr_hi90_raw + cqr_q90_std,
                    "CQR_Std_Width_90": (cqr_hi90_raw + cqr_q90_std) - (cqr_lo90_raw - cqr_q90_std),
                    "CQR_Std_Covered_90": ((y_true >= (cqr_lo90_raw - cqr_q90_std)) & (y_true <= (cqr_hi90_raw + cqr_q90_std))).astype(int),
                    "CQR_Std_Lower_95": cqr_lo95_raw - cqr_q95_std,
                    "CQR_Std_Upper_95": cqr_hi95_raw + cqr_q95_std,
                    "CQR_Std_Width_95": (cqr_hi95_raw + cqr_q95_std) - (cqr_lo95_raw - cqr_q95_std),
                    "CQR_Std_Covered_95": ((y_true >= (cqr_lo95_raw - cqr_q95_std)) & (y_true <= (cqr_hi95_raw + cqr_q95_std))).astype(int),
                }
            )

            # Parity verification against Stage 08.9 recovered intervals
            parity_pairs = [
                ("SplitConf_Hist_Lower_90", "Lower_90"),
                ("SplitConf_Hist_Upper_90", "Upper_90"),
                ("SplitConf_Hist_Lower_95", "Lower_95"),
                ("SplitConf_Hist_Upper_95", "Upper_95"),
                ("SplitConf_Std_Lower_90", "StdConf_Lower_90"),
                ("SplitConf_Std_Upper_90", "StdConf_Upper_90"),
                ("SplitConf_Std_Lower_95", "StdConf_Lower_95"),
                ("SplitConf_Std_Upper_95", "StdConf_Upper_95"),
                ("CQR_Hist_Lower_90", "CQR_Lower_90"),
                ("CQR_Hist_Upper_90", "CQR_Upper_90"),
                ("CQR_Hist_Lower_95", "CQR_Lower_95"),
                ("CQR_Hist_Upper_95", "CQR_Upper_95"),
            ]
            for new_col, ref_col in parity_pairs:
                a = out_sp[new_col].to_numpy(dtype=float)
                b = eval_sp[ref_col].to_numpy(dtype=float)
                inf_match = np.array_equal(np.isinf(a) & (a > 0), np.isinf(b) & (b > 0)) and np.array_equal(np.isinf(a) & (a < 0), np.isinf(b) & (b < 0))
                if not inf_match:
                    raise ValueError(f"Inf sign mismatch for {regime}/{split_id}/{new_col}")
                fin = np.isfinite(a)
                diff = float(np.max(np.abs(a[fin] - b[fin]))) if np.any(fin) else 0.0
                parity_checks[ref_col] = max(parity_checks.get(ref_col, 0.0), diff)
                if diff > 1e-12:
                    raise ValueError(f"Parity check failed for {regime}/{split_id}/{new_col}: diff={diff}")

            regime_split_eval_parts.append(out_sp)

            # Compute split-level metrics across Cohort x Method
            for cohort_name in ["Overall", "Warm_Start", "Cold_Start"]:
                sub = out_sp if cohort_name == "Overall" else out_sp[out_sp["Cohort"] == cohort_name]
                n_ev = int(len(sub))
                w_ev = int(sub["CSD_ID"].nunique())
                cal_meta = cal_lookup[(split_id, "Overall" if cohort_name == "Overall" else cohort_name)]

                for method_name, prefix in METHODS:
                    # For CQR methods, calibration is unstratified (use Overall Cal_N/Cal_Wells)
                    c_meta = cal_lookup[(split_id, "Overall")] if method_name.startswith("CQR_") else cal_meta
                    m = compute_interval_metrics(
                        sub["Observed_WatLevel"].to_numpy(float),
                        sub["Predicted_WatLevel"].to_numpy(float),
                        sub[f"{prefix}_Lower_90"].to_numpy(float),
                        sub[f"{prefix}_Upper_90"].to_numpy(float),
                        sub[f"{prefix}_Lower_95"].to_numpy(float),
                        sub[f"{prefix}_Upper_95"].to_numpy(float),
                    )
                    split_metric_rows.append(
                        {
                            "Regime": regime,
                            "Split_ID": split_id,
                            "Cohort": cohort_name,
                            "Method": method_name,
                            "Model": MODEL_NAME,
                            "Cal_N": c_meta["Cal_N"],
                            "Cal_Wells": c_meta["Cal_Wells"],
                            "Task7_Cal_Tier": c_meta["Task7_Cal_Tier"],
                            "Task7_Cal_Cold_Policy": c_meta["Task7_Cal_Cold_Policy"],
                            "Eval_N": n_ev,
                            "Eval_Wells": w_ev,
                            "Task7_Eval_Tier": classify_task7_tier(n_ev, w_ev),
                            "Task7_Eval_Cold_Policy": classify_task7_cold_policy(cohort_name, n_ev, w_ev),
                            **m,
                        }
                    )

            # Quantile method comparison rows for this split (Warm_Start, Cold_Start, CQR_Unstratified)
            split_m_df = pd.DataFrame([r for r in split_metric_rows if r["Regime"] == regime and r["Split_ID"] == split_id])
            for comp_unit, eval_cohort, h_method, s_method in [
                ("SplitConf_Warm_Start", "Warm_Start", "SplitConf_Historical", "SplitConf_Standard"),
                ("SplitConf_Cold_Start", "Cold_Start", "SplitConf_Historical", "SplitConf_Standard"),
                ("CQR_Unstratified", "Overall", "CQR_Historical", "CQR_Standard"),
            ]:
                hm = split_m_df[(split_m_df["Cohort"] == eval_cohort) & (split_m_df["Method"] == h_method)].iloc[0]
                sm = split_m_df[(split_m_df["Cohort"] == eval_cohort) & (split_m_df["Method"] == s_method)].iloc[0]

                if comp_unit == "CQR_Unstratified":
                    q90_h_v, q95_h_v = cqr_q90_hist, cqr_q95_hist
                    q90_s_v, q95_s_v = cqr_q90_std, cqr_q95_std
                    cal_n_v, cal_w_v = n_cal_total, w_cal_total
                    fb_flag = False
                else:
                    cm_stats = cohort_cal_stats[eval_cohort]
                    q90_h_v, q95_h_v = cm_stats["q90_h"], cm_stats["q95_h"]
                    q90_s_v, q95_s_v = cm_stats["q90_s"], cm_stats["q95_s"]
                    cal_n_v, cal_w_v = cm_stats["Cal_N"], cm_stats["Cal_Wells"]
                    fb_flag = cm_stats["Cold_Fallback_Triggered"]

                method_comp_rows.append(
                    {
                        "Regime": regime,
                        "Split_ID": split_id,
                        "Calibration_Unit": comp_unit,
                        "Model": MODEL_NAME,
                        "Cal_N": cal_n_v,
                        "Cal_Wells": cal_w_v,
                        "Cold_Fallback_Triggered": fb_flag,
                        "Q90_Hist": q90_h_v,
                        "Q90_Std": q90_s_v,
                        "Q90_Diff_Std_Minus_Hist": q90_s_v - q90_h_v,
                        "Q95_Hist": q95_h_v,
                        "Q95_Std": q95_s_v,
                        "Q95_Diff_Std_Minus_Hist": q95_s_v - q95_h_v,
                        "Eval_N": int(hm["Eval_N"]),
                        "PICP_90_Hist": float(hm["PICP_90"]),
                        "PICP_90_Std": float(sm["PICP_90"]),
                        "PICP_90_Diff": float(sm["PICP_90"] - hm["PICP_90"]),
                        "MPIW_90_Hist": float(hm["MPIW_90"]),
                        "MPIW_90_Std": float(sm["MPIW_90"]),
                        "n_inf_90_Std": int(sm["n_inf_90"]),
                        "PICP_95_Hist": float(hm["PICP_95"]),
                        "PICP_95_Std": float(sm["PICP_95"]),
                        "PICP_95_Diff": float(sm["PICP_95"] - hm["PICP_95"]),
                        "MPIW_95_Hist": float(hm["MPIW_95"]),
                        "MPIW_95_Std": float(sm["MPIW_95"]),
                        "n_inf_95_Std": int(sm["n_inf_95"]),
                    }
                )

        # Persist per-regime evaluation intervals
        df_regime_out = pd.concat(regime_split_eval_parts, ignore_index=True)
        regime_eval_frames[regime] = df_regime_out
        out_path = OUTPUT_DIR / f"task08_a0_intervals_{regime_slug}.csv"
        df_regime_out.to_csv(out_path, index=False)
        interval_outputs[regime_slug] = out_path

        # Regime-level pooled metrics & Warm vs Cold comparison
        for cohort_name in ["Overall", "Warm_Start", "Cold_Start"]:
            sub_r = df_regime_out if cohort_name == "Overall" else df_regime_out[df_regime_out["Cohort"] == cohort_name]
            n_ev_r = int(len(sub_r))
            w_ev_r = int(sub_r["CSD_ID"].nunique())
            if cohort_name == "Overall":
                cal_sub_r = df_res_all
            else:
                cal_sub_r = df_res_all[df_res_all["Cohort"] == cohort_name]
            cal_n_r = int(len(cal_sub_r))
            cal_w_r = int(cal_sub_r["CSD_ID"].nunique())

            for method_name, prefix in METHODS:
                c_n_use = int(len(df_res_all)) if method_name.startswith("CQR_") else cal_n_r
                c_w_use = int(df_res_all["CSD_ID"].nunique()) if method_name.startswith("CQR_") else cal_w_r
                m_r = compute_interval_metrics(
                    sub_r["Observed_WatLevel"].to_numpy(float),
                    sub_r["Predicted_WatLevel"].to_numpy(float),
                    sub_r[f"{prefix}_Lower_90"].to_numpy(float),
                    sub_r[f"{prefix}_Upper_90"].to_numpy(float),
                    sub_r[f"{prefix}_Lower_95"].to_numpy(float),
                    sub_r[f"{prefix}_Upper_95"].to_numpy(float),
                )
                regime_metric_rows.append(
                    {
                        "Regime": regime,
                        "N_Splits": len(splits),
                        "Cohort": cohort_name,
                        "Method": method_name,
                        "Model": MODEL_NAME,
                        "Total_Cal_Rows": c_n_use,
                        "Unique_Cal_Wells": c_w_use,
                        "Eval_N": n_ev_r,
                        "Eval_Wells": w_ev_r,
                        "Task7_Eval_Tier": classify_task7_tier(n_ev_r, w_ev_r),
                        "Task7_Eval_Cold_Policy": classify_task7_cold_policy(cohort_name, n_ev_r, w_ev_r),
                        **m_r,
                    }
                )

        # Warm vs Cold comparison rows for this regime
        reg_m_df = pd.DataFrame([r for r in regime_metric_rows if r["Regime"] == regime])
        for method_name, _ in METHODS:
            wm = reg_m_df[(reg_m_df["Cohort"] == "Warm_Start") & (reg_m_df["Method"] == method_name)].iloc[0]
            cm = reg_m_df[(reg_m_df["Cohort"] == "Cold_Start") & (reg_m_df["Method"] == method_name)].iloc[0]
            warm_cold_rows.append(
                {
                    "Regime": regime,
                    "Method": method_name,
                    "Model": MODEL_NAME,
                    "Warm_Eval_N": int(wm["Eval_N"]),
                    "Warm_Eval_Wells": int(wm["Eval_Wells"]),
                    "Warm_MAE": float(wm["MAE"]),
                    "Warm_RMSE": float(wm["RMSE"]),
                    "Warm_R2": float(wm["R2"]),
                    "Warm_PICP_90": float(wm["PICP_90"]),
                    "Warm_MPIW_90": float(wm["MPIW_90"]),
                    "Warm_MedWidth_90": float(wm["MedWidth_90"]),
                    "Warm_PICP_95": float(wm["PICP_95"]),
                    "Warm_MPIW_95": float(wm["MPIW_95"]),
                    "Cold_Eval_N": int(cm["Eval_N"]),
                    "Cold_Eval_Wells": int(cm["Eval_Wells"]),
                    "Cold_MAE": float(cm["MAE"]),
                    "Cold_RMSE": float(cm["RMSE"]),
                    "Cold_R2": float(cm["R2"]),
                    "Cold_PICP_90": float(cm["PICP_90"]),
                    "Cold_MPIW_90": float(cm["MPIW_90"]),
                    "Cold_MedWidth_90": float(cm["MedWidth_90"]),
                    "Cold_n_inf_90": int(cm["n_inf_90"]),
                    "Cold_PICP_95": float(cm["PICP_95"]),
                    "Cold_MPIW_95": float(cm["MPIW_95"]),
                    "Cold_n_inf_95": int(cm["n_inf_95"]),
                    "Cold_Minus_Warm_MAE": float(cm["MAE"] - wm["MAE"]),
                    "Cold_Minus_Warm_PICP_90": float(cm["PICP_90"] - wm["PICP_90"]),
                    "Cold_Minus_Warm_PICP_95": float(cm["PICP_95"] - wm["PICP_95"]),
                }
            )

    # Save summary CSVs
    csv_specs: list[tuple[str, pd.DataFrame]] = [
        ("task08_a0_group_sizes.csv", pd.DataFrame(group_size_rows)),
        ("task08_a0_historical_quantiles.csv", pd.DataFrame(hist_quant_rows)),
        ("task08_a0_standard_quantiles.csv", pd.DataFrame(std_quant_rows)),
        ("task08_a0_cqr_quantiles.csv", pd.DataFrame(cqr_quant_rows)),
        ("task08_a0_metrics_by_split.csv", pd.DataFrame(split_metric_rows)),
        ("task08_a0_metrics_by_regime_cohort.csv", pd.DataFrame(regime_metric_rows)),
        ("task08_a0_warm_vs_cold_comparison.csv", pd.DataFrame(warm_cold_rows)),
        ("task08_a0_quantile_method_comparison.csv", pd.DataFrame(method_comp_rows)),
    ]

    output_entries: list[dict[str, Any]] = []
    for filename, df_out in csv_specs:
        path = OUTPUT_DIR / filename
        df_out.to_csv(path, index=False)
        output_entries.append(
            {
                "relative_path": path.relative_to(REPO_ROOT).as_posix(),
                "rows": int(len(df_out)),
                "cols": int(df_out.shape[1]),
                "bytes": int(path.stat().st_size),
                "sha256": compute_sha256(path),
            }
        )

    for slug, path in interval_outputs.items():
        df_int = regime_eval_frames[
            {"temporal": "Temporal_Holdout", "repeated": "Repeated_Grouped_Well", "spatial": "Spatial_Cluster"}[slug]
        ]
        output_entries.append(
            {
                "relative_path": path.relative_to(REPO_ROOT).as_posix(),
                "rows": int(len(df_int)),
                "cols": int(df_int.shape[1]),
                "bytes": int(path.stat().st_size),
                "sha256": compute_sha256(path),
            }
        )

    output_entries.sort(key=lambda x: x["relative_path"])

    # Verify all 9 inputs remained untouched post-run
    for key, spec in INPUT_SPECS.items():
        post_sha = compute_sha256(spec["path"])
        if post_sha != spec["sha256"]:
            raise ValueError(f"Post-run SHA-256 changed for {key}")
        input_audit[key]["post_run_unchanged"] = True

    duration = round(time.perf_counter() - t0, 3)
    manifest = {
        "task_id": "module_a_task08_global_conformal_a0",
        "created_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "duration_seconds": duration,
        "script": Path(__file__).resolve().relative_to(REPO_ROOT).as_posix(),
        "script_sha256": compute_sha256(Path(__file__).resolve()),
        "calibrated_model": MODEL_NAME,
        "environment": {
            "python_version": platform.python_version(),
            "numpy_version": np.__version__,
            "pandas_version": pd.__version__,
        },
        "inputs": input_audit,
        "stage08_9_parity_max_abs_diff": parity_checks,
        "task7_thresholds": {
            "warm_preferred": {"min_rows": PREF_ROWS_WARM, "min_wells": PREF_WELLS_WARM},
            "warm_acceptable": {"min_rows": MIN_ROWS_WARM, "min_wells": MIN_WELLS_WARM},
            "cold_dedicated": {"min_rows": COLD_DEDICATED_MIN, "min_wells": COLD_DEDICATED_MIN},
            "cold_constrained_95_tie_min": COLD_CONSTRAINED_MIN,
        },
        "outputs": output_entries,
    }
    manifest_path = OUTPUT_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"Task 08 A0 Global Conformal completed in {duration}s")
    print(f"Parity max abs diffs vs Stage 08.9 recovery: {parity_checks}")
    print(f"Outputs written ({len(output_entries)} CSVs + manifest.json) to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
