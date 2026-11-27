"""Persistência em SQLite e remoção de notícias duplicadas."""
import hashlib
import re
import sqlite3
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from gta6bot.models import NewsItem

TRACKING_PARAMS = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "ref", "fbclid"}
SIMILARITY_THRESHOLD = 0.85


def normalize_url(url: str) -> str:
    parts = urlparse(url.strip())
    query = [(k, v) for k, v in parse_qsl(parts.query) if k.lower() not in TRACKING_PARAMS]
    return urlunparse(
        (parts.scheme.lower(), parts.netloc.lower().removeprefix("www."),
         parts.path.rstrip("/"), "", urlencode(query), "")
    )


def normalize_title(title: str) -> str:
    title = re.sub(r"\s[-|–]\s[^-|–]+$", "", title)  # remove " - Nome do Site" no fim
    return re.sub(r"[^a-z0-9 ]", "", title.lower()).strip()


def url_hash(url: str) -> str:
    return hashlib.sha256(normalize_url(url).encode()).hexdigest()


class Storage:
    def __init__(self, path: str):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS news (
                url_hash TEXT PRIMARY KEY,
                url TEXT NOT NULL,
                title TEXT NOT NULL,
                norm_title TEXT NOT NULL,
                source TEXT,
                status TEXT NOT NULL DEFAULT 'new',   -- new | posted | skipped | failed
                media_id TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )"""
        )
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS replies (
                event_id TEXT PRIMARY KEY,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )"""
        )
        self.conn.commit()

    # ---------- notícias ----------
    def _is_similar_to_known(self, norm_title: str) -> bool:
        rows = self.conn.execute(
            "SELECT norm_title FROM news ORDER BY created_at DESC LIMIT 300"
        ).fetchall()
        return any(
            SequenceMatcher(None, norm_title, known).ratio() >= SIMILARITY_THRESHOLD
            for (known,) in rows
        )

    def add_if_new(self, item: NewsItem) -> bool:
        """Guarda a notícia se ela for inédita. Devolve True se foi adicionada."""
        h = url_hash(item.url)
        if self.conn.execute("SELECT 1 FROM news WHERE url_hash = ?", (h,)).fetchone():
            return False
        norm = normalize_title(item.title)
        if self._is_similar_to_known(norm):
            return False
        self.conn.execute(
            "INSERT INTO news (url_hash, url, title, norm_title, source) VALUES (?, ?, ?, ?, ?)",
            (h, item.url, item.title, norm, item.source),
        )
        self.conn.commit()
        return True

    def next_pending(self) -> tuple[str, str, str, str] | None:
        return self.conn.execute(
            "SELECT url_hash, url, title, source FROM news WHERE status = 'new' "
            "ORDER BY created_at ASC LIMIT 1"
        ).fetchone()

    def mark(self, h: str, status: str, media_id: str | None = None) -> None:
        self.conn.execute(
            "UPDATE news SET status = ?, media_id = COALESCE(?, media_id) WHERE url_hash = ?",
            (status, media_id, h),
        )
        self.conn.commit()

    # ---------- idempotência do webhook ----------
    def first_time_seeing(self, event_id: str) -> bool:
        try:
            self.conn.execute("INSERT INTO replies (event_id) VALUES (?)", (event_id,))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
