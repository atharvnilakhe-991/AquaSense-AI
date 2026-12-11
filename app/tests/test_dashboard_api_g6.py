"""Automated integration tests for G6 Step 3.2 backend endpoints and backward compatibility."""

import hashlib
from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import data_adapter as da_mod


client = TestClient(app)

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
EXT_MOD_A = ROOT_DIR / "data" / "processed" / "advanced_ml" / "extensions" / "module_a_reliability"
EXT_MOD_B = ROOT_DIR / "data" / "processed" / "advanced_ml" / "extensions" / "module_b_monitoring"

EXPECTED_CSV_HASHES = {
    EXT_MOD_A / "task13_final_assessment" / "task13_regime_reliability_summary.csv": "5eb51407d2305cc1be5938e46d6fe4a8883a1dce4919ddc40933e87cfdef200f",
    EXT_MOD_A / "task13_final_assessment" / "task13_warm_cold_reliability_summary.csv": "17d6221bf5ddfc670324a38877efd5d9f1bf22fbe58b5b195e11a32f94b3d3eb",
    EXT_MOD_A / "task12_calibration_evaluation" / "task12_metrics_by_conditioning_group.csv": "79475e890fd3d21502396e055550d42f408b8059e423799e0f4c6bfdbc18993f",
    EXT_MOD_A / "task13_final_assessment" / "task13_limitations_register.csv": "c70a82a6c61eecf0a7a6f2b0e9be2809fc5214ad93f4edc2ffc8d0ec271ddbd1",
    EXT_MOD_B / "task20_aquasense_priority" / "task20_full_rankings.csv": "03f96bdc6f0e23c0a1f37763c3a0b89da424a531a2539d2439eed764cf8435a4",
    EXT_MOD_B / "task20_aquasense_priority" / "task20_priority_selections.csv": "3b58c29cb0e1f023158460d7b0b5a3d4cf3d3e2e5964c1b4a63cf4a31af3de77",
    EXT_MOD_B / "task22_budget_response" / "task22_overall_budget_summary.csv": "617d5c393ec9d01a64e1488d6044a3d132b4539709836e5b10b519381debdad4",
    EXT_MOD_B / "task22_budget_response" / "task22_regimewise_budget_summary.csv": "a4b9b067c4157124d634214a69fd31e5d91a93ec821f51080147be779c643324",
    EXT_MOD_B / "task19_widest_interval" / "task19_interval_feasibility_audit.csv": "31be31cef313dd096645c2585f1b6dab7f624c7a12347d861050cd6ca921017b",
}


# ---------------------------------------------------------------------------
# 1. Reliability API Tests (/api/v1/reliability)
# ---------------------------------------------------------------------------

def test_reliability_default_response():
    resp = client.get("/api/v1/reliability")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert "not guaranteed future or conditional coverage" in body["disclaimer"]
    assert len(body["regimeSummary"]) == 96
    assert len(body["warmColdSummary"]) == 192
    assert len(body["conditioningGroups"]) == 416
    assert len(body["limitations"]) == 4


def test_reliability_valid_regime_filter():
    resp = client.get("/api/v1/reliability", params={"regime": "Temporal_Holdout"})
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["regimeSummary"]) == 32
    assert all(r["regime"] == "Temporal_Holdout" for r in body["regimeSummary"])
    assert all(r["regime"] == "Temporal_Holdout" for r in body["warmColdSummary"])
    assert all(r["regime"] == "Temporal_Holdout" for r in body["conditioningGroups"])


def test_reliability_valid_approach_filter():
    resp = client.get("/api/v1/reliability", params={"approach": "A3"})
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["regimeSummary"]) == 24
    assert all(r["approach"] == "A3" for r in body["regimeSummary"])
    assert len(body["conditioningGroups"]) > 0
    assert all(r["approach"] == "A3" for r in body["conditioningGroups"])


def test_reliability_valid_method_filter():
    resp = client.get("/api/v1/reliability", params={"method": "SplitConf_Std"})
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["regimeSummary"]) == 24
    assert all(r["method"] == "SplitConf_Std" for r in body["regimeSummary"])


def test_reliability_valid_level_filter():
    resp = client.get("/api/v1/reliability", params={"level": 90})
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["regimeSummary"]) == 48
    assert all(r["level"] == 90 for r in body["regimeSummary"])


def test_reliability_simultaneous_filters_and_exact_csv_match():
    resp = client.get(
        "/api/v1/reliability",
        params={"regime": "Spatial_Cluster", "approach": "A3", "method": "SplitConf_Std", "level": 90},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["regimeSummary"]) == 1
    row = body["regimeSummary"][0]
    df = pd.read_csv(EXT_MOD_A / "task13_final_assessment" / "task13_regime_reliability_summary.csv")
    csv_row = df[(df.Approach == "A3") & (df.Method == "SplitConf_Std") & (df.Level == 90) & (df.Regime == "Spatial_Cluster")].iloc[0]
    assert row["wells"] == int(csv_row["Wells"])
    assert row["n"] == int(csv_row["N"])
    assert row["nominal"] == pytest.approx(float(csv_row["Nominal"]), abs=1e-12)
    assert row["picp"] == pytest.approx(float(csv_row["PICP"]), abs=1e-12)
    assert row["coverageDiffPp"] == pytest.approx(float(csv_row["Coverage_Diff_pp"]), abs=1e-12)
    assert row["nFinite"] == int(csv_row["n_finite"])
    assert row["nInf"] == int(csv_row["n_inf"])
    assert row["mpiw"] == pytest.approx(float(csv_row["MPIW"]), abs=1e-12)


def test_reliability_a0_empty_conditioning_groups():
    resp = client.get("/api/v1/reliability", params={"approach": "A0"})
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["regimeSummary"]) == 24
    assert len(body["warmColdSummary"]) == 48
    assert body["conditioningGroups"] == []


def test_reliability_null_metrics_and_finite_counts_preserved():
    resp = client.get(
        "/api/v1/reliability",
        params={"regime": "Temporal_Holdout", "method": "SplitConf_Std", "level": 90, "approach": "A3"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["regimeSummary"][0]["splits"] == 1
    assert body["regimeSummary"][0]["stdPicp"] is None

    cold_rows = [r for r in body["warmColdSummary"] if r["cohort"] == "Cold_Start"]
    assert len(cold_rows) == 1
    cold = cold_rows[0]
    assert cold["nFinite"] == 0
    assert cold["nInf"] == cold["n"] == 8
    assert cold["mpiw"] is None
    assert cold["meanIntervalScore"] is None


def test_reliability_invalid_filter_rejected():
    for params in [
        {"regime": "Unknown_Regime"},
        {"approach": "A9"},
        {"method": "BadMethod"},
        {"level": 80},
    ]:
        resp = client.get("/api/v1/reliability", params=params)
        assert resp.status_code == 400


def test_reliability_missing_artifact_returns_503(monkeypatch, tmp_path):
    monkeypatch.setattr(da_mod, "RELIABILITY_REGIME_PATH", tmp_path / "nonexistent.csv")
    resp = client.get("/api/v1/reliability")
    assert resp.status_code == 503
    assert str(tmp_path) not in resp.text


# ---------------------------------------------------------------------------
# 2. Monitoring Priority API Tests (/api/v1/monitoring-priority)
# ---------------------------------------------------------------------------

def test_monitoring_priority_default_and_full_row_count():
    resp = client.get("/api/v1/monitoring-priority")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["policyName"] == "AquaSense_Priority_v1.0"
    assert body["formula"] == "0.5 * R_stale + 0.5 * R_hist_deficit"
    assert body["decisionDate"] == "2023-01-01"
    assert body["regime"] == "Temporal_Holdout"
    assert body["eligibleWellsCount"] == 162
    assert body["totalFullRankingRows"] == 2907
    assert body["totalRankingsReturned"] == 162
    assert len(body["rankings"]) == 162
    assert "Retrospective open-loop" in body["scopeDisclaimer"]


def test_monitoring_priority_rank_1_verified_record():
    resp = client.get("/api/v1/monitoring-priority", params={"decision_date": "2023-01-01", "regime": "Temporal_Holdout"})
    assert resp.status_code == 200
    top = resp.json()["rankings"][0]
    assert top["rank"] == 1
    assert top["wellId"] == "402756099270601"
    assert top["stalenessDays"] == 8286
    assert top["priorObsCount"] == 1
    assert top["rStale"] == pytest.approx(1.0, abs=1e-12)
    assert top["rHistDeficit"] == pytest.approx(0.9937888198757764, abs=1e-12)
    assert top["priorityScore"] == pytest.approx(0.9968944099378882, abs=1e-12)
    assert top["selectedAtK16"] is True
    assert top["selectedAtK32"] is True
    assert top["selectedAtK48"] is True


def test_monitoring_priority_preserves_persisted_rank_without_reranking():
    # Specifically verifies 2018-01-01 Ranks 5 & 6 (IEEE-754 tie sensitivity) are NOT re-sorted from CSV floats
    resp = client.get("/api/v1/monitoring-priority", params={"decision_date": "2018-01-01", "regime": "Temporal_Holdout"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["eligibleWellsCount"] == 161
    ranks = [r["rank"] for r in body["rankings"]]
    assert ranks == list(range(1, 162))

    df_full = pd.read_csv(EXT_MOD_B / "task20_aquasense_priority" / "task20_full_rankings.csv", dtype={"CSD_ID": str})
    expected = df_full[(df_full.Regime == "Temporal_Holdout") & (df_full.Decision_Date == "2018-01-01")].sort_values("Rank")
    assert [r["wellId"] for r in body["rankings"]] == expected["CSD_ID"].tolist()
    assert body["rankings"][4]["rank"] == 5
    assert body["rankings"][4]["wellId"] == "403540099260002"
    assert body["rankings"][5]["rank"] == 6
    assert body["rankings"][5]["wellId"] == "403453099322801"


def test_monitoring_priority_regime_and_budget_filters():
    resp = client.get(
        "/api/v1/monitoring-priority",
        params={"decision_date": "2021-01-01", "regime": "Spatial_Cluster", "budget_k": 32},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["eligibleWellsCount"] == 162
    assert body["requestedBudgetK"] == 32
    selected_count = sum(1 for r in body["rankings"] if r["selectedAtRequestedBudget"])
    assert selected_count == 32
    assert all(r["regime"] == "Spatial_Cluster" for r in body["budgetReferenceSummary"]["byRegime"])


def test_monitoring_priority_pagination_and_empty_slice():
    p1 = client.get("/api/v1/monitoring-priority", params={"limit": 10, "offset": 5}).json()
    assert p1["totalRankingsReturned"] == 10
    assert [r["rank"] for r in p1["rankings"]] == list(range(6, 16))

    empty_resp = client.get("/api/v1/monitoring-priority", params={"limit": 10, "offset": 500})
    assert empty_resp.status_code == 200
    assert empty_resp.json()["rankings"] == []
    assert empty_resp.json()["totalRankingsReturned"] == 0


def test_monitoring_priority_missing_well_returns_404():
    resp = client.get("/api/v1/monitoring-priority", params={"well_id": "DOES_NOT_EXIST"})
    assert resp.status_code == 404


def test_monitoring_priority_invalid_params_rejected():
    for params in [
        {"decision_date": "2017-01-01"},
        {"regime": "Invalid"},
        {"budget_k": 24},
        {"limit": 0},
        {"offset": -1},
    ]:
        resp = client.get("/api/v1/monitoring-priority", params=params)
        assert resp.status_code == 400


def test_monitoring_priority_missing_artifact_returns_503(monkeypatch, tmp_path):
    monkeypatch.setattr(da_mod, "PRIORITY_FULL_RANKINGS_PATH", tmp_path / "missing_rankings.csv")
    resp = client.get("/api/v1/monitoring-priority")
    assert resp.status_code == 503
    assert str(tmp_path) not in resp.text


def test_task19_widest_interval_remains_blocked():
    resp = client.get("/api/v1/monitoring-priority")
    assert resp.status_code == 200
    body = resp.json()
    assert body["blockedStrategies"][0]["strategy"] == "Widest_Interval"
    assert body["blockedStrategies"][0]["status"] == "BLOCKED — INSUFFICIENT DECISION-TIME INTERVAL DATA"
    assert body["blockedStrategies"][0]["feasibleCombinations"] == "0/18"
    overall_strats = {r["strategy"] for r in body["budgetReferenceSummary"]["overall"]}
    regime_strats = {r["strategy"] for r in body["budgetReferenceSummary"]["byRegime"]}
    assert "Widest_Interval" not in overall_strats
    assert "Widest_Interval" not in regime_strats


# ---------------------------------------------------------------------------
# 3. Backward Compatibility & Research Data Immutability
# ---------------------------------------------------------------------------

def test_existing_routes_remain_operational():
    expected_paths = {
        "/api/v1/wells",
        "/api/v1/groundwater",
        "/api/v1/predictions",
        "/api/v1/recharge",
        "/api/v1/risk",
        "/api/v1/amdfe",
        "/api/v1/xai",
        "/api/v1/health",
        "/api/v1/reliability",
        "/api/v1/monitoring-priority",
    }
    paths = set(app.openapi()["paths"].keys())
    assert expected_paths.issubset(paths)

    for ep in ["/api/v1/health", "/api/v1/wells", "/api/v1/groundwater", "/api/v1/predictions", "/api/v1/recharge", "/api/v1/risk", "/api/v1/amdfe", "/api/v1/xai"]:
        r = client.get(ep)
        assert r.status_code == 200, f"{ep} failed with {r.status_code}"


def test_source_research_csv_hashes_unchanged():
    for path, expected_sha in EXPECTED_CSV_HASHES.items():
        actual_sha = hashlib.sha256(path.read_bytes()).hexdigest()
        assert actual_sha == expected_sha, f"Hash modified for {path.name}"
