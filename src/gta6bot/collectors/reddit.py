"""Coleta via API oficial do Reddit (OAuth "application only", somente leitura)."""
import logging
from datetime import UTC, datetime

import httpx

from gta6bot.config import Settings
from gta6bot.models import NewsItem

log = logging.getLogger(__name__)

TOKEN_URL = "https://www.reddit.com/api/v1/access_token"
API_URL = "https://oauth.reddit.com"


def _get_token(client: httpx.Client, settings: Settings) -> str:
    resp = client.post(
        TOKEN_URL,
        data={"grant_type": "client_credentials"},
        auth=(settings.reddit_client_id, settings.reddit_client_secret),
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def posts_to_items(payload: dict, subreddit: str) -> list[NewsItem]:
    items = []
    for child in payload.get("data", {}).get("children", []):
        post = child.get("data", {})
        # Ignora posts fixados e conteúdo marcado como spoiler/leak
        if post.get("stickied") or post.get("spoiler"):
            continue
        flair = (post.get("link_flair_text") or "").lower()
        if "leak" in flair or "rumor" in flair:
            continue
        url = post.get("url_overridden_by_dest") or f"https://www.reddit.com{post.get('permalink', '')}"
        items.append(
            NewsItem(
                title=post.get("title", "").strip(),
                url=url,
                source=f"r/{subreddit}",
                summary=(post.get("selftext") or "")[:1000],
                published_at=datetime.fromtimestamp(post.get("created_utc", 0), tz=UTC),
            )
        )
    return items


def collect_reddit(settings: Settings) -> list[NewsItem]:
    items: list[NewsItem] = []
    headers = {"User-Agent": settings.reddit_user_agent}
    try:
        with httpx.Client(headers=headers, timeout=20) as client:
            token = _get_token(client, settings)
            client.headers["Authorization"] = f"Bearer {token}"
            for sub in settings.subreddit_list:
                # "hot" com filtro por flair de notícia costuma trazer o que importa
                resp = client.get(f"{API_URL}/r/{sub}/hot", params={"limit": 25})
                resp.raise_for_status()
                items += posts_to_items(resp.json(), sub)
    except httpx.HTTPError:
        log.exception("Falha ao consultar a API do Reddit")
    return items
