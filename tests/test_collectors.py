from gta6bot.collectors import is_about_gta6
from gta6bot.collectors.reddit import posts_to_items
from gta6bot.collectors.rss import parse_feed
from gta6bot.models import NewsItem

RSS = """<?xml version="1.0"?><rss version="2.0"><channel><title>Site de Games</title>
<item><title>GTA VI: novo trailer</title><link>https://x.com/1</link>
<pubDate>Wed, 26 Nov 2026 10:00:00 GMT</pubDate></item>
<item><title>Sem link</title></item>
</channel></rss>"""


def test_parse_feed():
    items = parse_feed(RSS)
    assert len(items) == 1
    assert items[0].source == "Site de Games"
    assert items[0].published_at.year == 2026


def test_reddit_ignora_fixados_e_leaks():
    payload = {"data": {"children": [
        {"data": {"title": "Fixado", "stickied": True, "permalink": "/r/GTA6/1"}},
        {"data": {"title": "Vazou mapa", "link_flair_text": "Leak", "permalink": "/r/GTA6/2"}},
        {"data": {"title": "Trailer 3 oficial", "permalink": "/r/GTA6/3", "created_utc": 1}},
    ]}}
    items = posts_to_items(payload, "GTA6")
    assert [i.title for i in items] == ["Trailer 3 oficial"]


def test_filtro_palavras_chave():
    kw = ["gta vi", "gta 6"]
    assert is_about_gta6(NewsItem(title="Tudo sobre GTA 6", url="u", source="s"), kw)
    assert not is_about_gta6(NewsItem(title="Novo Zelda", url="u", source="s"), kw)
