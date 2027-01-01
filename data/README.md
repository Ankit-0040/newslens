# Data

Seed data loaded into Postgres by `backend/scripts/seed.py`.

| File | What it holds |
|---|---|
| `sources.json` | 112 news outlets (41 Indian, 71 international) with RSS feeds, political lean and trust score |
| `topics.json` | 14 topics (World, India, Cricket, AI...) with seed keywords for classification |
| `bundles.json` | 7 curated topic bundles (India Elections, AI News, Climate Watch...) |

## About the bias and trust ratings

The labels are **editorial estimates** informed by public media-bias ratings (AllSides, Ad Fontes Media, Media Bias/Fact Check) where an outlet is covered. Most Indian outlets aren't covered by those services, so their labels are estimates. Non-political outlets (tech, science, sports) default to `center`. Treat them as a starting point, not ground truth.

## Feeds

- Each outlet has one or more RSS feeds. A feed's optional `topic` is a hint used when it's a section feed (e.g. a Technology feed).
- Outlets without a working public RSS feed use **Google News RSS** filtered to that site (`"via": "google-news"`).
- Check all feeds with `python -m scripts.check_feeds` (from `backend/`). Last check: 131/132 feeds working; Zee News is inactive (no working feed).
