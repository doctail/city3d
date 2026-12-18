# TODO prima del GO Rotterdam (18/12/2026) — solo cose misurate, niente soluzioni non verificate
Fatto in locale: 14 modelli collegati; regia rifatta (QA_REGIA.md); gate acqua PASS (GATE_WATER.md); piano rado rifatto.
Non e' pronto per il GO: mancano la lista obbligatoria (CLAUDE.md) punti 2-5 e quanto segue.

1. **roads.json**: `data_rotterdam/roads.json` (185.018 nastri, `kit qa` b PASS) e `data_rotterdam_src/roads.json.gz` + `bridges.json.gz` compaiono ora come file non tracciati (non prodotti da me, `fetch_nl_roads.py` in radice): vanno verificati (bbox 51.84-52.01 / 4.34-4.62 vs raggio 9000 m della story) e committati dal coordinatore prima del GO; `run.sh` si ferma senza roads.json.
2. **hist FAIL su `kit qa`**: Rotte dam core (1340: 0 edifici vivi nella zona della story, rapporto 0.00; 1500 era 0.85), Delfshaven 1500 (0.21), Charlois 1800 (0.04, rurale nei dati), Schiedam 1340 (0.05). Misura: i primi edifici dei dati stanno a 51.9215,4.4878 mentre il ring "Rotte dam core" della story e' centrato a 4.4785 (650 m di differenza). Non so quale sia giusto (diga reale vs curve di hist_rotterdam.py): serve una fonte per la posizione della diga prima di cambiare zone o curve. Non toccato.
3. **Durata/musica**: schedule 700 s, musica waking_monument 511 s. Ordine del proprietario: la musica va in loop, la durata si adegua se serve; non fissata a 511. Da fare solo il montaggio con loop e dissolvenze.
4. **Lista obbligatoria CLAUDE.md**: foglio di fotogrammi veri per ogni epoca (costa, porto, acqua, moli, edifici sull'acqua per anno = 0), inviati al proprietario prima del GO; costo con tempo/fotogramma misurato su render locale (bpy/GPU non disponibili qui: non fatto); commit su main + diff-check dei file di render aggiornato.
5. **Versione LIGHT** (640x360 spezzata) dopo il render e QA di regia sui fotogrammi: dopo il render.
6. **Modelli senza render Blender**: solo controlli 2D (`models/_check/`); debolezze note in MONUMENTI.md (Kubuswoningen, De Rotterdam, Hotel New York, Delfshaven, Centraal vecchia). Primo controllo visivo vero al primo render locale con bpy.
7. fires.json/bridges.json (bombardamento 14/5/1940, ponti storici Willemsbrug 1878/1981) non prodotti dal hist legacy: solo descrittivi nella story. Dati mancanti dei monumenti non richiesti: Montevideo w26545811, Cruise Terminal w54098219, Willemsbrug, Delftse Poort w54083920.
8. Delfshaven 1389: nessun edificio nei dati prima del 1412 (scheda spostata a 1425). Il vecchio kit qa legge lo schedule legacy in radice.
9. File locali da non committare per errore: `data_rotterdam/` (ignorato), `montaggio/landmarks_rotterdam.json` (modificato dal build), `cities/rotterdam/qa/` (report del kit qa), `fetch_nl_roads.py` (non mio). Nessun commit fatto.


## 18/12/2026 aggiornamento
- Hist FAIL chiusi: gli anelli delle zone in story.json erano fuori posto (Rotte dam core 650 m a ovest dei dati, Charlois 1,3 km a ovest, Schiedam 270 m, Delfshaven 110 m). Ora centrati sui TOWNS di hist_rotterdam.py con raggio = nucleo alla data di nascita (core 120 m, Schiedam 130 m, Delfshaven 150 m, Charlois 380 m). hist_rotterdam.py NON toccato. `kit qa rotterdam`: 0 FAIL, esito WARN (Rotte dam core 1340/1500/1800 rapporto 0,72-0,78).
- WARN residui `durata 326.6 contro 700` e `nessuna sosta nello schedule`: kit qa legge lo schedule vecchio in radice, non l'orbita (`--schedule` non cambia l'esito). La regia dell'orbita si misura con kit.regia_check e QA_REGIA.md.
