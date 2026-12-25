# Firenze (Timelapse Cities): GO POD (Long + 3 Short, un solo lancio). PRONTO, non lanciato: serve il GO scritto della chat.

**Commit di render: `7981530`** (branch `claude/practical-turing-iuw3sv`, MAI `main`, nessun `git pull`). Long: 660 s, 15.840 fotogrammi 1920x1080, 24 fps, 8 campioni, `par_render.sh` con 3 processi. Short: Duomo, Palazzo Vecchio, Ponte Vecchio, 192 fotogrammi l'uno (tutti, 720x1280 portati a 1080x1920, 12 campioni), MP4 finiti. I file di render del Long sono identici a `49bd124` (diff vuoto fuori da `tools/monument_short` e `delivery`).

## Verificato in locale (25/12, clone pulito)
- Dati da `data_firenze_src` + `hist_firenze.py`: OK (`data_firenze.sh` serve solo a scaricare i dati grezzi, sul pod non si usa; non rilanciato).
- Mesh delle scansioni caricate (David marmo, David bronzo, Porcellino). `view_gate` OK.
- `kit gate`: `kit qa` WARN (nessun FAIL); unico FAIL "monumenti su acqua" = solo ponti e pescaie, corretto con `water_ok` (dati di render identici al byte); `--water-only` PASS.
- WARN aperti: zona romana -59 meno densa del 2026; aree vuote/viali 1800-1950; 15,0 s senza novita' a 49-64 s.
- `par_render.sh`: corretti 2 errori bloccanti (usciva dopo `uso: OPTIX`; nomi a 4/5 cifre che rompevano ffmpeg). Provati preparazione fino al render (qui senza GPU) e unione/video con 15.840 fotogrammi finti.

## Short: verificato e no
- `--test` guardati (inizio, meta', fine) in locale su CPU; prova di `--test` da clone pulito del commit: OK.
- Colore: resa del Long (`grade`, "colore C"), luce di giorno fino alla fine (lo stile Valencia finiva di notte: a Firenze diventava scuro).
- Palazzo Vecchio: David a 0,4 della misura del Long (li' e' circa 4 volte il vero). Duomo: Battistero gia' in piedi.
- NON verificato: video completi in movimento, tempo per fotogramma su GPU, `bpy` 5.1.2 con OPTIX su questo pod, script del job intero sul pod.

## Costo (NON misurato sul pod con Firenze)
- Base: Lione Long sul pod 1,04 s/fotogramma effettivo (PAR=3, 1080p); Parigi 2,2 (1 processo). Ipotesi Firenze 1,0-2,2 s: Long 4,5-10 h.
- Short: 576 fotogrammi; base: circa 18 s/fotogramma su CPU locale (4 core, 720x1280, 12 campioni); su A40 ipotesi 2-8 s: 0,5-1,5 h con installazione.
- **Totale 5-11,5 h, circa 2,5-5,8 EUR** a 0,5 EUR/h (prezzo A40 preso dal repo: leggere quello vero all'accensione).
- CPU locale (4 core, 8 campioni): 20,8 s (anno -51), 31,1 s (1436), 25,3 s (2026); le 48 s CPU precedenti sono un'altra macchina, non confrontabili, e non si convertono in tempo GPU.
- Costruzione scena locale ~5 min; RAM di picco 5,1 GB per processo (~15 GB con 3). VRAM non misurata.
- Soglia: dopo i primi 20 minuti di fotogrammi, se l'ETA del Long supera 10 h, scrivere in chat.

## Incolla nel terminale del pod (A40, RAM >= 30 GB, disco >= 50 GB liberi), una riga
```
mkdir -p /workspace && cd /workspace && { [ -d city3d ] || git clone -q https://github.com/doctail/city3d; } && git -C city3d fetch -q origin && git -C city3d show ca037f0:cities/firenze/delivery/go_firenze.sh > go_firenze.sh && bash go_firenze.sh
```
Lo script si ferma con `STOP` se la GPU non e' una A40 con cuInit = 0, stampa `lanciato` solo se il processo esiste, altrimenti `ERRORE: non partito`. Ordine del job: Long, copertine, 3 Short (se il Long fallisce gli Short partono lo stesso). Uno Short che renderizza su CPU viene fermato.

## Banner (dopo 5-15 min): incollare l'uscita in chat
```
cd /workspace/city3d; pgrep -af job_firenze; grep -aE "VERSIONE|fotogrammi|uso:|RENDER|STOP|MANCANO|ERRORE|rror" full.log | cut -c1-200; grep -ahE "GPU OPTIX|modello vero|ERRORE|Traceback" out/par_day_*.log | cut -c1-150; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader
```
Attesi: `VERSIONE: 7981530`, `fotogrammi 15840, ... %05d`, `uso: OPTIX`, `3 tratti, 3 alla volta, dispositivo OPTIX`, per ogni processo `modello vero` (david_marmo, david_bronzo, porcellino).
Se un tratto muore per memoria: `pkill -f job_firenze; pkill -f build_render`, poi `sed -i 's/PAR:-3/PAR:-2/' /workspace/job_firenze.sh` e rilanciare la riga `nohup` (con PAR diverso i tratti cambiano: prima `rm -rf /workspace/city3d/out/par_*`).

## Avanzamento (si ferma da solo)
```
bash /workspace/avanza.sh
```
Mostra `LONG n/15840`, poi `SHORT n/576` (riga `MONUMENTO ... | OPTIX` per ogni Short in `full.log`). `-1` = scena in costruzione. Ripresa: rilanciare `bash /workspace/go_firenze.sh` (se `out/firenze_full.mp4` e' intero salta il Long; gli Short saltano i fotogrammi gia' fatti). Se tutti i fotogrammi del Long sono in `out/full` e fallisce solo il video: PRIMA di rilanciare fare `ffmpeg -framerate 24 -i out/full/%05d.jpg -c:v libx264 -crf 18 -pix_fmt yuv420p out/firenze_full.mp4; cp out/full/years.json out/` (altrimenti rifa' tutto).

## Copertine
Le fa il job dopo il video (`run.sh cover`, camera `cover` di `city_firenze.json`): `out/firenze_cover_-59.jpg`, `out/firenze_cover_2026.jpg`. Inquadratura non ancora vista: controllarle.

## Si spegne il pod SOLO quando
1. `full.log` finisce con `=== TUTTO FINITO` (se fallisce solo la copertina, va bene lo stesso).
2. `cd /workspace/city3d/out && ls -l firenze_full.mp4 years.json firenze_cover_*.jpg firenze_short_mon.tar firenze_short_mon/*.mp4 && ffprobe -v error -show_entries format=duration -of csv=p=0 firenze_full.mp4` (660 s; 3 Short: `florence_cathedral_short.mp4`, `palazzo_vecchio_short.mp4`, `ponte_vecchio_short.mp4`, 8 s).
3. Scaricati `firenze_full.mp4`, `years.json`, le copertine e `firenze_short_mon.tar`, con dimensioni uguali a `ls -l`.
4. Terminate (non Stop).

Short: nessun montaggio; consegna da `athens-properties/consegne/firenze/`, testi in `SHORT_METADATA.md` (nessun link al Long).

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
