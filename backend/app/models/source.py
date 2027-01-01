from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, SmallInteger, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin
from app.models.enums import Bias, db_enum


class Source(TimestampMixin, Base):
    """A news outlet, with its political lean and trust score."""

    __tablename__ = "sources"
    __table_args__ = (CheckConstraint("trust_score BETWEEN 0 AND 100", name="trust_score_range"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(80), unique=True)
    name: Mapped[str] = mapped_column(String(120))
    homepage_url: Mapped[str] = mapped_column(Text)
    country: Mapped[str] = mapped_column(String(2), index=True)  # ISO code: IN, US, GB...
    language: Mapped[str] = mapped_column(String(8), default="en")
    bias: Mapped[Bias] = mapped_column(db_enum(Bias, "bias"), index=True)
    trust_score: Mapped[int] = mapped_column(SmallInteger)
    description: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")

    feeds: Mapped[list["SourceFeed"]] = relationship(back_populates="source", cascade="all, delete-orphan")


class SourceFeed(TimestampMixin, Base):
    """One RSS feed of a source. A source can have several (e.g. Top stories, Technology)."""

    __tablename__ = "source_feeds"

    id: Mapped[int] = mapped_column(primary_key=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("sources.id", ondelete="CASCADE"), index=True)
    url: Mapped[str] = mapped_column(Text, unique=True)
    # Optional topic hint when the feed is a section feed (e.g. a "technology" feed).
    topic_id: Mapped[int | None] = mapped_column(ForeignKey("topics.id", ondelete="SET NULL"))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")

    # Fetch bookkeeping for the pipeline: conditional GETs and failure tracking.
    etag: Mapped[str | None] = mapped_column(Text)
    last_modified: Mapped[str | None] = mapped_column(Text)
    last_fetched_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_status: Mapped[str | None] = mapped_column(String(40))
    consecutive_failures: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")

    source: Mapped[Source] = relationship(back_populates="feeds")
