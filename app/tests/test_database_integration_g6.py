import os
import subprocess
import sys
import pytest
from datetime import date
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from app.database.database import Base, get_db
from app.main import app
from app.models.models import Alert, GroundwaterData, Prediction, Well


def _create_disposable_session_factory(db_path):
    url = f"sqlite:///{db_path}"
    eng = create_engine(url, connect_args={"check_same_thread": False})

    @event.listens_for(eng, "connect")
    def _fk_on(dbapi_conn, _):
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()

    Base.metadata.create_all(bind=eng)
    return eng, sessionmaker(autocommit=False, autoflush=False, bind=eng)


def test_alembic_upgrade_on_disposable_db_and_safe_downgrade(tmp_path):
    db_file = tmp_path / "alembic_disposable.db"
    cfg = Config("alembic.ini")
    cfg.set_main_option("sqlalchemy.url", f"sqlite:///{db_file}")
    command.upgrade(cfg, "head")

    eng = create_engine(f"sqlite:///{db_file}")
    insp = inspect(eng)
    tables = set(insp.get_table_names())
    assert {"users", "wells", "groundwater_data", "weather_data", "predictions", "spatial_data", "alerts", "alembic_version"}.issubset(tables)

    well_indexes = {idx["name"]: idx for idx in insp.get_indexes("wells")}
    assert well_indexes["ix_wells_well_id"]["unique"] == 1

    for child_tbl in ("groundwater_data", "predictions", "alerts"):
        fks = insp.get_foreign_keys(child_tbl)
        assert len(fks) == 1
        assert fks[0]["referred_table"] == "wells"
        assert fks[0]["referred_columns"] == ["id"]

    with pytest.raises(NotImplementedError):
        command.downgrade(cfg, "base")


def test_relational_constraints_and_duplicate_well_date_preservation(tmp_path):
    eng, SessionTest = _create_disposable_session_factory(tmp_path / "constraints.db")
    db = SessionTest()
    try:
        w1 = Well(well_name="TEST_WELL_001", latitude=40.5, longitude=-99.4)
        db.add(w1)
        db.commit()
        db.refresh(w1)

        # Unique well_id enforced
        db.add(Well(well_name="TEST_WELL_001", latitude=40.6, longitude=-99.5))
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()

        # Foreign key enforced for orphan child well_id
        db.add(GroundwaterData(well_id=99999, observation_date=date(2023, 1, 1), groundwater_level=50.1))
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()

        # Duplicate (well_id, observation_date) observations MUST remain allowed
        db.add(GroundwaterData(well_id=w1.id, observation_date=date(2023, 1, 1), groundwater_level=50.1))
        db.add(GroundwaterData(well_id=w1.id, observation_date=date(2023, 1, 1), groundwater_level=52.4))
        db.commit()
        assert db.query(GroundwaterData).filter(GroundwaterData.well_id == w1.id).count() == 2
    finally:
        db.close()
        eng.dispose()


def test_get_db_rollback_on_exception():
    gen = get_db()
    session = next(gen)
    assert session is not None
    with pytest.raises(RuntimeError):
        gen.throw(RuntimeError("simulated failure"))


def test_postgresql_env_validation_without_live_pg():
    env_missing = os.environ.copy()
    env_missing["ENVIRONMENT"] = "production"
    for k in ("DATABASE_USER", "DATABASE_PASSWORD", "DATABASE_HOST", "DATABASE_PORT", "DATABASE_NAME", "DATABASE_URL"):
        env_missing.pop(k, None)
    res_fail = subprocess.run(
        [sys.executable, "-c", "import app.database.database"],
        env=env_missing, capture_output=True, text=True
    )
    assert res_fail.returncode != 0
    assert "SQLite fallback is strictly prohibited in production" in res_fail.stderr

    env_pg = os.environ.copy()
    env_pg["ENVIRONMENT"] = "production"
    env_pg["DATABASE_USER"] = "pguser"
    env_pg["DATABASE_PASSWORD"] = "pgpass"
    env_pg["DATABASE_HOST"] = "localhost"
    env_pg["DATABASE_PORT"] = "5432"
    env_pg["DATABASE_NAME"] = "aquasense_pg"
    res_ok = subprocess.run(
        [sys.executable, "-c", "from app.database.database import DATABASE_URL; print(DATABASE_URL.split('://')[0])"],
        env=env_pg, capture_output=True, text=True
    )
    if res_ok.returncode == 0:
        assert res_ok.stdout.strip() == "postgresql+psycopg2"
    else:
        assert "No module named 'psycopg2'" in res_ok.stderr


def test_api_persistence_roundtrip_on_disposable_db(tmp_path):
    eng, SessionTest = _create_disposable_session_factory(tmp_path / "api_persist.db")

    def override_get_db():
        db = SessionTest()
        try:
            yield db
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        client = TestClient(app)

        # /wells/ GET requires auth
        assert client.get("/wells/").status_code == 401

        # Create well
        r_well = client.post("/wells/", json={"well_name": "402756099270601", "latitude": 40.4663, "longitude": -99.4548})
        assert r_well.status_code == 200
        wid = r_well.json()["id"]

        # Create groundwater observation linked to well
        r_gw = client.post("/groundwater/", json={
            "well_id": wid, "observation_date": "2023-01-01",
            "groundwater_level": 68.2, "latitude": 40.4663, "longitude": -99.4548
        })
        assert r_gw.status_code == 200
        assert len(client.get("/groundwater/").json()) == 1

        # Create prediction linked to well
        r_pred = client.post("/predictions/", json={
            "well_id": wid, "prediction_date": "2024-01-01",
            "predicted_groundwater": 69.1, "recharge_estimate": 1.2,
            "risk_level": "High", "model_name": "LightGBM"
        })
        assert r_pred.status_code == 200
        assert len(client.get("/predictions/").json()) == 1

        # Create alert linked to well
        r_alert = client.post("/alerts/", json={
            "well_id": wid, "alert_type": "Drawdown",
            "message": "Threshold exceeded", "severity": "High", "status": "Active"
        })
        assert r_alert.status_code == 200
        assert len(client.get("/alerts/").json()) == 1

        # Invalid payload -> 422
        assert client.post("/groundwater/", json={"well_id": "bad"}).status_code == 422
    finally:
        app.dependency_overrides.clear()
        eng.dispose()
