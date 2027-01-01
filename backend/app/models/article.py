from datetime import datetime

from sqlalchemy import BigInteger, Computed, DateTime, Float, ForeignKey, Index, Integer, SmallInteger, String, Text, func
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import SummaryStatus, db_enum
from app.models.source import Source

# Full-text search document, kept up to date by Postgres itself.
# Weights: title (A) counts more than summary (B), which counts more than description (C).
SEARCH_VECTOR_SQL = (
    "setweight(to_tsvector('english', coalesce(title, '')), 'A') || "
    "setweight(to_tsvector('english', coalesce(summary, '')), 'B') || "
    "setweight(to_tsvector('english', coalesce(description, '')), 'C')"
)


class StoryCluster(Base):
    """A group of articles from different outlets about the same event."""

    __tablename__ = "story_clusters"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    title: Mapped[str] = mapped_column(Text)
    summary: Mapped[str | None] = mapped_column(Text)
    article_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    source_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    first_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    last_updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)

    articles: Mapped[list["Article"]] = relationship(back_populates="cluster")


class Article(Base):
    __tablename__ = "articles"
    __table_args__ = (
        Index("ix_articles_search_vector", "search_vector", postgresql_using="gin"),
        # Trigram index: fuzzy / typo-tolerant title search (pg_trgm).
        Index("ix_articles_title_trgm", "title", postgresql_using="gin", postgresql_ops={"title": "gin_trgm_ops"}),
        Index("ix_articles_source_published", "source_id", "published_at"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("sources.id", ondelete="CASCADE"))
    cluster_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("story_clusters.id", ondelete="SET NULL"), index=True
    )

    url: Mapped[str] = mapped_column(Text, unique=True)
    title: Mapped[str] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text)
    # First ~1,500 characters of the article text: input for the AI summary.
    # We don't store full articles (storage limits + publishers' copyright).
    content_snippet: Mapped[str | None] = mapped_column(Text)
    author: Mapped[str | None] = mapped_column(String(255))
    image_url: Mapped[str | None] = mapped_column(Text)
    language: Mapped[str] = mapped_column(String(8), default="en", server_default="en")
    reading_time_minutes: Mapped[int | None] = mapped_column(SmallInteger)

    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    fetched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    summary: Mapped[str | None] = mapped_column(Text)
    summary_status: Mapped[SummaryStatus] = mapped_column(
        db_enum(SummaryStatus, "summary_status"),
        default=SummaryStatus.PENDING,
        server_default=SummaryStatus.PENDING.value,
        index=True,
    )
    summary_model: Mapped[str | None] = mapped_column(String(64))
    summarized_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    search_vector: Mapped[str | None] = mapped_column(TSVECTOR, Computed(SEARCH_VECTOR_SQL, persisted=True))

    source: Mapped[Source] = relationship()
    cluster: Mapped[StoryCluster | None] = relationship(back_populates="articles")
    topics: Mapped[list["ArticleTopic"]] = relationship(cascade="all, delete-orphan")


class ArticleTopic(Base):
    """Which topics an article is about, with a confidence score (0-1)."""

    __tablename__ = "article_topics"

    article_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("articles.id", ondelete="CASCADE"), primary_key=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), primary_key=True, index=True)
    score: Mapped[float] = mapped_column(Float, default=1.0, server_default="1")
