from PIL import Image

from gta6bot.image_card import HEIGHT, WIDTH, render_card
from gta6bot.instagram import clamp_caption
from gta6bot.models import Caption


def test_card_tem_formato_do_instagram(tmp_path):
    path = render_card("Rockstar confirma novidade em GTA VI", "IGN Brasil", str(tmp_path))
    with Image.open(path) as img:
        assert img.size == (WIDTH, HEIGHT)
        assert img.format == "JPEG"


def test_legenda_respeita_limites():
    text = "a " * 2000 + " ".join(f"#tag{i}" for i in range(40))
    out = clamp_caption(text)
    assert len(out) <= 2200
    assert out.count("#") <= 30


def test_full_text_monta_hashtags():
    c = Caption(headline="h", caption="Texto", hashtags=["GTA6", "#GTAVI", "Vice City"], is_relevant=True)
    assert c.full_text("https://x.com").endswith("#GTA6 #GTAVI #ViceCity")
