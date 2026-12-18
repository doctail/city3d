# Rotterdam: monumenti (profile_stack)

Generazione: `python tools/rotterdam_profiles.py [nome...] [--check]` -> `cities/rotterdam/models/<nome>.json` + `models/_check/<nome>.png`.
Sistema locale: origine lat 51.9221, lon 4.4795 (metri, x est, y nord). Footprint e altezze da `data_rotterdam_osm/*.json.gz` (OSM reale) e 3DBAG (`data_rotterdam_src/buildings.json.gz`); acqua da `land.json.gz`. Etichette: [Certain] dato reale, [Likely] dedotto da fonti, [Guessing] stima.
Controllo acqua R16 (mio check semplificato su land.json, senza `land_close`): tutti 0 m2, tranne maastoren 69 m2 (2,5% del footprint, sotto soglia 150 m2); ponti `water_ok`. `kit.monument_water` ufficiale NON eseguito (serve la story).

| file | h (m) | anno e fasi (y -> y1) | fonti / note | conf |
|---|---|---|---|---|
| erasmusbrug | 139 | 1990.0 -> 1996.5 (opened 1996) | asse OSM way 45664765/45662382/315069710 [Certain]; 802 m, campata 284 m, pilone 139 m (wikipedia) [Certain]; pilone sulla sponda nord e posizione stralli [Likely]; ponte levatoio sud [Likely] | medium |
| hef | 46.5 | 1925.0 -> 1927.6 | OSM r6679897 h 46,5; asse way 450218390/393; Koningshavenbrug 1927, dismessa 1993 [Certain]; campata 58 m e dettagli a traliccio [Likely] | medium |
| euromast | 185 | torre 1958.5 -> 1960.4 (gruppi found, base, shaft, nest); antenna `mast` 1960.2 -> 1960.4 con d=1970.3; Space Tower 1969.5 -> 1970.8 (gruppo space) | centro da 3DBAG cerchio r 15 m (-885,-1846); 101 m e 185 m wikipedia [Certain]; geometria interna [Likely] | medium |
| markthal | 40.6 | 2009.5 -> 2014.5 | OSM w437982193 (8269 m2), 120x70x40 [Certain]; arco con pareti vetrate [Certain], colori [Guessing] | medium |
| kubuswoningen | 18.4 | 1982.0 -> 1984.8 | Piet Blom, 1977-1984 [Certain]; cubi su vertice, pilastro esagonale [Certain]; numero cubi 38 [Likely]; posizioni a coppie lungo la spina + braccio sud [Guessing] | medium |
| derotterdam | 151.5 | 2009.5 -> 2013.4 | OSM w244022370 h 151,3; 3DBAG 3 torri 145-147 m + basamento 28 m [Certain]; sfalsamento verticale delle torri non modellato [Likely]; colori [Guessing] | medium |
| maastoren | 169 | 2006.8 -> 2009.8 | OSM w84465867 h 169; 3DBAG 105/158/165 m [Certain]; il task dice 2009 (BAG/OSM 2011) [Likely] | medium |
| vannelle | 37.3 | 1926.0 -> 1931.0 | OSM w54087035 (14817 m2), 3DBAG 9-37 m [Certain]; vetro con solai bianchi ogni 4,2 m [Likely]; torri/ponti tra i volumi [Guessing] | medium |
| stadhuis | 70 | 1914.0 -> 1920.5 | 3DBAG blocco 8171 m2 h 26,6 e torre 69,9 m [Certain]; mansarda grigia, rame verde [Likely] | medium |
| laurenskerk | 62.2 | gruppi found/body/tower 1449 -> 1525; tetti vecchi `roof`+`troof` 1500 -> 1525 con d=1940.37 (bombardamento 14 mag 1940); `roof2`+`tower2` 1952 -> 1968 | OSM r3419078 (3996 m2); quote 3DBAG 17,5/22,5/31,3/62,2 m [Certain]; fasi 1449-1525/1940/1952-68 (wikipedia) [Certain]; origine della torre ovest [Guessing] | medium |
| centraal | 33 | vecchia stazione (gruppo old) 1954.0 -> 1957.5 con d=2007.0; nuova stazione 2008.5 -> 2014.2 (found, hall, hallroof, conc, concroof, canopy) | OSM w469665150/w222027439/w385454277; 3DBAG 2013 [Certain]; forma nuova stazione [Likely]; vecchio edificio 1957 [Guessing] | medium |
| witte_huis | 43 | 1897.0 -> 1898.6 | OSM w54078027 h 43, 12 livelli [Certain]; 21x21 m [Certain]; rivestimento e torrette [Likely] | medium |
| hotelnewyork | 40 | 1901.0 -> 1903.5 | OSM n2790953172; 3DBAG 1939 m2 h 19,9 anno 1900 [Certain]; torre d'angolo e tetti [Guessing] | low |
| delfshaven | 24.9 | 1417.0 -> 1425.0 | Oude Kerk / Pelgrimvaderskerk; 3DBAG navata 14,8 m, torre 20,9 m [Certain]; dettagli [Guessing] | low |

## Wiring (da fare nella story, come `cities/parigi/orbit/wire_monuments.py`)
Per ogni monumento: `kind: profile_stack`, `at: [lat, lon]` = campo `at` del JSON, `footprint: auto`, `params.file: models/<nome>.json`, `phases` = campo `phases` del JSON, `conf` = campo `conf`. Il JSON contiene anche `at_xy`, `src`, `note`.
- Ponti `erasmusbrug` e `hef`: `water_ok: true` (nel JSON). Asse ruotato dal campo `ang`.
- `laurenskerk`: le fasi con `d` fanno sparire i vecchi tetti nel 1940.37; mura e torre restano come rovina.
- `centraal`: la vecchia stazione sparisce nel 2007.0 prima della nuova.
- Mancano (non richiesti): Montevideo `w26545811`, Cruise Terminal `w54098219`, Willemsbrug, Delftse Poort `w54083920`.

## Debolezze note
- Nessun render Blender (bpy assente): solo controlli 2D (pianta + due viste) in `models/_check/`.
- Kubuswoningen: posizioni dei cubi non agganciate ai centri esagonali reali.
- De Rotterdam: tre volumi quasi alla stessa quota, manca lo sfalsamento verticale caratteristico.
- Hotel New York, Delfshaven, Centraal (vecchia stazione): dettagli stimati.

## Wiring fatto (18/12/2026)
`python3 cities/rotterdam/orbit/wire_monuments.py` (idempotente) collega i 14 modelli (at, phases, conf, water_ok dal JSON; 'Delfshaven Old Church' aggiunto alla story) e allinea soste/schede (lm_y0/lm_y1) alle fasi. Poi `python3 -m kit.landmarks_kit build rotterdam data_rotterdam` e `PYTHONPATH=. python3 cities/rotterdam/orbit/make_orbit.py`. Gate acqua: PASS (orbit/GATE_WATER.md). `maastoren.json` spostato di (+1.5,-2.0) m dopo il gate: se rigenerato da tools/rotterdam_profiles.py riapplicare.
