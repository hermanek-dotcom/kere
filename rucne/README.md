# Ruční tabulky

Tady je všechno, co nejde odvodit z prezentace: které snímky patří kterému
taxonu, české názvy, čeledi, etymologie, typ každé fotografie a záměnové
dvojice. **Opravy obsahu patří sem**, ne do `okruh/<id>/data.json` — ten se
při každém sestavení přepíše.

Soubory jsou tabulátorem oddělené (TSV), takže se dají otevřít v Excelu
(Data → Načíst z textu, oddělovač tabulátor, kódování UTF-8). Řádek začínající
`#` se přeskočí.

## okruh.json

```json
{
 "nazev": "Opadavé keře s ozdobnými plody a liány",
 "popis": "Krátká věta na rozcestník.",
 "pptx": "../Opad_keře_plody_liany.pptx",
 "zdroj": "Celá citace zdroje, ukáže se dole v aplikaci",
 "poradi": 2
}
```

## snimky.tsv — `snimek · taxon · role`

Jeden řádek na snímek prezentace.

| role | co to znamená |
|---|---|
| `hlavni` | snímek, ze kterého se vezme popis taxonu |
| `doplnek` | další snímek téhož taxonu (detaily, kultivary) |
| `uvod` | úvodní text k rodu, nepatří žádnému taxonu |
| `klic` | určovací klíč |
| `titul`, `preskocit` | titulní snímek, zdroje |

Když jeden snímek srovnává dva taxony, zapíšou se oba oddělené středníkem:
`cotoneaster-integerrimus;cotoneaster-melanocarpus`. Popis dostanou oba,
fotografie připadnou prvnímu — pokud je `fotky.tsv` nepřiřadí jinam.

Identifikátory taxonů si volíte sami; osvědčilo se `rod-druh` malými písmeny
bez diakritiky. Pseudo-identifikátory pro snímky bez taxonu začínají `__`.

## taxony.tsv — `id · latinsky · cesky · uroven · celed · etymologie · latinsky_v_prezentaci`

`uroven` je `druh`, `hybrid`, `varieta`, `kultivar` nebo `skupina`. Všechno
kromě `druh` se ve výchozím nastavení aplikace počítá pod mateřský druh —
aplikace ho pozná podle shody začátku latinského jména.

`latinsky_v_prezentaci` vyplňte jen tam, kde se jméno v aplikaci liší od toho
v prezentaci (překlep, taxonomická změna, poddruh navíc). Slouží ke kontrole.

## fotky.tsv — `poradi · typ · priznaky · tyka_se · poznamka`

`poradi` je pořadí fotografie napříč celým okruhem, tak jak je očísluje
`skripty/archy.py`. Podklad pro vyplnění jsou kontaktní archy:

```
python skripty/archy.py <id>
```

`typ`: `habitus`, `vetev`, `list`, `list-lic`, `list-rub`, `list-lic-rub`,
`kvet`, `plod`, `stanoviste`, `vysadba`, `srovnani`, `poskozeni`, `mapa`,
`kresba`, `screenshot`. Podle typu funguje v aplikaci filtr „jaké fotografie“.

`priznaky` (středníkem oddělené) vyřazují snímek z otázek, ale ve zpětné vazbě
se pořád ukáže: `nazev` (v obraze je napsané jméno), `screenshot`, `kresba`,
`mapa`, `herbar`, `overit` (nejste si jistý, co na snímku je).
`vodoznak` je jen poznámka, snímek vyřazený není.

`tyka_se` přiřadí fotografii jinému taxonu, než kterému patří snímek —
nebo víc taxonům najednou (středníkem). Určuje zároveň jméno souboru.

## zameny.tsv — `a · b · rozdil`

Dvojice, které se pletou. `rozdil` je text, který student uvidí ve zpětné
vazbě a ve cvičení „Rozlišovací souboje“. Píšou se oba taxony najednou,
ať je zřejmé, čím se liší: *„A má …, B má …“*.

## Po každé změně

```
python skripty/stavba.py <id>
```

Skript vypíše, kolik taxonů zůstalo bez použitelné fotografie a kolik
fotografií nemá určený typ — obojí je dobré číst jako seznam zbývající práce.
