"""Create the news table.

Revision ID: 20261208_news
"""

from alembic import op
import sqlalchemy as sa

revision = "20261208_news"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "news",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("cover_url", sa.String(500), nullable=False),
        sa.Column("gallery", sa.JSON(), nullable=False),
        sa.Column("author", sa.String(200), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_by", sa.String(200)),
        sa.Column("updated_at", sa.DateTime(timezone=True)),
        sa.Column("featured", sa.Boolean(), nullable=False),
        sa.Column("pinned", sa.Boolean(), nullable=False),
        sa.Column("seed_key", sa.String(60), unique=True),
    )
    op.create_index("ix_news_created_at", "news", ["created_at"])


def downgrade():
    op.drop_index("ix_news_created_at", table_name="news")
    op.drop_table("news")
