# Rotterdam: sessione pod UNICA di anteprima (18/12/2026). BOZZA: NON e' un GO del render lungo e il GO non e' dato.

Scopo: chiudere i punti 2-4 della lista obbligatoria (CLAUDE.md) con frame veri. Un solo pod, una sola scena, poi si spegne.
Commit da fissare: `955bf6e` (main dopo il push; segnaposto sostituito dal secondo commit, vedi riga "Fissato" in fondo). `run.sh` ha il modo nuovo `prova` (solo i fotogrammi di `FRAMES`, 1080p, 8 campioni, stesso `build_render.py`, schedule `cities/rotterdam/orbit/long/schedule_long.json`, 700 s). Il passo 3c (costo oggetti) e' saltato in `prova`.

## Lista obbligatoria CLAUDE.md
1. Decisioni del proprietario ATTIVE nei file che il pod scarica: **NON fatto** (da verificare sui valori reali di `story.json`/`city_rotterdam.json`; la schedule e' quella di `cities/rotterdam/orbit/long/`, 4 anni/s fuori dalle soste, QA_REGIA.md).
2. Foglio di fotogrammi veri per OGNI epoca + edifici sull'acqua = 0: **NON fatto**. Qui: 42 fotogrammi (sotto). Misura locale dei CENTROIDI su acqua (`tools/filtra_edifici_acqua.py --count`, dati locali, senza il filtro 10% e senza moli storici): 1340-2026: 0 (dati puliti, vedi ACQUA_ALBERI.md); sul pod si rifa' la misura sui dati costruiti dal pod.
3. Il proprietario vede i fotogrammi (almeno 5-6, antico e moderno) e dice ok: **NON fatto** (contact sheet qui sotto, da inviare).
4. Costo con base misurata, tempo per fotogramma su render rappresentativo: **NON fatto** (la sessione serve a questo: `full.log` riporta `fotogramma N: X s`).
5. Commit su main e diff-check dei file di render: **fatto per questa sessione** (`go_prova.sh` verifica `$PIN` antenato e `git diff --quiet $PIN HEAD` su run.sh, build_render.py, kit, tools, city_rotterdam.json, hist_rotterdam.py, harbours_rotterdam.py, data_rotterdam_src, story.json, models, orbit/long); da rifare per il GO del render lungo.

## Costo [Guessing: stima da Lione (scena ~30 min a processo, 145K edifici) e Pittsburgh (scena ~55 min, 180K); Rotterdam ha ~300K edifici vivi nel 1990, scena forse piu' lunga; Parigi 2,2 s/fotogramma]
Scena 40-70 min + 42 fotogrammi x 2-5 s (~3 min) + copertine in parallelo = circa 1-1,3 h di A40, ~0,5-0,7 EUR a 0,5 EUR/h. Il tempo vero per fotogramma si legge nel log: e' il dato che manca per il costo del render lungo.

## Fotogrammi (24 fps, schedule 22/12 da 600 s; epoca = 3 fotogrammi a +0, +3, +6 s; soste = inizio, meta', fine; + 6 fotogrammi dell'apertura)
1340: 241,313,385 · 1500: 1277,1349,1421 · 1800: 3848,3920,3992 · 1900: 5979,6051,6123 · 1950: 8969,9041,9113 · 1990: 10909,10981,11053 · oggi (~2020): 12658,12730,12802 · De Hef: 6837,6969,7089 · Euromast: 9375,9507,9627 · Erasmusbrug: 10908,11040,11160 · Markthal: 11608,11740,11860 · De Rotterdam: 11983,12115,12235 · apertura (20, 26, 34, 38, 46, 58 s): 481,625,817,913,1105,1393. Totale 42.

## 1. Lancio (una riga, terminale del pod; si ferma da sola se GPU/commit/diff-check non vanno)
```
cd /workspace && { [ -d city3d ] || git clone -q https://github.com/doctail/city3d; } && cd city3d && git fetch -q origin && git checkout -q main && git pull -q --ff-only && bash cities/rotterdam/delivery/go_prova.sh
```
Controlli dentro lo script: GPU A40 e `cuInit = 0`, `git log -1` (banner), commit `955bf6e` antenato, diff-check, lancio con `pgrep`. Poi il banner (dopo 3-8 min), una riga:
```
cd /workspace/city3d && grep -E "VERSIONE|fotogrammi|uso:|MANCANO|STOP|rror" full.log | cut -c1-200
```
Deve mostrare `VERSIONE: <hash>... | schedule cities/rotterdam/orbit/long/schedule_long.json: 600 s, lens 35`, `fotogrammi 14400, notte dal fotogramma 12961, nomi %05d`, `uso: OPTIX`. Altrimenti fermarsi e mandare la riga in chat.

## 2. Copertine in parallelo (durante la scena, dopo la riga `uso:`; una riga; RAM con 2 scene NON misurata: se compare `Killed`, rilanciarla dopo la prova)
```
cd /workspace/city3d && nohup env CITY=rotterdam BPYV=5.3.1 bash run.sh cover > cover.log 2>&1 &
```

## 3. Avanzamento in tempo reale (una riga ogni 60 s; i primi 40-70 min senza fotogrammi sono la scena)
```
cd /workspace/city3d; while :; do pgrep -f "run.sh prova" >/dev/null || { echo FERMO; tail -3 full.log; break; }; echo "$(date +%H:%M) fotogrammi $(ls out/prova 2>/dev/null|grep -c jpg)/42 | $(grep -E 'fotogramma' full.log|tail -1|cut -c1-80)"; sleep 60; done
```

## 4. A fine prova: tempo, acqua, contact sheet (tre righe)
```
cd /workspace/city3d && grep "fotogramma" full.log | awk '{n++; split($4,t,"s"); if(n>2){s+=t[1];k++}} END{printf "media senza i primi 2: %.2f s/fotogramma su %d\n", s/k, k}'; grep "fotogramma" full.log | sort -t: -k2 -n | tail -3
```
```
cd /workspace/city3d && python3 tools/filtra_edifici_acqua.py data_rotterdam city_rotterdam.json --count 1340,1500,1800,1900,1950,1990,2026
```
```
cd /workspace/city3d/out && ffmpeg -loglevel error -y -framerate 1 -pattern_type glob -i 'prova/*.jpg' -vf "scale=640:-1,tile=7x6" -frames:v 1 -q:v 3 rotterdam_contact.jpg && ls -l rotterdam_contact.jpg rotterdam_cover_*.jpg prova | head -50
```
Ordine nel foglio = numero di fotogramma crescente (241 ... 12802), non quello della lista sopra.

## 5. Si spegne SUBITO quando
1. `full.log` finisce con `=== FINITO prova` senza `rror`.
2. Scaricati (Jupyter, city3d/out): `rotterdam_contact.jpg`, `prova/*.jpg` (42), `rotterdam_cover_*.jpg` (se fatte), e incollato in chat l'output delle due righe tempo/acqua. Dimensioni uguali a `ls -l`.
3. Solo allora Terminate. Qualsiasi correzione = nuova sessione annunciata col costo.

## Dopo (chat, in locale)
Guardare contact sheet e fotogrammi uno per uno (costa, porto, acqua, moli, edifici sull'acqua), mostrare almeno 5-6 al proprietario, calcolare il costo del render lungo dal tempo misurato, rifare la lista e solo allora il GO del Long.

Fissato: commit `955bf6e` (22/12: regia apertura rifatta, schedule 600 s; prima `8cdddaa` dati puliti dall'acqua, ACQUA_ALBERI.md).

## Esito prova 1 (18/12): monumenti ASSENTI
36 fotogrammi, 2.46 s/fotogramma, 176 s (1080p, 8 campioni, schede A40, scena in ~3 min). De Hef, Euromast, Erasmusbrug, Markthal non si vedevano come modellati. Causa: `data_rotterdam_src/landmarks.json.gz` non era nel repo, quindi il pod non aveva i 937 pezzi dei monumenti. Aggiunto nel commit ed6b5ff (poi PIN 8cdddaa con i dati puliti dall'acqua). Serve una seconda prova breve (solo i fotogrammi delle soste: 9303-9399, 11850-11946, 13388-13484, 14091-14187, 14466-14562) prima del GO del Long.

## Regia apertura rifatta (22/12/2026) e costo Long
Schedule Long 600 s (era 700): 1340->1500 in 53 s (era 109), schede 3,5-4 s fino al 1700, anni 10-12 a/s fra le schede, camera stretta sul borgo che cresce (QA_REGIA.md). Fotogrammi da renderizzare (piano rado, passo 4, pieni 0-20 s e 530-600 s): 6.662 su 14.400 (46%).
Costo Long (base misurata: 2.46 s/fotogramma, prova 1): 6.662 x 2.46 s = 16.389 s = 4,55 h di render + scena 40-70 min (non misurata per il Long, stima da Lione/Pittsburgh) = 5,3-5,7 h di A40 ~ 2,7-2,9 EUR a 0,5 EUR/h. Nel tratto 1340-1500 i fotogrammi sono pochi edifici (scena leggera), la stima e' prudente.
