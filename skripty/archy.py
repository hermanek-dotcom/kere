# -*- coding: utf-8 -*-
"""Kontaktní archy 3×3 z fotografií okruhu — podklad pro ruční otagování typů.

    python skripty/archy.py <id-okruhu>

Archy se ukládají do skripty/archy/<id-okruhu>/. Číslo v rohu je sloupec
"poradi" v rucne/<id>/fotky.tsv.
"""
import io
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CELL, COLS, ROWS = 512, 3, 3
PER = COLS * ROWS


def archy(okruh_id):
    zdroj = os.path.join(ROOT, 'okruh', okruh_id, 'foto')
    man = json.load(io.open(os.path.join(ROOT, 'okruh', okruh_id, 'fotky.json'), encoding='utf-8'))
    cil = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'archy', okruh_id)
    os.makedirs(cil, exist_ok=True)
    font = ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', 34)

    for si in range(math.ceil(len(man) / PER)):
        cast = man[si * PER:(si + 1) * PER]
        arch = Image.new('RGB', (CELL * COLS, CELL * ROWS), (235, 235, 235))
        d = ImageDraw.Draw(arch)
        for i, rec in enumerate(cast):
            im = Image.open(os.path.join(zdroj, rec['soubor'])).convert('RGB')
            im.thumbnail((CELL - 6, CELL - 6))
            x = (i % COLS) * CELL + (CELL - im.width) // 2
            y = (i // COLS) * CELL + (CELL - im.height) // 2
            arch.paste(im, (x, y))
            lbl = str(rec['poradi'])
            bx, by = (i % COLS) * CELL + 4, (i // COLS) * CELL + 4
            d.rectangle([bx, by, bx + 20 + 22 * len(lbl), by + 44], fill=(0, 0, 0))
            d.text((bx + 10, by + 4), lbl, fill=(255, 255, 0), font=font)
            d.rectangle([(i % COLS) * CELL, (i // COLS) * CELL,
                         (i % COLS) * CELL + CELL - 1, (i // COLS) * CELL + CELL - 1],
                        outline=(120, 120, 120), width=2)
        arch.save(os.path.join(cil, 'arch%02d.jpg' % (si + 1)), quality=86)

    print('archů: %d   fotografií: %d   → %s'
          % (math.ceil(len(man) / PER), len(man), cil))
    for i, r in enumerate(man):
        if i % PER == 0:
            print('--- arch%02d' % (i // PER + 1))
        print('  %3d  %-42s snímek %d' % (r['poradi'], r['soubor'], r['snimek']))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    archy(sys.argv[1])
