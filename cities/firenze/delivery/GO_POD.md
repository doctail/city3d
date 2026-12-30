# Firenze (Timelapse Cities): GO POD (Long + 3 Short, un solo lancio). PRONTO, non lanciato: serve il GO scritto della chat.

**Commit di render: `9bc6424`** (branch `claude/practical-turing-iuw3sv`, MAI `main`, nessun `git pull`). Long: 660 s, 15.840 fotogrammi 1920x1080, 24 fps, 8 campioni, `par_render.sh` con 3 processi. Short: Duomo, Palazzo Vecchio, Ponte Vecchio, 192 fotogrammi l'uno a 8 s (tutti, 1080x1920 nativi, 8 campioni), dentro la stessa scena del Long (`tools/monument_short/firenze_pod.sh`), MP4 finiti. Come `short.py`: apertura e finale di notte sul monumento finito, in mezzo costruzione di giorno e tramonto, con impalcature di legno. Tre passate di luce (`--light day|sunset|night`, 831 fotogrammi in tutto, tre costruzioni di scena) fuse nella scritta. Cambia anche il Long rispetto a `49bd124` (correzioni 25/12): ponti antichi lastricati in pietra invece che asfaltati (49-573 s), Santa Reparata sotto la nuova cattedrale (94-298 s), piazza del Duomo in terra fino al 1420 (238-312 s), esedre dal 1439 (312-335 s), piu' il recap 627-645 s. I blocchi `lm_ground`, `scaffold` e `night_glow` di `build_render.py` si attivano solo con la regia degli Short.

## Verificato in locale (25-26/12, clone pulito)
- Dati da `data_firenze_src` + `hist_firenze.py`: OK (`data_firenze.sh` serve solo a scaricare i dati grezzi, sul pod non si usa; non rilanciato).
- Mesh delle scansioni caricate (David marmo, David bronzo, Porcellino). `view_gate` OK.
- `kit gate`: `kit qa` WARN (nessun FAIL); unico FAIL "monumenti su acqua" = solo ponti e pescaie, corretto con `water_ok` (dati di render identici al byte); `--water-only` PASS.
- WARN aperti: zona romana -59 meno densa del 2026; aree vuote/viali 1800-1950; 15,0 s senza novita' a 49-64 s.
- `par_render.sh`: corretti 2 errori bloccanti (usciva dopo `uso: OPTIX`; nomi a 4/5 cifre che rompevano ffmpeg). Provati preparazione fino al render (qui senza GPU) e unione/video con 15.840 fotogrammi finti.

## Short: verificato e no
- Fotogrammi veri della scena del Long guardati uno per uno (4 momenti per Short piu' i momenti di costruzione), CPU locale, 540x960. Foglio: `short_fogli5.jpg` (apertura notte, costruzione, tramonto, notte finale).
- Crescita: senza `lm_ground` il tetto di Palazzo Vecchio e parti di Duomo e Uffizi restavano sospesi; ora crescono dal suolo e dopo il loro appoggio. Controllato a campione, non su tutti i fotogrammi.
- David e' piu' grande del vero (modello del Long); Nettuno e Perseo non ci sono.
- Da clone pulito di `9bc6424`: `firenze_pod.sh --test` rc 0 (12 fotogrammi, 3 passate, foglio guardato); `build_render.py` rispetto a `6379dcf` ha solo aggiunte attive con la regia degli Short; scritte, mp4 e tar provati con fotogrammi finti.
- Resta: 1296-1380 il cantiere del Duomo e' uno spiazzo in terra con i muri che salgono; Santa Reparata (ricostruzione ipotetica) quasi nascosta dentro.
- Gate acqua monumenti e `view_gate` rifatti dopo le correzioni: PASS / OK; il resto di `kit gate` non rifatto.
- NON verificato: video in movimento, tempo per fotogramma su GPU, OPTIX sul pod, job intero sul pod.

## Costo (NON misurato sul pod con Firenze)
- Base Long: Lione sul pod 1,04 s/fotogramma effettivo (PAR=3, 1080p); Parigi 2,2 (1 processo). Ipotesi Firenze 1,0-2,2 s: 4,5-10 h.
- Short: 831 fotogrammi 1080x1920 (stessi pixel del Long), 1 processo, ipotesi 1-3 s piu' tre costruzioni di scena: 0,8-1,5 h. Misurato solo su CPU locale a 540x960: 9-15 min di costruzione e pulizia scena per passata, 7 s/fotogramma.
- **Totale 5,5-12 h, circa 3-6 EUR** a 0,5 EUR/h (prezzo A40 preso dal repo: leggere quello vero all'accensione).
- Soglia: dopo i primi 20 minuti di fotogrammi, se l'ETA del Long supera 10 h, scrivere in chat.

## Incolla nel terminale del pod (A40, RAM >= 30 GB, disco >= 50 GB liberi), una riga
```
mkdir -p /workspace && cd /workspace && { [ -d city3d ] || git clone -q https://github.com/doctail/city3d; } && git -C city3d fetch -q origin && git -C city3d show ff88219:cities/firenze/delivery/go_firenze.sh > go_firenze.sh && bash go_firenze.sh
```
Lo script si ferma con `STOP` se la GPU non e' una A40 con cuInit = 0, stampa `lanciato` solo se il processo esiste, altrimenti `ERRORE: non partito`. Ordine del job: Long, copertine, 3 Short (se il Long fallisce gli Short partono lo stesso). Se la GPU non risponde negli Short, `build_render.py` si ferma (nessun render su CPU).

## Banner (dopo 5-15 min): incollare l'uscita in chat
```
cd /workspace/city3d; pgrep -af job_firenze; grep -aE "VERSIONE|fotogrammi|uso:|RENDER|STOP|MANCANO|ERRORE|rror" full.log | cut -c1-200; grep -ahE "GPU OPTIX|modello vero|ERRORE|Traceback" out/par_day_*.log | cut -c1-150; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader
```
Attesi: `VERSIONE: 9bc6424`, `fotogrammi 15840, ... %05d`, `uso: OPTIX`, `3 tratti, 3 alla volta, dispositivo OPTIX`, per ogni processo `modello vero` (david_marmo, david_bronzo, porcellino).
Se un tratto muore per memoria: `pkill -f job_firenze; pkill -f build_render`, poi `sed -i 's/PAR:-3/PAR:-2/' /workspace/job_firenze.sh` e rilanciare la riga `nohup` (con PAR diverso i tratti cambiano: prima `rm -rf /workspace/city3d/out/par_*`).

## Avanzamento (si ferma da solo)
```
bash /workspace/avanza.sh
```
Mostra `LONG n/15840`, poi `SHORT n/831` (righe `[build] GPU OPTIX` e `fotogramma` in `full.log`). `-1` = scena in costruzione. Ripresa: rilanciare `bash /workspace/go_firenze.sh` (se `out/firenze_full.mp4` e' intero salta il Long; gli Short saltano i fotogrammi gia' fatti). Se tutti i fotogrammi del Long sono in `out/full` e fallisce solo il video: PRIMA di rilanciare fare `ffmpeg -framerate 24 -i out/full/%05d.jpg -c:v libx264 -crf 18 -pix_fmt yuv420p out/firenze_full.mp4; cp out/full/years.json out/` (altrimenti rifa' tutto).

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
