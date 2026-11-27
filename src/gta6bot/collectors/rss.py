"""Coleta via RSS (Google News, sites de games, newswire oficial se houver feed)."""
import logging
from datetime import UTC, datetime
from time import mktime

import feedparser

from gta6bot.models import NewsItem

log = logging.getLogger(__name__)


def _parse_date(entry) -> datetime | None:
    parsed = entry.get("published_parsed") or entry.get("updated_parsed")
    if not parsed:
        return None
    return datetime.fromtimestamp(mktime(parsed), tz=UTC)


def parse_feed(content: str | bytes, feed_url: str = "") -> list[NewsItem]:
    feed = feedparser.parse(content)
    source = feed.feed.get("title", feed_url) if feed.get("feed") else feed_url
    items = []
    for entry in feed.entries:
        if not entry.get("link") or not entry.get("title"):
            continue
        items.append(
            NewsItem(
                title=entry.title.strip(),
                url=entry.link,
                source=source,
                summary=entry.get("summary", "")[:1000],
                published_at=_parse_date(entry),
            )
        )
    return items


def collect_rss(feed_urls: list[str]) -> list[NewsItem]:
    items: list[NewsItem] = []
    for url in feed_urls:
        try:
            items += parse_feed(url, url)  # feedparser aceita a URL direto
        except Exception:  # um feed quebrado não pode derrubar o bot inteiro
            log.exception("Falha ao ler feed %s", url)
    return items
