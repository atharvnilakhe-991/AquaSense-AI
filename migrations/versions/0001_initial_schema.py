"""Initial application schema with relational integrity constraints.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-11
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing = set(inspector.get_table_names())

    if "users" not in existing:
        op.create_table(
            "users",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("name", sa.String(), nullable=False),
            sa.Column("email", sa.String(), nullable=False),
            sa.Column("password", sa.String(), nullable=False),
            sa.Column("role", sa.String(), nullable=True),
        )
        op.create_index("ix_users_id", "users", ["id"])
        op.create_index("ix_users_email", "users", ["email"], unique=True)

    if "wells" not in existing:
        op.create_table(
            "wells",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("well_id", sa.String(length=50), nullable=True),
            sa.Column("latitude", sa.Float(), nullable=True),
            sa.Column("longitude", sa.Float(), nullable=True),
        )
        op.create_index("ix_wells_id", "wells", ["id"])
        op.create_index("ix_wells_well_id", "wells", ["well_id"], unique=True)

    if "groundwater_data" not in existing:
        op.create_table(
            "groundwater_data",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("well_id", sa.Integer(), sa.ForeignKey("wells.id", ondelete="RESTRICT"), nullable=False),
            sa.Column("observation_date", sa.Date(), nullable=False),
            sa.Column("groundwater_level", sa.Numeric(10, 3), nullable=True),
            sa.Column("latitude", sa.Numeric(10, 7), nullable=True),
            sa.Column("longitude", sa.Numeric(10, 7), nullable=True),
        )
        op.create_index("ix_groundwater_data_id", "groundwater_data", ["id"])
        op.create_index("ix_groundwater_data_well_id", "groundwater_data", ["well_id"])

    if "weather_data" not in existing:
        op.create_table(
            "weather_data",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("observation_date", sa.Date(), nullable=False),
            sa.Column("latitude", sa.Numeric(10, 7), nullable=True),
            sa.Column("longitude", sa.Numeric(10, 7), nullable=True),
            sa.Column("temperature", sa.Numeric(10, 3), nullable=True),
            sa.Column("precipitation", sa.Numeric(10, 3), nullable=True),
            sa.Column("humidity", sa.Numeric(10, 3), nullable=True),
            sa.Column("solar_radiation", sa.Numeric(10, 3), nullable=True),
        )
        op.create_index("ix_weather_data_id", "weather_data", ["id"])

    if "predictions" not in existing:
        op.create_table(
            "predictions",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("well_id", sa.Integer(), sa.ForeignKey("wells.id", ondelete="RESTRICT"), nullable=False),
            sa.Column("prediction_date", sa.Date(), nullable=False),
            sa.Column("predicted_groundwater", sa.Numeric(10, 3), nullable=True),
            sa.Column("recharge_estimate", sa.Numeric(10, 3), nullable=True),
            sa.Column("risk_level", sa.String(), nullable=True),
            sa.Column("model_name", sa.String(), nullable=True),
        )
        op.create_index("ix_predictions_id", "predictions", ["id"])
        op.create_index("ix_predictions_well_id", "predictions", ["well_id"])

    if "spatial_data" not in existing:
        op.create_table(
            "spatial_data",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("dataset_name", sa.String(), nullable=True),
            sa.Column("dataset_type", sa.String(), nullable=True),
            sa.Column("acquisition_date", sa.Date(), nullable=True),
            sa.Column("file_path", sa.String(), nullable=True),
            sa.Column("latitude", sa.Numeric(10, 7), nullable=True),
            sa.Column("longitude", sa.Numeric(10, 7), nullable=True),
            sa.Column("description", sa.String(), nullable=True),
        )
        op.create_index("ix_spatial_data_id", "spatial_data", ["id"])

    if "alerts" not in existing:
        op.create_table(
            "alerts",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("well_id", sa.Integer(), sa.ForeignKey("wells.id", ondelete="RESTRICT"), nullable=False),
            sa.Column("alert_type", sa.String(), nullable=True),
            sa.Column("message", sa.String(), nullable=True),
            sa.Column("severity", sa.String(), nullable=True),
            sa.Column("status", sa.String(), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=True),
        )
        op.create_index("ix_alerts_id", "alerts", ["id"])
        op.create_index("ix_alerts_well_id", "alerts", ["well_id"])


def downgrade() -> None:
    raise NotImplementedError("Destructive downgrade is disabled to protect persisted application data.")
