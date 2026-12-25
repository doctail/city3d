# Firenze (Timelapse Cities): GO POD. PRONTO, non lanciato: serve il GO scritto della chat.

**Commit di render: `49bd124`** (branch `claude/practical-turing-iuw3sv`, MAI `main`, nessun `git pull`). Video 660 s, 15.840 fotogrammi 1920x1080, 24 fps, 8 campioni, niente notte, `par_render.sh` con 3 processi.

## Verificato in locale (25/12, clone pulito)
- Dati da `data_firenze_src` + `hist_firenze.py`: OK (`data_firenze.sh` serve solo a scaricare i dati grezzi, sul pod non si usa; non rilanciato).
- Mesh delle scansioni caricate (David marmo, David bronzo, Porcellino). `view_gate` OK.
- `kit gate`: `kit qa` WARN (nessun FAIL); unico FAIL "monumenti su acqua" = solo ponti e pescaie, corretto con `water_ok` (dati di render identici al byte); `--water-only` PASS.
- WARN aperti: zona romana -59 meno densa del 2026; aree vuote/viali 1800-1950; 15,0 s senza novita' a 49-64 s.
- `par_render.sh`: corretti 2 errori bloccanti (usciva dopo `uso: OPTIX`; nomi a 4/5 cifre che rompevano ffmpeg). Provati preparazione fino al render (qui senza GPU) e unione/video con 15.840 fotogrammi finti.

## Costo (NON misurato sul pod con Firenze)
- Base: Lione Long sul pod 1,04 s/fotogramma effettivo (PAR=3, 1080p); Parigi 2,2 (1 processo). Ipotesi Firenze 1,0-2,2 s: **4,5-10 h, circa 2,3-5 EUR** a 0,5 EUR/h (prezzo A40 preso dal repo: leggere quello vero all'accensione).
- CPU locale (4 core, 8 campioni): 20,8 s (anno -51), 31,1 s (1436), 25,3 s (2026); le 48 s CPU precedenti sono un'altra macchina, non confrontabili, e non si convertono in tempo GPU.
- Costruzione scena locale ~5 min; RAM di picco 5,1 GB per processo (~15 GB con 3). VRAM non misurata.
- Soglia: dopo i primi 20 minuti di fotogrammi, se l'ETA supera 10 h, scrivere in chat.

## Incolla nel terminale del pod (A40, RAM >= 30 GB, disco >= 50 GB liberi), tutto insieme
```
cat > /workspace/go_firenze.sh <<'EOS'
cd /workspace
echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0. Termina il pod e cambia host."; exit 2; }
free -g | awk '/Mem:/{print "RAM GB", $2}'; df -h /workspace | tail -1
pgrep -f job_firenze.sh >/dev/null && { echo "STOP: render gia' in corso"; exit 1; }
[ -d city3d ] || git clone -q https://github.com/doctail/city3d || { echo "ERRORE: clone fallito"; exit 3; }
cd city3d && git fetch -q origin && git checkout -q 49bd124 || { echo "ERRORE: commit 49bd124 non disponibile"; exit 3; }
git log -1 --oneline
cat > /workspace/job_firenze.sh <<'EOJ'
cd /workspace/city3d
echo "VERSIONE: $(git log -1 --oneline)"
CITY=firenze PAR=${PAR:-3} bash par_render.sh && CITY=firenze bash run.sh cover && echo "=== TUTTO FINITO"
EOJ
nohup bash -c 'bash /workspace/job_firenze.sh 2>&1 | cat > /workspace/city3d/full.log' >/dev/null 2>&1 &
sleep 5
pgrep -f job_firenze.sh >/dev/null && echo "lanciato" || { echo "ERRORE: non partito"; tail -20 full.log; exit 1; }
EOS
bash /workspace/go_firenze.sh
```

## Banner (dopo 5-15 min): incollare l'uscita in chat
```
cd /workspace/city3d; pgrep -af job_firenze; grep -aE "VERSIONE|fotogrammi|uso:|RENDER|STOP|MANCANO|ERRORE|rror" full.log | cut -c1-200; grep -ahE "GPU OPTIX|modello vero|ERRORE|Traceback" out/par_day_*.log | cut -c1-150; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader
```
Attesi: `VERSIONE: 49bd124`, `fotogrammi 15840, ... %05d`, `uso: OPTIX`, `3 tratti, 3 alla volta, dispositivo OPTIX`, per ogni processo `modello vero` (david_marmo, david_bronzo, porcellino).
Se un tratto muore per memoria: `pkill -f job_firenze; pkill -f build_render`, poi `sed -i 's/PAR:-3/PAR:-2/' /workspace/job_firenze.sh` e rilanciare la riga `nohup` (con PAR diverso i tratti cambiano: prima `rm -rf /workspace/city3d/out/par_*`).

## Avanzamento (si ferma da solo)
```
cd /workspace/city3d; T0=$(date +%s); while :; do
 grep -aq "TUTTO FINITO" full.log && { echo FINITO; break; }
 pgrep -f job_firenze.sh >/dev/null || { echo "FERMO: processo non attivo"; tail -15 full.log; break; }
 E=$(( $(date +%s)-T0 )); B=$(cat out/par_day_*.log 2>/dev/null | grep -ac '\[build\]')
 D=$(find out/par_day_* out/full -name '*.jpg' 2>/dev/null | wc -l); R=$(find out/par_day_* out/full -name '*.jpg' -mmin -5 2>/dev/null | wc -l)
 [ $E -gt 900 ] && [ $B -eq 0 ] && [ $D -lt 15840 ] && { echo "FERMO: dopo 15 min nessuna riga [build]"; break; }
 [ $E -gt 2400 ] && [ $R -eq 0 ] && [ $D -lt 15840 ] && { echo "FERMO: nessun fotogramma nuovo da 5 min"; break; }
 echo "$(date +%H:%M) $D/15840 ultimi5min $R ETA_min $(( R>0 ? (15840-D)*5/R : -1 ))"; sleep 60; done
```
`-1` = scena in costruzione (normale all'inizio). Se la ripresa serve: rilanciare `bash /workspace/go_firenze.sh` (salta i fotogrammi gia' fatti). Se tutti i fotogrammi sono gia' in `out/full` e fallisce solo il video: NON rilanciare (rifarebbe tutto), `ffmpeg -framerate 24 -i out/full/%05d.jpg -c:v libx264 -crf 18 -pix_fmt yuv420p out/firenze_full.mp4; cp out/full/years.json out/`.

## Copertine
Le fa il job dopo il video (`run.sh cover`, camera `cover` di `city_firenze.json`): `out/firenze_cover_-59.jpg`, `out/firenze_cover_2026.jpg`. Inquadratura non ancora vista: controllarle.

## Si spegne il pod SOLO quando
1. `full.log` finisce con `=== TUTTO FINITO` (se fallisce solo la copertina, il video va bene lo stesso).
2. `cd /workspace/city3d/out && ls -l firenze_full.mp4 years.json firenze_cover_*.jpg && ffprobe -v error -show_entries format=duration -of csv=p=0 firenze_full.mp4` (660 s).
3. File scaricati con dimensioni uguali a `ls -l`.
4. Terminate (non Stop).

## Dopo il render (chat/agente, in locale)
```
cp years.json montaggio/years_firenze.json
python -m kit montaggio firenze --A waking.mp3 --B monument.mp3
<python con bpy> montaggio/labels_cam.py schedule_firenze.json montaggio/landmarks_firenze.json montaggio/labels_firenze.json
python -m kit montaggio firenze --A waking.mp3 --B monument.mp3 --overlay
```
(`labels_firenze.json` non c'e' ancora: va fatto prima dell'overlay.) Provati `labels_cam` (48 fotogrammi) e `kit_city`; overlay Remotion completo non provato.

## Montaggio sul PC (cmd, una riga; nessun filtro colore: la resa approvata resta com'e')
```
ffmpeg -y -i firenze_full.mp4 -c:v libvpx-vp9 -i firenze_overlay.webm -i firenze_audio.m4a -filter_complex "[1:v][0:v]scale2ref=flags=lanczos[o][b];[b][o]overlay=format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 18 -c:a copy -shortest -movflags +faststart firenze_finale.mp4
```

## LIGHT e gate (obbligatorio prima di ogni "ok")
LIGHT CON overlay e montaggio finale, spezzata:
```
ffmpeg -y -i firenze_finale.mp4 -vf scale=640:360 -c:v libx264 -preset veryfast -crf 28 -force_key_frames "expr:gte(t,n_forced*120)" -c:a aac -b:a 64k -f segment -segment_time 120 -reset_timestamps 1 -segment_start_number 1 firenze_light_%d.mp4
python kit/qa_light.py make firenze firenze_light_1.mp4 firenze_light_2.mp4 firenze_light_3.mp4 firenze_light_4.mp4 firenze_light_5.mp4 firenze_light_6.mp4
python kit/qa_light.py check firenze
```
Un verdetto per foglio in `QA_LIGHT_firenze.md`; il rapporto inizia con l'esito del gate e i secondi non guardati.
