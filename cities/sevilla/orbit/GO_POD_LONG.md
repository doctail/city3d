# GO pod: Siviglia Long camera alta, story_first (Timelapse Cities)
**kit.view_gate: OK. kit.regia_check story_first: OK** (clone pulito, con `--schedule cities/sevilla/orbit/long/schedule_long.json`). Edifici sull'acqua 0, case dentro corpi grandi 0.
Commit di render: `d00530e` (branch `claude/affectionate-brahmagupta-3kwre1`, non su main: il pod fa checkout del commit).
Render rado passo 6, 6 campioni, 1080p, PAR=3: 5.920 fotogrammi veri su 15.840 (gli altri si ricostruiscono sul pod). Schedule 660 s, lens 35, 24 fps, niente notte. Primi 20 s, zoom e recap (627,5 s in poi) sempre completi.

## Stima [NON misurata sul pod]
- Probabile **~2,3 h** (base: Lione sul pod 1,04 s/fotogramma effettivo con PAR=3 = ~1,7 h di render, piu' una costruzione scena di 10-25 min e la ricostruzione).
- Alta **5,2 h** se PAR=3 non desse alcun guadagno (3,15 s/fotogramma da NYC): oltre il limite di 4 h, per questo c'e' la soglia al punto 3.
- Rispetto al GO precedente: +11% di fotogrammi veri (660 s), una costruzione scena in meno (niente notte); tetti nuovi: nessun aumento misurato in locale.

## 1. Incolla nel terminale del pod (si ferma da solo se qualcosa non va)
```
cat > /workspace/go_sev_long.sh <<'EOF'
cd /workspace
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
[ "$CU" = "0" ] || { echo "STOP: GPU non utilizzabile (cuInit=$CU). Termina il pod e cambia host."; exit 2; }
[ -d city3d ] || git clone -q https://github.com/doctail/city3d
C=d00530e09237b2d26abd05f9fbf8827ca9c63f71
cd city3d && git fetch -q origin claude/affectionate-brahmagupta-3kwre1 && git checkout -q $C || { echo "STOP: commit d00530e non trovato"; exit 3; }
git log -1 --oneline
git diff --quiet $C -- run.sh build_render.py gputest.py dusk.py pack.sh kit tools hist_sevilla.py city_sevilla.json data_sevilla_src cities/sevilla/story.json cities/sevilla/traffic.json cities/sevilla/qa/fix cities/sevilla/models cities/sevilla/orbit/long || { echo "STOP: file di render modificati nel pod. Chiedere in chat."; exit 4; }
for f in cities/sevilla/orbit/long/schedule_long.json cities/sevilla/orbit/long/piano_step6.json cities/sevilla/models/sketchfab/giralda_belfry_prep.glb cities/sevilla/models/sketchfab/torre_del_oro_prep.glb; do [ -s $f ] || { echo "STOP: manca $f"; exit 5; }; done
rm -rf out/full out/full_r 2>/dev/null
nohup env CITY=sevilla PAR=3 NOCOVER=1 BPYV=5.3.1 SAMPLES=6 SPARSE=cities/sevilla/orbit/long/piano_step6.json SCHED_OVR=cities/sevilla/orbit/long/schedule_long.json bash run.sh full > /workspace/city3d/full.log 2>&1 &
sleep 10
pgrep -f "run.sh full" >/dev/null && echo "lanciato" || { echo "ERRORE: non partito"; tail -5 /workspace/city3d/full.log; exit 6; }
EOF
bash /workspace/go_sev_long.sh
```
Subito dopo manda in chat l'output di: `pgrep -fa run.sh; tail -5 /workspace/city3d/full.log`

## 2. Banner (dopo 3-8 min)
```
cd /workspace/city3d && grep -E "VERSIONE|overlap|fotogrammi|uso:|MANCANO|STOP|costo|render 1|rror" full.log | cut -c1-200
```
Nel log dei dati deve comparire `[overlap] corpi grandi: 445 case accorciate, 193 tolte`. Deve mostrare: `VERSIONE: d00530e ... | schedule cities/sevilla/orbit/long/schedule_long.json: 660 s, lens 35`; `fotogrammi 15840, notte dal fotogramma 0, nomi %05d`; `uso: OPTIX`; `[costo] ... max in un fotogramma 441 (costo cambi ~0,37 h)`; `[build] render 1 -> 15840 1920x1080 6 campioni`. Una riga diversa o mancante: fermare e mandarla in chat.

## 3. Avanzamento (una riga ogni 60 s, si ferma da sola)
```
cd /workspace/city3d; S=$(date +%s); while :; do pgrep -f "run.sh full" >/dev/null || { echo "FERMO: run.sh non esiste piu'"; tail -3 full.log; break; }; D=$(ls out/full_r 2>/dev/null|grep -c jpg); [ $(( $(date +%s)-S )) -gt 2400 ] && [ $D -eq 0 ] && { echo "FERMO: dopo 40 min nessun fotogramma"; tail -5 full.log; break; }; R=$(find out/full_r -name '*.jpg' -mmin -5 2>/dev/null|wc -l); echo "$(date +%H:%M) giorno $D/5920 ultimi5min $R"; tail -1 full.log|cut -c1-110; sleep 60; done
```
Controllo una volta, a fotogrammi partiti: `pgrep -fc build_render; nvidia-smi dmon -s um -c 10; nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader; free -g | sed -n 2p`.
Soglia: `ultimi5min` sotto 150 per 3 letture di fila = non sta nelle 4 h: manda la riga in chat, non spegnere. Memoria: ~5 GB di RAM per processo (misurato in locale). Se un processo muore o va in OOM: `pkill -f run.sh; pkill -f build_render`, poi la sola riga `nohup ...` con `PAR=2` e `>> full.log` (riprende; non rifare lo script).
(I primi 10-30 min senza fotogrammi sono la costruzione della scena.) Un `Segmentation fault` in chiusura dopo `FATTO` e' stato visto in locale con fotogrammi completi: conta il numero di fotogrammi.

## 4. Fine e spegnimento
Spegni il pod SOLO quando in `full.log` compare `FINITO` E hai scaricato `out/sevilla_full.mp4` e `out/years.json`. Se compare `INCOMPLETO`, `ERRORE` o `FERMO`: manda la riga in chat e NON spegnere.

## 5. Dopo il render (in locale, non sul pod)
1. Confronta `years.json` del pod con `montaggio/years_sevilla.json` (15.840 fotogrammi, stessi anni).
2. `python3 montaggio/kit_city.py sevilla --schedule cities/sevilla/orbit/long/schedule_long.json` (years/eventi/labels/labs gia' rifatti su questa regia), poi `bash montaggio/ov_kit.sh sevilla long` (overlay, ~1 h CPU, riprende dai pezzi fatti).
3. Audio (le due musiche coprono i 660 s ripartendo in coda; provato con tracce finte di 295 e 216 s: -14,0 LUFS): `python3 montaggio/sfx_kit.py sevilla --A "Waking to Reality.mp3" --B "Monument.mp3" --schedule cities/sevilla/orbit/long/schedule_long.json` -> `out/sevilla_audio.m4a`.
4. Montaggio, una riga in `cmd` con i tre file nella stessa cartella:
```
ffmpeg -y -i sevilla_full.mp4 -c:v libvpx-vp9 -i sevilla_overlay.webm -i sevilla_audio.m4a -filter_complex "[0:v]eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07[b];[1:v][b]scale2ref=flags=lanczos[o][b2];[b2][o]overlay=format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 18 -c:a copy -shortest -movflags +faststart sevilla_finale.mp4
```
5. Copertine estratte dal video; versione LIGHT CON overlay in parti e `kit/qa_light.py` (un foglio ogni 2,5 s) prima dell'ok; metadata in `metadata_sevilla.md`.

## Controlli fatti
- Clone pulito di d00530e, dati preparati come sul pod: view_gate OK, regia_check story_first OK, edifici sull'acqua 0 per ogni anno, case dentro corpi grandi 0, `[costo]` 0,37 h (budget 1 h), modelli Sketchfab presenti, un fotogramma renderizzato.
- Foglio per il proprietario: `cities/sevilla/orbit/qa/proprietario.jpg`; tetti prima/dopo: `qa/tetti_prima_dopo.jpg`; fogli ogni 2,5 s: `qa/sheet_00..21.jpg`.
- Alluvioni 1961/1963: sagome schematiche, non rilievi (dichiarato nella descrizione).
- NON verificato: tempo sul pod, PAR=3 con questa scena, BPYV 5.3.1 (in locale bpy 4.2), overlay completo e LIGHT.
