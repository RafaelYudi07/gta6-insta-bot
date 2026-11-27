"""Modelos de dados compartilhados."""
from datetime import datetime

from pydantic import BaseModel, Field


class NewsItem(BaseModel):
    """Uma notícia coletada de alguma fonte pública."""

    title: str
    url: str
    source: str
    summary: str = ""
    published_at: datetime | None = None


class Caption(BaseModel):
    """Saída estruturada que pedimos para a IA."""

    headline: str = Field(description="Título curto e chamativo para o card, até 60 caracteres")
    caption: str = Field(description="Legenda em português do Brasil, 2 a 4 parágrafos curtos")
    hashtags: list[str] = Field(description="8 a 15 hashtags, sem o símbolo #")
    is_relevant: bool = Field(description="false se a notícia não for realmente sobre GTA VI")

    def full_text(self, source_url: str) -> str:
        tags = " ".join(f"#{t.lstrip('#').replace(' ', '')}" for t in self.hashtags)
        return f"{self.caption}\n\nFonte: {source_url}\n\n{tags}"
