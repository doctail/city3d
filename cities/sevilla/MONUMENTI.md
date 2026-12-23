# Siviglia: monumenti (profile_stack)

Generazione: `/home/user/bl/bin/python tools/sevilla_profiles.py [nome...] [--wire] [--sketchfab]` -> `cities/sevilla/models/<nome>.json`; `--wire` aggiorna solo `landmarks` di story.json.
Impronte dal Catasto (`data_sevilla_src/buildings.json.gz`), assi di ponti e ria da OSM. Render di prova in `models/qa/` (scena a parte, Cycles CPU, senza `kit build`).
Gate acqua (`kit.monument_water`, in memoria): 20 monumenti, nessun FAIL/WARN (ponti e pontile con `water_ok`).

| modello | h (m) | fasi | misure verificate | stimato [Guessing] | conf |
|---|---|---|---|---|---|
| giralda + giralda_belfry | 94,7 | minareto 1184-98, sfere giu' 1356, croce 1400, campanario 1558-68 | 13,6 m, 50,51 + 14,39 m, quote del campanario, cima 94,69 (es.wikipedia) | decorazioni | medium |
| great_mosque | 15 | 1182-98, demolita 1402-34 (cortile resta fino al 1434) | 17 navate non riverificate | altezze, tetti | medium |
| cathedral | 55 | 1402-1506, cimborrio 1513-19, Capilla Real 1551-75 | 116 x 76 m, volte 37 m (es.wikipedia) | cimborrio, contrafforti | medium |
| torre_del_oro (+_1760) | 36,75 | 1220-21, 2o corpo 1364-69, 3o 1760 | 15,2 m, 36,75 m | anno esatto del 2o corpo | medium |
| alcazar | 25 | 1150-1200, palazzo Pietro I 1364-66 | Patio de las Doncellas 21 x 15 m | TUTTA la disposizione interna (nessuna impronta) | low |
| maestranza | 18 | 1761-66, 1781-85, 1845-81 (legno provvisorio) | impronta Catasto, date | arena 63 m, settori per fase | medium |
| plaza_espana | 70 | ria 1914-19, edificio 1915-28 | emiciclo Catasto, torri 70 m, ria e 4 ponti OSM | decorazioni | medium |
| isabel_ii | 17 | 1845-52, Capilla del Carmen 1924-28 | 3 arcate, asse OSM | impalcato 7 m, posizione cappella | high |
| pontoon | 3 | 1171, demolito 1852 | - | posizione 40 m a monte | low |
| alamillo | 142 | 1989-92 | pilone 140 m a 32 gradi, 13 coppie, 200 m | larghezza 30 m | high |
| barqueta | 38 | 1989-92 | asse OSM | freccia 30 m | high |
| metropol + metropol_podium | 28 | 2005,5-2011,3 | 150 x 70 m, 26-28 m, 6 funghi | posizione dei funghi | medium |
| torre_sevilla | 180,5 | 2008,2-2015 | 180,5 / 157,2 m, ellittica, terracotta | 44 x 36 m, rastremazione | medium |
| expo_navigation | 60 | 1990-92 | impronte Catasto, 20 m, torre ~60 m | copertura, torre | medium |

Voci nuove nella story (label false): Navigation Pavilion, Belfry of the Giralda, Golden Tower of 1760, Parasol podium.
Sketchfab: vedi `MODELLI_SKETCHFAB.md`.

## Aperto
- `kit build` / `montaggio/landmarks_sevilla.json` vanno rigenerati dopo questo wiring.
- `real_models.json` non e' ancora nelle schedule.
- Non fatti: Torre Triana, padiglioni 1929 (Mudejar): nessuna impronta nei dati. Centenario, mura, Santa Justa: preset precedenti.
