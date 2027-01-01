"""Check every RSS feed in data/sources.json: reachable, parseable, has recent entries.

Usage (from backend/):  python -m scripts.check_feeds [--only-bad]
"""

import argparse
import asyncio
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import feedparser
import httpx

SOURCES_FILE = Path(__file__).resolve().parents[2] / "data" / "sources.json"
USER_AGENT = "NewsLens/0.1 (RSS reader)"
ACCEPT = "application/rss+xml, application/atom+xml, application/xml;q=0.9, */*;q=0.8"
STALE_AFTER_DAYS = 14


async def check_feed(client: httpx.AsyncClient, sem: asyncio.Semaphore, source: str, url: str) -> dict:
    async with sem:
        result = {"source": source, "url": url, "ok": False, "entries": 0, "newest": None, "note": ""}
        try:
            resp = await client.get(url)
        except httpx.HTTPError as exc:
            result["note"] = f"request failed: {type(exc).__name__}"
            return result
        if resp.status_code != 200:
            result["note"] = f"HTTP {resp.status_code}"
            return result

        parsed = feedparser.parse(resp.content)
        result["entries"] = len(parsed.entries)
        if not parsed.entries:
            result["note"] = "no entries (not a feed?)"
            return result

        dates = [e.get("published_parsed") or e.get("updated_parsed") for e in parsed.entries]
        dates = [datetime.fromtimestamp(time.mktime(d), tz=timezone.utc) for d in dates if d]
        if dates:
            newest = max(dates)
            result["newest"] = newest.date().isoformat()
            age_days = (datetime.now(timezone.utc) - newest).days
            if age_days > STALE_AFTER_DAYS:
                result["note"] = f"stale: newest entry {age_days} days old"
                return result
        else:
            result["note"] = "entries have no dates"
        if str(resp.url) != url:
            result["note"] = (result["note"] + f" redirected to {resp.url}").strip()
        result["ok"] = True
        return result


async def main(only_bad: bool) -> None:
    data = json.loads(SOURCES_FILE.read_text(encoding="utf-8"))
    jobs = [(s["slug"], f["url"]) for s in data["sources"] for f in s["feeds"]]
    sem = asyncio.Semaphore(6)
    async with httpx.AsyncClient(
        timeout=20, follow_redirects=True, headers={"User-Agent": USER_AGENT, "Accept": ACCEPT}
    ) as client:
        results = await asyncio.gather(*(check_feed(client, sem, s, u) for s, u in jobs))

    bad = [r for r in results if not r["ok"]]
    for r in results:
        if only_bad and r["ok"]:
            continue
        mark = "OK  " if r["ok"] else "FAIL"
        print(f"{mark} {r['source']:<24} {r['entries']:>3} entries  newest={r['newest']}  {r['note']}  {'' if r['ok'] else r['url']}")
    ok_sources = {r["source"] for r in results if r["ok"]}
    print(f"\n{len(results) - len(bad)}/{len(results)} feeds OK; "
          f"{len(ok_sources)}/{len(data['sources'])} sources have at least one working feed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--only-bad", action="store_true")
    asyncio.run(main(parser.parse_args().only_bad))
