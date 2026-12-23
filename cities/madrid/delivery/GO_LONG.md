# Madrid LONG (Timelapse Cities): regia story_first, render rado 660 s. PRONTO per il GO; il GO NON e' dato, pod non acceso.

Commit di render FISSO: `c682715`. **Prima del GO** il branch `claude/amazing-bell-isithb` va unito a `main` (senza merge lo script si ferma con `STOP: manca il commit`).
Edifici sull'acqua: 0 in ogni epoca (4 tolti dal pacchetto dati). Fogli: `cities/madrid/orbit/qa/foglio_1..13.jpg` e `foglio_fine.jpg`, `foglio_inizio.jpg` (0-90 s, apertura nuova). Storie e fonti: `cities/madrid/delivery/STORIE_FONTI.md`. Il proprietario non ha ancora visto i fotogrammi.
Schedule `cities/madrid/orbit/long/schedule_long.json` (660 s, lens 35, 15.840 fotogrammi, niente notte), piano `long/piano.json` passo 4, pieni 0-20 s e 590-660 s: **8.382** fotogrammi veri, 1080p, 8 campioni, 1 processo.

## Costo [stima, non misurata su Madrid]
8.382 x 2,2-2,5 s = 5,1-5,8 h di A40 + costruzione scena (sul pod non misurata; in locale su CPU ~20 min) = **~5,5-6,3 h, circa 2,8-3,8 EUR a 0,5-0,6 EUR/h**. Se a regime i s/fotogramma superano 3,5, scrivere in chat.

## 1. Lancio (una riga)
```
cd /workspace && { [ -d city3d ] || git clone -q https://github.com/doctail/city3d; } && cd city3d && git fetch -q origin && git checkout -q main && git pull -q --ff-only && bash cities/madrid/delivery/go_long.sh
```
Atteso dopo 60 s: `lanciato (commit c682715)`. Ogni `STOP:` o `ERRORE:` = non partito. Banner (dopo 3-10 min):
```
cd /workspace/city3d && grep -a -E "VERSIONE|fotogrammi|uso:|STOP|rror" full.log | cut -c1-200
```
Atteso: `VERSIONE: <hash> | schedule cities/madrid/orbit/long/schedule_long.json: 660 s, lens 35`, `fotogrammi 15840, notte dal fotogramma 0`, `uso: OPTIX`.

## 2. Avanzamento
```
bash /workspace/city3d/cities/madrid/delivery/avanza_long.sh
```

## 3. Errori
Non rilanciare `go_long.sh`, non spegnere: mandare in chat `grep -a -E "STOP|INCOMPLET|ERRORE|rror|Killed" /workspace/city3d/full.log | tail -8 | cut -c1-200`.
Ripresa (riga decisa dalla chat):
```
cd /workspace/city3d && nohup env CITY=madrid PAR=1 NOCOVER=1 NOFILL=1 BPYV=5.3.1 SAMPLES=8 SPARSE=cities/madrid/orbit/long/piano.json SCHED_OVR=cities/madrid/orbit/long/schedule_long.json bash run.sh full >> full.log 2>&1 < /dev/null &
```

## 4. Fine e spegnimento
`full.log` finisce con `=== FINITO` e `cd /workspace/city3d/out && ls -l madrid_pod.tar && tar -tf madrid_pod.tar | grep -c jpg` mostra 8382. Scaricare `madrid_pod.tar`, `years.json`, `full.log`, poi Terminate.

## Dopo (in locale)
`tools/render_sparse.py fill`, overlay e audio (cancellare `montaggio/years_madrid.json`, `eventi_madrid.json`, `labels_madrid.json`), LIGHT con overlay e gate `kit/qa_light.py`.

Gate (OK sullo schedule long): `python -m kit.regia_check madrid --schedule cities/madrid/orbit/long/schedule_long.json`; `python -m kit.view_gate cities/madrid/orbit/long/schedule_long.json data_madrid` = OK. Nessun GO se non è OK.
