# Valencia Long, camera alta (orbit_high): regia pronta, nessun GO scritto

**Esito: QA di regia VERDE** (`long/qa_regia.txt`). Nulla lanciato sul pod. Gate LIGHT non fatto (serve il render).

## File (`cities/valencia/orbit/`)
- `make_orbit.py`: genera tutto. `python3 hist_valencia.py <data> && PYTHONPATH=. python3 cities/valencia/orbit/make_orbit.py <data>`
- `long/schedule_long.json`, `_night.json`, `piano_step6.json`, `landmarks.json.gz`, `regia.txt`
- `qa_regia.py`, `qa/sheet_00-01.jpg` (18 fotogrammi 640x360, 4 campioni, CPU).

## Regia
- 540 s (12.960 fotogrammi), notte da 525 s, giro 0,9 gradi/s, quota da 600 m (1238) a 2.300 m (oggi), `c_path` che segue la citta'.
- 58 voci, 12 zoom con sosta. Soste doppione di una scheda tolte; schede +1 s di lettura (nessun vuoto oltre 9,9 s dopo il titolo).
- Schede lontane dal centro: il giro scivola sul bersaglio (massimo 0,45 distanze/s, America's Cup -> DANA). Zoom: il giro accosta il lato di MONUMENTI.md (massimo 20 gradi/s).
- Niente zoom su Basilica e Mestalla (modelli generici). Oceanografic al posto del Palau nella sosta 2001.
- Primi 20 s: citta' in quadro, acqua al massimo 9%.

## Stima render (NON misurata sul pod)
- 4.105 fotogrammi di giorno + 360 di notte = **4.465 render**, passo 6, 1080p, 6 campioni.
- Basi pod misurate: NYC 2,8 s/fotogramma (8 campioni, tutto compreso), Parigi 2,2 s (5 campioni). A 1,8-2,8 s: **2,5-3,8 h** con la scena.
- Locale, stessa VM, 1080p 8 campioni: Valencia 55 s/fotogramma (4 fotogrammi), Marsiglia 83 s (2 fotogrammi, VM carica). Confronto grezzo: Valencia non piu' pesante. Misurare dopo 15 min di pod.

## Da fare PRIMA del GO (fuori dal mio ambito)
1. `data_valencia_src/landmarks.json.gz` e' VECCHIO (nomi Serranos/Lonja/Mercado, sagome vecchie): il pod renderebbe quelli. Rifare il pack, oppure nel GO, dopo `hist_valencia.py`, scompattare `long/landmarks.json.gz` in `data_valencia/landmarks.json` (run.sh non lo ricostruisce).
2. `build_render.py` (modifica), `cities/valencia/models/real/` e `tools/valencia_real_models.py` non sono committati: senza, niente modelli veri. I fotogrammi in `qa/` li usano.
3. Citta' delle Arti: lastre di terreno spezzate attraverso le vasche (DEM contro acqua piatta), visibili negli zoom Hemisferic e Oceanografic.
4. `city_valencia.json` non ha i "colori nuovi" (niente ground_tint ne' navi, a differenza di Marsiglia).
5. Overlay/audio da rifare sul nuovo schedule (`years`, `eventi`, `labels`, `labs` di valencia; HANDOFF 15/12).
6. Non misurati: edifici sull'acqua per anno, `kit gate`, crescita dei monumenti a meta' cantiere (`lm_year`), BPYV del pod.

## story.json
Nessuna modifica necessaria: gli override stanno in `make_orbit.py`. Facoltativo: `cities/valencia/regia.txt` e' della regia vecchia.
