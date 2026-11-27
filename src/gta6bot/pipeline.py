"""Orquestra: coletar -> deduplicar -> escrever legenda -> gerar card -> publicar."""
import logging

from gta6bot.ai import AIWriter
from gta6bot.collectors import collect_all
from gta6bot.config import Settings
from gta6bot.image_card import render_card
from gta6bot.instagram import InstagramClient
from gta6bot.models import NewsItem
from gta6bot.storage import Storage

log = logging.getLogger(__name__)


def collect(settings: Settings, storage: Storage) -> int:
    new = sum(storage.add_if_new(item) for item in collect_all(settings))
    log.info("%d notícias novas na fila", new)
    return new


def post_next(settings: Settings, storage: Storage, writer: AIWriter | None = None,
              ig: InstagramClient | None = None) -> str | None:
    """Publica a notícia mais antiga da fila. Devolve o media_id (ou caminho do card no dry-run)."""
    row = storage.next_pending()
    if not row:
        log.info("Fila vazia, nada para postar")
        return None
    h, url, title, source = row
    writer = writer or AIWriter(settings)
    caption = writer.write_caption(NewsItem(title=title, url=url, source=source))
    if caption is None or not caption.is_relevant:
        storage.mark(h, "skipped")
        return None

    card = render_card(caption.headline, source, settings.cards_dir, settings.ig_handle)
    text = caption.full_text(url)

    if settings.dry_run:
        log.info("[DRY RUN] card=%s\n%s", card, text)
        storage.mark(h, "dry_run")
        return str(card)

    image_url = f"{settings.public_base_url.rstrip('/')}/media/{card.name}"
    ig = ig or InstagramClient(settings)
    try:
        media_id = ig.publish_image(image_url, text)
    except Exception:
        log.exception("Falha ao publicar %s", url)
        storage.mark(h, "failed")
        raise
    storage.mark(h, "posted", media_id)
    return media_id
