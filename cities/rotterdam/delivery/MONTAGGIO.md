# Rotterdam Long: DOPO IL POD (sul PC Windows, senza usare il pod) — 22/12/2026
Pod spento. `rotterdam_pod.tar` (4.668.252.160 byte, 7.092 jpg) + `years.json` + `full.log` sono in `C:\Users\farig\Downloads`.
Ogni blocco = UNA riga da incollare in `cmd` (non PowerShell). Un passo alla volta: dopo ognuno controlla "Deve apparire". Nessun `.bat`.
Cartelle: repo `C:\Users\farig\Downloads\city3d`, lavoro `C:\Users\farig\Downloads\rotterdam_work`. Spazio libero: **~25 GB** (tar 4,7 + estratto 4,7 + giorno ricostruito ~9 + notte 0,7 + mp4 ~2); dopo il passo 3 si puo' cancellare il tar.
Python con `python -X utf8` (Windows altrimenti legge i json in cp1252). Nelle righe `&` separa comandi indipendenti (parte anche se il precedente fallisce): se un passo non mostra il "Deve apparire", NON andare avanti. [Certain: i passi 3-8 e l'audio sono stati provati in locale su Linux con file sintetici; su Windows reale NON provati, vedi in fondo.]

## 0. Prerequisiti (una volta; se li hai gia' dal Lione salta)
```
where python & where ffmpeg & where ffprobe & python --version & tar --version
```
Deve mostrare i percorsi e `Python 3.10` o piu'. Se manca qualcosa (poi riapri `cmd`): `winget install -e --id Python.Python.3.12 & winget install -e --id Gyan.FFmpeg`. Librerie:
```
python -m pip install numpy scipy opencv-python-headless pillow
```
Repo (zip, e' pubblico). **Deve essere quello aggiornato di oggi**: se `city3d` esiste gia', cancellalo (`rmdir /s /q C:\Users\farig\Downloads\city3d`) e scarica di nuovo:
```
cd /d C:\Users\farig\Downloads && curl.exe -L -o city3d.zip https://github.com/doctail/city3d/archive/refs/heads/main.zip && tar -xf city3d.zip && ren city3d-main city3d
```
Controllo (deve stampare 3 righe: due `def link` e il file piano):
```
findstr /c:"def link" C:\Users\farig\Downloads\city3d\dusk.py C:\Users\farig\Downloads\city3d\tools\render_sparse.py & dir /b C:\Users\farig\Downloads\city3d\cities\rotterdam\orbit\long\plan_day.json
```

## 1. Estrazione del tar (2-6 min)
```
mkdir C:\Users\farig\Downloads\rotterdam_work & tar -xf C:\Users\farig\Downloads\rotterdam_pod.tar -C C:\Users\farig\Downloads\rotterdam_work
```
Controllo:
```
dir /b C:\Users\farig\Downloads\rotterdam_work\full_r\*.jpg | find /c ".jpg" & dir /b C:\Users\farig\Downloads\rotterdam_work\night_r\*.jpg | find /c ".jpg" & dir /b C:\Users\farig\Downloads\rotterdam_work
```
Deve stampare **5772**, **1320**, poi `full_r night_r plan_day.json plan_night.json years.json`. Altri numeri: fermati e scrivi in chat.

## 2. Anni del pod = anni dell'overlay (5 s)
```
cd /d C:\Users\farig\Downloads\city3d && python -X utf8 montaggio\check_years_pod.py rotterdam C:\Users\farig\Downloads\rotterdam_work\years.json
```
Deve finire con `OK: overlay e video hanno gli stessi anni.` Se scrive `DIVERSI`: scrivi in chat (l'overlay si rifa').

## 3. Ricostruzione del GIORNO (la parte lunga: 40-100 min)
**Piano nuovo:** il `plan_day.json` dentro il tar e' quello PRIMA del rifacimento dell'apertura (5.463 fotogrammi veri): userebbe solo quelli e ricostruirebbe a vuoto i 309 nuovi. Si usa quindi il piano del repo (`cities\rotterdam\orbit\long\plan_day.json` = 5.772 veri, giorno 1-13201), non quello del tar.
Dei 13.201 fotogrammi del giorno 5.772 sono veri, 7.429 si ricostruiscono con `ffmpeg minterpolate` (stima ~0,55 s l'uno con 1 processo = ~70 min; con `--jobs 2` 35-70 min; `--jobs 2` e' il massimo, con 4 va in SIGSEGV). Se si interrompe, rilancia la stessa riga: riprende. Non c'e' barra: si guarda la cartella `full` (controllo sotto).
```
cd /d C:\Users\farig\Downloads\city3d && python -X utf8 tools\render_sparse.py fill cities\rotterdam\orbit\long\plan_day.json C:\Users\farig\Downloads\rotterdam_work\full_r C:\Users\farig\Downloads\rotterdam_work\full --jobs 2
```
Deve finire con `finale: 13201/14400 fotogrammi in ...\full`. Se si ferma con `mancano N fotogrammi renderizzati`: il tar non ha i frame del piano nuovo, scrivi in chat. Avanzamento da un'altra `cmd`: `dir /b C:\Users\farig\Downloads\rotterdam_work\full\*.jpg | find /c ".jpg"` (sale fino a 13201).
Notte (1.320 fotogrammi tutti veri: copia, pochi secondi):
```
cd /d C:\Users\farig\Downloads\city3d && python -X utf8 tools\render_sparse.py fill cities\rotterdam\orbit\long\plan_night.json C:\Users\farig\Downloads\rotterdam_work\night_r C:\Users\farig\Downloads\rotterdam_work\night --jobs 2
```
Deve finire con `finale: 1320/14400 fotogrammi in ...\night`.

## 4. Tramonto (1-3 min)
Fotogrammi 12961-13201: giorno -> tramonto -> ora blu -> notte (`dusk.py`); il resto e' collegato (hardlink).
```
cd /d C:\Users\farig\Downloads\city3d && python -X utf8 dusk.py C:\Users\farig\Downloads\rotterdam_work\full C:\Users\farig\Downloads\rotterdam_work\night C:\Users\farig\Downloads\rotterdam_work\mix 12961 14400
```
Deve finire con `[dusk] collegati 14160, tramonto/ora blu 240 fotogrammi (12961-13201)`. Prima ~120 righe `WARN ... can't open/read file: ...night\130xx.jpg` sono **normali** (la notte vera parte dal 13081).

## 5. Video: rotterdam_full.mp4 (10-25 min)
```
ffmpeg -y -framerate 24 -i C:\Users\farig\Downloads\rotterdam_work\mix\%05d.jpg -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p C:\Users\farig\Downloads\rotterdam_work\rotterdam_full.mp4
```
(`%05d` cosi' in `cmd`.) Controllo:
```
ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames,width,height,r_frame_rate -show_entries format=duration -of default=nw=1 C:\Users\farig\Downloads\rotterdam_work\rotterdam_full.mp4
```
Deve mostrare `width=1920`, `height=1080`, `r_frame_rate=24/1`, `nb_frames=14400`, `duration=600.000000`. Tieni `mix` finche' il video non e' approvato; poi `rmdir /s /q ...\full ...\full_r` se serve spazio.

## 6. Copertine: fotogrammi veri pieni (secondi)
Senza overlay, 1920x1080, copiati dal `mix` (nessuna ricompressione): Erasmusbrug finito (11101), Rotterdam 1340 (253), Markthal (11800), notte (13801).
```
cd /d C:\Users\farig\Downloads\rotterdam_work && copy mix\11101.jpg cover_erasmus.jpg & copy mix\00253.jpg cover_1340.jpg & copy mix\11800.jpg cover_markthal.jpg & copy mix\13801.jpg cover_night.jpg
```
Deve creare 4 jpg. Mandameli in chat (la miniatura si compone da questi: brief in `METADATA.md`).

## 7. Audio (1-2 min; non dipende dal pod, si puo' fare anche prima)
Le due musiche sono in `C:\Users\farig\Downloads`. Controllo nomi:
```
dir "C:\Users\farig\Downloads\Waking to Reality - Unicorn Heads.mp3" "C:\Users\farig\Downloads\Monument - TrackTribe.mp3"
```
Deve elencare 2 file (altrimenti manda l'output di `dir C:\Users\farig\Downloads\*.mp3`). Poi (A = Waking to Reality, B = Monument; il cambio A->B avviene su una sosta, a ~272,7 s = City Hall; la musica segue il video):
```
cd /d C:\Users\farig\Downloads\city3d && python -X utf8 montaggio\sfx_kit.py rotterdam --A "C:\Users\farig\Downloads\Waking to Reality - Unicorn Heads.mp3" --B "C:\Users\farig\Downloads\Monument - TrackTribe.mp3" --schedule cities\rotterdam\orbit\long\schedule_long.json --out C:\Users\farig\Downloads\rotterdam_work
```
Deve elencare gli effetti (provato con mp3 sintetici: 17 effetti) e finire con `ok ...rotterdam_audio.m4a: 600.0 s, misurato ... LUFS -> -14.0 LUFS, picco vero ... dBTP` (<= -1,4) e `rotterdam_short_audio.m4a: 28.0 s`. File: `rotterdam_work\rotterdam_audio.m4a`.

## 8. Overlay e montaggio finale
L'overlay (HUD, anni, schede, etichette, Subscribe, CTA, Sources con "TIMELAPSE CITIES") e' stato reso qui sullo schedule da 600 s: ti arriva in 2 file (< 30 MB l'uno) `rotterdam_overlay_1.webm` (fotogrammi 0-7199) e `rotterdam_overlay_2.webm` (7200-14399). Mettili in `C:\Users\farig\Downloads\rotterdam_work`, insieme a `rotterdam_full.mp4` e `rotterdam_audio.m4a`. Unione:
```
cd /d C:\Users\farig\Downloads\rotterdam_work && (echo file rotterdam_overlay_1.webm)>list.txt && (echo file rotterdam_overlay_2.webm)>>list.txt && ffmpeg -y -f concat -safe 0 -i list.txt -c copy rotterdam_overlay.webm
```
Deve creare `rotterdam_overlay.webm` (600 s). Montaggio (**30-60 min**, preset slow):
```
cd /d C:\Users\farig\Downloads\rotterdam_work && ffmpeg -y -i rotterdam_full.mp4 -c:v libvpx-vp9 -i rotterdam_overlay.webm -i rotterdam_audio.m4a -filter_complex "[0:v]eq=contrast=1.03:saturation=1.08[b];[1:v][b]scale2ref=flags=lanczos[o][b2];[b2][o]overlay=format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 18 -c:a copy -shortest -movflags +faststart rotterdam_finale.mp4
```
Controllo: `ffprobe -v error -show_entries format=duration -of default=nw=1 C:\Users\farig\Downloads\rotterdam_work\rotterdam_finale.mp4` -> `duration=600.0...` (piu' corta = `-shortest` ha tagliato le schede finali: scrivi in chat). **Niente cold open** (R14): il video parte com'e'.

## 9. Versione LIGHT per la chat (3-6 min)
640x360 in 4 parti da 3 minuti (`rotterdam_light_00.mp4` ... `_03.mp4`, ~8-15 MB l'una): mandale in chat. La chat le guarda con `python kit/qa_light.py make rotterdam <parti>` (un foglio di 12 fotogrammi ogni 2,5 s, 20 fogli in tutto) e dice ok solo con `qa_light.py check rotterdam` verde.
```
cd /d C:\Users\farig\Downloads\rotterdam_work && ffmpeg -y -i rotterdam_finale.mp4 -vf scale=640:360 -c:v libx264 -preset fast -crf 28 -c:a aac -b:a 64k -force_key_frames "expr:gte(t,n_forced*180)" -f segment -segment_time 180 -reset_timestamps 1 rotterdam_light_%02d.mp4
```
Deve creare 4 file (`dir rotterdam_light_*.mp4`).

## Overlay: cosa e' stato fatto qui e cosa resta
FATTO qui (nel repo): `years_rotterdam.json` (14.400 fotogrammi dallo schedule da 600 s; i vecchi file del video precedente erano stantii e sono stati rigenerati), `eventi_rotterdam.json` (16 soste, 59 schede, Subscribe a 134 s, CTA 587,5-592 s, Sources 592-600 s), `labels_rotterdam.json` (`labels_cam.py`, 14 monumenti, 14.401 fotogrammi), `labs_rotterdam.json` (14 finestre dagli `zoom_t`), `kit_rotterdam.json`; render completo dell'overlay (`ov_kit.sh rotterdam`).
Modifiche a `story.json`: Subscribe da 10 s a 134 s (a 10 s cadeva su titolo e scheda); tolto il capitolo "A Dam on the Rotte" (collideva col testo di apertura e col titolo ROTTERDAM); `label_years` spento (le etichette "Erasmus Bridge · 1990" contraddicevano la didascalia "1996"); fonti: 3DBAG (TU Delft, CC BY 4.0) e OpenStreetMap (ODbL) al posto della sola BAG.
Marchio "TIMELAPSE CITIES": SOLO nelle schede finali (Sources 592-600 s = fotogrammi 14208-14399): l'unico pezzo overlay che dipende dal nome e' l'ultimo (da fotogramma 13600, `p_13600`). Cambio nome = si rifa' solo quello (cancella `out\rotterdam_overlay_pezzi\p_13600.*` e rilancia `ov_kit.sh`).
RESTA dopo il montaggio: guardare l'overlay sul VIDEO vero (R13: schede ed etichette rispetto a cio' che la camera inquadra) dalle 4 parti LIGHT; la miniatura dai 4 jpg; conferma capitoli sul video.

## Cosa e' provato e cosa no
PROVATO (Linux, 4 core): `fill` (minterpolate) su fotogrammi 1920x1080, `dusk.py` e video ffmpeg su set di prova con la stessa logica; merge e LIGHT su file di prova; `sfx_kit.py` con mp3 sintetici lunghi 330 e 400 s (nomi con spazi e trattino): 600,0 s, -14,0 LUFS, -1,5 dBTP; piano nuovo: `subset` da `piano.json` = 5.772 giorno + 1.320 notte (coincidono col conteggio dei jpg del tar); overlay: 25+ fotogrammi fermi controllati a mano sullo schedule vero.
NON PROVATO: nessuna riga su Windows reale; tempi di `minterpolate` sui fotogrammi veri di Rotterdam; musiche vere (cambio A->B non ascoltato; se B e' piu' corta del necessario l'audio torna ad A da solo); che il tar contenga proprio i fotogrammi del piano nuovo (lo dice `fill` al passo 3: errore `mancano N`); `years.json` del pod (passo 2).
