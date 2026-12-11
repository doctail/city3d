# New York: Long "camera alta + zoom sulle schede" e Short estraibili (11/12/2026)
Idea: Nodum `CH Ledger of Cities/IDEA Diorama Pocket 2026-12-11`. Camera provata dal proprietario (test 22 s, "movimento ok"): `tools/diorama_test/`.
Numeri misurati da `cities/nyc/story.json` e `regia.txt` [Certain]; il resto e' etichettato.

## Perche' il Long attuale da' mal di mare [Certain]
`regia.txt`: 15 tappe in hover = 98 s, voli = 425,7 s. Il **81% del video la camera vola**, anni a 1,8/s (mediana), picchi 11,8/s.

## Long nuovo (stessi dati, nuova regia)
- **Camera alta** a quota fissa, yaw lento costante (~0,9 gradi/s, provato), anni che scorrono, citta' che cresce. Niente voli.
- **Scheda con monumento** (25 landmark con fasi nel `story.json`): zoom esponenziale (3 s) -> hover 5-8 s con anni della citta' FERMI e monumento che si costruisce con le SUE fasi (`phases` y->y1) -> zoom fuori (3 s) -> anni riprendono.
- **Schede senza monumento** (52 schede in tutto): solo cartello sulla camera alta, nessuno zoom.
- Stima durata [Likely]: ~25 zoom x ~13 s = ~5,5 min + scorrimento ~4 min = 9-10 min, come oggi.

## Cosa manca nel kit [Likely, da verificare nel codice]
1. `regia.camera = "orbit_high"` in `kit/regia_kit.py` (oggi cuts|continuous|drone).
2. Anno locale del landmark durante l'hover (oggi il landmark segue l'anno globale; qui anno citta' fermo, anno monumento che corre). Test fatto solo in 2D (`dio_big.py`, parametro `Ylm`).
3. Zoom esponenziale e uscita; QA di regia aggiornato (voli ~0 s).
4. Modelli veri dei monumenti: oggi sono preset generici (`skyscraper`, `church`...). Qualita' `conf: high` solo per Chrysler, Empire State, One WTC, St. Patrick, St. Paul. Gli altri sono medium/low: da modellare/verificare uno a uno.

## Short estraibili: ~23 candidati (9:16, 20-30 s)
- **Monumenti che crescono (13 landmark + 4 ponti = 17)**: Empire State 1930-31, Chrysler 1929-30, Statua della Liberta' 1884-87, Flatiron 1902-03, Woolworth 1910-13, Grand Central 1903-13, **Penn Station costruita 1904-11 e demolita 1963-66**, One WTC 2006-13, St. Patrick 1859-89, Trinity 1840-46, Castle Clinton 1808-11, Yankee Stadium 1922-23 (demolito 2008-10), Twin Towers 1968-72 (demolite 2001: tema sensibile, decide il proprietario); ponti Brooklyn, Williamsburg, Queensboro, Manhattan (in `BRIDGES.md`, da verificare se modellati).
- **Eventi (2-3)**: Grande Incendio 1776, Grande Incendio 1835 (fx fuoco gia' presente); Triangle fire solo con cautela.
- **Citta' intera (3)**: "417 YEARS IN 30 SECONDS" (`short_tag` gia' nello story), corsa dei grattacieli 1902-1931, "edifici perduti" (Penn Station, Yankee Stadium, Twin Towers).
- **Terra (1)**: "Manhattan cresce" (8 gradini di riempimento est/ovest gia' nei dati).
- Primo lotto consigliato (8): Empire State, Chrysler, Penn Station, Statua della Liberta', One WTC, Manhattan cresce, corsa grattacieli, 417 anni.

## Costo [NON misurato per questo stile]
- Render Long su pod: la stima NYC attuale e' ~8-9 h (GO_POD.md, misura locale x2, non del pod). Il nuovo Long va ri-reso.
- Short: `build_render.py --crop` esiste (ritaglio per area): uno Short su 300 m dovrebbe costare molto meno di un fotogramma di citta' intera [Guessing: non misurato].
- Nessun pod senza GO scritto (CLAUDE.md).

## Passi proposti (un agente alla volta)
1. Test locale di UN monumento vero (Empire State, conf high) con zoom + costruzione in 9:16, CPU, `--crop`: misura tempo per fotogramma.
2. Se regge: `orbit_high` + anno locale nel kit, QA di regia.
3. Poi Long NYC v2 e primo lotto di Short.
4. Dopo NYC, stessa regia per le citta' europee (Parigi ha gia' le fasi di Notre-Dame).

## Stato 11/12/2026 sera: monumenti da modello 3D pubblico (Empire State fatto)
- Fonte: modello 3D NYC OTI 2014 (NYC Open Data `tnru-abg2`, CityGML `DA_WISE_GML.zip`, 20 aree; l'area 12 = Manhattan centrale: Empire State, Chrysler, One WTC, Grand Central, Flatiron, Woolworth). Edifici demoliti prima del 2014 (Penn Station, Twin Towers, Yankee 1923) NON ci sono.
- Procedura per ogni monumento (minuti): `tools/citygml_extract.py` (estrae l'area da un GML via lettura a range) -> `tools/nyc3d_profile.py` (fette da 3 m in metri locali) -> `cities/nyc/models/<nome>_profile.json` -> story `kind: profile_stack`, `params.file`.
- Facciata: `build_render.city_mat` riconosce alpha 0.8 (`A_DECO`) = colonne di finestre strette tra pilastri, ombra sui pilastri, marcapiani. Vale per tutti i grattacieli art deco (Chrysler, ecc.). Solo alpha 0.8: le altre citta' non cambiano.
- Misurato in locale (CPU, 540x960, 12 campioni): ~10 s a fotogramma con facciata nuova; ~2-5 min di setup scena.
- Da fare: anno separato del monumento, camera alta rotante, estrazione Chrysler/One WTC/Grand Central/Flatiron/Woolworth, modelli a parte per i demoliti.
