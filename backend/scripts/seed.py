"""Load topics, sources (with feeds) and curated bundles from data/*.json into the database.

Idempotent: re-running updates existing rows (matched by slug / feed URL) instead of duplicating.
Usage (from backend/):  python -m scripts.seed
"""

import json
from pathlib import Path

from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models import Bundle, Source, SourceFeed, Topic

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def load(name: str):
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def upsert(db: Session, model, rows: list[dict], key: str = "slug") -> None:
    if not rows:
        return
    stmt = insert(model).values(rows)
    updatable = {c: stmt.excluded[c] for c in rows[0] if c != key}
    db.execute(stmt.on_conflict_do_update(index_elements=[key], set_=updatable))


def seed_topics(db: Session) -> dict[str, int]:
    upsert(db, Topic, load("topics.json"))
    return dict(db.execute(select(Topic.slug, Topic.id)).all())


def seed_sources(db: Session, topic_ids: dict[str, int]) -> None:
    sources = load("sources.json")["sources"]
    upsert(db, Source, [
        {
            "slug": s["slug"], "name": s["name"], "homepage_url": s["homepage_url"],
            "country": s["country"], "language": s.get("language", "en"), "bias": s["bias"],
            "trust_score": s["trust_score"], "description": s.get("description"),
            "is_active": s.get("is_active", True),
        }
        for s in sources
    ])
    source_ids = dict(db.execute(select(Source.slug, Source.id)).all())

    feed_rows, wanted_urls = [], set()
    for s in sources:
        for f in s["feeds"]:
            if f.get("topic") and f["topic"] not in topic_ids:
                raise ValueError(f"{s['slug']}: unknown topic '{f['topic']}'")
            feed_rows.append({
                "source_id": source_ids[s["slug"]], "url": f["url"],
                "topic_id": topic_ids.get(f.get("topic")), "is_active": s.get("is_active", True),
            })
            wanted_urls.add(f["url"])
    upsert(db, SourceFeed, feed_rows, key="url")
    # Feeds removed from the JSON are deactivated, not deleted (keeps history intact).
    db.execute(update(SourceFeed).where(SourceFeed.url.not_in(wanted_urls)).values(is_active=False))


def seed_bundles(db: Session) -> None:
    upsert(db, Bundle, [{**b, "is_curated": True} for b in load("bundles.json")])


def main() -> None:
    with SessionLocal() as db, db.begin():
        topic_ids = seed_topics(db)
        seed_sources(db, topic_ids)
        seed_bundles(db)

    with SessionLocal() as db:
        counts = {m.__tablename__: db.query(m).count() for m in (Topic, Source, SourceFeed, Bundle)}
    print("Seeded:", ", ".join(f"{n} {t}" for t, n in counts.items()))


if __name__ == "__main__":
    main()
