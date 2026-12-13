"""Agrega el cuerpo enriquecido a las noticias."""

import sqlalchemy as sa
from alembic import op

revision = "20261213_news_rich_body"
down_revision = "a1e45b2e367c"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("news", sa.Column("body_html", sa.Text(), nullable=True))


def downgrade():
    op.drop_column("news", "body_html")
