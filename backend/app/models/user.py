from datetime import datetime

from sqlalchemy import BigInteger, Boolean, CheckConstraint, DateTime, Float, ForeignKey, Index, Integer, SmallInteger, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin
from app.models.enums import DigestFrequency, InteractionType, db_enum


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    # Google's stable account id ("sub" claim). Null for the demo guest account.
    google_sub: Mapped[str | None] = mapped_column(String(64), unique=True)
    email: Mapped[str | None] = mapped_column(String(320), unique=True)
    name: Mapped[str] = mapped_column(String(120))
    avatar_url: Mapped[str | None] = mapped_column(Text)
    is_guest: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")

    onboarded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    daily_goal_minutes: Mapped[int] = mapped_column(SmallInteger, default=15, server_default="15")
    digest_frequency: Mapped[DigestFrequency] = mapped_column(
        db_enum(DigestFrequency, "digest_frequency"),
        default=DigestFrequency.WEEKLY,
        server_default=DigestFrequency.WEEKLY.value,
    )
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class UserTopicPref(Base):
    """How much a user cares about a topic. Set at onboarding, then learned from behaviour."""

    __tablename__ = "user_topic_prefs"

    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), primary_key=True)
    weight: Mapped[float] = mapped_column(Float, default=1.0, server_default="1")
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class UserSourcePref(Base):
    """Preferred (or hidden) outlets for a user."""

    __tablename__ = "user_source_prefs"

    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("sources.id", ondelete="CASCADE"), primary_key=True)
    weight: Mapped[float] = mapped_column(Float, default=1.0, server_default="1")
    is_blocked: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")


class ArticleReaction(Base):
    """Thumbs up (+1) or down (-1). One current reaction per user per article."""

    __tablename__ = "article_reactions"
    __table_args__ = (CheckConstraint("value IN (-1, 1)", name="value_is_vote"),)

    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    article_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("articles.id", ondelete="CASCADE"), primary_key=True)
    value: Mapped[int] = mapped_column(SmallInteger)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class Interaction(Base):
    """Event log of reading behaviour: views (with time spent), skips, shares, summary flags.
    Powers personalization, the reading tracker and the bias-distribution dashboard."""

    __tablename__ = "interactions"
    __table_args__ = (
        Index("ix_interactions_user_created", "user_id", "created_at"),
        Index("ix_interactions_article_type", "article_id", "type"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"))
    article_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("articles.id", ondelete="CASCADE"))
    type: Mapped[InteractionType] = mapped_column(db_enum(InteractionType, "interaction_type"))
    read_seconds: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Bookmark(TimestampMixin, Base):
    """Saved articles, organised in folders, with reading progress for resuming."""

    __tablename__ = "bookmarks"

    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    article_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("articles.id", ondelete="CASCADE"), primary_key=True)
    folder: Mapped[str] = mapped_column(String(50), default="Read Later", server_default="Read Later")
    read_progress: Mapped[float] = mapped_column(Float, default=0, server_default="0")  # 0..1
