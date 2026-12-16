# Lione: primo lotto di 8 Short (monumenti) — 16/12/2026

Formato come NYC/ESB: 1080x1920, 24 fps, citta' ferma all'anno del monumento, il monumento cresce con le sue fasi (`lm_year`), zoom d'apertura, giro 4 gradi/s, spinta finale.
Generatore: `PYTHONPATH=. python3 cities/lyon/orbit/shorts/make_shorts.py [chiave|all]` -> `cities/lyon/orbit/shorts/schedule_<chiave>.json` (stampa anche il `--crop` consigliato).
Etichette: [Certain] misurato/letto, [Likely] da fonte non riletta, [Guessing] stimato. `conf` = qualita' dei dati del monumento (story.json).

## Classifica (interesse x solidita' dei dati x resa in render)
| # | Short | Anni | Perche' | conf | Durata | Chiave |
|---|---|---|---|---|---|---|
| 1 | Tour Part-Dieu "Le Crayon" | 1974-77 | il grattacielo-simbolo del quartiere d'affari, 164 m, costruito in tre anni sul vecchio quartiere militare; si legge subito in render | **high** (fusto, altezza OSM 141,9 + 164,9 m), corona low (parte rettangolare) | 40 s | partdieu |
| 2 | 2.000 YEARS OF LYON IN 30 SECONDS | -43 -> 2026 | il formato "citta' intera" del canale, Lugdunum -> Presqu'ile -> Part-Dieu | medium (storico approssimato prima del 1840) | 32 s | lyon2000 |
| 3 | Basilica di Fourviere | 1872-84 | il simbolo di Lione, costruita per voto dopo il 1870 con fondi privati | medium (sagoma OSM building:part); resa attuale: lastra pallida, da migliorare prima di pubblicare | 40 s | fourviere |
| 4 | Cattedrale Saint-Jean: 296 anni di cantiere | 1180-1476 | il cantiere piu' lungo; fasi compresse (lm_y0/lm_y1) | medium (sagoma OSM, altezze doc. approssimative) | 40 s | saintjean |
| 5 | Tour Incity | 2013-15 | 202 m con la punta, la piu' alta di Lione | medium (sagoma e 170 m da OSM; punta da fonte, forma stimata) | 36 s | incity |
| 6 | Anfiteatro delle Tre Gallie | 19 d.C. | dove nel 177 morirono i martiri di Lugdunum; capitale delle Gallie | medium (preset ellisse romana, semiassi stimati; punto OSM) | 36 s | amphitheatre |
| 7 | Palazzo di Giustizia: 24 colonne | 1835-42 | il peristilio sulla Saona; sagoma reale OSM | medium (colonne: numero documentato) | 34 s | justice |
| 8 | I ponti saltati, settembre 1944 | 1944,55-1944,80 | evento forte, i ponti (dati bridges.json) distrutti uno dopo l'altro | medium (date S6/S7; nessun modello) | 36 s | bridges1944 |
Riserva (schedule gia' generati, dati piu' deboli): Teatro romano (low), Opera (medium, volta 1993), Tour metallique (low, 4 gambe piene), Musee des Confluences (low), Saint-Nizier/Ainay (low, in `story.json`, non in `make_shorts`).
Eventi non inclusi nel primo lotto: assedio 1793, canuts, piena 1856 (hanno fuoco/acqua nello story ma la regia monumento non li mostra meglio del Long).

## Short di prova completo: Tour Part-Dieu (il migliore per dati e leggibilita')
**Fatto in locale, completo** (960 fotogrammi, 40 s, 540x960, senza overlay/audio): `out/short_partdieu.mp4` (non su git, 13 MB; rigenerabile).
- Render rado passo 2: **529 fotogrammi veri** di 960 in 53,9 min (**6,0 s/fotogramma**, 6 campioni, CPU, crop `520 -1621 2320 179`), ricostruiti con `tools/render_sparse.py fill` (1,5 min). Qualita' dei ricostruiti misurata su 3 fotogrammi veri: **30,1 / 32,3 / 34,7 dB** [Certain].
- Fotogrammi di controllo: `qa/short_partdieu_prova_4fotogrammi.jpg` (+ 4 singoli `short_partdieu_f*.jpg`; t=1,3 s / 12,5 s / 25 s / 38,8 s). **Guardabile**: la citta' e' ferma al 1975, il cilindro sale, la camera gira e chiude sulla cima. Difetti: la cima e' un parallelepipedo a righe (la "matita" e' la parte rettangolare di OSM), il cielo occupa molto il quadro, nessun overlay.
- Short citta' intera (`lyon2000`): 3 fotogrammi veri a 540x960 (7,1 s/fotogramma, crop -2600 -4300 2700 1500): `qa/short_lyon2000_3fotogrammi.jpg`, **guardabile** (Lugdunum, Presqu'ile, citta' moderna). Non reso per intero.
- Fourviere: 6 fotogrammi (`qa/short_fourviere_6fotogrammi.jpg`): **poco guardabile** come monumento (lastra pallida, torre gialla), per questo e' al #3 e non al #1.

## Costi
- **Locale (CPU 4 core, MISURATO)**: 540x960, crop, 6-8 campioni: **~6,0-7,1 s/fotogramma** (Part-Dieu 6,9; Fourviere 6,3); 960 fotogrammi = ~1,8 h a pieno ritmo. Scena con crop: ~90 s di costruzione. La scena SENZA crop non e' finita in 25 min (usare sempre `--crop` in locale).
- **Pod (NON misurato per Lione)**: per analogia con NYC (Short 1080x1920, 12 campioni, **misurato** ~2,1 s/fotogramma, 37 min per 1056 fotogrammi) = ~34 min di render per 960 fotogrammi + costruzione scena con crop (pochi minuti) -> **~40 min per Short** [Likely]. Per la costruzione scena a Lione con crop non ho misura sul pod.
- Render rado (passo 2 e ricostruzione `minterpolate`) provato sulla prova Part-Dieu (vedi sotto): dimezza il render ma e' da guardare.

## Comandi (locale, per ogni Short)
```
PYTHONPATH=. python3 cities/lyon/orbit/shorts/make_shorts.py <chiave>      # schedule + crop consigliato
python3 build_render.py -- data_lyon out/short_<chiave> --frames 1 <N> --res 1080 1920 --samples 12 --device CPU --schedule cities/lyon/orbit/shorts/schedule_<chiave>.json --city city_lyon.json --crop <x0 y0 x1 y1>
```
(Il pod usa `--device OPTIX` e `run.sh`/GO come NYC: nessun GO e' stato preparato.)
