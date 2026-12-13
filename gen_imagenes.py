"""Genera las imagenes de la pagina de Mira (formas y portada)."""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "img"
OUT.mkdir(parents=True, exist_ok=True)

VERDE = (0, 255, 0, 255)
NEGRO = (0, 0, 0, 255)
S = 5  # escala

SIZE = 12 * S
THICK = 2 * S
GAP = 4 * S
LIENZO = 150


def cruz(d, cx, cy, color, t, con_punto=False):
    h = t / 2
    for rect in (
        (cx - h, cy - GAP - SIZE, cx + h, cy - GAP),
        (cx - h, cy + GAP, cx + h, cy + GAP + SIZE),
        (cx - GAP - SIZE, cy - h, cx - GAP, cy + h),
        (cx + GAP, cy - h, cx + GAP + SIZE, cy + h),
    ):
        d.rectangle(rect, fill=color)
    if con_punto:
        r = max(1.5 * S, t * 0.75)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)


def dibujar(nombre, fn, grosor_extra=0):
    img = Image.new("RGBA", (LIENZO, LIENZO), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = cy = LIENZO / 2
    # contorno negro, luego el color
    fn(d, cx, cy, NEGRO, THICK + 2 * S + grosor_extra)
    fn(d, cx, cy, VERDE, THICK + grosor_extra)
    # halo suave
    halo = img.filter(ImageFilter.GaussianBlur(6))
    base = Image.new("RGBA", img.size, (0, 0, 0, 0))
    base.alpha_composite(halo)
    base.alpha_composite(img)
    base.save(OUT / f"{nombre}.png")
    print("  ", nombre + ".png")


def punto(d, cx, cy, color, t):
    r = SIZE / 3
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)


def circulo(d, cx, cy, color, t):
    d.ellipse((cx - SIZE, cy - SIZE, cx + SIZE, cy + SIZE), outline=color, width=int(t))


def te(d, cx, cy, color, t):
    d.rectangle((cx - SIZE, cy - GAP - t, cx + SIZE, cy - GAP), fill=color)
    d.rectangle((cx - t / 2, cy, cx + t / 2, cy + SIZE + GAP), fill=color)


def chevron(d, cx, cy, color, t):
    w = max(1, int(t))
    d.line([(cx - SIZE, cy + SIZE / 2), (cx, cy - SIZE / 2)], fill=color, width=w)
    d.line([(cx, cy - SIZE / 2), (cx + SIZE, cy + SIZE / 2)], fill=color, width=w)


def cuadrado(d, cx, cy, color, t):
    d.rectangle((cx - SIZE, cy - SIZE, cx + SIZE, cy + SIZE), outline=color, width=int(t))


def rombo(d, cx, cy, color, t):
    pts = [(cx, cy - SIZE), (cx + SIZE, cy), (cx, cy + SIZE), (cx - SIZE, cy)]
    d.polygon(pts, outline=color, width=int(t))


print("formas:")
dibujar("cruz", lambda d, cx, cy, c, t: cruz(d, cx, cy, c, t))
dibujar("cruz-punto", lambda d, cx, cy, c, t: cruz(d, cx, cy, c, t, con_punto=True))
dibujar("punto", punto)
dibujar("circulo", circulo)
dibujar("te", te)
dibujar("chevron", chevron)
dibujar("cuadrado", cuadrado)
dibujar("rombo", rombo)

# ---------- portada ----------
ANCHO, ALTO = 1400, 520
hero = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 255))
px = hero.load()
for y in range(ALTO):
    for x in range(ANCHO):
        dx = (x - ANCHO / 2) / (ANCHO / 2)
        dy = (y - ALTO / 2) / (ALTO / 2)
        dist = math.sqrt(dx * dx + dy * dy)
        v = max(0.0, 1.0 - dist * 0.9)
        r = int(8 + 26 * v)
        g = int(14 + 58 * v)
        b = int(20 + 40 * v)
        px[x, y] = (r, g, b, 255)

# rejilla tenue
d = ImageDraw.Draw(hero)
for x in range(0, ANCHO, 70):
    d.line([(x, 0), (x, ALTO)], fill=(255, 255, 255, 8))
for y in range(0, ALTO, 70):
    d.line([(0, y), (ANCHO, y)], fill=(255, 255, 255, 8))

# mira grande con resplandor
capa = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
dc = ImageDraw.Draw(capa)
cx, cy = ANCHO / 2, ALTO / 2
radio = 54
for ang, (x1, y1, x2, y2) in enumerate((
    (cx - 150, cy - 6, cx - 62, cy - 6),
    (cx + 62, cy - 6, cx + 150, cy - 6),
    (cx - 6, cy - 150, cx - 6, cy - 62),
    (cx - 6, cy + 62, cx - 6, cy + 150),
)):
    dc.rectangle((x1, y1, x2, y2), fill=VERDE)
dc.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=VERDE)
resplandor = capa.filter(ImageFilter.GaussianBlur(18))
hero.alpha_composite(resplandor)
hero.alpha_composite(capa)
hero.convert("RGB").save(OUT / "hero.jpg", quality=92)
print("  hero.jpg")
