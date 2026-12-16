# Marsiglia: base rocciosa del Fort Saint-Jean

## Misura (area dell'impronta del forte su poligoni d'acqua, `qa/fort/measure_fort.py`)
| Forte | Prima | Dopo |
|---|---|---|
| Saint-Jean, 1660 | 2.636 m2 (17,0%) | 0 |
| Saint-Jean, 1665 | 2.711 m2 (17,3%) | n.m. |
| Saint-Jean, 1700-2026 | 2.737 m2 (17,4%) di 15.705 | 0 (1700, 2026) |
| Saint-Jean + margine 10 m | 5.067 m2 su 21.454 | 0 |
| Saint-Nicolas (tutti gli anni, anche con margine) | 0 m2 (0%) di 38.385 | invariato |
| Torre del Re Rene' | 1 m2 (0,3%) | invariato |
Solo Saint-Jean ha la base sull'acqua (lato ovest/torri). Saint-Nicolas e la torre sono gia' su terra: non toccati.

## Dove si decide terra/acqua
`build_render.py`: `lgeom` da `data_marseille/land.json` (chiuso con `land_close` 15 m), meno le lastre di `landphases.json`, che sono poi rimesse come lastre `phase_i` (z~0,02) visibili solo con `from <= anno < to`. `landphases.json` esce da `kit/hist_kit.py landphases()` da `story.json` `history.water`.

## Correzione
- `cities/marseille/story.json`: una voce in `history.water`, "Fort Saint-Jean rock base", c `rock`, from 1659, to 2030, anello = parte d'acqua di impronta + 10 m (5.062 m2). Generata da `qa/fort/make_fort_base.py` (idempotente).
- `build_render.py`: materiale fase `rock` (grigio-beige calcare, `rock_ground` opzionale in story).
- `kit/traffic_kit.py` `land_fn`: ignora le fasi " rock base". Senza questo la nuova terra faceva sparire 10 navi (91 -> 81) e cambiava fotogrammi ovunque. Con la correzione: 91 navi, stesse 9 scartate, report identico.
- from 1659 (non 1660): durante lo zoom l'anno citta' e' esattamente 1660,0 e l'anno del monumento 1659,95.
- Edifici: `hist.json`, `buildings.json`, `landmarks.json` identici byte per byte prima/dopo la ricostruzione (nessun edificio su acqua creato o spostato; water_fix: hist 36, buildings 0, come prima).
- `kit qa marseille`: 0 FAIL (WARN preesistenti). `pytest kit/tests`: 6 falliti = identici alla baseline (dati Valencia/Copenhagen mancanti).

## Verifica visiva (locale, bpy 5.3.1, CPU, prima | dopo) in `fortfix/`
`check_1_zoom_1660.jpg` (zoom 6110), `check_2_orbit_1700.jpg`, `check_3_modern_2026.jpg`, `check_4_zoom_4m28.jpg` (t 268,3 s), `check_5_orbit_2026_f60.jpg`. Visti anche i fotogrammi 6060, 7000, 12300. In tutti la base poggia sulla roccia, nessuna torre/lato sull'acqua.

## Fotogrammi del Long che cambiano (`fortfix/frames.py`)
Proiezione della lastra di roccia (+6 m, punti a z 0 e 3 m, margine 8% fuori quadro) sulla camera dello schedule, anno citta' >= 1659.
- Cambiano esattamente: 6.175 di 14.880 (41,5%), 15 tratti (1-109 rewind iniziale, 5999-6636 zoom ai forti, orbite fino a 14238-14880).
- Con 12 fotogrammi di margine: 12 intervalli, 6.499 fotogrammi.
- Da rendere (`long/piano_fortfix.json`, passo 6 come `piano_step6` dentro gli intervalli + estremi): 2.431 fotogrammi; render pod 2.552 (giorno 2.312 fino a 14.761 + notte 240 da 14.641; i 121 della coda in entrambe le passate).
- Tempo pod [stima NON misurata]: 2.552 x 1,7-2,3 s (base REPORT_GO) + scene fino a ~0,5 h = 1,2-2,1 h.

## Strumenti
- `run.sh` `MODE=fortfix` (richiede SPARSE): giorno -> `out/ff_day_r`, notte -> `out/ff_night_r`, controlli di completezza, `out/fortfix_pod.tar`. Nessun fill/dusk/video sul pod.
- `tools/render_sparse.py`: `fill` e `subset` gestiscono piani con `intervals` (senza `intervals` invariato per costruzione).
- `tools/fortfix_merge.py` (PC): fill giorno/notte, dusk, ricomposizione col video intero (trim vecchio + sequenze nuove, concat, x264 crf 18, controllo conteggio). Provato su video sintetico di 300 fotogrammi: conteggio e intervalli esatti.

## Non verificato
- Tempo e GPU/OptiX con BPYV=5.3.1 sul pod (solo stima).
- `fortfix_merge.py` su fotogrammi reali (solo sintetico); coda tramonto con dati reali.
- Regressione di `render_sparse` su piani senza `intervals`: ragionata, non eseguita.
- Proiezione camera con interpolazione lineare delle chiavi (coperta da margine 8% e 12 fotogrammi).
- Seconda codifica crf 18 del video intero.
- Copertina 1700s non resa. Saint-Nicolas invariato perche' 0 m2 su acqua per misura.
