# Dendrologie — poznávání dřevin

Výuková aplikace k dendrologickým prezentacím pro VOŠ, ČZA Mělník.
Cvičí dvě věci: **poznání dřeviny z fotografie** a **její latinský název**.

Jedna aplikace, víc tematických okruhů. Na úvodní obrazovce se vybere okruh,
každý má vlastní data i vlastní plán opakování.

| Okruh | Taxonů | Fotografií | Zdroj |
|---|---|---|---|
| Stálezelené keře listnaté | 55 | 152 | Bety-keře.pptx |
| Opadavé keře s ozdobnými plody a liány | 67 | 149 | Opad_keře_plody_liany.pptx |

## Jak to je složené

```
index.html              celá aplikace (37 kB) — rozcestník i cvičení
okruhy.json             seznam okruhů pro rozcestník
okruh/<id>/data.json    taxony okruhu (~50 kB)
okruh/<id>/foto/        fotografie k otázkám, delší hrana 900 px
okruh/<id>/nahled/      tytéž fotografie na 320 px pro zpětnou vazbu
rucne/<id>/*.tsv        ruční tabulky — jediné místo, kam se zapisují opravy
skripty/                nástroje, kterými se okruh sestaví z .pptx
offline/                jednosouborové verze ke stažení
```

**Fotografie se stahují po jedné, až když na ně dojde.** Proto je start
aplikace rychlý i na mobilních datech: úvodní obrazovka je pár desítek kilobajtů,
kolo o dvaceti otázkách stáhne kolem 2,7 MB a podruhé už skoro nic, protože
prohlížeč si fotky nechává. Pro srovnání, jednosouborová offline verze stáhne
13–14 MB dřív, než student odpoví na první otázku.

Velká fotka jde do otázky, malý náhled do zpětné vazby — náhledy jsou asi
osmina velikosti, a protože se jich po každé odpovědi ukazuje několik, je to
druhá polovina úspory.

## Přidání dalšího okruhu

Postup je v [rucne/README.md](rucne/README.md). Ve zkratce: prezentace se dá
vedle složky, založí se `rucne/<id>/` se čtyřmi tabulkami a spustí se

```
python skripty/stavba.py <id>
```

## Offline verze

```
python skripty/pack.py <id>
```

Vyrobí v `offline/` jeden .html soubor se vším uvnitř (13–14 MB), který funguje
po dvojkliku bez internetu a bez Pythonu. Hodí se na poslání e-mailem nebo na
flash disk. Python je potřeba jen při sestavování, ne u toho, komu soubor pošlete.

## Co se ukládá

Postup (plán opakování podle algoritmu SM-2) se ukládá do prohlížeče
v `localStorage`, zvlášť pro každý okruh. Zůstává tedy na jednom počítači
a v jednom prohlížeči, nepřenáší se mezi zařízeními a vyučující do něj nevidí.

## Původ fotografií

Fotografie pocházejí ze zdrojových prezentací. Část z nich je převzatá z cizích
webů a nese vodoznaky (LuontoPortti, JungleDragon, flora.upol.cz, havlis.cz,
Bruns, Plant Select a další). Pro výuku uvnitř školy je to běžná praxe;
před širším zveřejněním je potřeba to vyřešit.

Zdroje uvedené v prezentacích: [POWO](https://powo.science.kew.org/),
[botany.cz](https://botany.cz), [Pladias](https://pladias.cz),
[Trees and Shrubs Online](https://www.treesandshrubsonline.org),
[databáze dendrologie](http://databaze.dendrologie.cz/),
[RHS](https://www.rhs.org.uk/).
