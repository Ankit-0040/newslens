"""Database engine and session.

Neon gives two connection strings:
- DATABASE_URL (pooled, via PgBouncer): used by the app for normal queries.
- DATABASE_URL_UNPOOLED (direct): used by Alembic for migrations.
"""

from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool

from app.core.config import get_settings


def to_sqlalchemy_url(url: str) -> str:
    """Neon hands out postgresql:// URLs; tell SQLAlchemy to use the psycopg 3 driver."""
    for prefix in ("postgresql://", "postgres://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix):]
    return url


def make_engine(url: str, *, serverless: bool = False):
    if not url:
        raise RuntimeError("DATABASE_URL is not set. Run `neon env pull` in the repo root.")
    kwargs = {
        "pool_pre_ping": True,  # Neon computes sleep when idle; drop dead connections
        # PgBouncer in transaction mode can't keep server-side prepared statements.
        "connect_args": {"prepare_threshold": None},
    }
    if serverless:
        # Each serverless invocation is short-lived; let Neon's pooler do the pooling.
        kwargs["poolclass"] = NullPool
    else:
        kwargs.update(pool_size=5, max_overflow=5, pool_recycle=300)
    return create_engine(to_sqlalchemy_url(url), **kwargs)


settings = get_settings()
engine = make_engine(settings.database_url, serverless=settings.environment == "production") if settings.database_url else None
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    """FastAPI dependency: one session per request, always closed."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
