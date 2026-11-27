"""Coletores de notícias. Cada um devolve uma lista de NewsItem."""
import logging

from gta6bot.collectors.reddit import collect_reddit
from gta6bot.collectors.rss import collect_rss
from gta6bot.config import Settings
from gta6bot.models import NewsItem

log = logging.getLogger(__name__)


def is_about_gta6(item: NewsItem, keywords: list[str]) -> bool:
    text = f"{item.title} {item.summary}".lower()
    return any(k in text for k in keywords)


def collect_all(settings: Settings) -> list[NewsItem]:
    items: list[NewsItem] = []
    items += collect_rss(settings.rss_feed_list)
    if settings.reddit_client_id:
        items += collect_reddit(settings)
    else:
        log.info("Reddit desativado (REDDIT_CLIENT_ID vazio)")
    filtered = [i for i in items if is_about_gta6(i, settings.keyword_list)]
    log.info("Coletadas %d notícias, %d sobre GTA VI", len(items), len(filtered))
    return filtered
