"""Phase 1 Module A — Task 10: History-Conditioned Conformal Calibration (A2).

Implements Task 7's `A2_Count_Coarse_v2` (Cold_Start=0, 1-5, 6-20, >20) on
`Previous_Observation_Count` strictly from recovered Stage 08.9 calibration
residuals/CQR scores, Task 8 A0 evaluation intervals, and Task 9 A1 evaluation
intervals.

Strict Scope & Integrity:
- A2 only (no A3/Task 11, no model retraining, no new point predictions).
- Calibrated model is strictly `XGBRegressor_A3`.
- Keeps Temporal_Holdout, Repeated_Grouped_Well, and Spatial_Cluster strictly separate.
- Applies Task 7 sample-size rules:
  * Warm: Preferred (>=50 rows & >=25 wells), Acceptable (>=30 rows & >=15 wells),
    Below_Minimum -> Merge_Adjacent within same (Regime, Split_ID, Warm_Start)
    -> Global_Warm_Fallback if still Below_Minimum.
  * Cold_Start: Cold_Dedicated_Eligible (>=30 rows & >=30 wells),
    Cold_Constrained_95_Tie (15 <= rows < 30), Cold_Pooled_Fallback (<15).
    Historical 08.9 falls back to pooled D_cal when n_cal_cold < 15;
    Standard Split Conformal preserves +inf when k > n with NO fallback.
- Evaluates all 4 quantile methods (SplitConf_Historical, SplitConf_Standard,
  CQR_Historical, CQR_Standard) and computes exact matched A2 vs A0 and A2 vs A1 comparisons.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import platform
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
TASK08_DIR = (
    REPO_ROOT
    / "data"
    / "processed"
    / "advanced_ml"
    / "extensions"
    / "module_a_reliability"
    / "task08_global_conformal"
)
TASK09_DIR = (
    REPO_ROOT
    / "data"
    / "processed"
    / "advanced_ml"
    / "extensions"
    / "module_a_reliability"
    / "task09_staleness_conformal"
)
OUTPUT_DIR = (
    REPO_ROOT
    / "data"
    / "processed"
    / "advanced_ml"
    / "extensions"
    / "module_a_reliability"
    / "task10_history_conformal"
)

MODEL_NAME = "XGBRegressor_A3"

# Task 7 thresholds
MIN_ROWS_WARM = 30
MIN_WELLS_WARM = 15
PREF_ROWS_WARM = 50
PREF_WELLS_WARM = 25
COLD_DEDICATED_MIN = 30
COLD_CONSTRAINED_MIN = 15

A2_GROUPS = ["1-5", "6-20", ">20", "Cold_Start"]
EVAL_COHORTS = ["Overall", "Warm_Start", "Cold_Start", "1-5", "6-20", ">20"]

METHODS: list[tuple[str, str, str, str, str]] = [
    # (method_name, paradigm, a2_prefix, a0_prefix, a1_prefix)
    ("SplitConf_Historical", "Historical", "A2_SplitConf_Hist", "SplitConf_Hist", "A1_SplitConf_Hist"),
    ("SplitConf_Standard", "Standard", "A2_SplitConf_Std", "SplitConf_Std", "A1_SplitConf_Std"),
    ("CQR_Historical", "Historical", "A2_CQR_Hist", "CQR_Hist", "A1_CQR_Hist"),
    ("CQR_Standard", "Standard", "A2_CQR_Std", "CQR_Std", "A1_CQR_Std"),
]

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
    "task08_a0_intervals_temporal": {
        "path": TASK08_DIR / "task08_a0_intervals_temporal.csv",
        "rows": 188,
        "sha256": "dea00da0eeb741e00aa1535c8a9578b9265b55734f0d2aa9763dcb4ef985f389",
    },
    "task08_a0_intervals_repeated": {
        "path": TASK08_DIR / "task08_a0_intervals_repeated.csv",
        "rows": 7788,
        "sha256": "8d08de03e40d11b2667776889e9cacd3c586cf603a5bda2f0150ab8a7f938bff",
    },
    "task08_a0_intervals_spatial": {
        "path": TASK08_DIR / "task08_a0_intervals_spatial.csv",
        "rows": 3844,
        "sha256": "fec0ae8aa5278aef7ce0b6d91bb36c4b5b2c334e363b3fe1a9904a8b2562f92b",
    },
    "task09_a1_intervals_temporal": {
        "path": TASK09_DIR / "task09_a1_intervals_temporal.csv",
        "rows": 188,
        "sha256": "5a934fbcd1b2b4012ad1297d58c1a7d4fec2232e5ee1d78ac1acc7dcdfbdfb5a",
    },
    "task09_a1_intervals_repeated": {
        "path": TASK09_DIR / "task09_a1_intervals_repeated.csv",
        "rows": 7788,
        "sha256": "735fd3bc5e8c421c010b6d8e5f238c6777c6e9587fcf727c6f765dbfecd098f4",
    },
    "task09_a1_intervals_spatial": {
        "path": TASK09_DIR / "task09_a1_intervals_spatial.csv",
        "rows": 3844,
        "sha256": "6b05b635067b9f18baca6ddbba7e61dd63ca0131637711b2cd50815e129aeed1",
    },
}

REGIME_SPECS: list[tuple[str, str, str, str, str, str]] = [
    (
        "Temporal_Holdout",
        "temporal",
        "dcal_residuals_temporal",
        "dcal_cqr_scores_temporal",
        "task08_a0_intervals_temporal",
        "task09_a1_intervals_temporal",
    ),
    (
        "Repeated_Grouped_Well",
        "repeated",
        "dcal_residuals_repeated",
        "dcal_cqr_scores_repeated",
        "task08_a0_intervals_repeated",
        "task09_a1_intervals_repeated",
    ),
    (
        "Spatial_Cluster",
        "spatial",
        "dcal_residuals_spatial",
        "dcal_cqr_scores_spatial",
        "task08_a0_intervals_spatial",
        "task09_a1_intervals_spatial",
    ),
]


def compute_sha256(path: Path) -> str:
    """Compute SHA-256 hex digest of a file."""
    hasher = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def verify_and_load_inputs() -> tuple[dict[str, pd.DataFrame], dict[str, dict[str, Any]]]:
    """Verify all 12 input CSVs by SHA-256, row count, and schema."""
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
                raise ValueError(f"Unexpected Model values in {key}: {models}")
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


def assign_a2_group(cohort_series: pd.Series, count_series: pd.Series) -> pd.Series:
    """Assign A2_Count_Coarse_v2 labels on Warm_Start and Cold_Start rows."""
    is_cold = cohort_series == "Cold_Start"
    is_warm = cohort_series == "Warm_Start"
    if int((~(is_cold | is_warm)).sum()) != 0:
        raise ValueError("Unexpected Cohort value outside Warm_Start/Cold_Start")
    if int((is_warm & (count_series <= 0)).sum()) != 0:
        raise ValueError("Warm_Start row has Previous_Observation_Count <= 0")
    if int((is_cold & (count_series != 0)).sum()) != 0:
        raise ValueError("Cold_Start row has Previous_Observation_Count != 0")

    labels = pd.Series("Cold_Start", index=cohort_series.index, dtype="object")
    labels.loc[is_warm & (count_series >= 1) & (count_series <= 5)] = "1-5"
    labels.loc[is_warm & (count_series >= 6) & (count_series <= 20)] = "6-20"
    labels.loc[is_warm & (count_series > 20)] = ">20"
    return labels


def classify_reliability(group_label: str, n_rows: int, n_wells: int) -> str:
    """Classify sample-size eligibility under Task 7 rules."""
    if group_label in ("Cold_Start", "Cold_Start (0)"):
        if n_rows >= COLD_DEDICATED_MIN and n_wells >= COLD_DEDICATED_MIN:
            return "Cold_Dedicated_Eligible"
        if n_rows >= COLD_CONSTRAINED_MIN:
            return "Cold_Constrained_95_Tie"
        return "Cold_Pooled_Fallback"
    if n_rows >= PREF_ROWS_WARM and n_wells >= PREF_WELLS_WARM:
        return "Preferred"
    if n_rows >= MIN_ROWS_WARM and n_wells >= MIN_WELLS_WARM:
        return "Acceptable"
    return "Below_Minimum"


def compute_historical_quantile(scores: np.ndarray, alpha: float) -> tuple[float, float, int]:
    """Exact Stage 08.9 capped quantile: q_level=min(1.0, ceil((n+1)*(1-alpha))/n), method='higher'."""
    scores = np.asarray(scores, dtype=float)
    n = len(scores)
    k = int(np.ceil((n + 1) * (1.0 - alpha)))
    if n == 0:
        return float("nan"), float("nan"), k
    q_level = float(min(1.0, k / n))
    return float(np.quantile(scores, q_level, method="higher")), q_level, k


def compute_standard_quantile(scores: np.ndarray, alpha: float) -> tuple[float, int]:
    """Standard split-conformal order statistic: k=ceil((n+1)*(1-alpha)); +inf when k > n."""
    scores = np.asarray(scores, dtype=float)
    n = len(scores)
    k = int(np.ceil((n + 1) * (1.0 - alpha)))
    if n == 0 or k > n or k < 1:
        return float("inf"), k
    sorted_scores = np.sort(scores)
    return float(sorted_scores[k - 1]), k


def resolve_a2_source(
    cal_df: pd.DataFrame,
    orig_group: str,
    paradigm: str,
) -> dict[str, Any]:
    """Resolve calibration indices, source group label, and fallback status under Task 7 rules."""
    orig_mask = (cal_df["A2_Group"] == orig_group).to_numpy()
    orig_sub = cal_df[orig_mask]
    orig_n = int(len(orig_sub))
    orig_w = int(orig_sub["CSD_ID"].nunique())
    orig_rel = classify_reliability(orig_group, orig_n, orig_w)

    if orig_group == "Cold_Start":
        if paradigm == "Historical":
            if orig_n < COLD_CONSTRAINED_MIN:
                src_mask = np.ones(len(cal_df), dtype=bool)
                src_group = "All_Dcal_Pooled"
                fb_status = "Cold_Pooled_Fallback"
            else:
                src_mask = orig_mask
                src_group = "Cold_Start"
                fb_status = "None"
        else:
            src_mask = orig_mask
            src_group = "Cold_Start"
            fb_status = "None (Standard_No_Fallback)"
    else:
        if orig_n >= MIN_ROWS_WARM and orig_w >= MIN_WELLS_WARM:
            src_mask = orig_mask
            src_group = orig_group
            fb_status = "None"
        else:
            cnt = cal_df["Previous_Observation_Count"]
            is_warm = cal_df["Cohort"] == "Warm_Start"
            if orig_group == "1-5":
                cand_mask = (is_warm & (cnt >= 1) & (cnt <= 20)).to_numpy()
                cand_label = "1-20"
            elif orig_group == ">20":
                cand_mask = (is_warm & (cnt >= 6)).to_numpy()
                cand_label = ">5"
            else:
                m_lo = (is_warm & (cnt >= 1) & (cnt <= 20)).to_numpy()
                m_hi = (is_warm & (cnt >= 6)).to_numpy()
                if int(m_lo.sum()) >= int(m_hi.sum()):
                    cand_mask, cand_label = m_lo, "1-20"
                else:
                    cand_mask, cand_label = m_hi, ">5"

            cand_sub = cal_df[cand_mask]
            cand_n = int(len(cand_sub))
            cand_w = int(cand_sub["CSD_ID"].nunique())
            if cand_n >= MIN_ROWS_WARM and cand_w >= MIN_WELLS_WARM:
                src_mask = cand_mask
                src_group = cand_label
                fb_status = "Merge_Adjacent"
            else:
                src_mask = is_warm.to_numpy()
                src_group = "Warm_Start_Global"
                fb_status = "Global_Warm_Fallback"

    src_sub = cal_df[src_mask]
    src_n = int(len(src_sub))
    src_w = int(src_sub["CSD_ID"].nunique())
    src_rel = classify_reliability(src_group if src_group != "All_Dcal_Pooled" else "Overall", src_n, src_w)

    return {
        "orig_n": orig_n,
        "orig_w": orig_w,
        "orig_rel": orig_rel,
        "src_mask": src_mask,
        "src_group": src_group,
        "fb_status": fb_status,
        "src_n": src_n,
        "src_w": src_w,
        "src_rel": src_rel,
    }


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


def build_pair_comparison_row(
    meta: dict[str, Any],
    base_label: str,
    m_base: dict[str, Any],
    m_a2: dict[str, Any],
) -> dict[str, Any]:
    """Build exact matched A2 vs baseline (A0 or A1) comparison row."""
    def _rel(b_val: float, a2_val: float) -> float:
        if not (np.isfinite(b_val) and np.isfinite(a2_val)) or b_val == 0.0:
            return float("nan")
        return float(100.0 * (a2_val - b_val) / b_val)

    def _diff(b_val: float, a2_val: float) -> float:
        if not (np.isfinite(b_val) and np.isfinite(a2_val)):
            return float("nan")
        return float(a2_val - b_val)

    return {
        **meta,
        "MAE": m_a2["MAE"],
        "RMSE": m_a2["RMSE"],
        "R2": m_a2["R2"],
        f"{base_label}_PICP_90": m_base["PICP_90"],
        "A2_PICP_90": m_a2["PICP_90"],
        "PICP_90_Abs_Diff": _diff(m_base["PICP_90"], m_a2["PICP_90"]),
        "PICP_90_Rel_Pct": _rel(m_base["PICP_90"], m_a2["PICP_90"]),
        f"{base_label}_MPIW_90": m_base["MPIW_90"],
        "A2_MPIW_90": m_a2["MPIW_90"],
        "MPIW_90_Abs_Diff": _diff(m_base["MPIW_90"], m_a2["MPIW_90"]),
        "MPIW_90_Rel_Pct": _rel(m_base["MPIW_90"], m_a2["MPIW_90"]),
        f"{base_label}_MedWidth_90": m_base["MedWidth_90"],
        "A2_MedWidth_90": m_a2["MedWidth_90"],
        "MedWidth_90_Abs_Diff": _diff(m_base["MedWidth_90"], m_a2["MedWidth_90"]),
        "MedWidth_90_Rel_Pct": _rel(m_base["MedWidth_90"], m_a2["MedWidth_90"]),
        f"{base_label}_n_inf_90": m_base["n_inf_90"],
        "A2_n_inf_90": m_a2["n_inf_90"],
        f"{base_label}_PICP_95": m_base["PICP_95"],
        "A2_PICP_95": m_a2["PICP_95"],
        "PICP_95_Abs_Diff": _diff(m_base["PICP_95"], m_a2["PICP_95"]),
        "PICP_95_Rel_Pct": _rel(m_base["PICP_95"], m_a2["PICP_95"]),
        f"{base_label}_MPIW_95": m_base["MPIW_95"],
        "A2_MPIW_95": m_a2["MPIW_95"],
        "MPIW_95_Abs_Diff": _diff(m_base["MPIW_95"], m_a2["MPIW_95"]),
        "MPIW_95_Rel_Pct": _rel(m_base["MPIW_95"], m_a2["MPIW_95"]),
        f"{base_label}_MedWidth_95": m_base["MedWidth_95"],
        "A2_MedWidth_95": m_a2["MedWidth_95"],
        "MedWidth_95_Abs_Diff": _diff(m_base["MedWidth_95"], m_a2["MedWidth_95"]),
        "MedWidth_95_Rel_Pct": _rel(m_base["MedWidth_95"], m_a2["MedWidth_95"]),
        f"{base_label}_n_inf_95": m_base["n_inf_95"],
        "A2_n_inf_95": m_a2["n_inf_95"],
    }


def filter_cohort(df: pd.DataFrame, cohort_name: str) -> pd.DataFrame:
    """Slice evaluation DataFrame by Overall, Warm_Start, Cold_Start, or A2_Group."""
    if cohort_name == "Overall":
        return df
    if cohort_name in ("Warm_Start", "Cold_Start"):
        return df[df["Cohort"] == cohort_name]
    return df[df["A2_Group"] == cohort_name]


def main() -> None:
    t0 = time.perf_counter()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    frames, input_audit = verify_and_load_inputs()

    calib_rows: list[dict[str, Any]] = []
    fallback_rows: list[dict[str, Any]] = []
    split_metric_rows: list[dict[str, Any]] = []
    regime_metric_rows: list[dict[str, Any]] = []
    comp_a0_split_rows: list[dict[str, Any]] = []
    comp_a0_regime_rows: list[dict[str, Any]] = []
    comp_a1_split_rows: list[dict[str, Any]] = []
    comp_a1_regime_rows: list[dict[str, Any]] = []

    interval_outputs: dict[str, Path] = {}
    regime_eval_frames: dict[str, pd.DataFrame] = {}

    for regime, slug, res_key, cqr_key, a0_key, a1_key in REGIME_SPECS:
        df_res_all = frames[res_key].copy()
        df_cqr_all = frames[cqr_key].copy()
        df_a0_all = frames[a0_key].copy()
        df_a1_all = frames[a1_key].copy()

        # Verify 1-to-1 row alignment between A0 and A1 evaluation frames
        key_cols = ["Regime", "Split_ID", "CSD_ID", "DateMsr", "Row_Seq"]
        if not df_a0_all[key_cols].equals(df_a1_all[key_cols]):
            raise ValueError(f"Row alignment mismatch between A0 and A1 intervals in {regime}")

        df_res_all["A2_Group"] = assign_a2_group(df_res_all["Cohort"], df_res_all["Previous_Observation_Count"])
        df_a0_all["A2_Group"] = assign_a2_group(df_a0_all["Cohort"], df_a0_all["Previous_Observation_Count"])

        # Join E90_Score / E95_Score onto df_res_all strictly by (Regime, Split_ID, Row_Seq)
        df_cal_all = df_res_all.merge(
            df_cqr_all[["Regime", "Split_ID", "Row_Seq", "E90_Score", "E95_Score"]],
            on=["Regime", "Split_ID", "Row_Seq"],
            how="inner",
            validate="one_to_one",
        )
        if len(df_cal_all) != len(df_res_all):
            raise ValueError(f"1-to-1 D_cal merge mismatch in {regime}: {len(df_cal_all)} != {len(df_res_all)}")

        splits = list(dict.fromkeys(df_a0_all["Split_ID"].tolist()))
        split_eval_parts: list[pd.DataFrame] = []

        for split_id in splits:
            cal_sp = df_cal_all[df_cal_all["Split_ID"] == split_id].reset_index(drop=True)
            a0_sp = df_a0_all[df_a0_all["Split_ID"] == split_id].reset_index(drop=True)
            a1_sp = df_a1_all[df_a1_all["Split_ID"] == split_id].reset_index(drop=True)

            quant_lookup: dict[tuple[str, str, int], float] = {}
            source_lookup: dict[tuple[str, str], str] = {}

            for orig_group in A2_GROUPS:
                for paradigm in ("Historical", "Standard"):
                    res_info = resolve_a2_source(cal_sp, orig_group, paradigm)
                    source_lookup[(orig_group, paradigm)] = res_info["src_group"]
                    fallback_rows.append(
                        {
                            "Regime": regime,
                            "Split_ID": split_id,
                            "Model": MODEL_NAME,
                            "Quantile_Paradigm": paradigm,
                            "Original_Group": orig_group,
                            "Original_Cal_Rows": res_info["orig_n"],
                            "Original_Unique_Wells": res_info["orig_w"],
                            "Original_Reliability_Classification": res_info["orig_rel"],
                            "Actual_Source_Group": res_info["src_group"],
                            "Fallback_Status": res_info["fb_status"],
                            "Calibration_Row_Count": res_info["src_n"],
                            "Unique_Well_Count": res_info["src_w"],
                            "Reliability_Classification": res_info["src_rel"],
                        }
                    )

                    src_df = cal_sp[res_info["src_mask"]]
                    res_scores = src_df["Calibration_Residual"].to_numpy(dtype=float)
                    e90_scores = src_df["E90_Score"].to_numpy(dtype=float)
                    e95_scores = src_df["E95_Score"].to_numpy(dtype=float)

                    for method_name, m_paradigm, _, _, _ in METHODS:
                        if m_paradigm != paradigm:
                            continue
                        scores_90 = res_scores if method_name.startswith("SplitConf") else e90_scores
                        scores_95 = res_scores if method_name.startswith("SplitConf") else e95_scores

                        for lvl, alpha, sc in [(90, 0.10, scores_90), (95, 0.05, scores_95)]:
                            if paradigm == "Historical":
                                q_val, q_lvl, k_val = compute_historical_quantile(sc, alpha)
                            else:
                                q_val, k_val = compute_standard_quantile(sc, alpha)
                                q_lvl = float("nan")

                            quant_lookup[(orig_group, method_name, lvl)] = q_val
                            calib_rows.append(
                                {
                                    "Regime": regime,
                                    "Split_ID": split_id,
                                    "Model": MODEL_NAME,
                                    "Method": method_name,
                                    "Coverage_Level": lvl,
                                    "Alpha": alpha,
                                    "Original_Group": orig_group,
                                    "Original_Cal_Rows": res_info["orig_n"],
                                    "Original_Unique_Wells": res_info["orig_w"],
                                    "Original_Reliability_Classification": res_info["orig_rel"],
                                    "Actual_Source_Group": res_info["src_group"],
                                    "Fallback_Status": res_info["fb_status"],
                                    "Calibration_Row_Count": res_info["src_n"],
                                    "Unique_Well_Count": res_info["src_w"],
                                    "Reliability_Classification": res_info["src_rel"],
                                    "q_level": q_lvl,
                                    "k": k_val,
                                    "Quantile": q_val,
                                    "Is_Inf": bool(np.isinf(q_val)),
                                }
                            )

            eval_groups = a0_sp["A2_Group"].tolist()
            y_true = a0_sp["Observed_WatLevel"].to_numpy(dtype=float)
            y_pred = a0_sp["Predicted_WatLevel"].to_numpy(dtype=float)
            lo90_raw = a0_sp["CQR_Lo90_Raw"].to_numpy(dtype=float)
            hi90_raw = a0_sp["CQR_Hi90_Raw"].to_numpy(dtype=float)
            lo95_raw = a0_sp["CQR_Lo95_Raw"].to_numpy(dtype=float)
            hi95_raw = a0_sp["CQR_Hi95_Raw"].to_numpy(dtype=float)

            out_dict: dict[str, Any] = {
                "Regime": a0_sp["Regime"].to_numpy(),
                "Split_ID": a0_sp["Split_ID"].to_numpy(),
                "Model": a0_sp["Model"].to_numpy(),
                "CSD_ID": a0_sp["CSD_ID"].to_numpy(),
                "DateMsr": a0_sp["DateMsr"].to_numpy(),
                "Row_Seq": a0_sp["Row_Seq"].to_numpy(dtype=int),
                "Cohort": a0_sp["Cohort"].to_numpy(),
                "A2_Group": a0_sp["A2_Group"].to_numpy(),
                "A2_Source_Group_Hist": [source_lookup[(g, "Historical")] for g in eval_groups],
                "A2_Source_Group_Std": [source_lookup[(g, "Standard")] for g in eval_groups],
                "Previous_Observation_Count": a0_sp["Previous_Observation_Count"].to_numpy(dtype=int),
                "Days_Since_Previous": a0_sp["Days_Since_Previous"].to_numpy(dtype=float),
                "Observed_WatLevel": y_true,
                "Predicted_WatLevel": y_pred,
                "Absolute_Error": a0_sp["Absolute_Error"].to_numpy(dtype=float),
                "CQR_Lo90_Raw": lo90_raw,
                "CQR_Hi90_Raw": hi90_raw,
                "CQR_Lo95_Raw": lo95_raw,
                "CQR_Hi95_Raw": hi95_raw,
            }

            for method_name, _, a2_pref, _, _ in METHODS:
                q90_vec = np.array([quant_lookup[(g, method_name, 90)] for g in eval_groups], dtype=float)
                q95_vec = np.array([quant_lookup[(g, method_name, 95)] for g in eval_groups], dtype=float)

                if method_name.startswith("SplitConf"):
                    l90, u90 = y_pred - q90_vec, y_pred + q90_vec
                    l95, u95 = y_pred - q95_vec, y_pred + q95_vec
                else:
                    l90, u90 = lo90_raw - q90_vec, hi90_raw + q90_vec
                    l95, u95 = lo95_raw - q95_vec, hi95_raw + q95_vec

                out_dict[f"{a2_pref}_Lower_90"] = l90
                out_dict[f"{a2_pref}_Upper_90"] = u90
                out_dict[f"{a2_pref}_Width_90"] = u90 - l90
                out_dict[f"{a2_pref}_Covered_90"] = ((y_true >= l90) & (y_true <= u90)).astype(int)
                out_dict[f"{a2_pref}_Lower_95"] = l95
                out_dict[f"{a2_pref}_Upper_95"] = u95
                out_dict[f"{a2_pref}_Width_95"] = u95 - l95
                out_dict[f"{a2_pref}_Covered_95"] = ((y_true >= l95) & (y_true <= u95)).astype(int)

            out_sp = pd.DataFrame(out_dict)
            a0_cols = [c for c in a0_sp.columns if c.startswith(("SplitConf_Hist_", "SplitConf_Std_", "CQR_Hist_", "CQR_Std_"))]
            a1_cols = [c for c in a1_sp.columns if c.startswith(("A1_SplitConf_Hist_", "A1_SplitConf_Std_", "A1_CQR_Hist_", "A1_CQR_Std_"))]
            eval_merged = pd.concat([out_sp, a0_sp[a0_cols], a1_sp[a1_cols]], axis=1)
            split_eval_parts.append(eval_merged)

            for cohort_name in EVAL_COHORTS:
                sub = filter_cohort(eval_merged, cohort_name)
                n_ev = int(len(sub))
                w_ev = int(sub["CSD_ID"].nunique())
                ev_rel = classify_reliability(cohort_name, n_ev, w_ev)
                yt = sub["Observed_WatLevel"].to_numpy(float)
                yp = sub["Predicted_WatLevel"].to_numpy(float)

                for method_name, _, a2_pref, a0_pref, a1_pref in METHODS:
                    m_a2 = compute_interval_metrics(
                        yt, yp,
                        sub[f"{a2_pref}_Lower_90"].to_numpy(float), sub[f"{a2_pref}_Upper_90"].to_numpy(float),
                        sub[f"{a2_pref}_Lower_95"].to_numpy(float), sub[f"{a2_pref}_Upper_95"].to_numpy(float),
                    )
                    m_a0 = compute_interval_metrics(
                        yt, yp,
                        sub[f"{a0_pref}_Lower_90"].to_numpy(float), sub[f"{a0_pref}_Upper_90"].to_numpy(float),
                        sub[f"{a0_pref}_Lower_95"].to_numpy(float), sub[f"{a0_pref}_Upper_95"].to_numpy(float),
                    )
                    m_a1 = compute_interval_metrics(
                        yt, yp,
                        sub[f"{a1_pref}_Lower_90"].to_numpy(float), sub[f"{a1_pref}_Upper_90"].to_numpy(float),
                        sub[f"{a1_pref}_Lower_95"].to_numpy(float), sub[f"{a1_pref}_Upper_95"].to_numpy(float),
                    )
                    base_meta = {
                        "Regime": regime,
                        "Split_ID": split_id,
                        "Cohort": cohort_name,
                        "Method": method_name,
                        "Model": MODEL_NAME,
                        "Eval_N": n_ev,
                        "Eval_Wells": w_ev,
                        "Eval_Reliability_Classification": ev_rel,
                    }
                    split_metric_rows.append({**base_meta, **m_a2})
                    comp_a0_split_rows.append(build_pair_comparison_row(base_meta, "A0", m_a0, m_a2))
                    comp_a1_split_rows.append(build_pair_comparison_row(base_meta, "A1", m_a1, m_a2))

        df_regime_full = pd.concat(split_eval_parts, ignore_index=True)
        a2_only_cols = [
            c for c in df_regime_full.columns
            if not c.startswith(("SplitConf_Hist_", "SplitConf_Std_", "CQR_Hist_", "CQR_Std_", "A1_"))
        ]
        df_regime_out = df_regime_full[a2_only_cols]
        out_path = OUTPUT_DIR / f"task10_a2_intervals_{slug}.csv"
        df_regime_out.to_csv(out_path, index=False)
        interval_outputs[slug] = out_path
        regime_eval_frames[slug] = df_regime_out

        for cohort_name in EVAL_COHORTS:
            sub_r = filter_cohort(df_regime_full, cohort_name)
            n_ev_r = int(len(sub_r))
            w_ev_r = int(sub_r["CSD_ID"].nunique())
            ev_rel_r = classify_reliability(cohort_name, n_ev_r, w_ev_r)
            yt_r = sub_r["Observed_WatLevel"].to_numpy(float)
            yp_r = sub_r["Predicted_WatLevel"].to_numpy(float)

            for method_name, _, a2_pref, a0_pref, a1_pref in METHODS:
                m_a2_r = compute_interval_metrics(
                    yt_r, yp_r,
                    sub_r[f"{a2_pref}_Lower_90"].to_numpy(float), sub_r[f"{a2_pref}_Upper_90"].to_numpy(float),
                    sub_r[f"{a2_pref}_Lower_95"].to_numpy(float), sub_r[f"{a2_pref}_Upper_95"].to_numpy(float),
                )
                m_a0_r = compute_interval_metrics(
                    yt_r, yp_r,
                    sub_r[f"{a0_pref}_Lower_90"].to_numpy(float), sub_r[f"{a0_pref}_Upper_90"].to_numpy(float),
                    sub_r[f"{a0_pref}_Lower_95"].to_numpy(float), sub_r[f"{a0_pref}_Upper_95"].to_numpy(float),
                )
                m_a1_r = compute_interval_metrics(
                    yt_r, yp_r,
                    sub_r[f"{a1_pref}_Lower_90"].to_numpy(float), sub_r[f"{a1_pref}_Upper_90"].to_numpy(float),
                    sub_r[f"{a1_pref}_Lower_95"].to_numpy(float), sub_r[f"{a1_pref}_Upper_95"].to_numpy(float),
                )
                reg_meta = {
                    "Regime": regime,
                    "N_Splits": len(splits),
                    "Cohort": cohort_name,
                    "Method": method_name,
                    "Model": MODEL_NAME,
                    "Eval_N": n_ev_r,
                    "Eval_Wells": w_ev_r,
                    "Eval_Reliability_Classification": ev_rel_r,
                }
                regime_metric_rows.append({**reg_meta, **m_a2_r})
                comp_a0_regime_rows.append(build_pair_comparison_row(reg_meta, "A0", m_a0_r, m_a2_r))
                comp_a1_regime_rows.append(build_pair_comparison_row(reg_meta, "A1", m_a1_r, m_a2_r))

    csv_specs: list[tuple[str, pd.DataFrame]] = [
        ("task10_a2_calibration_quantiles.csv", pd.DataFrame(calib_rows)),
        ("task10_a2_fallback_audit.csv", pd.DataFrame(fallback_rows)),
        ("task10_a2_metrics_by_split.csv", pd.DataFrame(split_metric_rows)),
        ("task10_a2_metrics_by_regime_group.csv", pd.DataFrame(regime_metric_rows)),
        ("task10_a2_vs_a0_comparison_split.csv", pd.DataFrame(comp_a0_split_rows)),
        ("task10_a2_vs_a0_comparison_regime.csv", pd.DataFrame(comp_a0_regime_rows)),
        ("task10_a2_vs_a1_comparison_split.csv", pd.DataFrame(comp_a1_split_rows)),
        ("task10_a2_vs_a1_comparison_regime.csv", pd.DataFrame(comp_a1_regime_rows)),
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
        df_int = regime_eval_frames[slug]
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

    for key, spec in INPUT_SPECS.items():
        if compute_sha256(spec["path"]) != spec["sha256"]:
            raise ValueError(f"Post-run SHA-256 changed for {key}")
        input_audit[key]["post_run_unchanged"] = True

    duration = round(time.perf_counter() - t0, 3)
    manifest = {
        "task_id": "module_a_task10_history_conformal_a2",
        "created_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "duration_seconds": duration,
        "script": Path(__file__).resolve().relative_to(REPO_ROOT).as_posix(),
        "script_sha256": compute_sha256(Path(__file__).resolve()),
        "calibrated_model": MODEL_NAME,
        "scheme": "A2_Count_Coarse_v2",
        "environment": {
            "python_version": platform.python_version(),
            "numpy_version": np.__version__,
            "pandas_version": pd.__version__,
        },
        "inputs": input_audit,
        "outputs": output_entries,
    }
    (OUTPUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"Task 10 A2 History Conformal completed in {duration}s")
    print(f"Outputs written ({len(output_entries)} CSVs + manifest.json) to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
