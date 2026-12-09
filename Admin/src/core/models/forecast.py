from src.core.database import db


class Forecast(db.Model):
    __tablename__ = "forecasts"

    id = db.Column(db.Integer, primary_key=True)
    city_id = db.Column(db.Integer, db.ForeignKey("cities.id"), nullable=False)
    # El pronosticador se toma de la sesión autenticada y no se modifica nunca.
    forecaster_id = db.Column(
        db.Integer, db.ForeignKey("usuarios.id"), nullable=False
    )
    publication_date = db.Column(db.Date, nullable=False)
    publication_time = db.Column(db.Time, nullable=False)
    extended_description = db.Column(db.Text, nullable=True)
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False, server_default=db.func.now()
    )
    last_editor_id = db.Column(
        db.Integer, db.ForeignKey("usuarios.id"), nullable=True
    )
    # Baja lógica: los registros eliminados no se exponen.
    deleted_at = db.Column(db.DateTime(timezone=True), nullable=True)

    city = db.relationship("City", back_populates="forecasts")
    days = db.relationship(
        "DayBlock",
        back_populates="forecast",
        cascade="all, delete-orphan",
        order_by="DayBlock.day_number",
    )