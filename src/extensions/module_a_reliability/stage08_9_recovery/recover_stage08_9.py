"""Isolated Stage 08.9 Recovery and Complete Regeneration (Track C).

Strictly isolated from the frozen Stage 08.9 baseline:
- Reads frozen input: data/processed/advanced_ml/irregular_observation/groundwater_irregular_observation_features.csv
- Reads frozen parity references in: data/processed/advanced_ml/uncertainty/
- Writes ZERO files to src/08_9_uncertainty_quantification.py, data/processed/advanced_ml/uncertainty/,
  root models/, or Task 5/6/7 artifacts.
- Persists 96 fitted models in models/extensions/stage08_9_recovery/
- Persists split memberships, D_cal residuals, CQR calibration scores, Historical 08.9 & Standard
  Split-Conformal calibration summaries, evaluation predictions/intervals, evaluation metrics,
  Warm/Cold comparisons, baseline parity report (Grades A-E), config snapshot, environment
  manifest, execution log, and SHA-256 manifest in
  data/processed/advanced_ml/extensions/module_a_reliability/stage08_9_recovery/.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import importlib.metadata as importlib_meta
import json
import os
import platform
import sys
import time
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split
from xgboost import XGBRegressor


REPO_ROOT = Path(__file__).resolve().parents[4]
INPUT_FILE = (
    REPO_ROOT
    / "data"
    / "processed"
    / "advanced_ml"
    / "irregular_observation"
    / "groundwater_irregular_observation_features.csv"
)
FROZEN_UQ_DIR = REPO_ROOT / "data" / "processed" / "advanced_ml" / "uncertainty"
MODEL_DIR = REPO_ROOT / "models" / "extensions" / "stage08_9_recovery"
OUTPUT_DIR = (
    REPO_ROOT
    / "data"
    / "processed"
    / "advanced_ml"
    / "extensions"
    / "module_a_reliability"
    / "stage08_9_recovery"
)

EXPECTED_INPUT_SHA256 = "28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20"
EXPECTED_INPUT_ROWS = 3844
EXPECTED_INPUT_COLS = 31
EXPECTED_INPUT_WELLS = 170

FROZEN_PARITY_REFS: dict[str, Path] = {
    "intervals_temporal": FROZEN_UQ_DIR / "intervals" / "prediction_intervals_temporal.csv",
    "intervals_repeated": FROZEN_UQ_DIR / "intervals" / "prediction_intervals_repeated.csv",
    "intervals_spatial": FROZEN_UQ_DIR / "intervals" / "prediction_intervals_spatial.csv",
    "calibration_summary": FROZEN_UQ_DIR / "calibration" / "conformal_calibration_summary.csv",
    "metrics_summary": FROZEN_UQ_DIR / "evaluations" / "uncertainty_metrics_summary.csv",
}

TARGET = "WatLevel"
MODEL_LABEL = "XGBRegressor_A3"

FEATURES_A3 = [
    "LatDD",
    "LongDD",
    "Surf_Elev",
    "Annual_Temperature_Mean",
    "Annual_Precipitation_Total",
    "Annual_Humidity_Mean",
    "Annual_WindSpeed_Mean",
    "Annual_SolarRadiation_Mean",
    "Previous_WatLevel",
    "Previous2_WatLevel",
    "Days_Since_Previous",
    "Years_Since_Previous",
    "Rolling_Mean_3",
    "Rolling_Std_3",
    "Previous_Level_Change",
    "Recent_Trend",
    "Historical_Mean",
    "Historical_Std",
    "Historical_Min",
    "Historical_Max",
]

ENV_FEATURES = [
    "LatDD",
    "LongDD",
    "Surf_Elev",
    "Annual_Temperature_Mean",
    "Annual_Precipitation_Total",
    "Annual_Humidity_Mean",
    "Annual_WindSpeed_Mean",
    "Annual_SolarRadiation_Mean",
]

SEEDS = [42, 101, 202, 303, 404, 505, 606, 707, 808, 909]
CLUSTER_DESC = {
    0: "Northwest Phelps",
    1: "North-Central Phelps",
    2: "East Phelps",
    3: "South-Central Phelps",
    4: "Southwest Phelps",
}

XGB_POINT_PARAMS: dict[str, Any] = {
    "n_estimators": 500,
    "learning_rate": 0.05,
    "max_depth": 6,
    "min_child_weight": 2,
    "subsample": 0.8,
    "colsample_bytree": 0.8,
    "objective": "reg:squarederror",
    "eval_metric": "rmse",
    "random_state": 42,
    "n_jobs": -1,
}

RF_REF_PARAMS: dict[str, Any] = {
    "n_estimators": 400,
    "max_depth": None,
    "min_samples_split": 2,
    "min_samples_leaf": 1,
    "random_state": 42,
    "n_jobs": -1,
}

XGB_CQR_BASE_PARAMS: dict[str, Any] = {
    "n_estimators": 300,
    "learning_rate": 0.05,
    "max_depth": 5,
    "subsample": 0.8,
    "colsample_bytree": 0.8,
    "objective": "reg:quantileerror",
    "random_state": 42,
    "n_jobs": -1,
}
CQR_ALPHAS = [0.05, 0.95, 0.025, 0.975]


class Logger:
    """In-memory and stdout execution logger."""

    def __init__(self) -> None:
        self.lines: list[str] = []

    def log(self, msg: str) -> None:
        ts = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        line = f"[{ts}] {msg}"
        self.lines.append(line)
        print(line, flush=True)


def compute_sha256(path: Path) -> str:
    """Compute SHA-256 hex digest of a file."""
    hasher = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def get_xgb_point_model() -> XGBRegressor:
    return XGBRegressor(**XGB_POINT_PARAMS)


def get_rf_reference_model() -> RandomForestRegressor:
    return RandomForestRegressor(**RF_REF_PARAMS)


def get_xgb_quantile_model(alpha: float) -> XGBRegressor:
    return XGBRegressor(**XGB_CQR_BASE_PARAMS, quantile_alpha=alpha)


def compute_historical_conformal_quantile(scores: np.ndarray, alpha: float) -> float:
    """Exact Stage 08.9 historical capped quantile: min(1.0, ceil((n+1)*(1-alpha))/n) with method='higher'."""
    scores = np.asarray(scores, dtype=float)
    n = len(scores)
    if n == 0:
        return float("nan")
    q_level = float(min(1.0, np.ceil((n + 1) * (1.0 - alpha)) / n))
    return float(np.quantile(scores, q_level, method="higher"))


def compute_standard_split_conformal_quantile(scores: np.ndarray, alpha: float) -> tuple[float, int]:
    """Standard split-conformal finite-sample order statistic: k = ceil((n+1)*(1-alpha)); +inf when k > n."""
    scores = np.asarray(scores, dtype=float)
    n = len(scores)
    k = int(np.ceil((n + 1) * (1.0 - alpha)))
    if n == 0 or k > n or k < 1:
        return float("inf"), k
    sorted_scores = np.sort(scores)
    return float(sorted_scores[k - 1]), k


def haversine_np(lat1: float, lon1: float, lat2: np.ndarray, lon2: np.ndarray) -> np.ndarray:
    """Calculate distance in km between a query point and array of training coordinates."""
    r = 6371.0
    dlat = np.radians(lat2 - lat1)
    dlon = np.radians(lon2 - lon1)
    a = (
        np.sin(dlat / 2.0) ** 2
        + np.cos(np.radians(lat1)) * np.cos(np.radians(lat2)) * np.sin(dlon / 2.0) ** 2
    )
    c = 2.0 * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))
    return r * c


def compute_interval_summary(y_true: np.ndarray, lower: np.ndarray, upper: np.ndarray) -> dict[str, Any]:
    """Compute PICP, MPIW, MedWidth, and inf counts without dropping +inf intervals."""
    covered = (y_true >= lower) & (y_true <= upper)
    widths = upper - lower
    inf_mask = np.isinf(widths)
    return {
        "picp": float(np.mean(covered)),
        "mpiw": float(np.inf) if np.any(inf_mask) else float(np.mean(widths)),
        "med_width": float(np.median(widths)),
        "inf_count": int(np.sum(inf_mask)),
    }


def evaluate_group_row(
    df_sub: pd.DataFrame,
    regime: str,
    split_name: str,
    cohort_name: str,
    cal_n: int,
) -> dict[str, Any]:
    """Compute evaluation metrics for a regime/split/cohort slice."""
    y_true = df_sub["Observed_WatLevel"].to_numpy(dtype=float)
    y_pred = df_sub["Predicted_WatLevel"].to_numpy(dtype=float)
    err = y_pred - y_true
    abs_err = np.abs(err)

    h90 = compute_interval_summary(y_true, df_sub["Lower_90"].to_numpy(float), df_sub["Upper_90"].to_numpy(float))
    h95 = compute_interval_summary(y_true, df_sub["Lower_95"].to_numpy(float), df_sub["Upper_95"].to_numpy(float))
    s90 = compute_interval_summary(y_true, df_sub["StdConf_Lower_90"].to_numpy(float), df_sub["StdConf_Upper_90"].to_numpy(float))
    s95 = compute_interval_summary(y_true, df_sub["StdConf_Lower_95"].to_numpy(float), df_sub["StdConf_Upper_95"].to_numpy(float))
    c90 = compute_interval_summary(y_true, df_sub["CQR_Lower_90"].to_numpy(float), df_sub["CQR_Upper_90"].to_numpy(float))
    c95 = compute_interval_summary(y_true, df_sub["CQR_Lower_95"].to_numpy(float), df_sub["CQR_Upper_95"].to_numpy(float))

    return {
        "Regime": regime,
        "Split": split_name,
        "Cohort": cohort_name,
        "Model": MODEL_LABEL,
        "Cal_N": int(cal_n),
        "Eval_N": int(len(df_sub)),
        "Unique_Wells": int(df_sub["CSD_ID"].nunique()),
        "MAE": float(np.mean(abs_err)),
        "RMSE": float(np.sqrt(np.mean(err ** 2))),
        "R2": float(r2_score(y_true, y_pred)) if len(y_true) > 1 else float("nan"),
        "Mean_Error": float(np.mean(err)),
        "MedAE": float(np.median(abs_err)),
        "P90_AE": float(np.percentile(abs_err, 90)),
        "P95_AE": float(np.percentile(abs_err, 95)),
        "Conformal_PICP_90": h90["picp"],
        "Conformal_CovDev_90": h90["picp"] - 0.90,
        "Conformal_MPIW_90": h90["mpiw"],
        "Conformal_MedWidth_90": h90["med_width"],
        "Conformal_PICP_95": h95["picp"],
        "Conformal_CovDev_95": h95["picp"] - 0.95,
        "Conformal_MPIW_95": h95["mpiw"],
        "Conformal_MedWidth_95": h95["med_width"],
        "StdConf_PICP_90": s90["picp"],
        "StdConf_CovDev_90": s90["picp"] - 0.90,
        "StdConf_MPIW_90": s90["mpiw"],
        "StdConf_MedWidth_90": s90["med_width"],
        "StdConf_Inf_Count_90": s90["inf_count"],
        "StdConf_PICP_95": s95["picp"],
        "StdConf_CovDev_95": s95["picp"] - 0.95,
        "StdConf_MPIW_95": s95["mpiw"],
        "StdConf_MedWidth_95": s95["med_width"],
        "StdConf_Inf_Count_95": s95["inf_count"],
        "CQR_PICP_90": c90["picp"],
        "CQR_CovDev_90": c90["picp"] - 0.90,
        "CQR_MPIW_90": c90["mpiw"],
        "CQR_MedWidth_90": c90["med_width"],
        "CQR_PICP_95": c95["picp"],
        "CQR_CovDev_95": c95["picp"] - 0.95,
        "CQR_MPIW_95": c95["mpiw"],
        "CQR_MedWidth_95": c95["med_width"],
    }


def grade_numeric_diff(abs_diff: float, tol_b: float, tol_c: float) -> str:
    """Assign Grade A/B/C/D for numeric parity checks."""
    if np.isnan(abs_diff):
        return "D"
    if abs_diff <= 1e-12:
        return "A"
    if abs_diff <= tol_b:
        return "B"
    if abs_diff <= tol_c:
        return "C"
    return "D"


def run_single_split(
    regime: str,
    split_id_cal: str,
    split_id_eval: str,
    cluster_name: str | None,
    train_sub: pd.DataFrame,
    cal_sub: pd.DataFrame,
    test_sub: pd.DataFrame,
    logger: Logger,
) -> dict[str, Any]:
    """Fit all 6 estimators, persist models, collect D_cal residuals, quantiles, and test intervals."""
    X_train = train_sub[FEATURES_A3]
    y_train = train_sub[TARGET]
    X_cal = cal_sub[FEATURES_A3]
    y_cal = cal_sub[TARGET]
    X_test = test_sub[FEATURES_A3]
    y_test = test_sub[TARGET]

    xgb_point = get_xgb_point_model().fit(X_train, y_train)
    rf_ref = get_rf_reference_model().fit(X_train, y_train)
    cqr_models = {a: get_xgb_quantile_model(a).fit(X_train, y_train) for a in CQR_ALPHAS}

    # Persist all 6 estimators in isolated models/extensions/stage08_9_recovery/
    split_model_dir = MODEL_DIR / regime.lower() / split_id_eval
    split_model_dir.mkdir(parents=True, exist_ok=True)
    saved_models: list[dict[str, Any]] = []

    xgb_path = split_model_dir / "xgb_point_a3.ubj"
    xgb_point.save_model(str(xgb_path))
    saved_models.append({"regime": regime, "split_id": split_id_eval, "estimator": "xgb_point_a3", "path": xgb_path})

    rf_path = split_model_dir / "rf_reference_a3.joblib"
    joblib.dump(rf_ref, str(rf_path))
    saved_models.append({"regime": regime, "split_id": split_id_eval, "estimator": "rf_reference_a3", "path": rf_path})

    for a, mod in cqr_models.items():
        tag = str(a).replace(".", "")
        cpath = split_model_dir / f"xgb_cqr_alpha_{tag}.ubj"
        mod.save_model(str(cpath))
        saved_models.append({"regime": regime, "split_id": split_id_eval, "estimator": f"xgb_cqr_alpha_{tag}", "path": cpath})

    # Calibration predictions & D_cal residuals
    cal_preds = xgb_point.predict(X_cal)
    cal_resids = np.abs(y_cal.to_numpy(float) - cal_preds)

    cal_warm_mask = (cal_sub["Previous_Observation_Count"] > 0).to_numpy()
    cal_cold_mask = (cal_sub["Previous_Observation_Count"] == 0).to_numpy()
    n_warm = int(np.sum(cal_warm_mask))
    n_cold = int(np.sum(cal_cold_mask))

    dcal_rows: list[dict[str, Any]] = []
    for idx_i in range(len(cal_sub)):
        row = cal_sub.iloc[idx_i]
        is_warm = int(row["Previous_Observation_Count"]) > 0
        dcal_rows.append(
            {
                "Regime": regime,
                "Split_ID": split_id_eval,
                "Model": MODEL_LABEL,
                "CSD_ID": row["CSD_ID_str"],
                "Date": row["DateMsr"].strftime("%Y-%m-%d"),
                "Cohort": "Warm_Start" if is_warm else "Cold_Start",
                "Observed_WatLevel": float(y_cal.iloc[idx_i]),
                "Predicted_WatLevel": float(cal_preds[idx_i]),
                "Calibration_Residual": float(cal_resids[idx_i]),
                "Previous_Observation_Count": int(row["Previous_Observation_Count"]),
                "Staleness_Days": float(row["Days_Since_Previous"]) if is_warm else np.nan,
                "Row_Seq": int(row["Row_Seq"]),
            }
        )

    # CQR calibration conformity scores (unstratified, matching Stage 08.9)
    cqr_lo90_cal = cqr_models[0.05].predict(X_cal)
    cqr_hi90_cal = cqr_models[0.95].predict(X_cal)
    cqr_lo95_cal = cqr_models[0.025].predict(X_cal)
    cqr_hi95_cal = cqr_models[0.975].predict(X_cal)
    e90 = np.maximum(cqr_lo90_cal - y_cal.to_numpy(float), y_cal.to_numpy(float) - cqr_hi90_cal)
    e95 = np.maximum(cqr_lo95_cal - y_cal.to_numpy(float), y_cal.to_numpy(float) - cqr_hi95_cal)

    dcal_cqr_rows: list[dict[str, Any]] = []
    for idx_i in range(len(cal_sub)):
        row = cal_sub.iloc[idx_i]
        is_warm = int(row["Previous_Observation_Count"]) > 0
        dcal_cqr_rows.append(
            {
                "Regime": regime,
                "Split_ID": split_id_eval,
                "CSD_ID": row["CSD_ID_str"],
                "Date": row["DateMsr"].strftime("%Y-%m-%d"),
                "Cohort": "Warm_Start" if is_warm else "Cold_Start",
                "Observed_WatLevel": float(y_cal.iloc[idx_i]),
                "CQR_Lo90_Cal": float(cqr_lo90_cal[idx_i]),
                "CQR_Hi90_Cal": float(cqr_hi90_cal[idx_i]),
                "E90_Score": float(e90[idx_i]),
                "CQR_Lo95_Cal": float(cqr_lo95_cal[idx_i]),
                "CQR_Hi95_Cal": float(cqr_hi95_cal[idx_i]),
                "E95_Score": float(e95[idx_i]),
                "Row_Seq": int(row["Row_Seq"]),
            }
        )

    # 1. Historical 08.9 capped quantiles (with n_cold < 15 pooled fallback)
    q90_warm_hist = compute_historical_conformal_quantile(cal_resids[cal_warm_mask], 0.10)
    q95_warm_hist = compute_historical_conformal_quantile(cal_resids[cal_warm_mask], 0.05)
    cold_fallback = n_cold < 15
    if not cold_fallback:
        q90_cold_hist = compute_historical_conformal_quantile(cal_resids[cal_cold_mask], 0.10)
        q95_cold_hist = compute_historical_conformal_quantile(cal_resids[cal_cold_mask], 0.05)
    else:
        q90_cold_hist = compute_historical_conformal_quantile(cal_resids, 0.10)
        q95_cold_hist = compute_historical_conformal_quantile(cal_resids, 0.05)

    cal_mae_warm = float(np.mean(cal_resids[cal_warm_mask]))
    cal_mae_cold = float(np.mean(cal_resids[cal_cold_mask])) if n_cold > 0 else np.nan
    cqr_q90_adj_hist = compute_historical_conformal_quantile(e90, 0.10)
    cqr_q95_adj_hist = compute_historical_conformal_quantile(e95, 0.05)

    # 2. Standard Split Conformal reference quantiles (exact k, +inf if k > n, NO silent cold pooling)
    q90_warm_std, k90_warm = compute_standard_split_conformal_quantile(cal_resids[cal_warm_mask], 0.10)
    q95_warm_std, k95_warm = compute_standard_split_conformal_quantile(cal_resids[cal_warm_mask], 0.05)
    q90_cold_std, k90_cold = compute_standard_split_conformal_quantile(cal_resids[cal_cold_mask], 0.10)
    q95_cold_std, k95_cold = compute_standard_split_conformal_quantile(cal_resids[cal_cold_mask], 0.05)
    cqr_q90_adj_std, k90_cqr = compute_standard_split_conformal_quantile(e90, 0.10)
    cqr_q95_adj_std, k95_cqr = compute_standard_split_conformal_quantile(e95, 0.05)

    n_train_wells = int(train_sub["CSD_ID_str"].nunique())
    n_cal_wells = int(cal_sub["CSD_ID_str"].nunique())
    n_test_wells = int(test_sub["CSD_ID_str"].nunique())

    hist_summary = {
        "Regime": regime,
        "Split_ID": split_id_cal,
        "Eval_Split_ID": split_id_eval,
        "Model": MODEL_LABEL,
        "Train_Wells": n_train_wells,
        "Cal_Wells": n_cal_wells,
        "Test_Wells": n_test_wells,
        "Cal_Warm_Obs": n_warm,
        "Cal_Cold_Obs": n_cold,
        "Cold_Fallback_Triggered": bool(cold_fallback),
        "Q90_Warm": q90_warm_hist,
        "Q95_Warm": q95_warm_hist,
        "Q90_Cold": q90_cold_hist,
        "Q95_Cold": q95_cold_hist,
        "CQR_Q90_Adj": cqr_q90_adj_hist,
        "CQR_Q95_Adj": cqr_q95_adj_hist,
        "Cal_MAE_Warm": cal_mae_warm,
        "Cal_MAE_Cold": cal_mae_cold,
    }

    std_summary = {
        "Regime": regime,
        "Split_ID": split_id_cal,
        "Eval_Split_ID": split_id_eval,
        "Model": MODEL_LABEL,
        "Cal_Warm_Obs": n_warm,
        "Cal_Cold_Obs": n_cold,
        "k90_Warm": k90_warm,
        "Q90_Warm_Std": q90_warm_std,
        "k95_Warm": k95_warm,
        "Q95_Warm_Std": q95_warm_std,
        "k90_Cold": k90_cold,
        "Q90_Cold_Std": q90_cold_std,
        "k95_Cold": k95_cold,
        "Q95_Cold_Std": q95_cold_std,
        "k90_CQR": k90_cqr,
        "CQR_Q90_Adj_Std": cqr_q90_adj_std,
        "k95_CQR": k95_cqr,
        "CQR_Q95_Adj_Std": cqr_q95_adj_std,
    }

    # Applicability parameters fitted strictly on train_sub
    env_train = train_sub[ENV_FEATURES].to_numpy(dtype=float)
    mu_env = np.mean(env_train, axis=0)
    cov_env = np.cov(env_train, rowvar=False)
    lambda_r = 1e-4 * np.trace(cov_env)
    cov_inv = np.linalg.inv(cov_env + lambda_r * np.eye(len(ENV_FEATURES)))
    train_coords = train_sub[["LatDD", "LongDD"]].drop_duplicates().to_numpy(dtype=float)
    min_env = np.min(env_train, axis=0)
    max_env = np.max(env_train, axis=0)

    # Test predictions
    preds_test = xgb_point.predict(X_test)
    preds_rf = rf_ref.predict(X_test)
    cqr_lo90_test = cqr_models[0.05].predict(X_test)
    cqr_hi90_test = cqr_models[0.95].predict(X_test)
    cqr_lo95_test = cqr_models[0.025].predict(X_test)
    cqr_hi95_test = cqr_models[0.975].predict(X_test)

    pred_rows: list[dict[str, Any]] = []
    for idx_i in range(len(test_sub)):
        row = test_sub.iloc[idx_i]
        is_warm = int(row["Previous_Observation_Count"]) > 0

        q90_h = q90_warm_hist if is_warm else q90_cold_hist
        q95_h = q95_warm_hist if is_warm else q95_cold_hist
        q90_s = q90_warm_std if is_warm else q90_cold_std
        q95_s = q95_warm_std if is_warm else q95_cold_std
        cal_mae = cal_mae_warm if is_warm else cal_mae_cold

        y_pred = float(preds_test[idx_i])
        y_rf = float(preds_rf[idx_i])
        y_act = float(y_test.iloc[idx_i])

        l90, u90 = y_pred - q90_h, y_pred + q90_h
        l95, u95 = y_pred - q95_h, y_pred + q95_h
        sl90, su90 = y_pred - q90_s, y_pred + q90_s
        sl95, su95 = y_pred - q95_s, y_pred + q95_s

        cqr_l90 = float(cqr_lo90_test[idx_i] - cqr_q90_adj_hist)
        cqr_u90 = float(cqr_hi90_test[idx_i] + cqr_q90_adj_hist)
        cqr_l95 = float(cqr_lo95_test[idx_i] - cqr_q95_adj_hist)
        cqr_u95 = float(cqr_hi95_test[idx_i] + cqr_q95_adj_hist)

        env_vec = row[ENV_FEATURES].to_numpy(dtype=float)
        diff = env_vec - mu_env
        d_m = float(np.sqrt(np.maximum(0.0, diff @ cov_inv @ diff)))
        d_spat_km = float(np.min(haversine_np(float(row["LatDD"]), float(row["LongDD"]), train_coords[:, 0], train_coords[:, 1])))
        out_of_range = int(np.sum((env_vec < min_env) | (env_vec > max_env)))

        rec: dict[str, Any] = {
            "Regime": regime,
            "Split_ID": split_id_eval,
        }
        if cluster_name is not None:
            rec["Cluster_Name"] = cluster_name
        rec.update(
            {
                "Model": MODEL_LABEL,
                "CSD_ID": row["CSD_ID_str"],
                "DateMsr": row["DateMsr"].strftime("%Y-%m-%d"),
                "Row_Seq": int(row["Row_Seq"]),
                "Predicted_WatLevel": y_pred,
                "RF_Predicted_WatLevel": y_rf,
                "Observed_WatLevel": y_act,
                "Absolute_Error": abs(y_pred - y_act),
                "Lower_90": l90,
                "Upper_90": u90,
                "Interval_Width_90": u90 - l90,
                "Covered_90": (y_act >= l90) and (y_act <= u90),
                "Lower_95": l95,
                "Upper_95": u95,
                "Interval_Width_95": u95 - l95,
                "Covered_95": (y_act >= l95) and (y_act <= u95),
                "StdConf_Lower_90": sl90,
                "StdConf_Upper_90": su90,
                "StdConf_Width_90": su90 - sl90,
                "StdConf_Covered_90": (y_act >= sl90) and (y_act <= su90),
                "StdConf_Lower_95": sl95,
                "StdConf_Upper_95": su95,
                "StdConf_Width_95": su95 - sl95,
                "StdConf_Covered_95": (y_act >= sl95) and (y_act <= su95),
                "CQR_Lower_90": cqr_l90,
                "CQR_Upper_90": cqr_u90,
                "CQR_Interval_Width_90": cqr_u90 - cqr_l90,
                "CQR_Covered_90": (y_act >= cqr_l90) and (y_act <= cqr_u90),
                "CQR_Lower_95": cqr_l95,
                "CQR_Upper_95": cqr_u95,
                "CQR_Interval_Width_95": cqr_u95 - cqr_l95,
                "CQR_Covered_95": (y_act >= cqr_l95) and (y_act <= cqr_u95),
                "Warm_Cold_Status": "Warm_Start" if is_warm else "Cold_Start",
                "Previous_Observation_Count": int(row["Previous_Observation_Count"]),
                "Observation_Density": float(row["Observation_Density"]),
                "Days_Since_Previous": float(row["Days_Since_Previous"]) if is_warm else np.nan,
                "Long_Gap_Flag": int(row["Long_Gap_Flag"]),
                "Very_Long_Gap_Flag": int(row["Very_Long_Gap_Flag"]),
                "Model_Disagreement": abs(y_pred - y_rf),
                "Calibration_Cohort_MAE": cal_mae,
                "Mahalanobis_Distance": d_m,
                "Spatial_Distance_To_Train_Well_KM": d_spat_km,
                "Environmental_Out_Of_Range_Count": out_of_range,
            }
        )
        pred_rows.append(rec)

    logger.log(
        f"  Finished {regime} / {split_id_eval}: Train={len(train_sub)}, Cal={len(cal_sub)} "
        f"(W={n_warm}, C={n_cold}), Test={len(test_sub)}, "
        f"Q90_W={q90_warm_hist:.4f}, Q90_C={q90_cold_hist:.4f}, Q90_C_Std={q90_cold_std}"
    )

    return {
        "models": saved_models,
        "dcal_rows": dcal_rows,
        "dcal_cqr_rows": dcal_cqr_rows,
        "hist_summary": hist_summary,
        "std_summary": std_summary,
        "pred_rows": pred_rows,
    }


def make_membership_rows(
    regime: str,
    split_id: str,
    train_sub: pd.DataFrame,
    cal_sub: pd.DataFrame,
    test_sub: pd.DataFrame,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for part_name, sub in [("train", train_sub), ("cal", cal_sub), ("test", test_sub)]:
        for _, r in sub.iterrows():
            cnt = int(r["Previous_Observation_Count"])
            rows.append(
                {
                    "Regime": regime,
                    "Split_ID": split_id,
                    "Partition": part_name,
                    "CSD_ID": r["CSD_ID_str"],
                    "DateMsr": r["DateMsr"].strftime("%Y-%m-%d"),
                    "Row_Seq": int(r["Row_Seq"]),
                    "Cohort": "Warm_Start" if cnt > 0 else "Cold_Start",
                    "Previous_Observation_Count": cnt,
                }
            )
    return rows


def build_baseline_parity_report(
    df_temp_rec: pd.DataFrame,
    df_rep_rec: pd.DataFrame,
    df_spat_rec: pd.DataFrame,
    df_hist_cal_rec: pd.DataFrame,
    df_eval_rec: pd.DataFrame,
    logger: Logger,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Compare all recovered outputs against frozen Stage 08.9 CSVs with Parity Grades A-E."""
    parity_rows: list[dict[str, Any]] = []

    def add_check(
        category: str,
        regime: str,
        split_id: str,
        metric: str,
        frozen_val: Any,
        recovered_val: Any,
        tol_b: float,
        tol_c: float,
        notes: str = "",
    ) -> None:
        if frozen_val is None or (isinstance(frozen_val, float) and np.isnan(frozen_val)):
            parity_rows.append(
                {
                    "Category": category,
                    "Regime": regime,
                    "Split_ID": split_id,
                    "Metric": metric,
                    "Frozen_Value": np.nan,
                    "Recovered_Value": recovered_val,
                    "Abs_Diff": np.nan,
                    "Parity_Grade": "E",
                    "Status": "Missing_Baseline_Reference",
                    "Notes": notes,
                }
            )
            return

        if isinstance(frozen_val, (bool, np.bool_)) or isinstance(frozen_val, (int, np.integer)):
            match = bool(frozen_val == recovered_val)
            parity_rows.append(
                {
                    "Category": category,
                    "Regime": regime,
                    "Split_ID": split_id,
                    "Metric": metric,
                    "Frozen_Value": frozen_val,
                    "Recovered_Value": recovered_val,
                    "Abs_Diff": 0.0 if match else 1.0,
                    "Parity_Grade": "A" if match else "D",
                    "Status": "Exact_Match" if match else "Structural_Mismatch",
                    "Notes": notes,
                }
            )
            return

        diff = abs(float(recovered_val) - float(frozen_val))
        grade = grade_numeric_diff(diff, tol_b, tol_c)
        status_map = {
            "A": "Exact_Equality",
            "B": "Within_Strict_Tolerance",
            "C": "Execution_Variability_Parity",
            "D": "Numerical_Mismatch",
        }
        parity_rows.append(
            {
                "Category": category,
                "Regime": regime,
                "Split_ID": split_id,
                "Metric": metric,
                "Frozen_Value": float(frozen_val),
                "Recovered_Value": float(recovered_val),
                "Abs_Diff": float(diff),
                "Parity_Grade": grade,
                "Status": status_map[grade],
                "Notes": notes,
            }
        )

    # 1. Row-level interval & prediction parity (Temporal, Repeated, Spatial)
    for regime, rec_df, ref_key in [
        ("Temporal_Holdout", df_temp_rec, "intervals_temporal"),
        ("Repeated_Grouped_Well", df_rep_rec, "intervals_repeated"),
        ("Spatial_Cluster", df_spat_rec, "intervals_spatial"),
    ]:
        f_df = pd.read_csv(FROZEN_PARITY_REFS[ref_key])
        f_df["CSD_ID"] = f_df["CSD_ID"].astype(str)
        add_check("Row_Alignment", regime, "All", "Row_Count", len(f_df), len(rec_df), 0.0, 0.0)
        key_ok = bool((f_df["CSD_ID"].values == rec_df["CSD_ID"].values).all() and (f_df["DateMsr"].values == rec_df["DateMsr"].values).all())
        add_check("Row_Alignment", regime, "All", "CSD_Date_Order_Match", True, key_ok, 0.0, 0.0)

        for col, tol_b, tol_c in [
            ("Predicted_WatLevel", 1e-6, 1e-2),
            ("Absolute_Error", 1e-6, 1e-2),
            ("Model_Disagreement", 1e-6, 1e-2),
            ("Lower_90", 1e-4, 1e-2),
            ("Upper_90", 1e-4, 1e-2),
            ("CQR_Lower_90", 1e-4, 5e-2),
            ("CQR_Upper_90", 1e-4, 5e-2),
            ("Mahalanobis_Distance", 1e-6, 1e-6),
            ("Spatial_Distance_To_Train_Well_KM", 1e-6, 1e-6),
        ]:
            diffs = np.abs(rec_df[col].to_numpy(float) - f_df[col].to_numpy(float))
            add_check("Row_Level_Max_Diff", regime, "All", f"{col}_max_abs_diff", 0.0, float(np.max(diffs)), tol_b, tol_c, f"mean_abs_diff={np.mean(diffs):.6g}")
            add_check("Row_Level_Mean_Diff", regime, "All", f"{col}_mean_abs_diff", 0.0, float(np.mean(diffs)), tol_b, tol_c)

        for bcol in ["Covered_90", "Covered_95", "CQR_Covered_90", "CQR_Covered_95"]:
            agree = float(np.mean(rec_df[bcol].to_numpy(bool) == f_df[bcol].to_numpy(bool)))
            add_check("Row_Level_Coverage_Agreement", regime, "All", f"{bcol}_row_agreement_rate", 1.0, agree, 1e-4, 0.02)

    # 2. Calibration summary parity (Repeated + Spatial 15 rows + Temporal derived anchors)
    f_cal = pd.read_csv(FROZEN_PARITY_REFS["calibration_summary"])
    for _, fr in f_cal.iterrows():
        rr = df_hist_cal_rec[(df_hist_cal_rec["Regime"] == fr["Regime"]) & (df_hist_cal_rec["Split_ID"] == fr["Split_ID"])].iloc[0]
        for col in ["Train_Wells", "Cal_Wells", "Test_Wells", "Cal_Warm_Obs", "Cal_Cold_Obs", "Cold_Fallback_Triggered"]:
            add_check("Calibration_Split", fr["Regime"], fr["Split_ID"], col, fr[col], rr[col], 0.0, 0.0)
        for col, tol_b, tol_c in [
            ("Q90_Warm", 5e-5, 1e-2),
            ("Q95_Warm", 5e-5, 1e-2),
            ("Q90_Cold", 5e-5, 5e-2),
            ("Q95_Cold", 5e-5, 5e-2),
            ("CQR_Q90_Adj", 5e-5, 5e-2),
            ("CQR_Q95_Adj", 5e-5, 5e-2),
            ("Cal_MAE_Warm", 5e-5, 1e-2),
            ("Cal_MAE_Cold", 5e-5, 5e-2),
        ]:
            add_check("Calibration_Quantiles", fr["Regime"], fr["Split_ID"], col, float(fr[col]), float(rr[col]), tol_b, tol_c)

    # Temporal calibration parity against derived anchors in prediction_intervals_temporal.csv
    f_temp = pd.read_csv(FROZEN_PARITY_REFS["intervals_temporal"])
    t_cal_rec = df_hist_cal_rec[df_hist_cal_rec["Regime"] == "Temporal_Holdout"].iloc[0]
    t_warm_f = f_temp[f_temp["Warm_Cold_Status"] == "Warm_Start"].iloc[0]
    t_cold_f = f_temp[f_temp["Warm_Cold_Status"] == "Cold_Start"].iloc[0]
    derived_anchors = {
        "Q90_Warm_Derived": float((t_warm_f["Upper_90"] - t_warm_f["Lower_90"]) / 2.0),
        "Q95_Warm_Derived": float((t_warm_f["Upper_95"] - t_warm_f["Lower_95"]) / 2.0),
        "Q90_Cold_Derived": float((t_cold_f["Upper_90"] - t_cold_f["Lower_90"]) / 2.0),
        "Q95_Cold_Derived": float((t_cold_f["Upper_95"] - t_cold_f["Lower_95"]) / 2.0),
        "Cal_MAE_Warm_Derived": float(t_warm_f["Calibration_Cohort_MAE"]),
        "Cal_MAE_Cold_Derived": float(t_cold_f["Calibration_Cohort_MAE"]),
    }
    rec_map_t = {
        "Q90_Warm_Derived": t_cal_rec["Q90_Warm"],
        "Q95_Warm_Derived": t_cal_rec["Q95_Warm"],
        "Q90_Cold_Derived": t_cal_rec["Q90_Cold"],
        "Q95_Cold_Derived": t_cal_rec["Q95_Cold"],
        "Cal_MAE_Warm_Derived": t_cal_rec["Cal_MAE_Warm"],
        "Cal_MAE_Cold_Derived": t_cal_rec["Cal_MAE_Cold"],
    }
    for m_name, d_val in derived_anchors.items():
        add_check("Temporal_Calibration_Derived", "Temporal_Holdout", "Temporal_2023_2024", m_name, d_val, rec_map_t[m_name], 5e-5, 1e-2, "Derived from frozen prediction_intervals_temporal.csv")
    add_check("Calibration_Persistence", "Temporal_Holdout", "Temporal_2023_2024", "conformal_calibration_summary_row", None, "Persisted_In_Recovery", 0.0, 0.0, "Omitted from frozen conformal_calibration_summary.csv")

    # 3. Evaluation metrics summary parity (all 24 rows in frozen uncertainty_metrics_summary.csv)
    f_eval = pd.read_csv(FROZEN_PARITY_REFS["metrics_summary"])
    for _, fr in f_eval.iterrows():
        m = df_eval_rec[(df_eval_rec["Regime"] == fr["Experiment"]) & (df_eval_rec["Split"] == fr["Split"]) & (df_eval_rec["Cohort"] == fr["Cohort"])]
        rr = m.iloc[0]
        add_check("Eval_Summary_Count", fr["Experiment"], f"{fr['Split']}|{fr['Cohort']}", "N", int(fr["N"]), int(rr["Eval_N"]), 0.0, 0.0)
        for col, tol_b, tol_c in [
            ("MAE", 1e-4, 1e-2),
            ("RMSE", 1e-4, 1e-2),
            ("MedAE", 1e-4, 1e-2),
            ("P90_AE", 1e-4, 2e-2),
            ("P95_AE", 1e-4, 5e-2),
            ("Mean_Error", 1e-4, 1e-2),
            ("Conformal_PICP_90", 1e-4, 0.02),
            ("Conformal_MPIW_90", 1e-4, 5e-2),
            ("Conformal_MedWidth_90", 1e-4, 5e-2),
            ("Conformal_PICP_95", 1e-4, 0.02),
            ("Conformal_MPIW_95", 1e-4, 5e-2),
            ("CQR_PICP_90", 1e-4, 0.02),
            ("CQR_MPIW_90", 1e-4, 5e-2),
            ("CQR_PICP_95", 1e-4, 0.02),
            ("CQR_MPIW_95", 1e-4, 5e-2),
        ]:
            add_check("Eval_Summary_Metric", fr["Experiment"], f"{fr['Split']}|{fr['Cohort']}", col, float(fr[col]), float(rr[col]), tol_b, tol_c)

    # 4. Explicit Missing Reference entries (Grade E)
    add_check("Missing_Frozen_Reference", "All_Regimes", "All", "D_cal_Per_Row_Residuals", None, "Persisted_In_Recovery", 0.0, 0.0, "Never persisted in frozen Stage 08.9")
    add_check("Missing_Frozen_Reference", "All_Regimes", "All", "Fitted_Models_96_Estimators", None, "Persisted_In_Recovery", 0.0, 0.0, "Never persisted in frozen Stage 08.9")
    add_check("Missing_Frozen_Reference", "All_Regimes", "All", "Raw_RF_And_CQR_Predictions", None, "Persisted_In_Recovery", 0.0, 0.0, "Only Model_Disagreement & post-adj CQR bounds persisted in frozen Stage 08.9")

    parity_df = pd.DataFrame(parity_rows)
    grade_counts = parity_df["Parity_Grade"].value_counts().to_dict()
    summary = {
        "total_checks": int(len(parity_df)),
        "grade_counts": {k: int(grade_counts.get(k, 0)) for k in ["A", "B", "C", "D", "E"]},
        "max_point_pred_diff_ft": {
            reg: float(
                parity_df[
                    (parity_df["Category"] == "Row_Level_Max_Diff")
                    & (parity_df["Regime"] == reg)
                    & (parity_df["Metric"] == "Predicted_WatLevel_max_abs_diff")
                ]["Recovered_Value"].iloc[0]
            )
            for reg in ["Temporal_Holdout", "Repeated_Grouped_Well", "Spatial_Cluster"]
        },
        "max_eval_mae_diff_ft": float(
            parity_df[(parity_df["Category"] == "Eval_Summary_Metric") & (parity_df["Metric"] == "MAE")]["Abs_Diff"].max()
        ),
        "max_eval_picp90_diff": float(
            parity_df[(parity_df["Category"] == "Eval_Summary_Metric") & (parity_df["Metric"] == "Conformal_PICP_90")]["Abs_Diff"].max()
        ),
    }
    logger.log(f"Baseline parity summary: {summary['grade_counts']}")
    return parity_df, summary


def main() -> None:
    t0 = time.time()
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    logger = Logger()
    logger.log("Starting isolated Stage 08.9 Recovery (Track C)...")

    # 1. Verify frozen input & frozen parity reference SHA-256s pre-run
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Missing input dataset: {INPUT_FILE}")
    in_sha_pre = compute_sha256(INPUT_FILE)
    if in_sha_pre != EXPECTED_INPUT_SHA256:
        raise ValueError(f"Input SHA-256 mismatch: expected {EXPECTED_INPUT_SHA256}, got {in_sha_pre}")
    frozen_ref_hashes_pre = {k: compute_sha256(p) for k, p in FROZEN_PARITY_REFS.items()}

    df = pd.read_csv(INPUT_FILE)
    if df.shape[0] != EXPECTED_INPUT_ROWS or df.shape[1] != EXPECTED_INPUT_COLS:
        raise ValueError(f"Unexpected dataset dimensions: {df.shape}")
    df["Row_Seq"] = np.arange(len(df), dtype=int)
    df["DateMsr"] = pd.to_datetime(df["DateMsr"])
    df["CSD_ID_str"] = df["CSD_ID"].astype(str)
    if df["CSD_ID_str"].nunique() != EXPECTED_INPUT_WELLS:
        raise ValueError(f"Unexpected well count: {df['CSD_ID_str'].nunique()}")
    logger.log(f"Verified input CSV: {len(df)} rows, {EXPECTED_INPUT_COLS} cols, {df['CSD_ID_str'].nunique()} wells, SHA-256={in_sha_pre}")

    # 2. Pre-validate split reconstruction against frozen CSVs BEFORE any training
    sorted_wells = np.sort(df["CSD_ID_str"].unique())
    f_temp = pd.read_csv(FROZEN_PARITY_REFS["intervals_temporal"])
    f_rep = pd.read_csv(FROZEN_PARITY_REFS["intervals_repeated"])
    f_spat = pd.read_csv(FROZEN_PARITY_REFS["intervals_spatial"])
    f_cal = pd.read_csv(FROZEN_PARITY_REFS["calibration_summary"])

    # Temporal split check
    temp_train = df[df["Temporal_Split"] == "train"].copy()
    temp_cal = df[df["Temporal_Split"] == "validation"].copy()
    temp_test = df[df["Temporal_Split"] == "test"].copy()
    if len(temp_train) != 3247 or len(temp_cal) != 409 or len(temp_test) != 188:
        raise RuntimeError("Temporal split count mismatch!")
    if not (temp_test["CSD_ID_str"].values == f_temp["CSD_ID"].astype(str).values).all():
        raise RuntimeError("Temporal test well alignment mismatch!")

    # Repeated split check
    repeated_splits: list[tuple[int, pd.DataFrame, pd.DataFrame, pd.DataFrame]] = []
    for seed in SEEDS:
        dev_w, test_w = train_test_split(sorted_wells, test_size=0.20, random_state=seed)
        dev_w = np.sort(dev_w)
        test_w = np.sort(test_w)
        tr_w, cal_w = train_test_split(dev_w, test_size=28, random_state=seed)
        tr_sub = df[df["CSD_ID_str"].isin(set(tr_w))].copy()
        c_sub = df[df["CSD_ID_str"].isin(set(cal_w))].copy()
        te_sub = df[df["CSD_ID_str"].isin(set(test_w))].copy()
        f_seed = f_rep[f_rep["Split_ID"] == f"Seed_{seed}"]
        if len(te_sub) != len(f_seed) or not (te_sub["CSD_ID_str"].values == f_seed["CSD_ID"].astype(str).values).all():
            raise RuntimeError(f"Repeated Seed_{seed} test alignment mismatch!")
        cs = f_cal[(f_cal["Regime"] == "Repeated_Grouped_Well") & (f_cal["Split_ID"] == f"Seed_{seed}")].iloc[0]
        if int((c_sub["Previous_Observation_Count"] > 0).sum()) != int(cs["Cal_Warm_Obs"]) or int((c_sub["Previous_Observation_Count"] == 0).sum()) != int(cs["Cal_Cold_Obs"]):
            raise RuntimeError(f"Repeated Seed_{seed} calibration count mismatch!")
        repeated_splits.append((seed, tr_sub, c_sub, te_sub))

    # Spatial split check (ddof=1 standardization)
    well_coords = df[["CSD_ID_str", "LatDD", "LongDD"]].drop_duplicates("CSD_ID_str").reset_index(drop=True)
    lat_m, lat_s = well_coords["LatDD"].mean(), well_coords["LatDD"].std()
    lon_m, lon_s = well_coords["LongDD"].mean(), well_coords["LongDD"].std()
    coords_scaled = np.column_stack([(well_coords["LatDD"] - lat_m) / lat_s, (well_coords["LongDD"] - lon_m) / lon_s])
    kmeans = KMeans(n_clusters=5, random_state=42, n_init=10).fit(coords_scaled)
    well_coords["Spatial_Cluster"] = kmeans.labels_
    df_spat = df.merge(well_coords[["CSD_ID_str", "Spatial_Cluster"]], on="CSD_ID_str", how="left")

    spatial_splits: list[tuple[int, pd.DataFrame, pd.DataFrame, pd.DataFrame]] = []
    for k in range(5):
        te_sub = df_spat[df_spat["Spatial_Cluster"] == k].copy()
        dev_sub = df_spat[df_spat["Spatial_Cluster"] != k].copy()
        dev_w = np.sort(dev_sub["CSD_ID_str"].unique())
        tr_w, cal_w = train_test_split(dev_w, test_size=0.20, random_state=42)
        tr_sub = dev_sub[dev_sub["CSD_ID_str"].isin(set(tr_w))].copy()
        c_sub = dev_sub[dev_sub["CSD_ID_str"].isin(set(cal_w))].copy()
        f_cl = f_spat[f_spat["Split_ID"] == f"Cluster_{k}"]
        if len(te_sub) != len(f_cl) or not (te_sub["CSD_ID_str"].values == f_cl["CSD_ID"].astype(str).values).all():
            raise RuntimeError(f"Spatial Cluster_{k} test alignment mismatch!")
        cs = f_cal[(f_cal["Regime"] == "Spatial_Cluster") & (f_cal["Split_ID"].str.startswith(f"Cluster_{k}_"))].iloc[0]
        if int((c_sub["Previous_Observation_Count"] > 0).sum()) != int(cs["Cal_Warm_Obs"]) or int((c_sub["Previous_Observation_Count"] == 0).sum()) != int(cs["Cal_Cold_Obs"]):
            raise RuntimeError(f"Spatial Cluster_{k} calibration count mismatch!")
        spatial_splits.append((k, tr_sub, c_sub, te_sub))

    logger.log("Pre-training split reconstruction verified: 0 mismatches across Temporal, 10 Repeated seeds, and 5 Spatial clusters.")

    # Save split membership tables
    mem_temp = pd.DataFrame(make_membership_rows("Temporal_Holdout", "Temporal_2023_2024", temp_train, temp_cal, temp_test))
    mem_rep = pd.DataFrame([r for seed, tr, ca, te in repeated_splits for r in make_membership_rows("Repeated_Grouped_Well", f"Seed_{seed}", tr, ca, te)])
    mem_spat = pd.DataFrame([r for k, tr, ca, te in spatial_splits for r in make_membership_rows("Spatial_Cluster", f"Cluster_{k}", tr, ca, te)])
    mem_temp.to_csv(OUTPUT_DIR / "split_membership_temporal.csv", index=False)
    mem_rep.to_csv(OUTPUT_DIR / "split_membership_repeated.csv", index=False)
    mem_spat.to_csv(OUTPUT_DIR / "split_membership_spatial.csv", index=False)

    # 3. Execute all 16 split iterations (96 model fits)
    all_models: list[dict[str, Any]] = []
    hist_cal_rows: list[dict[str, Any]] = []
    std_cal_rows: list[dict[str, Any]] = []

    # Experiment 1: Temporal
    logger.log("Running Experiment 1: Temporal Holdout (6 fits)...")
    res_temp = run_single_split(
        "Temporal_Holdout", "Temporal_2023_2024", "Temporal_2023_2024", None,
        temp_train, temp_cal, temp_test, logger,
    )
    all_models.extend(res_temp["models"])
    hist_cal_rows.append(res_temp["hist_summary"])
    std_cal_rows.append(res_temp["std_summary"])
    df_temp_preds = pd.DataFrame(res_temp["pred_rows"])
    df_dcal_temp = pd.DataFrame(res_temp["dcal_rows"])
    df_dcal_cqr_temp = pd.DataFrame(res_temp["dcal_cqr_rows"])

    # Experiment 2: Repeated (10 seeds -> 60 fits)
    logger.log("Running Experiment 2: Repeated Grouped-Well (10 seeds x 6 = 60 fits)...")
    rep_preds_list, rep_dcal_list, rep_cqr_list = [], [], []
    for seed, tr_sub, c_sub, te_sub in repeated_splits:
        res_s = run_single_split(
            "Repeated_Grouped_Well", f"Seed_{seed}", f"Seed_{seed}", None,
            tr_sub, c_sub, te_sub, logger,
        )
        all_models.extend(res_s["models"])
        hist_cal_rows.append(res_s["hist_summary"])
        std_cal_rows.append(res_s["std_summary"])
        rep_preds_list.extend(res_s["pred_rows"])
        rep_dcal_list.extend(res_s["dcal_rows"])
        rep_cqr_list.extend(res_s["dcal_cqr_rows"])
    df_rep_preds = pd.DataFrame(rep_preds_list)
    df_dcal_rep = pd.DataFrame(rep_dcal_list)
    df_dcal_cqr_rep = pd.DataFrame(rep_cqr_list)

    # Experiment 3: Spatial (5 clusters -> 30 fits)
    logger.log("Running Experiment 3: Spatial Cluster (5 clusters x 6 = 30 fits)...")
    spat_preds_list, spat_dcal_list, spat_cqr_list = [], [], []
    for k, tr_sub, c_sub, te_sub in spatial_splits:
        sp_cal_id = f"Cluster_{k}_{CLUSTER_DESC[k].replace(' ', '_')}"
        res_k = run_single_split(
            "Spatial_Cluster", sp_cal_id, f"Cluster_{k}", CLUSTER_DESC[k],
            tr_sub, c_sub, te_sub, logger,
        )
        all_models.extend(res_k["models"])
        hist_cal_rows.append(res_k["hist_summary"])
        std_cal_rows.append(res_k["std_summary"])
        spat_preds_list.extend(res_k["pred_rows"])
        spat_dcal_list.extend(res_k["dcal_rows"])
        spat_cqr_list.extend(res_k["dcal_cqr_rows"])
    df_spat_preds = pd.DataFrame(spat_preds_list)
    df_dcal_spat = pd.DataFrame(spat_dcal_list)
    df_dcal_cqr_spat = pd.DataFrame(spat_cqr_list)

    if len(all_models) != 96:
        raise RuntimeError(f"Expected 96 saved models, got {len(all_models)}")
    logger.log(f"Completed all 96 model fits and persisted {len(all_models)} model artifacts.")

    # Save D_cal residuals, calibration summaries, and prediction intervals
    df_dcal_temp.to_csv(OUTPUT_DIR / "dcal_residuals_temporal.csv", index=False)
    df_dcal_rep.to_csv(OUTPUT_DIR / "dcal_residuals_repeated.csv", index=False)
    df_dcal_spat.to_csv(OUTPUT_DIR / "dcal_residuals_spatial.csv", index=False)

    df_dcal_cqr_temp.to_csv(OUTPUT_DIR / "dcal_cqr_scores_temporal.csv", index=False)
    df_dcal_cqr_rep.to_csv(OUTPUT_DIR / "dcal_cqr_scores_repeated.csv", index=False)
    df_dcal_cqr_spat.to_csv(OUTPUT_DIR / "dcal_cqr_scores_spatial.csv", index=False)

    df_hist_cal = pd.DataFrame(hist_cal_rows)
    df_std_cal = pd.DataFrame(std_cal_rows)
    df_hist_cal.to_csv(OUTPUT_DIR / "calibration_summary_historical08_9.csv", index=False)
    df_std_cal.to_csv(OUTPUT_DIR / "calibration_summary_standard_conformal.csv", index=False)

    df_temp_preds.to_csv(OUTPUT_DIR / "prediction_intervals_temporal.csv", index=False)
    df_rep_preds.to_csv(OUTPUT_DIR / "prediction_intervals_repeated.csv", index=False)
    df_spat_preds.to_csv(OUTPUT_DIR / "prediction_intervals_spatial.csv", index=False)

    # 4. Evaluation metrics & Warm/Cold comparison
    eval_rows: list[dict[str, Any]] = []
    temp_cal_n = len(temp_cal)
    for cohort in ["Overall", "Warm_Start", "Cold_Start"]:
        sub = df_temp_preds if cohort == "Overall" else df_temp_preds[df_temp_preds["Warm_Cold_Status"] == cohort]
        eval_rows.append(evaluate_group_row(sub, "Temporal_Holdout", "2023_2024", cohort, temp_cal_n))

    rep_cal_n_total = int(len(df_dcal_rep))
    for cohort in ["Overall", "Warm_Start", "Cold_Start"]:
        sub = df_rep_preds if cohort == "Overall" else df_rep_preds[df_rep_preds["Warm_Cold_Status"] == cohort]
        eval_rows.append(evaluate_group_row(sub, "Repeated_Grouped_Well", "Pooled_10_Seeds", cohort, rep_cal_n_total))
    for seed in SEEDS:
        s_df = df_rep_preds[df_rep_preds["Split_ID"] == f"Seed_{seed}"]
        s_cal_n = int((df_dcal_rep["Split_ID"] == f"Seed_{seed}").sum())
        eval_rows.append(evaluate_group_row(s_df, "Repeated_Grouped_Well", f"Seed_{seed}", "Overall", s_cal_n))

    spat_cal_n_total = int(len(df_dcal_spat))
    for cohort in ["Overall", "Warm_Start", "Cold_Start"]:
        sub = df_spat_preds if cohort == "Overall" else df_spat_preds[df_spat_preds["Warm_Cold_Status"] == cohort]
        eval_rows.append(evaluate_group_row(sub, "Spatial_Cluster", "Pooled_5_Folds", cohort, spat_cal_n_total))
    for k in range(5):
        f_df = df_spat_preds[df_spat_preds["Split_ID"] == f"Cluster_{k}"]
        f_cal_n = int((df_dcal_spat["Split_ID"] == f"Cluster_{k}").sum())
        eval_rows.append(evaluate_group_row(f_df, "Spatial_Cluster", f"Cluster_{k}_{CLUSTER_DESC[k].replace(' ', '_')}", "Overall", f_cal_n))

    df_eval = pd.DataFrame(eval_rows)
    df_eval.to_csv(OUTPUT_DIR / "evaluation_metrics_summary.csv", index=False)

    df_wvc = df_eval[df_eval["Cohort"].isin(["Warm_Start", "Cold_Start"])].copy()
    df_wvc.to_csv(OUTPUT_DIR / "warm_vs_cold_comparison.csv", index=False)

    # 5. Baseline parity report (Grades A-E)
    df_parity, parity_summary = build_baseline_parity_report(
        df_temp_preds, df_rep_preds, df_spat_preds, df_hist_cal, df_eval, logger
    )
    df_parity.to_csv(OUTPUT_DIR / "baseline_parity_report.csv", index=False)
    (OUTPUT_DIR / "baseline_parity_summary.json").write_text(json.dumps(parity_summary, indent=2), encoding="utf-8")

    # 6. Config snapshot, environment manifest, execution log, and SHA-256 manifest
    config_snapshot = {
        "input_dataset": INPUT_FILE.relative_to(REPO_ROOT).as_posix(),
        "target": TARGET,
        "features_a3": FEATURES_A3,
        "env_features": ENV_FEATURES,
        "seeds_repeated": SEEDS,
        "spatial_kmeans": {"n_clusters": 5, "random_state": 42, "n_init": 10, "standardization": "pandas_ddof_1"},
        "estimators": {
            "xgb_point_a3": XGB_POINT_PARAMS,
            "rf_reference_a3": RF_REF_PARAMS,
            "xgb_cqr": {**XGB_CQR_BASE_PARAMS, "quantile_alphas": CQR_ALPHAS},
        },
        "conformal_variants": {
            "historical_08_9": "q = min(1.0, ceil((n+1)*(1-alpha))/n), np.quantile(..., method='higher'), n_cold < 15 pooled fallback",
            "standard_split_conformal": "k = ceil((n+1)*(1-alpha)), +inf when k > n, strict warm/cold stratification",
        },
    }
    (OUTPUT_DIR / "model_config_snapshot.json").write_text(json.dumps(config_snapshot, indent=2), encoding="utf-8")

    pkg_names = ["numpy", "pandas", "scikit-learn", "xgboost", "lightgbm", "scipy", "joblib", "shap", "matplotlib"]
    pkg_versions = {}
    for p in pkg_names:
        try:
            pkg_versions[p] = importlib_meta.version(p)
        except importlib_meta.PackageNotFoundError:
            pkg_versions[p] = None

    env_manifest = {
        "created_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "python_executable": sys.executable,
        "python_version": sys.version,
        "platform": platform.platform(),
        "cpu_count_logical": os.cpu_count(),
        "packages": pkg_versions,
    }
    (OUTPUT_DIR / "environment_manifest.json").write_text(json.dumps(env_manifest, indent=2), encoding="utf-8")

    # Verify frozen input & frozen parity references unchanged post-run
    if compute_sha256(INPUT_FILE) != EXPECTED_INPUT_SHA256:
        raise RuntimeError("Post-run input SHA-256 check failed!")
    for k, p in FROZEN_PARITY_REFS.items():
        if compute_sha256(p) != frozen_ref_hashes_pre[k]:
            raise RuntimeError(f"Post-run frozen parity file altered: {p}")

    elapsed = time.time() - t0
    logger.log(f"Stage 08.9 recovery completed cleanly in {elapsed:.2f}s.")
    (OUTPUT_DIR / "execution_log.txt").write_text("\n".join(logger.lines) + "\n", encoding="utf-8")

    # Build final manifest.json with SHA-256 of every model and output file
    model_manifest = [
        {
            "regime": m["regime"],
            "split_id": m["split_id"],
            "estimator": m["estimator"],
            "relative_path": m["path"].relative_to(REPO_ROOT).as_posix(),
            "bytes": int(m["path"].stat().st_size),
            "sha256": compute_sha256(m["path"]),
        }
        for m in all_models
    ]

    output_files = sorted(
        [p for p in OUTPUT_DIR.iterdir() if p.is_file() and p.name != "manifest.json"],
        key=lambda p: p.name,
    )
    output_manifest = []
    for fpath in output_files:
        row_cnt = None
        if fpath.suffix == ".csv":
            with fpath.open("r", encoding="utf-8") as fh:
                row_cnt = max(0, sum(1 for _ in fh) - 1)
        output_manifest.append(
            {
                "relative_path": fpath.relative_to(REPO_ROOT).as_posix(),
                "type": fpath.suffix.lstrip("."),
                "rows": row_cnt,
                "bytes": int(fpath.stat().st_size),
                "sha256": compute_sha256(fpath),
            }
        )

    manifest = {
        "task_id": "track_c_stage08_9_recovery",
        "created_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "duration_seconds": round(elapsed, 2),
        "script": Path(__file__).relative_to(REPO_ROOT).as_posix(),
        "baseline_classification": "parity_verified_new_experimental_baseline",
        "frozen_input": {
            "relative_path": INPUT_FILE.relative_to(REPO_ROOT).as_posix(),
            "rows": EXPECTED_INPUT_ROWS,
            "cols": EXPECTED_INPUT_COLS,
            "wells": EXPECTED_INPUT_WELLS,
            "sha256": in_sha_pre,
            "post_run_unchanged": True,
        },
        "frozen_parity_references": {
            k: {"relative_path": p.relative_to(REPO_ROOT).as_posix(), "sha256": frozen_ref_hashes_pre[k], "post_run_unchanged": True}
            for k, p in FROZEN_PARITY_REFS.items()
        },
        "model_count": len(model_manifest),
        "models": model_manifest,
        "outputs": output_manifest,
        "parity_summary": parity_summary,
    }
    (OUTPUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Manifest written to {OUTPUT_DIR / 'manifest.json'}")


if __name__ == "__main__":
    main()
