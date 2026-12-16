"""add forecast models

Revision ID: c4d8a2f6e915
Revises: b7c1e4f90a2d
Create Date: 2026-12-16 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "c4d8a2f6e915"
down_revision = "b7c1e4f90a2d"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "forecasts",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("city_id", sa.Integer(), nullable=False),
        sa.Column("forecaster_id", sa.Integer(), nullable=False),
        sa.Column("publication_date", sa.Date(), nullable=False),
        sa.Column("publication_time", sa.Time(), nullable=False),
        sa.Column("extended_description", sa.Text(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True),
            server_default=sa.func.now(), nullable=False,
        ),
        sa.Column("last_editor_id", sa.Integer(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["city_id"], ["cities.id"]),
        sa.ForeignKeyConstraint(["forecaster_id"], ["usuarios.id"]),
        sa.ForeignKeyConstraint(["last_editor_id"], ["usuarios.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_forecasts_city_publication",
        "forecasts",
        ["city_id", "publication_date", "publication_time"],
    )
    op.create_table(
        "day_blocks",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("forecast_id", sa.Integer(), nullable=False),
        sa.Column("day_number", sa.Integer(), nullable=False),
        sa.Column("min_temperature", sa.Float(), nullable=True),
        sa.Column("max_temperature", sa.Float(), nullable=True),
        sa.Column("min_temperature_urban", sa.Float(), nullable=True),
        sa.Column("min_temperature_suburban", sa.Float(), nullable=True),
        sa.Column("max_temperature_urban", sa.Float(), nullable=True),
        sa.Column("max_temperature_suburban", sa.Float(), nullable=True),
        sa.ForeignKeyConstraint(["forecast_id"], ["forecasts.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("forecast_id", "day_number", name="uq_day_block_number"),
    )
    op.create_table(
        "time_slots",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("day_id", sa.Integer(), nullable=False),
        sa.Column("period", sa.String(length=20), nullable=False),
        sa.Column("condition", sa.String(length=60), nullable=False),
        sa.Column("precipitation_probability", sa.String(length=20), nullable=True),
        sa.Column("temperature", sa.Float(), nullable=True),
        sa.Column("wind_intensity", sa.String(length=20), nullable=False),
        sa.Column("wind_direction", sa.String(length=20), nullable=False),
        sa.Column("gusts_kmh", sa.Float(), nullable=True),
        sa.ForeignKeyConstraint(["day_id"], ["day_blocks.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("day_id", "period", name="uq_time_slot_day_period"),
    )


def downgrade():
    op.drop_table("time_slots")
    op.drop_table("day_blocks")
    op.drop_index("ix_forecasts_city_publication", table_name="forecasts")
    op.drop_table("forecasts")
