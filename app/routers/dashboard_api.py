from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from app.services.data_adapter import (
    ArtifactUnavailableError,
    InvalidQueryParameterError,
    ResourceNotFoundError,
    data_adapter,
)

router = APIRouter(tags=["AquaSense Dashboard & Scientific Data"])


@router.get("/api/v1/wells")
@router.get("/wells/summary")
def get_wells(
    risk_filter: Optional[str] = Query(None, alias="risk"),
    search: Optional[str] = Query(None)
):
    """Returns all 170 monitored wells with real hydrogeological and ML decision tiers."""
    return data_adapter.get_wells(risk_filter=risk_filter, search=search)


@router.get("/api/v1/wells/{well_id}")
@router.get("/wells/summary/{well_id}")
def get_well_detail(well_id: str):
    """Returns specific well detail with predictions and decision support action."""
    return data_adapter.get_well_by_id(well_id)


@router.get("/api/v1/groundwater")
@router.get("/groundwater/overview")
def get_groundwater_data():
    """Provides core groundwater statistics, facts, and KPI card metrics."""
    return data_adapter.get_groundwater_data()


@router.get("/api/v1/predictions")
@router.get("/predictions/overview")
def get_predictions(
    timeframe: str = Query("all"),
    well_id: Optional[str] = Query(None, alias="well_id")
):
    """Provides ML prediction horizons, model performance benchmarks, and uncertainty envelopes."""
    return data_adapter.get_predictions_data(timeframe=timeframe, well_id=well_id)


@router.get("/api/v1/predictions/{well_id}")
def get_well_prediction_detail(
    well_id: str,
    timeframe: str = Query("all")
):
    """Provides ML prediction horizons and uncertainty envelopes for a specific well."""
    return data_adapter.get_predictions_data(timeframe=timeframe, well_id=well_id)


@router.get("/api/v1/recharge")
@router.get("/recharge")
def get_recharge_data():
    """Provides recharge categories, hydro-meteorological factors, and RRPI metrics."""
    return data_adapter.get_recharge_data()


@router.get("/api/v1/risk")
@router.get("/risk")
def get_risk_data():
    """Provides risk distributions and operational alerts."""
    return data_adapter.get_risk_data()


@router.get("/api/v1/amdfe")
@router.get("/amdfe")
def get_amdfe_data():
    """Provides Member 2 AMDFE sensor modalities, SNR reliability metrics, and fusion weights."""
    return data_adapter.get_amdfe_data()


@router.get("/api/v1/xai")
@router.get("/xai")
def get_xai_data():
    """Provides Member 4 Explainable AI (TreeSHAP) attributions and decision directives."""
    return data_adapter.get_xai_data()


@router.get("/api/v1/health")
@router.get("/health")
def health_check():
    """System health check endpoint."""
    return {
        "status": "healthy",
        "service": "AquaSense AI Integrated Platform",
        "version": "1.0.0",
        "scientific_data_loaded": True,
        "monitored_stations": 170,
        "observations_analyzed": 3943
    }


@router.get("/api/v1/reliability")
def get_reliability_metrics(
    regime: Optional[str] = Query(None),
    approach: Optional[str] = Query(None),
    method: Optional[str] = Query(None),
    level: Optional[int] = Query(None),
):
    """Provides Module A conformal reliability summaries across separate evaluation tables."""
    try:
        return data_adapter.get_reliability_data(
            regime=regime,
            approach=approach,
            method=method,
            level=level,
        )
    except InvalidQueryParameterError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ArtifactUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.get("/api/v1/monitoring-priority")
def get_monitoring_priority(
    decision_date: str = Query("2023-01-01"),
    regime: str = Query("Temporal_Holdout"),
    budget_k: Optional[int] = Query(None),
    well_id: Optional[str] = Query(None),
    limit: Optional[int] = Query(None),
    offset: int = Query(0),
):
    """Provides Module B precomputed AquaSense_Priority_v1.0 well triage rankings."""
    try:
        return data_adapter.get_monitoring_priority_data(
            decision_date=decision_date,
            regime=regime,
            budget_k=budget_k,
            well_id=well_id,
            limit=limit,
            offset=offset,
        )
    except InvalidQueryParameterError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ArtifactUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
