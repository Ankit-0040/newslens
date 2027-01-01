"""Response shapes for the catalog endpoints (what the API returns, not how it's stored)."""

from pydantic import BaseModel, ConfigDict

from app.models.enums import Bias


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class TopicOut(ORMModel):
    id: int
    slug: str
    name: str
    description: str | None


class SourceOut(ORMModel):
    id: int
    slug: str
    name: str
    homepage_url: str
    country: str
    bias: Bias
    trust_score: int
    feed_count: int = 0


class BundleOut(ORMModel):
    id: int
    slug: str
    name: str
    description: str | None
    keywords: list[str]
    is_curated: bool
