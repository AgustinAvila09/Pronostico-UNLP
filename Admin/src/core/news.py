from sqlalchemy import Boolean, DateTime, Index, Integer, JSON, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from src.core.database import db


class News(db.Model):
    __tablename__ = "news"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    body: Mapped[str] = mapped_column(Text)
    body_html: Mapped[str | None] = mapped_column(Text)
    cover_url: Mapped[str] = mapped_column(String(500))
    gallery: Mapped[list] = mapped_column(JSON, default=list)
    author: Mapped[str] = mapped_column(String(200))
    created_at = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    updated_by: Mapped[str | None] = mapped_column(String(200))
    updated_at = mapped_column(DateTime(timezone=True))
    featured: Mapped[bool] = mapped_column(Boolean, default=False)
    pinned: Mapped[bool] = mapped_column(Boolean, default=False)
    seed_key: Mapped[str | None] = mapped_column(String(60), unique=True)

    __table_args__ = (
        Index("uq_news_pinned", "pinned", unique=True,
              postgresql_where=text("pinned"), sqlite_where=text("pinned")),
    )
