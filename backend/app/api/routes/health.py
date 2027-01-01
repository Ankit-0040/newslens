from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException
from sqlalchemy import text

from app.core.config import get_settings
from app.db.session import engine

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict:
    """Used by the frontend and uptime checks to confirm the API is running."""
    settings = get_settings()
    return {
        "status": "ok",
        "service": settings.app_name,
        "environment": settings.environment,
        "time": datetime.now(timezone.utc).isoformat(),
    }


@router.get("/health/db")
def health_db() -> dict:
    """Confirms the API can reach Postgres (first call may take ~1s while Neon wakes up)."""
    if engine is None:
        raise HTTPException(503, "DATABASE_URL is not configured")
    try:
        with engine.connect() as conn:
            conn.execute(text("select 1"))
    except Exception as exc:  # report, don't crash
        raise HTTPException(503, f"database unreachable: {type(exc).__name__}") from exc
    return {"status": "ok", "database": "reachable"}
