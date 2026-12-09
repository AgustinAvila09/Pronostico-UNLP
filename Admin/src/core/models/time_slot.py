from sqlalchemy import UniqueConstraint

from src.core.database import db


class TimeSlot(db.Model):
    __tablename__ = "time_slots"
    __table_args__ = (
        UniqueConstraint("day_id", "period", name="uq_time_slot_day_period"),
    )

    id = db.Column(db.Integer, primary_key=True)
    day_id = db.Column(db.Integer, db.ForeignKey("day_blocks.id"), nullable=False)
    period = db.Column(db.String(20), nullable=False)
    condition = db.Column(db.String(60), nullable=False)
    precipitation_probability = db.Column(db.String(20), nullable=True)
    temperature = db.Column(db.Float, nullable=True)
    wind_intensity = db.Column(db.String(20), nullable=False)
    wind_direction = db.Column(db.String(20), nullable=False)
    # Las ráfagas son opcionales; su presencia activa el ícono de viento.
    gusts_kmh = db.Column(db.Float, nullable=True)

    day = db.relationship("DayBlock", back_populates="slots")