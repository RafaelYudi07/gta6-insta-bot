from pathlib import Path

from gta6bot import pipeline
from gta6bot.models import Caption, NewsItem
from gta6bot.storage import Storage


class FakeWriter:
    def __init__(self, relevant=True):
        self.relevant = relevant

    def write_caption(self, item):
        return Caption(headline="Novo trailer de GTA VI", caption="Saiu! O que acharam?",
                       hashtags=["GTA6"], is_relevant=self.relevant)


class FakeIG:
    def __init__(self):
        self.published = []

    def publish_image(self, url, caption):
        self.published.append((url, caption))
        return "media123"


def _queue(settings):
    s = Storage(settings.database_path)
    s.add_if_new(NewsItem(title="Trailer de GTA VI", url="https://x.com/1", source="IGN"))
    return s


def test_dry_run_gera_card_sem_publicar(settings):
    s = _queue(settings)
    result = pipeline.post_next(settings, s, writer=FakeWriter(), ig=FakeIG())
    assert Path(result).exists()
    assert s.next_pending() is None


def test_publica_com_url_publica(settings):
    settings.dry_run = False
    settings.public_base_url = "https://bot.exemplo.com/"
    s, ig = _queue(settings), FakeIG()
    assert pipeline.post_next(settings, s, writer=FakeWriter(), ig=ig) == "media123"
    url, caption = ig.published[0]
    assert url.startswith("https://bot.exemplo.com/media/") and url.endswith(".jpg")
    assert "#GTA6" in caption and "https://x.com/1" in caption


def test_pula_noticia_irrelevante(settings):
    s, ig = _queue(settings), FakeIG()
    settings.dry_run = False
    assert pipeline.post_next(settings, s, writer=FakeWriter(relevant=False), ig=ig) is None
    assert ig.published == []
