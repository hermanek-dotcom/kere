# -*- coding: utf-8 -*-
"""Sestaví jeden tematický okruh: data.json + fotografie ve dvou velikostech.

    python skripty/stavba.py <id-okruhu>

Vstupem jsou ruční tabulky v rucne/<id>/ (viz rucne/README.md) a zdrojová
prezentace, na kterou ukazuje rucne/<id>/okruh.json. Výstupem je okruh/<id>/.
Všechno ostatní — popis, zvýrazněné znaky, přiřazení fotek ke snímkům —
se odvozuje z prezentace, takže opravy obsahu patří do tabulek, ne do výstupu.
"""
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pptx
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FOTO_HRANA, FOTO_KVALITA = 900, 80
NAHLED_HRANA, NAHLED_KVALITA = 320, 72

# příznaky, které vyřazují snímek z otázek (ve zpětné vazbě se pořád ukáže)
NEPOUZITELNE = {'nazev', 'screenshot', 'kresba', 'mapa', 'herbar', 'overit', 'dvojice'}

# typy, které aplikace umí pojmenovat (TYP_CZ v index.html); překlep se jinak
# projeví až tím, že se fotka nedá filtrovat a popisek zůstane bez diakritiky
ZNAME_TYPY = {'habitus', 'vetev', 'vetev-lic', 'vetev-rub', 'pupen', 'list', 'list-lic',
              'list-rub', 'list-lic-rub', 'kvet', 'plod', 'siska', 'semeno',
              'kura', 'stanoviste', 'vysadba', 'srovnani', 'poskozeni',
              'screenshot', 'mapa', 'kresba', 'neurceno'}


# ---------------------------------------------------------------- tabulky --
def tsv(cesta, povinne=True):
    """Načte TSV s hlavičkou na prvním řádku. Řádky od # se ignorují."""
    if not os.path.exists(cesta):
        if povinne:
            raise SystemExit('chybí tabulka %s' % cesta)
        return []
    radky = []
    with io.open(cesta, encoding='utf-8') as f:
        hlavicka = None
        for radek in f:
            radek = radek.rstrip('\n').rstrip('\r')
            if not radek.strip() or radek.lstrip().startswith('#'):
                continue
            pole = radek.split('\t')
            if hlavicka is None:
                hlavicka = [p.strip() for p in pole]
                continue
            pole += [''] * (len(hlavicka) - len(pole))
            radky.append(dict(zip(hlavicka, [p.strip() for p in pole])))
    return radky


def diagnostika(text):
    """Úseky, které autor prezentace zakončil vykřičníkem = zvýrazněný znak."""
    ven = []
    for m in re.finditer(r'[^;,/!|]{3,120}!', text):
        frag = m.group(0).strip(' ,;/|')
        if frag:
            ven.append(frag)
    return ven


# ----------------------------------------------------------------- obrázky --
def uloz_obrazek(bajty, cil, hrana, kvalita):
    im = Image.open(io.BytesIO(bajty))
    if im.mode not in ('RGB', 'L'):
        im = im.convert('RGB')
    if max(im.size) > hrana:
        im.thumbnail((hrana, hrana), Image.LANCZOS)
    im.save(cil, 'JPEG', quality=kvalita, optimize=True, progressive=True)
    return im.size


# ------------------------------------------------------------------ stavba --
def sestav(okruh_id):
    rucne = os.path.join(ROOT, 'rucne', okruh_id)
    meta = json.load(io.open(os.path.join(rucne, 'okruh.json'), encoding='utf-8'))
    zdroj = meta['pptx']
    if not os.path.isabs(zdroj):
        zdroj = os.path.join(ROOT, zdroj)
    if not os.path.exists(zdroj):
        raise SystemExit('nenalezena prezentace %s' % zdroj)

    snimky = {s['snimek']: s for s in pptx.snimky(zdroj)}

    # jeden snímek může patřit víc taxonům (např. srovnání dvou podobných druhů);
    # v tabulce se zapíšou oddělené středníkem, první z nich "vlastní" fotografie
    role = {}
    for r in tsv(os.path.join(rucne, 'snimky.tsv')):
        role[int(r['snimek'])] = ([t for t in r['taxon'].split(';') if t], r['role'])

    popisy = {}
    for r in tsv(os.path.join(rucne, 'taxony.tsv')):
        popisy[r['id']] = r

    typy = {}
    for r in tsv(os.path.join(rucne, 'fotky.tsv'), povinne=False):
        typy[int(r['poradi'])] = r

    # --- taxony -----------------------------------------------------------
    taxony, poradi_v_okruhu = {}, 0
    for n in sorted(snimky):
        if n not in role:
            continue
        tidy, jak = role[n]
        if jak in ('titul', 'uvod', 'klic', 'preskocit'):
            continue
        text = pptx.text_snimku(snimky[n])
        for tid in tidy:
            if tid.startswith('__'):
                continue
            zdroj_t = popisy.get(tid)
            if zdroj_t is None:
                raise SystemExit('snímek %d ukazuje na taxon "%s", který není v taxony.tsv'
                                 % (n, tid))
            t = taxony.get(tid)
            if t is None:
                poradi_v_okruhu += 1
                t = taxony[tid] = {
                    'id': tid,
                    'lat': zdroj_t['latinsky'],
                    'cz': zdroj_t.get('cesky') or '',
                    'rod': zdroj_t['latinsky'].split()[0],
                    'celed': zdroj_t.get('celed') or '',
                    'uroven': zdroj_t.get('uroven') or 'druh',
                    'popis': '',
                    'doplnky': [],
                    'diag': [],
                    'etym': zdroj_t.get('etymologie') or None,
                    'obr': [],
                }
            if jak == 'hlavni' and not t['popis']:
                t['popis'] = text
            elif jak != 'hlavni':
                t['doplnky'].append(text)
            for d in diagnostika(text):
                if d not in t['diag']:
                    t['diag'].append(d)

    # --- fotografie -------------------------------------------------------
    foto_dir = os.path.join(ROOT, 'okruh', okruh_id, 'foto')
    nahled_dir = os.path.join(ROOT, 'okruh', okruh_id, 'nahled')
    os.makedirs(foto_dir, exist_ok=True)
    os.makedirs(nahled_dir, exist_ok=True)
    for d in (foto_dir, nahled_dir):
        for f in os.listdir(d):
            os.remove(os.path.join(d, f))

    citac, manifest, poradi = {}, [], 0
    puvodni = velke = male = 0
    for n in sorted(snimky):
        if n not in role:
            continue
        tidy, jak = role[n]
        tid = tidy[0] if tidy else '__'
        for zdrojovy in snimky[n]['obrazky']:
            poradi += 1
            info = typy.get(poradi, {})
            typ = info.get('typ') or 'neurceno'
            priznaky = [p for p in (info.get('priznaky') or '').split(';') if p]
            tyka_se = [x for x in (info.get('tyka_se') or '').split(';') if x] or [tid]
            # soubor se jmenuje podle taxonu, na jehož snímku fotka je — pokud ji
            # ale fotky.tsv výslovně přiřadí jinam, rozhoduje to přiřazení
            zaklad = tyka_se[0] if (tid.startswith('__') or info.get('tyka_se')) else tid
            citac[zaklad] = citac.get(zaklad, 0) + 1
            jmeno = '%s_%02d.jpg' % (zaklad, citac[zaklad])
            bajty = pptx.medium(zdroj, zdrojovy)
            puvodni += len(bajty)
            uloz_obrazek(bajty, os.path.join(foto_dir, jmeno), FOTO_HRANA, FOTO_KVALITA)
            uloz_obrazek(bajty, os.path.join(nahled_dir, jmeno), NAHLED_HRANA, NAHLED_KVALITA)
            velke += os.path.getsize(os.path.join(foto_dir, jmeno))
            male += os.path.getsize(os.path.join(nahled_dir, jmeno))
            # z otázek jsou venku snímky, které odpověď prozrazují (napsané jméno,
            # snímek obrazovky), kresby a mapy místo fotografií a vše neověřené
            pro_kviz = (not ((set(priznaky) | {typ}) & NEPOUZITELNE)) and typ != 'neurceno'
            manifest.append({'soubor': jmeno, 'poradi': poradi, 'snimek': n,
                             'zdroj_v_pptx': zdrojovy, 'typ': typ,
                             'priznaky': priznaky, 'tyka_se': tyka_se,
                             'pro_kviz': pro_kviz})
            for t in tyka_se:
                if t in taxony:
                    taxony[t]['obr'].append({'s': jmeno, 't': typ, 'q': pro_kviz})

    # --- fotografie mimo prezentaci ---------------------------------------
    # rucne/<okruh>/vlastni.tsv + složka vlastni/ ; sloupce:
    #   soubor, taxon, typ, priznaky, poznamka, zdroj
    vlastni_dir = os.path.join(rucne, 'vlastni')
    zdroje = []
    for r in tsv(os.path.join(rucne, 'vlastni.tsv'), povinne=False):
        tid = r['taxon']
        if tid not in taxony:
            print('  pozor: vlastní fotka ukazuje na taxon mimo okruh:', tid)
            continue
        cesta = os.path.join(vlastni_dir, r['soubor'])
        if not os.path.exists(cesta):
            raise SystemExit('chybí soubor %s' % cesta)
        poradi += 1
        typ = r.get('typ') or 'neurceno'
        priznaky = [x for x in (r.get('priznaky') or '').split(';') if x]
        citac[tid] = citac.get(tid, 0) + 1
        jmeno = '%s_%02d.jpg' % (tid, citac[tid])
        bajty = io.open(cesta, 'rb').read()
        puvodni += len(bajty)
        uloz_obrazek(bajty, os.path.join(foto_dir, jmeno), FOTO_HRANA, FOTO_KVALITA)
        uloz_obrazek(bajty, os.path.join(nahled_dir, jmeno), NAHLED_HRANA, NAHLED_KVALITA)
        velke += os.path.getsize(os.path.join(foto_dir, jmeno))
        male += os.path.getsize(os.path.join(nahled_dir, jmeno))
        pro_kviz = (not ((set(priznaky) | {typ}) & NEPOUZITELNE)) and typ != 'neurceno'
        manifest.append({'soubor': jmeno, 'poradi': poradi, 'snimek': None,
                         'zdroj_v_pptx': None, 'typ': typ, 'priznaky': priznaky,
                         'tyka_se': [tid], 'pro_kviz': pro_kviz,
                         'zdroj': r.get('zdroj') or ''})
        taxony[tid]['obr'].append({'s': jmeno, 't': typ, 'q': pro_kviz})
        if r.get('zdroj') and r['zdroj'] not in zdroje:
            zdroje.append(r['zdroj'])

    # --- záměnové páry ----------------------------------------------------
    zameny = []
    for r in tsv(os.path.join(rucne, 'zameny.tsv'), povinne=False):
        if r['a'] in taxony and r['b'] in taxony:
            zameny.append({'a': r['a'], 'b': r['b'], 'rozdil': r['rozdil']})
        else:
            print('  pozor: záměnová dvojice mimo okruh:', r['a'], '×', r['b'])

    # --- zápis ------------------------------------------------------------
    s_fotkou = [t for t in taxony.values() if any(o['q'] for o in t['obr'])]
    data = {
        'okruh': okruh_id,
        'nazev': meta['nazev'],
        'zdroj': meta.get('zdroj', ''),
        'taxony': list(taxony.values()),
        'zameny': zameny,
        'zdroje': zdroje,
    }
    cil = os.path.join(ROOT, 'okruh', okruh_id)
    with io.open(os.path.join(cil, 'data.json'), 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    with io.open(os.path.join(cil, 'fotky.json'), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)

    print('okruh %s' % okruh_id)
    print('  taxonů: %d  (s použitelnou fotkou: %d)' % (len(taxony), len(s_fotkou)))
    print('  fotografií: %d   v prezentaci %.1f MB → foto %.1f MB + náhledy %.1f MB'
          % (len(manifest), puvodni / 1e6, velke / 1e6, male / 1e6))
    print('  data.json: %.0f kB' % (os.path.getsize(os.path.join(cil, 'data.json')) / 1024))
    bez = [t['lat'] for t in taxony.values() if not any(o['q'] for o in t['obr'])]
    if bez:
        print('  bez použitelné fotografie: %s' % ', '.join(bez))
    nezname = sorted({m['typ'] for m in manifest} - ZNAME_TYPY)
    if nezname:
        print('  POZOR: neznámý typ fotky (překlep?):', ', '.join(nezname))
    neurcene = [m['poradi'] for m in manifest if m['typ'] == 'neurceno']
    if neurcene:
        print('  fotek bez určeného typu (nebudou v otázkách): %d' % len(neurcene))
    return data


def zapis_rejstrik():
    """Projde okruh/*/data.json a sestaví okruhy.json pro rozcestník."""
    ven = []
    adr = os.path.join(ROOT, 'okruh')
    for okruh_id in sorted(os.listdir(adr)):
        p = os.path.join(adr, okruh_id, 'data.json')
        if not os.path.exists(p):
            continue
        d = json.load(io.open(p, encoding='utf-8'))
        kviz = [t for t in d['taxony'] if any(o['q'] for o in t['obr'])]
        fotek = len({o['s'] for t in d['taxony'] for o in t['obr']})
        poradi = 99
        meta_p = os.path.join(ROOT, 'rucne', okruh_id, 'okruh.json')
        popis = ''
        if os.path.exists(meta_p):
            meta = json.load(io.open(meta_p, encoding='utf-8'))
            poradi = meta.get('poradi', 99)
            popis = meta.get('popis', '')
        ven.append({'id': okruh_id, 'nazev': d['nazev'], 'popis': popis,
                    'taxonu': len(kviz), 'fotek': fotek, 'poradi': poradi})
    ven.sort(key=lambda x: (x['poradi'], x['nazev']))
    with io.open(os.path.join(ROOT, 'okruhy.json'), 'w', encoding='utf-8') as f:
        json.dump(ven, f, ensure_ascii=False, indent=1)
    print('okruhy.json: %d okruhů' % len(ven))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for okruh_id in sys.argv[1:]:
        sestav(okruh_id)
    zapis_rejstrik()
