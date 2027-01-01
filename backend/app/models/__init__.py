"""Import every model here so Base.metadata knows all tables (needed by Alembic)."""

from app.models.article import Article, ArticleTopic, StoryCluster
from app.models.bundle import Bundle, BundleFollow, BundleSource
from app.models.enums import Bias, DigestFrequency, InteractionType, SummaryStatus
from app.models.source import Source, SourceFeed
from app.models.topic import Topic
from app.models.user import ArticleReaction, Bookmark, Interaction, User, UserSourcePref, UserTopicPref

__all__ = [
    "Article", "ArticleReaction", "ArticleTopic", "Bias", "Bookmark", "Bundle", "BundleFollow",
    "BundleSource", "DigestFrequency", "Interaction", "InteractionType", "Source", "SourceFeed",
    "StoryCluster", "SummaryStatus", "Topic", "User", "UserSourcePref", "UserTopicPref",
]
