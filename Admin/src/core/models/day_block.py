from sqlalchemy import UniqueConstraint

from src.core.database import db


class DayBlock(db.Model):
    __tablename__ = "day_blocks"
    __table_args__ = (
        UniqueConstraint("forecast_id", "day_number", name="uq_day_block_number"),
    )

    id = db.Column(db.Integer, primary_key=True)
    forecast_id = db.Column(
        db.Integer, db.ForeignKey("forecasts.id"), nullable=False
    )
    day_number = db.Column(db.Integer, nullable=False)
    min_temperature = db.Column(db.Float, nullable=True)
    max_temperature = db.Column(db.Float, nullable=True)
    min_temperature_urban = db.Column(db.Float, nullable=True)
    min_temperature_suburban = db.Column(db.Float, nullable=True)
    max_temperature_urban = db.Column(db.Float, nullable=True)
    max_temperature_suburban = db.Column(db.Float, nullable=True)

    forecast = db.relationship("Forecast", back_populates="days")
    slots = db.relationship(
        "TimeSlot",
        back_populates="day",
        cascade="all, delete-orphan",
        order_by="TimeSlot.id",
    )