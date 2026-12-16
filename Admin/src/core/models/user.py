from werkzeug.security import check_password_hash, generate_password_hash

from src.core.database import db


class User(db.Model):
    """Usuario del panel: administradores y pronosticadores (RF 1.x y 3.x)."""

    __tablename__ = "usuarios" 

    # Roles posibles (SRS §2.3). El público general no tiene usuario.
    ROLE_ADMIN = "ADMIN"
    ROLE_FORECASTER = "PRONOSTICADOR"
    ROLES = (ROLE_ADMIN, ROLE_FORECASTER)

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    # Único incluso para usuarios dados de baja (mockup #s-pronosticadores).
    email = db.Column(db.String(255), nullable=False, unique=True, index=True)
    # Nunca se guarda la clave en texto plano: sólo el hash (scrypt + salt).
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default=ROLE_FORECASTER)
    # True cuando la clave es temporal (RF 1.6 y RF 3.2): obliga a cambiarla.
    must_change_password = db.Column(
        db.Boolean, nullable=False, default=False, server_default=db.false()
    )

    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False, server_default=db.func.now()
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=db.func.now(),
        onupdate=db.func.now(),
    )
    # Baja lógica (RF 3.3): si tiene fecha, el usuario no puede loguearse.
    deleted_at = db.Column(db.DateTime(timezone=True), nullable=True)

    __table_args__ = (
        db.CheckConstraint(
            "role IN ('ADMIN', 'PRONOSTICADOR')", name="ck_usuarios_role"
        ),
    )

    # ---------- contraseña ----------
    def set_password(self, raw_password: str) -> None:
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)

    # ---------- helpers ----------
    @property
    def is_active(self) -> bool:
        return self.deleted_at is None

    @property
    def is_admin(self) -> bool:
        return self.role == self.ROLE_ADMIN

    def to_dict(self) -> dict:
        """Datos públicos del usuario. Nunca incluye password_hash."""
        return {
            "id": self.id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "role": self.role,
            "must_change_password": self.must_change_password,
        }

    def __repr__(self) -> str:
        return f"<User {self.id} {self.email} {self.role}>"