from gta6bot.models import NewsItem
from gta6bot.storage import Storage, normalize_url


def test_normalize_url_remove_rastreamento():
    a = normalize_url("https://www.site.com/noticia/?utm_source=x&id=2")
    b = normalize_url("https://site.com/noticia?id=2")
    assert a == b


def test_dedupe_por_url_e_titulo(settings):
    s = Storage(settings.database_path)
    n1 = NewsItem(title="Rockstar divulga novo trailer de GTA VI - IGN", url="https://a.com/1", source="IGN")
    n2 = NewsItem(title="Rockstar divulga novo trailer de GTA VI - Tecmundo", url="https://b.com/2", source="TM")
    n3 = NewsItem(title="GTA VI ganha data de pré-venda", url="https://c.com/3", source="X")
    assert s.add_if_new(n1) is True
    assert s.add_if_new(n1) is False          # mesma URL
    assert s.add_if_new(n2) is False          # mesmo título em outro site
    assert s.add_if_new(n3) is True
    assert s.next_pending()[1] == "https://a.com/1"


def test_evento_webhook_idempotente(settings):
    s = Storage(settings.database_path)
    assert s.first_time_seeing("evt1") is True
    assert s.first_time_seeing("evt1") is False
