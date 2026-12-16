from datetime import datetime, timezone

from src.core.database import db


def utc_now():
    return datetime.now(timezone.utc)


class Forecast(db.Model):
    """Pronóstico de una ciudad para cuatro días (RF 2.1)."""

    __tablename__ = "forecasts"
    __table_args__ = (
        db.Index(
            "ix_forecasts_city_publication",
            "city_id", "publication_date", "publication_time",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    city_id = db.Column(db.Integer, db.ForeignKey("cities.id"), nullable=False)
    # El pronosticador se toma de la sesión autenticada y no se modifica nunca.
    forecaster_id = db.Column(
        db.Integer, db.ForeignKey("usuarios.id"), nullable=False
    )
    # Fecha y hora locales de Buenos Aires: definen cuándo se publica (RF 2.3).
    publication_date = db.Column(db.Date, nullable=False)
    publication_time = db.Column(db.Time, nullable=False)
    extended_description = db.Column(db.Text, nullable=True)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=utc_now,
        server_default=db.func.now(),
    )
    # Quedan vacíos hasta la primera edición (RF 2.4).
    last_editor_id = db.Column(
        db.Integer, db.ForeignKey("usuarios.id"), nullable=True
    )
    updated_at = db.Column(db.DateTime(timezone=True), nullable=True)
    # Baja lógica: los registros eliminados no se exponen.
    deleted_at = db.Column(db.DateTime(timezone=True), nullable=True)

    city = db.relationship("City", back_populates="forecasts")
    forecaster = db.relationship("User", foreign_keys=[forecaster_id])
    last_editor = db.relationship("User", foreign_keys=[last_editor_id])
    days = db.relationship(
        "DayBlock",
        back_populates="forecast",
        cascade="all, delete-orphan",
        order_by="DayBlock.day_number",
    )

    def is_published(self, now: datetime) -> bool:
        """Indica si ya llegó la publicación. `now` es la hora local."""
        return (self.publication_date, self.publication_time) <= (
            now.date(), now.time(),
        )

    @classmethod
    def published_filter(cls, now: datetime):
        """Misma regla que `is_published`, expresada como condición SQL."""
        return db.or_(
            cls.publication_date < now.date(),
            db.and_(
                cls.publication_date == now.date(),
                cls.publication_time <= now.time(),
            ),
        )
