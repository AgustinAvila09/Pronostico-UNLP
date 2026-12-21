"""add contact settings (RF 3.6)

Revision ID: d6f1a3b7c820
Revises: c4d8a2f6e915
Create Date: 2026-12-21 18:00:00

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "d6f1a3b7c820"
down_revision = "c4d8a2f6e915"
branch_labels = None
depends_on = None


def upgrade():
    table = op.create_table(
        "contact_settings",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("instagram_url", sa.String(length=255), nullable=False, server_default=""),
        sa.Column("youtube_url", sa.String(length=255), nullable=False, server_default=""),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_by_id", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["updated_by_id"], ["usuarios.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    # Valores iniciales: los mismos que usaba el portal (Portal/src/portalContact.js).
    op.bulk_insert(table, [{
        "id": 1,
        "email": "contacto@fcaglp.unlp.edu.ar",
        "instagram_url": "https://www.instagram.com/grupopronostico.unlp",
        "youtube_url": "https://www.youtube.com/@grupopronosticounlp",
    }])


def downgrade():
    op.drop_table("contact_settings")
