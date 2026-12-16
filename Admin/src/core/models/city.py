from sqlalchemy import UniqueConstraint

from src.core.database import db


class City(db.Model):
    __tablename__ = "cities"
    __table_args__ = (
        UniqueConstraint("name", "province", name="uq_city_name_province"),
    )

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    province = db.Column(db.String(120), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    # Indica si la ciudad pronostica por separado zona urbana y suburbana.
    splits_urban_suburban = db.Column(db.Boolean, nullable=False, default=False)
    enabled = db.Column(db.Boolean, nullable=False, default=True)

    forecasts = db.relationship("Forecast", back_populates="city")