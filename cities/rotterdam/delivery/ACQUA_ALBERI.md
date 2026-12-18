# Rotterdam: edifici sull'acqua e alberi (18/12/2026)

## Esito
Centroidi su acqua (`tools/filtra_edifici_acqua.py --count`), dati come li costruisce il pod (simulati in cartella pulita): 1340: 0, 1500: 0, 1800: 0, 1900: 0, 1950: 0, 1990: 0, 2026: 0. Prima (dati del pod): 0,0,31,331,548,476,82. Nessun molo storico tenuto: nessun caso legittimo trovato.

## Origine
- Il pod usava `data_rotterdam_src/buildings.json.gz` NON filtrato (268466). `run.sh` non chiamava il filtro.
- `hist_rotterdam.py` genera i predecessori copiando le impronte di buildings.json: ogni edificio di oggi su acqua generava predecessori su acqua (da 2 a 3 generazioni per lotto). Era la fonte principale (hist: 826 su acqua; BAG: 82).
- I rimasti dopo il filtro <10% erano edifici a filo riva/banchina (mediana 9 m dalla terra, 90% entro 28 m: riva OSM imprecisa), edifici con 10-50% su terra e centroide in acqua, qualche impronta di ponte. Il bacino portuale prima dello scavo (harbours.json) non c'entra: nessun edificio vi cade (stessi conteggi con e senza).
- Classificazione: tutti "da togliere" (nessuna palafitta/chiatta/molo storico nei dati; i moli veri sono in landmarks/bridges).

## Correzioni
1. `tools/filtra_edifici_acqua.py`: nuove opzioni `--centroid` (toglie anche gli edifici con centroide, vero e media dei vertici, su acqua) e `--hist` (stessi criteri su hist.json; `--no-buildings` salta gli edifici). Default invariati (Copenaghen non cambia).
2. `data_rotterdam_src/buildings.json.gz` reimpacchettato filtrato: 268466 -> 268029. hist del pod nasce quindi da dati puliti.
3. `run.sh`: dopo la costruzione dati, solo per rotterdam, `filtra --centroid --hist --no-buildings` (hist 265362 -> 265320).
4. `tools/pulisci_parchi.py` (nuovo) e `data_rotterdam_src/parks.json.gz` reimpacchettato: parchi tagliati sull'acqua (206 ha su 18 parchi, Kralingse Plas ecc.) e sotto gli edifici (25 ha su 4 parchi, uno al 100%): 285 anelli -> 891 pezzi senza buchi, 5301 -> 4931 ha. landmarks.json.gz intatto. build_render.py NON toccato.

## Alberi (build_render.py ~1044-1130)
Fonti di alberi: (a) parchi (`parks.json`, quota z 0,25, densita' park_trees 0,006, scala 1,8-3,2, lift 2,5: chioma da z 0,3 a ~6); (b) FOREST: forest_box [0,0,1,1] = nessuna cella, nessun albero; (c) isolati: block_trees = 0; (d) `vegetation`: assente in city_rotterdam.json (e' solo Siviglia). Nessun'altra fonte a quota sbagliata. Prima il lift di 4 con scala 3,5-6,5 (chioma da ~z 0 a 12 m) e gli alberi su isolati/edifici davano l'effetto "volano". Ora gli alberi di parco non stanno piu' su acqua ne' su impronte attuali. Non coperto: edifici distrutti prima del 1940 sotto un parco (predecessori coprono le stesse impronte di oggi: tolte).
Limite: l'anno di apparizione di ogni pezzo di parco e' ricalcolato sul suo centroide (urban_year), puo' differire di pochi anni dal parco intero.

## Controlli
`kit qa rotterdam`: 0 FAIL (stessi WARN di prima: dem.npz, hist, densita' 1340-1800, corridoi, sosta). `kit gate rotterdam --water-only`: PASS (0 FAIL su 511 campioni). Diff-check go_prova.sh: PIN aggiornato.
