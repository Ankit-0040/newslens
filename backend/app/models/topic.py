from sqlalchemy import String, Text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Topic(Base):
    """A broad subject (Technology, Cricket...). Articles get tagged with one or more."""

    __tablename__ = "topics"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(50), unique=True)
    name: Mapped[str] = mapped_column(String(80))
    description: Mapped[str | None] = mapped_column(Text)
    # Seed keywords for the keyword-based classifier (the AI classifier comes in Phase 5).
    keywords: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list, server_default="{}")
