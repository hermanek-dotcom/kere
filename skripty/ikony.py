# -*- coding: utf-8 -*-
"""Vykreslí ikony aplikace do složky ikony/.

    python skripty/ikony.py

Kreslí se list: dva oblouky sbíhající se do špičky, střední žilka a tři páry
postranních žilek; báze s řapíkem je dole, špička nahoře. Barvy jsou stejné jako v aplikaci. Vzniknou:

    icon-192.png, icon-512.png   běžné ikony pro manifest
    maskable-512.png             ikona s rezervou pro ořez do kolečka/čtverce
    apple-touch-icon.png         180 px pro iPhone (bez průhlednosti)
    favicon-32.png               ikona do záložky prohlížeče
"""
import math
import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VEN = os.path.join(ROOT, 'ikony')

POZADI = (18, 21, 15)        # --bg
LIST = (158, 196, 95)        # --accent
ZILKA = (52, 70, 30)         # tmavá zeleň pro žilky


def obrys(stred, delka, sirka, sklon, kroku=220):
    """Body obrysu listu: šířka sleduje sin(pi*u), takže báze i špička jsou ostré."""
    cx, cy = stred
    s, c = math.sin(sklon), math.cos(sklon)
    leva, prava = [], []
    for i in range(kroku + 1):
        u = i / kroku
        y = (u - 0.5) * delka
        w = sirka * 0.5 * math.sin(math.pi * u) ** 0.75
        for pole, znam in ((leva, -1), (prava, 1)):
            x = znam * w
            pole.append((cx + x * c - y * s, cy + x * s + y * c))
    return leva + prava[::-1]


def bod(stred, delka, sklon, u, odsazeni=0.0):
    """Bod na střední žilce (odsazeni posune kolmo na ni)."""
    cx, cy = stred
    s, c = math.sin(sklon), math.cos(sklon)
    y = (u - 0.5) * delka
    return (cx + odsazeni * c - y * s, cy + odsazeni * s + y * c)


def kresli(velikost, podil=0.74, pozadi=POZADI, pruhledne=False):
    nasobek = 4
    n = velikost * nasobek
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0) if pruhledne else pozadi + (255,))
    d = ImageDraw.Draw(im)

    stred = (n * 0.5, n * 0.5)
    delka = n * podil
    sirka = delka * 0.52
    sklon = math.radians(-18)

    d.polygon(obrys(stred, delka, sirka, sklon), fill=LIST + (255,))

    # střední žilka od báze (u=0) ke špičce (u=1)
    tloustka = max(2, int(n * 0.012))
    d.line([bod(stred, delka, sklon, 0.0), bod(stred, delka, sklon, 1.0)],
           fill=ZILKA + (255,), width=tloustka, joint='curve')

    # postranní žilky — od středové žilky šikmo vzhůru ke kraji
    for u in (0.38, 0.55, 0.72):
        w = sirka * 0.5 * math.sin(math.pi * u) ** 0.75
        for znam in (-1, 1):
            d.line([bod(stred, delka, sklon, u),
                    bod(stred, delka, sklon, u - 0.14, znam * w * 0.82)],
                   fill=ZILKA + (255,), width=max(2, int(tloustka * 0.62)), joint='curve')

    # řapík pod bází listu (báze je dole, špička nahoře)
    d.line([bod(stred, delka, sklon, 1.0), bod(stred, delka, sklon, 1.12)],
           fill=ZILKA + (255,), width=tloustka)

    return im.resize((velikost, velikost), Image.LANCZOS)


def uloz(im, jmeno, bez_pruhlednosti=False):
    cesta = os.path.join(VEN, jmeno)
    if bez_pruhlednosti:
        plocha = Image.new('RGB', im.size, POZADI)
        plocha.paste(im, (0, 0), im)
        im = plocha
    im.save(cesta, 'PNG', optimize=True)
    print('  %-24s %5d B' % (jmeno, os.path.getsize(cesta)))


if __name__ == '__main__':
    os.makedirs(VEN, exist_ok=True)
    print('ikony:')
    uloz(kresli(192), 'icon-192.png')
    uloz(kresli(512), 'icon-512.png')
    # maskable: list menší, aby ořez do kolečka nic neukousl (bezpečná zóna 80 %)
    uloz(kresli(512, podil=0.52), 'maskable-512.png')
    uloz(kresli(180), 'apple-touch-icon.png', bez_pruhlednosti=True)
    uloz(kresli(32, podil=0.80), 'favicon-32.png')
