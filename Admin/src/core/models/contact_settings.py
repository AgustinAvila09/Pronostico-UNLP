from src.core.database import db


class ContactSettings(db.Model):
    """Datos de contacto y redes del portal público (RF 3.6). Una sola fila (id = 1)."""

    __tablename__ = "contact_settings"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), nullable=False)
    instagram_url = db.Column(db.String(255), nullable=False, default="")
    youtube_url = db.Column(db.String(255), nullable=False, default="")
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=db.func.now(),
        onupdate=db.func.now(),
    )
    updated_by_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=True)

    def to_dict(self):
        return {
            "email": self.email,
            "instagram_url": self.instagram_url,
            "youtube_url": self.youtube_url,
        }
