"""Phase 1 Module A — Task 7: Define Reliability Groups and Minimum Sample-Size Rules.

Evaluates candidate staleness (A1), observation-count (A2), and combined (A3)
reliability grouping strategies across Temporal, Repeated (10 seeds), and Spatial
(5 clusters) Stage 08.9 Grade A interval datasets strictly separately. Quantifies
per-regime and per-split sample sizes, Cartesian (5x7) sparsity, and explicit
minimum/preferred sample-size eligibility & fallback policies without retraining
models, modifying frozen/Task5/Task6 files, or inferring the missing Model ID.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


REPO_ROOT = Path(__file__).resolve().parents[3]
INPUT_DIR = REPO_ROOT / "data" / "processed" / "advanced_ml" / "uncertainty" / "intervals"
OUTPUT_DIR = (
    REPO_ROOT
    / "data"
    / "processed"
    / "advanced_ml"
    / "extensions"
    / "module_a_reliability"
    / "task07_reliability_groups"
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

# Explicit Minimum Sample-Size Policy Constants
MIN_ROWS_WARM = 30
MIN_WELLS_WARM = 15
PREF_ROWS_WARM = 50
PREF_WELLS_WARM = 25
COLD_DEDICATED_MIN = 30
COLD_CONSTRAINED_MIN = 15  # Matches Stage 08.9 n_cold >= 15 floor (95% tie for n <= 38, 90% tie for n <= 28)

STALENESS_FINE_BINS: list[tuple[str, float, float]] = [
    ("<=180d", -np.inf, 180.0),
    ("(180,365.25]d", 180.0, 365.25),
    ("(365.25,730.5]d", 365.25, 730.5),
    ("(730.5,1095.75]d", 730.5, 1095.75),
    (">1095.75d", 1095.75, np.inf),
]

STALENESS_COARSE_BINS: list[tuple[str, float, float]] = [
    ("<=180d", -np.inf, 180.0),
    ("(180,730.5]d", 180.0, 730.5),
    (">730.5d", 730.5, np.inf),
]

COUNT_FINE_BINS: list[tuple[str, int, int | None]] = [
    ("1 (Single_Prior)", 1, 1),
    ("2-5", 2, 5),
    ("6-10", 6, 10),
    ("11-15", 11, 15),
    ("16-20", 16, 20),
    ("21-30", 21, 30),
    (">30", 31, None),
]

COUNT_COARSE_V1_BINS: list[tuple[str, int, int | None]] = [
    ("1-15", 1, 15),
    ("16-30", 16, 30),
    (">30", 31, None),
]

COUNT_COARSE_V2_BINS: list[tuple[str, int, int | None]] = [
    ("1-5", 1, 5),
    ("6-20", 6, 20),
    (">20", 21, None),
]

SCHEME_ORDERS: dict[str, list[str]] = {
    "A1_Staleness_Fine": ["Cold_Start (0)"] + [b[0] for b in STALENESS_FINE_BINS],
    "A1_Staleness_Coarse": ["Cold_Start (0)"] + [b[0] for b in STALENESS_COARSE_BINS],
    "A2_Count_Fine": ["Cold_Start (0)"] + [b[0] for b in COUNT_FINE_BINS],
    "A2_Count_Coarse_v1": ["Cold_Start (0)"] + [b[0] for b in COUNT_COARSE_V1_BINS],
    "A2_Count_Coarse_v2": ["Cold_Start (0)"] + [b[0] for b in COUNT_COARSE_V2_BINS],
    "A3_Combined_Compact": [
        "Cold_Start (0)",
        "Warm_Standard (<=20)",
        "Warm_HighFreq_HighCount (<=180d & >20)",
        "Warm_HighCount_Other (>180d & >20)",
    ],
    "A3_Combined_2Tier_Warm": [
        "Cold_Start (0)",
        "Warm_Standard (1-20)",
        "Warm_HighCount (>20)",
    ],
}

FALLBACK_MAP: dict[str, dict[str, str]] = {
    "A1_Staleness_Fine": {
        "Cold_Start (0)": "Global_Pooled_Fallback_If_Below_15",
        "<=180d": "Merge_Adjacent_Into_(<=365.25d)_Or_Global_Warm",
        "(180,365.25]d": "Merge_Adjacent_Into_(<=730.5d)_Or_Global_Warm",
        "(365.25,730.5]d": "Merge_Adjacent_Into_(180,730.5]d_Or_Global_Warm",
        "(730.5,1095.75]d": "Merge_Adjacent_Into_(>730.5d)_Or_Global_Warm",
        ">1095.75d": "Merge_Adjacent_Into_(>730.5d)_Or_Global_Warm",
    },
    "A1_Staleness_Coarse": {
        "Cold_Start (0)": "Global_Pooled_Fallback_If_Below_15",
        "<=180d": "Merge_Adjacent_Into_(<=730.5d)_Or_Global_Warm",
        "(180,730.5]d": "Global_Warm_Fallback",
        ">730.5d": "Merge_Adjacent_Into_(>180d)_Or_Global_Warm",
    },
    "A2_Count_Fine": {
        "Cold_Start (0)": "Global_Pooled_Fallback_If_Below_15",
        "1 (Single_Prior)": "Merge_Adjacent_Into_(1-15)_Or_Global_Warm",
        "2-5": "Merge_Adjacent_Into_(1-15)_Or_Global_Warm",
        "6-10": "Merge_Adjacent_Into_(1-15)_Or_Global_Warm",
        "11-15": "Merge_Adjacent_Into_(1-15)_Or_Global_Warm",
        "16-20": "Merge_Adjacent_Into_(16-30)_Or_Global_Warm",
        "21-30": "Merge_Adjacent_Into_(>20)_Or_Global_Warm",
        ">30": "Merge_Adjacent_Into_(>20)_Or_Global_Warm",
    },
    "A2_Count_Coarse_v1": {
        "Cold_Start (0)": "Global_Pooled_Fallback_If_Below_15",
        "1-15": "Merge_Adjacent_Into_(1-30)_Or_Global_Warm",
        "16-30": "Global_Warm_Fallback",
        ">30": "Merge_Adjacent_Into_(>15)_Or_Global_Warm",
    },
    "A2_Count_Coarse_v2": {
        "Cold_Start (0)": "Global_Pooled_Fallback_If_Below_15",
        "1-5": "Merge_Adjacent_Into_(1-20)_Or_Global_Warm",
        "6-20": "Merge_Adjacent_Into_(1-20)_Or_Global_Warm",
        ">20": "Global_Warm_Fallback",
    },
    "A3_Combined_Compact": {
        "Cold_Start (0)": "Global_Pooled_Fallback_If_Below_15",
        "Warm_Standard (<=20)": "Global_Warm_Fallback",
        "Warm_HighFreq_HighCount (<=180d & >20)": "Merge_Into_Warm_HighCount_(>20)_Or_Global_Warm",
        "Warm_HighCount_Other (>180d & >20)": "Merge_Into_Warm_HighCount_(>20)_Or_Global_Warm",
    },
    "A3_Combined_2Tier_Warm": {
        "Cold_Start (0)": "Global_Pooled_Fallback_If_Below_15",
        "Warm_Standard (1-20)": "Global_Warm_Fallback",
        "Warm_HighCount (>20)": "Global_Warm_Fallback",
    },
}


def compute_sha256(path: Path) -> str:
    """Compute SHA-256 hex digest of a file."""
    hasher = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def verify_and_load_inputs() -> tuple[dict[str, pd.DataFrame], dict[str, dict[str, Any]]]:
    """Verify frozen input SHA-256s and row counts before loading."""
    frames: dict[str, pd.DataFrame] = {}
    audit: dict[str, dict[str, Any]] = {}
    for regime, spec in EXPECTED_INPUTS.items():
        path: Path = spec["path"]
        actual_sha = compute_sha256(path)
        if actual_sha != spec["expected_sha256"]:
            raise ValueError(f"SHA-256 mismatch for {path}")
        df = pd.read_csv(path)
        if len(df) != spec["expected_rows"]:
            raise ValueError(f"Row count mismatch for {path}")
        df["CSD_ID"] = df["CSD_ID"].astype(str)
        cold_bad = int(((df["Warm_Cold_Status"] == "Cold_Start") != (df["Previous_Observation_Count"] == 0)).sum())
        if cold_bad != 0:
            raise ValueError(f"Warm/Cold mismatch in {regime}")
        y = df["Observed_WatLevel"]
        df["Calc_CQR_Cov90"] = ((y >= df["CQR_Lower_90"]) & (y <= df["CQR_Upper_90"])).astype(float)
        df["Calc_Conf_Cov90"] = ((y >= df["Lower_90"]) & (y <= df["Upper_90"])).astype(float)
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
    return frames, audit


def assign_all_schemes(df: pd.DataFrame) -> pd.DataFrame:
    """Attach group assignment columns for A1, A2, A3, and 5x7 Cartesian schemes."""
    out = df.copy()
    is_cold = out["Previous_Observation_Count"] == 0
    is_warm = ~is_cold
    days = out["Days_Since_Previous"]
    cnt = out["Previous_Observation_Count"]

    def map_staleness(bins: list[tuple[str, float, float]]) -> pd.Series:
        s = pd.Series("Cold_Start (0)", index=out.index, dtype="object")
        for label, lo, hi in bins:
            if np.isneginf(lo):
                m = is_warm & (days <= hi)
            elif np.isposinf(hi):
                m = is_warm & (days > lo)
            else:
                m = is_warm & (days > lo) & (days <= hi)
            s.loc[m] = label
        return s

    def map_count(bins: list[tuple[str, int, int | None]]) -> pd.Series:
        s = pd.Series("Cold_Start (0)", index=out.index, dtype="object")
        for label, lo, hi in bins:
            m = is_warm & (cnt >= lo) if hi is None else is_warm & (cnt >= lo) & (cnt <= hi)
            s.loc[m] = label
        return s

    out["A1_Staleness_Fine"] = map_staleness(STALENESS_FINE_BINS)
    out["A1_Staleness_Coarse"] = map_staleness(STALENESS_COARSE_BINS)
    out["A2_Count_Fine"] = map_count(COUNT_FINE_BINS)
    out["A2_Count_Coarse_v1"] = map_count(COUNT_COARSE_V1_BINS)
    out["A2_Count_Coarse_v2"] = map_count(COUNT_COARSE_V2_BINS)

    comb = pd.Series("Cold_Start (0)", index=out.index, dtype="object")
    comb.loc[is_warm & (cnt <= 20)] = "Warm_Standard (<=20)"
    comb.loc[is_warm & (cnt > 20) & (days <= 180.0)] = "Warm_HighFreq_HighCount (<=180d & >20)"
    comb.loc[is_warm & (cnt > 20) & (days > 180.0)] = "Warm_HighCount_Other (>180d & >20)"
    out["A3_Combined_Compact"] = comb

    comb2 = pd.Series("Cold_Start (0)", index=out.index, dtype="object")
    comb2.loc[is_warm & (cnt <= 20)] = "Warm_Standard (1-20)"
    comb2.loc[is_warm & (cnt > 20)] = "Warm_HighCount (>20)"
    out["A3_Combined_2Tier_Warm"] = comb2

    return out


def classify_policy_status(group_label: str, n_rows: int, n_wells: int) -> str:
    """Classify sample-size eligibility under explicit Warm_Start and Cold_Start rules."""
    if group_label == "Cold_Start (0)":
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


def status_severity_rank(status: str) -> int:
    """Higher rank = worse eligibility status across splits."""
    ranks = {
        "Preferred": 0,
        "Cold_Dedicated_Eligible": 0,
        "Acceptable": 1,
        "Cold_Constrained_95_Tie": 2,
        "Below_Minimum": 3,
        "Cold_Pooled_Fallback": 3,
    }
    return ranks[status]


def evaluate_schemes(
    frames: dict[str, pd.DataFrame],
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Evaluate all candidate schemes, per-split sizes, 5x7 Cartesian sparsity, and policy recommendations."""
    cand_rows: list[dict[str, Any]] = []
    split_rows: list[dict[str, Any]] = []
    cart_rows: list[dict[str, Any]] = []
    rec_rows: list[dict[str, Any]] = []

    for regime, df in frames.items():
        splits = sorted(df["Split_ID"].unique().tolist())
        total_n = int(len(df))

        # 1. Candidate schemes (A1, A2, A3)
        for scheme_id, ordered_labels in SCHEME_ORDERS.items():
            splits_all_min_pass = True
            splits_all_pref_pass = True
            groups_failing_regime = 0
            groups_failing_any_split = 0

            for label in ordered_labels:
                sub = df[df[scheme_id] == label]
                n_r = int(len(sub))
                n_w = int(sub["CSD_ID"].nunique())
                reg_status = classify_policy_status(label, n_r, n_w)

                sp_ns: list[int] = []
                sp_ws: list[int] = []
                sp_statuses: list[str] = []
                for sp_id in splits:
                    sp_sub = sub[sub["Split_ID"] == sp_id]
                    sn = int(len(sp_sub))
                    sw = int(sp_sub["CSD_ID"].nunique())
                    st = classify_policy_status(label, sn, sw)
                    sp_ns.append(sn)
                    sp_ws.append(sw)
                    sp_statuses.append(st)
                    split_rows.append(
                        {
                            "Regime": regime,
                            "Split_ID": sp_id,
                            "Scheme_ID": scheme_id,
                            "Group_Label": label,
                            "n_rows": sn,
                            "n_unique_wells": sw,
                            "Policy_Status": st,
                            "Fallback_Action": "None"
                            if st in ("Preferred", "Acceptable", "Cold_Dedicated_Eligible")
                            else FALLBACK_MAP[scheme_id][label],
                        }
                    )

                below_cnt = sum(1 for st in sp_statuses if st in ("Below_Minimum", "Cold_Pooled_Fallback"))
                pref_cnt = sum(1 for st in sp_statuses if st in ("Preferred", "Cold_Dedicated_Eligible"))
                worst_status = max(sp_statuses, key=status_severity_rank)

                if reg_status in ("Below_Minimum", "Cold_Pooled_Fallback"):
                    groups_failing_regime += 1
                if below_cnt > 0:
                    groups_failing_any_split += 1
                    if label != "Cold_Start (0)":
                        splits_all_min_pass = False
                if any(st not in ("Preferred", "Cold_Dedicated_Eligible") for st in sp_statuses) and label != "Cold_Start (0)":
                    splits_all_pref_pass = False

                cand_rows.append(
                    {
                        "Regime": regime,
                        "Scheme_ID": scheme_id,
                        "Group_Label": label,
                        "Regime_Rows": n_r,
                        "Regime_Unique_Wells": n_w,
                        "Pct_of_Regime": float(100.0 * n_r / total_n),
                        "Regime_Policy_Status": reg_status,
                        "Num_Splits": int(len(splits)),
                        "Split_Min_Rows": int(min(sp_ns)),
                        "Split_Median_Rows": float(np.median(sp_ns)),
                        "Split_Max_Rows": int(max(sp_ns)),
                        "Split_Min_Wells": int(min(sp_ws)),
                        "Split_Median_Wells": float(np.median(sp_ws)),
                        "Split_Max_Wells": int(max(sp_ws)),
                        "Splits_Below_Minimum": int(below_cnt),
                        "Splits_Preferred_Or_Dedicated": int(pref_cnt),
                        "Worst_Split_Policy_Status": worst_status,
                        "Recommended_Fallback_Action": "None"
                        if worst_status in ("Preferred", "Acceptable", "Cold_Dedicated_Eligible")
                        else FALLBACK_MAP[scheme_id][label],
                        "Descriptive_MAE": float(sub["Absolute_Error"].mean()) if n_r > 0 else np.nan,
                        "Descriptive_P90_AE": float(np.percentile(sub["Absolute_Error"], 90)) if n_r > 0 else np.nan,
                        "Descriptive_CQR_PICP_90": float(sub["Calc_CQR_Cov90"].mean()) if n_r > 0 else np.nan,
                        "Descriptive_Conformal_PICP_90": float(sub["Calc_Conf_Cov90"].mean()) if n_r > 0 else np.nan,
                    }
                )

            warm_groups = [g for g in ordered_labels if g != "Cold_Start (0)"]
            warm_min_rows_worst_split = min(
                r["Split_Min_Rows"]
                for r in cand_rows
                if r["Regime"] == regime and r["Scheme_ID"] == scheme_id and r["Group_Label"] in warm_groups
            )
            warm_min_wells_worst_split = min(
                r["Split_Min_Wells"]
                for r in cand_rows
                if r["Regime"] == regime and r["Scheme_ID"] == scheme_id and r["Group_Label"] in warm_groups
            )
            rec_rows.append(
                {
                    "Regime": regime,
                    "Scheme_ID": scheme_id,
                    "Total_Groups": int(len(ordered_labels)),
                    "Warm_Groups": int(len(warm_groups)),
                    "Groups_Below_Min_At_Regime_Level": int(groups_failing_regime),
                    "Groups_Below_Min_In_Any_Split": int(groups_failing_any_split),
                    "All_Warm_Groups_Meet_Min_In_Every_Split": bool(splits_all_min_pass),
                    "All_Warm_Groups_Meet_Pref_In_Every_Split": bool(splits_all_pref_pass),
                    "Worst_Warm_Split_Min_Rows": int(warm_min_rows_worst_split),
                    "Worst_Warm_Split_Min_Wells": int(warm_min_wells_worst_split),
                    "Regime_Recommendation": (
                        "Recommended_Zero_Fallback"
                        if splits_all_min_pass
                        else "Requires_Merge_Or_Global_Warm_Fallback"
                    ),
                }
            )

        # 2. Full 5 x 7 Cartesian product (35 Warm cells + 1 Cold_Start = 36 cells)
        cart_cells: list[tuple[str, str]] = [("Cold_Start (0)", "Cold_Start (0)")] + [
            (s_lbl, c_lbl) for s_lbl, _, _ in STALENESS_FINE_BINS for c_lbl, _, _ in COUNT_FINE_BINS
        ]
        for s_lbl, c_lbl in cart_cells:
            if s_lbl == "Cold_Start (0)":
                sub = df[df["Previous_Observation_Count"] == 0]
                g_label = "Cold_Start (0)"
            else:
                sub = df[(df["A1_Staleness_Fine"] == s_lbl) & (df["A2_Count_Fine"] == c_lbl)]
                g_label = f"{s_lbl} x {c_lbl}"
            n_r = int(len(sub))
            n_w = int(sub["CSD_ID"].nunique())
            reg_status = classify_policy_status("Cold_Start (0)" if s_lbl == "Cold_Start (0)" else g_label, n_r, n_w)

            sp_ns = [int((sub["Split_ID"] == sp_id).sum()) for sp_id in splits]
            sp_ws = [int(sub.loc[sub["Split_ID"] == sp_id, "CSD_ID"].nunique()) for sp_id in splits]
            sp_statuses = [
                classify_policy_status("Cold_Start (0)" if s_lbl == "Cold_Start (0)" else g_label, sn, sw)
                for sn, sw in zip(sp_ns, sp_ws)
            ]
            cart_rows.append(
                {
                    "Regime": regime,
                    "Staleness_Bin": s_lbl,
                    "Count_Group": c_lbl,
                    "Cell_Label": g_label,
                    "Regime_Rows": n_r,
                    "Regime_Unique_Wells": n_w,
                    "Regime_Policy_Status": reg_status,
                    "Split_Min_Rows": int(min(sp_ns)),
                    "Split_Max_Rows": int(max(sp_ns)),
                    "Split_Min_Wells": int(min(sp_ws)),
                    "Empty_Splits_Count": int(sum(1 for sn in sp_ns if sn == 0)),
                    "Splits_Below_Minimum": int(
                        sum(1 for st in sp_statuses if st in ("Below_Minimum", "Cold_Pooled_Fallback"))
                    ),
                    "Worst_Split_Policy_Status": max(sp_statuses, key=status_severity_rank),
                }
            )

    return (
        pd.DataFrame(cand_rows),
        pd.DataFrame(split_rows),
        pd.DataFrame(cart_rows),
        pd.DataFrame(rec_rows),
    )


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    frames, input_audit = verify_and_load_inputs()
    assigned_frames = {regime: assign_all_schemes(df) for regime, df in frames.items()}

    cand_df, split_df, cart_df, rec_df = evaluate_schemes(assigned_frames)

    csv_specs: list[tuple[str, pd.DataFrame]] = [
        ("task07_candidate_group_sizes.csv", cand_df),
        ("task07_per_split_group_sizes.csv", split_df),
        ("task07_cartesian_sparsity.csv", cart_df),
        ("task07_policy_recommendations.csv", rec_df),
    ]
    for fname, df_out in csv_specs:
        df_out.to_csv(OUTPUT_DIR / fname, index=False)

    # Post-run input SHA-256 verification
    for regime, spec in EXPECTED_INPUTS.items():
        if compute_sha256(spec["path"]) != spec["expected_sha256"]:
            raise RuntimeError(f"Post-run SHA-256 verification failed for {spec['path']}")

    output_manifest = []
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

    manifest = {
        "task_id": "phase1_module_a_task07_reliability_groups",
        "created_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "script": Path(__file__).relative_to(REPO_ROOT).as_posix(),
        "python_executable": sys.executable,
        "python_version": sys.version.split()[0],
        "package_versions": {
            "numpy": np.__version__,
            "pandas": pd.__version__,
        },
        "minimum_sample_size_policy": {
            "warm_preferred": {"min_rows": PREF_ROWS_WARM, "min_unique_wells": PREF_WELLS_WARM},
            "warm_acceptable": {"min_rows": MIN_ROWS_WARM, "min_unique_wells": MIN_WELLS_WARM},
            "cold_dedicated_eligible": {"min_rows": COLD_DEDICATED_MIN, "min_unique_wells": COLD_DEDICATED_MIN},
            "cold_constrained_95_tie": {"min_rows": COLD_CONSTRAINED_MIN, "max_rows": COLD_DEDICATED_MIN - 1},
            "cold_pooled_fallback": {"max_rows_exclusive": COLD_CONSTRAINED_MIN},
            "below_minimum_action": "Merge_Adjacent if combined group meets Minimum; otherwise Global_Warm_Fallback",
        },
        "methodological_boundaries": {
            "regimes_analyzed_strictly_separately": ["Temporal", "Repeated", "Spatial"],
            "warm_and_cold_kept_separate": True,
            "model_attribution_inferred": False,
            "conformal_recalibration_executed": False,
        },
        "inputs": input_audit,
        "outputs": output_manifest,
    }
    (OUTPUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Completed Task 7 reliability grouping evaluation. Outputs written to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
