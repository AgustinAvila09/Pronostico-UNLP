"""Ensure only one news article can be pinned.

Revision ID: 20261209_news_single_pinned
Revises: 20261208_news
"""

import sqlalchemy as sa
from alembic import op

revision = "20261209_news_single_pinned"
down_revision = "20261208_news"
branch_labels = None
depends_on = None


def upgrade():
    op.create_index(
        "uq_news_pinned", "news", ["pinned"], unique=True,
        postgresql_where=sa.text("pinned"), sqlite_where=sa.text("pinned"),
    )


def downgrade():
    op.drop_index("uq_news_pinned", table_name="news")
