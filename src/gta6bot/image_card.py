"""Gera um card original (1080x1350) com Pillow. Sem arte, logo ou fonte da Rockstar."""
import hashlib
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

WIDTH, HEIGHT = 1080, 1350  # formato retrato 4:5, o que mais ocupa a tela no feed

# Paletas "pôr do sol neon" originais; a escolha é determinística pelo título
PALETTES = [
    ((255, 94, 120), (88, 28, 135)),
    ((255, 159, 67), (190, 24, 93)),
    ((45, 212, 191), (30, 27, 75)),
    ((244, 114, 182), (17, 24, 39)),
]

FONT_CANDIDATES = [
    "assets/fonts/Inter-Bold.ttf",  # coloque aqui uma fonte livre (OFL) se quiser
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]


def _font(size: int) -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


def _gradient(top: tuple, bottom: tuple) -> Image.Image:
    base = Image.new("RGB", (WIDTH, HEIGHT), bottom)
    draw = ImageDraw.Draw(base)
    for y in range(HEIGHT):
        t = y / HEIGHT
        color = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        draw.line([(0, y), (WIDTH, y)], fill=color)
    return base


def _decorate(img: Image.Image, seed: int) -> None:
    """Sol estilizado + linhas de horizonte, para dar identidade visual própria."""
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    cx = 300 + seed % 480
    g.ellipse([cx - 300, 160, cx + 300, 760], fill=(255, 200, 120, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(60))
    g = ImageDraw.Draw(glow)
    g.ellipse([cx - 220, 240, cx + 220, 680], fill=(255, 236, 170, 235))
    img.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(img)
    # "faixas" no sol, estilo retrô, e linhas de horizonte acima da faixa de texto
    for i in range(5):
        y = 560 + i * 26
        d.rectangle([0, y, WIDTH, y + 6 + i * 2], fill=img.getpixel((0, y)))
    for i in range(5):
        y = 700 + i * i * 6
        d.line([(0, y), (WIDTH, y)], fill=(255, 255, 255), width=2)


def render_card(headline: str, source: str, out_dir: str, handle: str = "@sua_pagina") -> Path:
    seed = int(hashlib.md5(headline.encode()).hexdigest(), 16)
    top, bottom = PALETTES[seed % len(PALETTES)]
    img = _gradient(top, bottom)
    _decorate(img, seed)

    # Faixa escura para leitura do texto
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(overlay).rectangle([0, 820, WIDTH, HEIGHT], fill=(0, 0, 0, 170))
    img.paste(overlay, (0, 0), overlay)

    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([60, 60, 330, 120], radius=30, fill=(0, 0, 0))
    draw.text((85, 72), "NOTÍCIA", font=_font(34), fill=(255, 255, 255))

    title_font = _font(64)
    lines = textwrap.wrap(headline.upper(), width=24)[:4]
    y = 870
    for line in lines:
        draw.text((60, y), line, font=title_font, fill=(255, 255, 255))
        y += 78

    small = _font(28)
    draw.text((60, HEIGHT - 80), f"Fonte: {source}"[:60], font=small, fill=(220, 220, 220))
    draw.text((60, HEIGHT - 130), f"{handle} • página de fã, não oficial", font=small,
              fill=(255, 200, 120))

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{seed:x}"[:16]
    path = path.with_suffix(".jpg")
    img.save(path, "JPEG", quality=92)  # a API do Instagram só aceita JPEG para imagem
    return path
