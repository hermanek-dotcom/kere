# -*- coding: utf-8 -*-
"""Čtení .pptx — společné pro všechny tematické okruhy.

Prezentace je ZIP s XML uvnitř; nic se nerozbaluje na disk.
Vrací pro každý snímek jeho text po blocích a názvy obrázků v pořadí,
v jakém jsou na snímku umístěné.
"""
import posixpath
import re
import zipfile
import xml.etree.ElementTree as ET

A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
P = '{http://schemas.openxmlformats.org/presentationml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'


def snimky(cesta):
    """[{'snimek': 1, 'bloky': [[radek, ...], ...], 'obrazky': ['image1.jpeg', ...]}, ...]"""
    with zipfile.ZipFile(cesta) as z:
        jmena = [n for n in z.namelist() if re.match(r'ppt/slides/slide\d+\.xml$', n)]
        jmena.sort(key=lambda n: int(re.search(r'(\d+)\.xml$', n).group(1)))
        ven = []
        for n in jmena:
            cis = int(re.search(r'(\d+)\.xml$', n).group(1))
            koren = ET.fromstring(z.read(n))
            bloky = []
            for sp in koren.iter(P + 'sp'):
                buf = []
                for para in sp.iter(A + 'p'):
                    radek = ''.join(x.text or '' for x in para.iter(A + 't'))
                    if radek.strip():
                        buf.append(radek.strip())
                if buf:
                    bloky.append(buf)
            obr = []
            try:
                rr = ET.fromstring(z.read('ppt/slides/_rels/slide%d.xml.rels' % cis))
                mapa = {e.get('Id'): e.get('Target') for e in rr}
                for pic in koren.iter(P + 'pic'):
                    for bl in pic.iter(A + 'blip'):
                        t = mapa.get(bl.get(R + 'embed'))
                        if t:
                            obr.append(posixpath.basename(t))
            except KeyError:
                pass
            ven.append({'snimek': cis, 'bloky': bloky, 'obrazky': obr})
    return ven


def medium(cesta, jmeno):
    """Bajty jednoho obrázku z ppt/media/."""
    with zipfile.ZipFile(cesta) as z:
        return z.read('ppt/media/' + jmeno)


def text_snimku(s):
    """Všechen text snímku na jednom řádku — pro hledání názvů."""
    return ' / '.join(' / '.join(b) for b in s['bloky'])
