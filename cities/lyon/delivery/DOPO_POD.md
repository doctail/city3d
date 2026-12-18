# Lione Long: DOPO IL POD (sul PC Windows di Fabio) — 18/12/2026
Pod finito: 7.285 s = 2,0 h con PAR=3 (stima era 3,5 h). `lyon_pod.tar` (4,7 GB) e' in `C:\Users\farig\Downloads` (cartella di default per ogni download e per le due musiche).
Ogni blocco sotto e' UNA riga da incollare in `cmd` (non PowerShell). Un passo alla volta: dopo ognuno controlla "Deve apparire". Nessun `.bat`.
Cartelle: repo `C:\Users\farig\Downloads\city3d`, lavoro `C:\Users\farig\Downloads\lyon_work`. Spazio libero richiesto: **~25 GB** (tar 4,7 + estratto 4,7 + giorno ricostruito ~9 + notte 0,7 + mp4 ~2); dopo il passo 3 si puo' cancellare il tar.
Tutti i comandi Python usano `python -X utf8` (Windows altrimenti legge i json in cp1252 e si rompe sugli accenti). [Certain: i passi 3-7 e l'audio sono stati provati in locale su Linux con file sintetici; su Windows reale NON provati, vedi "Cosa e' provato" in fondo.]

## 0. Prerequisiti (una volta)
Controllo:
```
where python & where ffmpeg & where ffprobe & python --version & tar --version
```
Deve mostrare un percorso per `python`, `ffmpeg`, `ffprobe` e `Python 3.10` o piu' nuovo (`tar` e' `bsdtar`, c'e' gia' in Windows 10/11). Se manca qualcosa (poi chiudi e riapri `cmd`):
```
winget install -e --id Python.Python.3.12 & winget install -e --id Gyan.FFmpeg
```
Librerie Python (numpy, scipy per l'audio, opencv per il tramonto, pillow per gli Short):
```
python -m pip install numpy scipy opencv-python-headless pillow
```
Deve finire con `Successfully installed ...` (o `Requirement already satisfied`). **Non servono** Blender/bpy, Node, Git. Il repo si scarica come zip (il repo e' pubblico, il pod lo clonava senza credenziali):
```
cd /d C:\Users\farig\Downloads && curl.exe -L -o city3d.zip https://github.com/doctail/city3d/archive/refs/heads/main.zip && tar -xf city3d.zip && ren city3d-main city3d
```
Se la cartella `city3d` esiste gia' (clone vecchio): `cd /d C:\Users\farig\Downloads\city3d && git pull origin main`. Controllo che il codice sia quello giusto (cerca `def link`, introdotta il 18/12 per Windows senza symlink):
```
findstr /c:"def link" C:\Users\farig\Downloads\city3d\dusk.py C:\Users\farig\Downloads\city3d\tools\render_sparse.py
```
Deve stampare 2 righe (una per file). Se non stampa nulla, il repo e' vecchio: ripeti il download.

## 1. Estrazione del tar (2-6 min)
```
mkdir C:\Users\farig\Downloads\lyon_work & tar -xf C:\Users\farig\Downloads\lyon_pod.tar -C C:\Users\farig\Downloads\lyon_work
```
Controllo (due numeri e i file):
```
dir /b C:\Users\farig\Downloads\lyon_work\full_r\*.jpg | find /c ".jpg" & dir /b C:\Users\farig\Downloads\lyon_work\night_r\*.jpg | find /c ".jpg" & dir /b C:\Users\farig\Downloads\lyon_work
```
Deve stampare **5922**, **1080**, poi l'elenco `full_r night_r plan_day.json plan_night.json years.json`. Se i numeri sono diversi: fermati e scrivi in chat.

## 2. Anni del pod = anni dell'overlay (5 s)
```
cd /d C:\Users\farig\Downloads\city3d && python -X utf8 montaggio\check_years_pod.py lyon C:\Users\farig\Downloads\lyon_work\years.json
```
Deve finire con `OK: overlay e video hanno gli stessi anni.` Se scrive `DIVERSI` (successe a NYC: 119 fotogrammi in meno): scrivi in chat, l'overlay si rifa' (lo faccio io).

## 3. Ricostruzione del GIORNO (la parte lunga)
Dei 13.441 fotogrammi del giorno il pod ne ha fatti 5.922 veri; gli altri 7.519 si ricostruiscono con `ffmpeg minterpolate`. **Stima onesta: ~0,55 s a fotogramma a 1080p su un solo processo (misurato su 72 fotogrammi 1920x1080 di una scena di prova, 4 core) = ~70 min con 1 processo, ~35-70 min con `--jobs 2`; sulla scena vera puo' essere piu' lento (minterpolate dipende dal movimento): 40-100 min.** Non c'e' barra di avanzamento: la cartella `full` si riempie (controllo sotto). `--jobs 2` e' il massimo (con 4 minterpolate va in SIGSEGV). Se si interrompe, rilancia la stessa riga: riprende dai blocchi finiti.
```
cd /d C:\Users\farig\Downloads\city3d && python -X utf8 tools\render_sparse.py fill C:\Users\farig\Downloads\lyon_work\plan_day.json C:\Users\farig\Downloads\lyon_work\full_r C:\Users\farig\Downloads\lyon_work\full --jobs 2
```
Deve finire con `finale: 13441/14400 fotogrammi in ...\full` (13.441 = giorno fino a 10 s dopo l'inizio della notte, e' giusto). Per vedere l'avanzamento da un'altra finestra `cmd`: `dir /b C:\Users\farig\Downloads\lyon_work\full\*.jpg | find /c ".jpg"` (sale fino a 13441).
Notte (i 1.080 fotogrammi sono tutti veri: questa riga li copia, pochi secondi):
```
cd /d C:\Users\farig\Downloads\city3d && python -X utf8 tools\render_sparse.py fill C:\Users\farig\Downloads\lyon_work\plan_night.json C:\Users\farig\Downloads\lyon_work\night_r C:\Users\farig\Downloads\lyon_work\night --jobs 2
```
Deve finire con `finale: 1080/14400 fotogrammi in ...\night`.

## 4. Tramonto (1-3 min)
Fotogrammi 13.201-13.441: giorno -> tramonto -> ora blu -> notte (`dusk.py`). Il resto viene collegato (hardlink, non occupa spazio).
```
cd /d C:\Users\farig\Downloads\city3d && python -X utf8 dusk.py C:\Users\farig\Downloads\lyon_work\full C:\Users\farig\Downloads\lyon_work\night C:\Users\farig\Downloads\lyon_work\mix 13201 14400
```
Deve finire con `[dusk] collegati 14160, tramonto/ora blu 240 fotogrammi (13201-13441)`. Prima possono comparire ~120 righe `WARN ... can't open/read file: ...night\132xx.jpg`: **normali** (la notte vera parte dal 13.321, i primi 120 fotogrammi del tramonto usano solo il giorno).

## 5. Video: lyon_full.mp4 (10-25 min)
```
ffmpeg -y -framerate 24 -i C:\Users\farig\Downloads\lyon_work\mix\%05d.jpg -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p C:\Users\farig\Downloads\lyon_work\lyon_full.mp4
```
(In `cmd` si scrive `%05d` cosi', non `%%05d`.) Controllo: durata 600 s e 14.400 fotogrammi:
```
ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames,width,height,r_frame_rate -show_entries format=duration -of default=nw=1 C:\Users\farig\Downloads\lyon_work\lyon_full.mp4
```
Deve mostrare `width=1920`, `height=1080`, `r_frame_rate=24/1`, `nb_frames=14400`, `duration=600.000000`. Poi si puo' cancellare il tar e le cartelle intermedie (`rmdir /s /q ...\full` e `...\full_r`) se serve spazio; **tieni** `mix` finche' il video non e' approvato.

## 6. Copertine estratte dal video (secondi)
Senza overlay, 1920x1080: Lugdunum anno 100 (58 s), assedio 1793 (272,5 s), Lione oggi di giorno (545 s), notte 2026 (575 s). Un file per riga di comando, le quattro in una:
```
cd /d C:\Users\farig\Downloads\lyon_work && ffmpeg -y -ss 58 -i lyon_full.mp4 -frames:v 1 -q:v 2 cover_roman_100.jpg & ffmpeg -y -ss 272.5 -i lyon_full.mp4 -frames:v 1 -q:v 2 cover_1793.jpg & ffmpeg -y -ss 545 -i lyon_full.mp4 -frames:v 1 -q:v 2 cover_now_day.jpg & ffmpeg -y -ss 575 -i lyon_full.mp4 -frames:v 1 -q:v 2 cover_now_night.jpg
```
Deve creare i 4 jpg. Mandameli in chat (la miniatura si compone da questi; le vecchie in `cities/lyon/copertina/` sono di un altro render).

## 7. Audio (1-2 min; si puo' fare anche PRIMA, non dipende dal pod)
Le due musiche sono sempre in `C:\Users\farig\Downloads`. Controllo dei nomi (hanno spazi e trattino, per questo vanno tra virgolette):
```
dir "C:\Users\farig\Downloads\Waking to Reality - Unicorn Heads.mp3" "C:\Users\farig\Downloads\Monument - TrackTribe.mp3"
```
Deve elencare i 2 file. Se scrive `File Not Found` il nome e' diverso: manda l'output di `dir C:\Users\farig\Downloads\*.mp3`. Poi (A = Waking, B = Monument da 260 s, cambio coperto dalla sosta di Place Bellecour a 4:07):
```
cd /d C:\Users\farig\Downloads\city3d && python -X utf8 montaggio\sfx_kit.py lyon --A "C:\Users\farig\Downloads\Waking to Reality - Unicorn Heads.mp3" --B "C:\Users\farig\Downloads\Monument - TrackTribe.mp3" --schedule cities\lyon\orbit\long\schedule_long.json --out C:\Users\farig\Downloads\lyon_work
```
Deve elencare gli effetti (bell, crowd, cannon, hammer, boom, water, crash, build, train...) e finire con `ok ...lyon_audio.m4a: 600.0 s, misurato ... LUFS -> -14.0 LUFS, picco vero ... dBTP` (picco vero <= -1,4) e `lyon_short_audio.m4a: 28.0 s`. File: `lyon_work\lyon_audio.m4a`.

## 8. Overlay (grafica) e montaggio finale
L'overlay (HUD, anni, schede, etichette, Subscribe, CTA, Sources con "TIMELAPSE CITIES") e' stato reso qui sullo schedule da 600 s e ti arriva in 2 file (< 30 MB l'uno): `lyon_overlay_1.webm` (fotogrammi 0-7199) e `lyon_overlay_2.webm` (7200-14399). Mettili in `C:\Users\farig\Downloads\lyon_work` insieme a `lyon_full.mp4` e `lyon_audio.m4a`. Prima unione dei due pezzi:
```
cd /d C:\Users\farig\Downloads\lyon_work && (echo file lyon_overlay_1.webm)>list.txt && (echo file lyon_overlay_2.webm)>>list.txt && ffmpeg -y -f concat -safe 0 -i list.txt -c copy lyon_overlay.webm
```
Deve creare `lyon_overlay.webm` (600 s). Poi il montaggio (identico a NYC: stesso filtro, slug `lyon`; **30-60 min**, preset slow):
```
cd /d C:\Users\farig\Downloads\lyon_work && ffmpeg -y -i lyon_full.mp4 -c:v libvpx-vp9 -i lyon_overlay.webm -i lyon_audio.m4a -filter_complex "[0:v]eq=contrast=1.03:saturation=1.08[b];[1:v][b]scale2ref=flags=lanczos[o][b2];[b2][o]overlay=format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 18 -c:a copy -shortest -movflags +faststart lyon_finale.mp4
```
Deve creare `lyon_finale.mp4` di 600 s. Controllo: `ffprobe -v error -show_entries format=duration -of default=nw=1 C:\Users\farig\Downloads\lyon_work\lyon_finale.mp4` -> `duration=600.0...` (se e' piu' corta `-shortest` ha tagliato le schede finali: scrivi in chat). **Niente cold open** (regola NYC R14): il video parte com'e'.

## 9. Versione LIGHT per la chat (3-6 min)
640x360, in 4 parti da 3 minuti (`lyon_light_00.mp4` ... `_03.mp4`, ~8-15 MB l'una, con audio a 64 kbit): mandale in chat, io guardo un fotogramma ogni 2-3 s prima di dire ok.
```
cd /d C:\Users\farig\Downloads\lyon_work && ffmpeg -y -i lyon_finale.mp4 -vf scale=640:360 -c:v libx264 -preset fast -crf 28 -c:a aac -b:a 64k -force_key_frames "expr:gte(t,n_forced*180)" -f segment -segment_time 180 -reset_timestamps 1 lyon_light_%02d.mp4
```
Deve creare 4 file (`dir lyon_light_*.mp4`).

## Cosa dell'overlay si poteva fare solo DOPO il tar (e cosa resta)
FATTO qui (non richiede i fotogrammi): `years_lyon.json` (14.400 fotogrammi, dallo schedule), `eventi_lyon.json`, `labels_lyon.json` (`labels_cam.py` con bpy 5.3.1, 15 monumenti, 14.401 fotogrammi, quota del suolo dal DEM: senza il DEM le etichette cadevano sotto il quadro), `labs_lyon.json` (17 finestre, generate da `montaggio/labs_lyon.py` dagli `zoom_t` dello schedule), `kit_lyon.json` (`kit_city.py --schedule cities/lyon/orbit/long/schedule_long.json`), e render completo dell'overlay (`ov_kit.sh lyon`, 14.400 fotogrammi). Testi in inglese americano, marchio "Timelapse Cities" nelle sole schede finali (`story.montaggio.channel`; prima l'overlay avrebbe scritto "YEAR BUILT"). Controllati a occhio 11 fotogrammi dell'overlay sui fotogrammi di `qa/` di una versione precedente dello schedule (il fondo non corrisponde sempre all'anno: guardavo solo testi e posizioni).
Date delle schede riletti da fonte (WebFetch, 18/12): Claudius 10 a.C. e 43-47 d.C., fondazione 43 a.C. "dibattuta", fiere di Luigi XI 1461-83, metro (linea C 1974, A e B 1978): confermati su `History of Lyon` (S2). Ponti: Pasteur distrutto il 2/9/1944 e riaperto 1952, Lafayette riaperto 1946, Ainay mai ricostruito (S6): confermati. Canuts: 1831 (rivolta 21-22 nov, Soult 3 dic, ~100 soldati e 69 civili morti) e 1834 (9-15 aprile): confermati (S3). **Corretta 1 scheda**: "A fort to watch the hill" diceva "Afterwards the government builds a fort" dopo il 1834, ma la fonte (S3) lo lega alla rivolta del 1831: ora "After the first revolt the government decides to build a fort...". **Non verificabile in S2**: la scheda "Silk comes to Lyon" usa il 1536 solo come ancora temporale (il testo non riporta l'anno; S2 dice "privilegi di tessitura, prima monopolio italiano" senza data).
RESTA SOLO DOPO IL TAR: (1) `check_years_pod.py` (passo 2); (2) guardare l'overlay sul VIDEO vero (schede e etichette sui monumenti rispetto a quello che la camera inquadra, zoom di 3 s sui monumenti, sosta con anno fermo): lo faccio dalle 4 parti LIGHT; (3) miniatura dai fotogrammi veri; (4) capitoli con orari finali dal `years.json` vero. L'unico pezzo che dipende dal nome del canale e' l'ultimo (da fotogramma 12.800: End e Sources): se il nome cambia si rifa' solo quello (`ov_kit.sh` riprende i pezzi gia' fatti: cancella `out\lyon_overlay_pezzi\p_12800.*` e successivi e rilancia).

## Cosa e' provato davvero e cosa no
PROVATO (Linux, 4 core, 18/12): ricostruzione `fill` con minterpolate su 97 fotogrammi (540x960 e 1920x1080), `dusk.py` e video ffmpeg su un set di 300 fotogrammi con la stessa logica (giorno 1-261, notte 141-300, NT=21: 300/300, mp4 h264 corretto); il merge ffmpeg e lo spezzettamento LIGHT su file di prova; `sfx_kit.py` con file mp3 dal nome `Waking to Reality - Unicorn Heads.mp3` / `Monument - TrackTribe.mp3` (spazi e trattino, mp3 sintetici lunghi 330 e 400 s: 600,0 s, -14,0 LUFS, -1,4 dBTP); overlay su 11 fotogrammi; etichette e finestre.
NON PROVATO: nessuna riga e' stata eseguita su Windows reale (percorsi, `tar`, `winget`, `curl.exe`: sono comandi standard; `os.symlink` non e' piu' un problema perche' `dusk.py` e `fill` ricadono su hardlink/copia); i tempi su un PC con piu' o meno di 4 core; i veri mp3 (qui sintetici: il cambio A->B e il taglio al secondo 260 non sono stati ascoltati); la ricostruzione sui fotogrammi VERI del pod (qualita' dei fotogrammi ricostruiti non misurata su Lione Long: Short Part-Dieu 30-35 dB a passo 2, Parigi/NYC 31-35 dB a passo 4 [Certain per quelle prove]).
Lezione per le altre citta': il pod Lione ha fatto 7.002 fotogrammi veri in 7.285 s (2,0 h) con PAR=3 (stima 3,5 h; 1 processo stimato 5,3 h): ~1,04 s per fotogramma effettivo. Costruzione scena stimata ~23 min per processo (night: 360 fotogrammi a 2,80 s in 2.392 s). Con `NOFILL=1` il pod produce solo i fotogrammi veri; ricostruzione + tramonto + video in locale costano ~1-2 h di PC invece di pod.
