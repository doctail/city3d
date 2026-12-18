# Parigi: Short sui monumenti — 16/12/2026

Formato NYC/Lione: 1080x1920, 24 fps, citta' ferma all'anno del monumento, il monumento cresce con le sue fasi (`lm_year`), zoom d'apertura, giro 4 gradi/s, spinta finale sulla cima.
Generatore: `PYTHONPATH=. python3 cities/parigi/orbit/shorts/make_shorts.py [chiave|all]` -> `schedule_<chiave>.json` + `--crop` consigliato.
Modelli: `tools/paris_profiles.py` -> `cities/parigi/models/*.json` (parametrici, quote Wikipedia, orientamento dai ring OSM legacy) [Likely]; collegati con `cities/parigi/orbit/wire_monuments.py`.

## Classifica (interesse x resa nel render di prova)
| # | Short | Anni | Perche' | Resa (visto nei fotogrammi) | Chiave |
|---|---|---|---|---|---|
| 1 | Tour Eiffel: 2 anni e 2 mesi | 1887-89 | il monumento-simbolo, costruito in tempo record, traliccio che sale | **buona** (4 piloni, arcata, 3 piattaforme, lanterna) | eiffel |
| 2 | Notre-Dame in fiamme e rinata | 2019-24 | guglia e tetti spariscono (15 apr 2019), ricostruzione 2023-24 | media (volumi ok, dettaglio facciata semplice) | ndfire |
| 3 | Notre-Dame: 150 anni di cantiere | 1190-1345 | coro, navata, torri, contrafforti | media | ndgothic |
| 4 | Arco di Trionfo | 1806-36 | 30 anni di cantiere voluto da Napoleone | **buona** (archi, cornicione, attico, gruppi) | arc |
| 5 | Cupola degli Invalides | 1671-1706 | cupola dorata del Re Sole | **buona** (tamburo a colonne, calotta d'oro) | invalides |
| 6 | Sacre-Coeur | 1875-1914 | 39 anni, cupola e 4 cupolette | media-buona | sacrecoeur |
| 7 | Pantheon | 1758-90 | portico, tamburo, cupola | buona | pantheon |
| 8 | Tour Montparnasse | 1969-73 | la torre che Parigi non voleva | buona (vetro scuro) | montparnasse |
Non inclusi: Bastille (nessun modello, demolizione gia' nel Long), Pompidou (scatola con tubi: da migliorare), citta' intera (da fare con `c_path` come Lione).
Prima scelta consigliata: **Eiffel**, poi **Notre-Dame fuoco e rinascita**, poi **Arco**.

## Costi (locale, MISURATO)
- Scena Parigi con crop: ~90 s; senza crop ~450 s. Fotogramma 540x960, 8 campioni, CPU: vedi sotto la prova. Pod: NON misurato per Parigi (NYC Short ~2,1 s/fotogramma, 1056 fotogrammi ~37 min).

## Difetti noti
- Orientamento di Sacre-Coeur, Invalides e Pompidou stimato (non da OSM) [Guessing].
- Notre-Dame: facciata non visibile da tutte le inquadrature; rosoni come scatole scure.

## Prova Short Eiffel (locale, MISURATA)
4 fotogrammi 540x960, 8 campioni, CPU, crop -4962 -303 -3162 1497: **4,9 s/fotogramma**, scena ~90 s. 960 fotogrammi = ~78 min a pieno ritmo (o meta' con render rado). Guardabile: gambe, piattaforme e punta salgono; camera avvicinata (ds 0.55, elevazione +12).
## Bug corretto 16/12 (build_render.py)
La fusione delle parti dei monumenti (`merge_parts`) perdeva il nome: l'anno proprio del monumento (`lm_year`) non si applicava e i monumenti restavano a pezzi durante le soste. Ora il nome fa parte della chiave di fusione. Vale per tutte le citta'.
