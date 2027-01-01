"""Read-only reference data: topics, sources and curated bundles."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Bias, Bundle, Source, SourceFeed, Topic
from app.schemas.catalog import BundleOut, SourceOut, TopicOut

router = APIRouter(tags=["catalog"])
DB = Annotated[Session, Depends(get_db)]


@router.get("/topics", response_model=list[TopicOut])
def list_topics(db: DB):
    return db.scalars(select(Topic).order_by(Topic.id)).all()


@router.get("/sources", response_model=list[SourceOut])
def list_sources(
    db: DB,
    bias: Annotated[list[Bias] | None, Query(description="Filter by one or more leans")] = None,
    country: Annotated[str | None, Query(min_length=2, max_length=2, description="ISO country code, e.g. IN")] = None,
):
    feed_count = (
        select(func.count(SourceFeed.id))
        .where(SourceFeed.source_id == Source.id, SourceFeed.is_active)
        .correlate(Source)
        .scalar_subquery()
    )
    stmt = select(Source, feed_count.label("feed_count")).where(Source.is_active).order_by(Source.name)
    if bias:
        stmt = stmt.where(Source.bias.in_(bias))
    if country:
        stmt = stmt.where(Source.country == country.upper())
    return [
        SourceOut.model_validate(source).model_copy(update={"feed_count": count})
        for source, count in db.execute(stmt).all()
    ]


@router.get("/bundles", response_model=list[BundleOut])
def list_bundles(db: DB):
    return db.scalars(select(Bundle).where(Bundle.is_curated).order_by(Bundle.name)).all()
