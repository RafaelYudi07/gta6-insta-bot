"""Configuração centralizada, lida do arquivo .env."""
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


def _split(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # IA
    anthropic_api_key: str = ""
    llm_model: str = "claude-opus-5-5"

    # Instagram
    ig_user_id: str = ""
    ig_access_token: str = ""
    ig_handle: str = "@sua_pagina"
    graph_api_host: str = "https://graph.instagram.com"
    graph_api_version: str = "v23.0"

    # Webhook
    webhook_verify_token: str = "troque-isto"
    meta_app_secret: str = ""
    public_base_url: str = "http://localhost:8000"

    # Fontes
    rss_feeds: str = ""
    reddit_client_id: str = ""
    reddit_client_secret: str = ""
    reddit_user_agent: str = "gta6-fan-bot/0.1"
    reddit_subreddits: str = "GTA6"
    keywords: str = "gta 6,gta vi,grand theft auto vi,gta6"

    # Agendamento
    post_times: str = "10:00,19:00"
    timezone: str = "America/Sao_Paulo"
    dry_run: bool = True

    database_path: str = "data/bot.db"
    cards_dir: str = Field(default="data/cards")

    @property
    def rss_feed_list(self) -> list[str]:
        return _split(self.rss_feeds)

    @property
    def subreddit_list(self) -> list[str]:
        return _split(self.reddit_subreddits)

    @property
    def keyword_list(self) -> list[str]:
        return [k.lower() for k in _split(self.keywords)]

    @property
    def post_time_list(self) -> list[tuple[int, int]]:
        result = []
        for item in _split(self.post_times):
            hour, minute = item.split(":")
            result.append((int(hour), int(minute)))
        return result


@lru_cache
def get_settings() -> Settings:
    return Settings()
