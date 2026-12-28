# -*- coding: utf-8 -*-
"""Sbalí jeden okruh do jediného .html souboru, který funguje po dvojkliku.

    python skripty/pack.py <id-okruhu> [hrana] [kvalita]

Fotografie se vloží přímo do souboru jako data: URI, takže stránka nenačítá
nic zvenčí a nepotřebuje server ani Python na cílovém počítači. Je to varianta
pro poslání e-mailem nebo na flash disku; na webu je lepší normální verze,
která stahuje jen fotky, na které opravdu dojde.

Výsledek se ukládá do offline/.
"""
import base64
import io
import json
import os
import re
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def vloz(adresar, hrana, kvalita):
    """{jméno souboru: data: URI} ze složky, se zmenšením."""
    ven, puvodni, nove = {}, 0, 0
    for jmeno in sorted(os.listdir(adresar)):
        cesta = os.path.join(adresar, jmeno)
        puvodni += os.path.getsize(cesta)
        im = Image.open(cesta)
        if im.mode not in ('RGB', 'L'):
            im = im.convert('RGB')
        if max(im.size) > hrana:
            im.thumbnail((hrana, hrana), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, 'JPEG', quality=kvalita, optimize=True, progressive=True)
        b = buf.getvalue()
        nove += len(b)
        ven[jmeno] = 'data:image/jpeg;base64,' + base64.b64encode(b).decode('ascii')
    return ven, puvodni, nove


def zabal(okruh_id, hrana=700, kvalita=78):
    zdroj = os.path.join(ROOT, 'okruh', okruh_id)
    if not os.path.isdir(zdroj):
        raise SystemExit('okruh %s neexistuje — nejdřív spusťte stavba.py' % okruh_id)
    data = json.load(io.open(os.path.join(zdroj, 'data.json'), encoding='utf-8'))
    html = io.open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()

    print('  vkládám fotografie…')
    # náhledy se do offline verze nevkládají — prohlížeč si velké fotky zmenší sám
    # a soubor tím zůstane o pětinu menší
    foto, p1, n1 = vloz(os.path.join(zdroj, 'foto'), hrana, kvalita)
    p2 = n2 = 0

    blok = ('<script>\n'
            'window.IMGS = ' + json.dumps(foto, ensure_ascii=False, separators=(',', ':')) + ';\n'
            'window.DATA = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
            '</script>')

    # zavaděč nahradíme přímým spuštěním nad vloženými daty
    znacka = '<script>\nwindow.spustAplikaci = function(D, okruhId){'
    if znacka not in html:
        raise SystemExit('index.html nemá očekávaný tvar — upravte pack.py')
    html = html.replace(znacka, blok + '\n' + znacka, 1)
    html, kolik = re.subn(r'if \(!kam\)\{ rozcestnik\(\); \}\n else \{.*?\n\}\n\}\)\(\);'.replace(' else', 'else'),
                          'window.spustAplikaci(window.DATA, %s);\n})();' % json.dumps(okruh_id),
                          html, count=1, flags=re.S)
    if not kolik:
        raise SystemExit('v index.html se nepodařilo najít zavaděč — upravte pack.py')
    # tlačítko „Jiný okruh“ v offline verzi nikam nevede
    html = html.replace('<div class="zpet"><button class="ghost" id="jinyOkruh">← Jiný okruh</button></div>',
                        '<div class="zpet" hidden><button class="ghost" id="jinyOkruh"></button></div>')

    # manifest, ikony a service worker patří jen na web — v jediném souboru
    # nemají co načítat a přes file:// by jen hlásily chybu
    for radek in ('<link rel="manifest" href="manifest.json">\n',
                  '<link rel="apple-touch-icon" href="ikony/apple-touch-icon.png">\n',
                  '<link rel="icon" href="ikony/favicon-32.png" sizes="32x32" type="image/png">\n'):
        html = html.replace(radek, '')
    html, _ = re.subn(r"/\* Service worker.*?\n\}\n", '', html, count=1, flags=re.S)

    os.makedirs(os.path.join(ROOT, 'offline'), exist_ok=True)
    cil = os.path.join(ROOT, 'offline', 'Dendrologie-%s.html' % okruh_id)
    io.open(cil, 'w', encoding='utf-8').write(html)
    print('hotovo: %s' % cil)
    print('  fotografií: %d   v okruhu %.1f MB → po zmenšení %.1f MB   soubor %.1f MB'
          % (len(foto), (p1 + p2) / 1e6, (n1 + n2) / 1e6, os.path.getsize(cil) / 1e6))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    zabal(sys.argv[1],
          int(sys.argv[2]) if len(sys.argv) > 2 else 700,
          int(sys.argv[3]) if len(sys.argv) > 3 else 78)
