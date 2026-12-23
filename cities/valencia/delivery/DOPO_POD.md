# Valencia Long: DOPO IL POD (sul PC Windows)
`valencia_pod.tar` è in `C:\Users\farig\Downloads`, con le due musiche. Ogni blocco è UNA riga da incollare in `cmd` (non PowerShell), uno alla volta. Cartelle: `C:\Users\farig\Downloads\city3d` (repo) e `C:\Users\farig\Downloads\valencia_work`. Video: 660 s, 15.840 fotogrammi, niente notte né tramonto.
Spazio libero: tar + estratto + ricostruito + mp4; tieni libero almeno 3 volte il tar più 10 GB [stima].

## 0. Repo aggiornato e programmi
Controllo programmi (devono comparire i percorsi e Python 3.10+):
```
where python & where ffmpeg & where ffprobe & python --version
```
Se manca qualcosa: `winget install -e --id Python.Python.3.12 & winget install -e --id Gyan.FFmpeg`, poi riapri `cmd`. Librerie per l'audio:
```
python -m pip install numpy scipy
```
Repo nuovo (se `city3d` esiste già come zip vecchio, prima rinominalo):
```
cd /d C:\Users\farig\Downloads && curl.exe -L -o city3d.zip https://github.com/doctail/city3d/archive/refs/heads/main.zip && tar -xf city3d.zip && ren city3d-main city3d
```
Deve esistere il file (serve il commit di questo post-pod su main):
```
dir C:\Users\farig\Downloads\city3d\cities\valencia\orbit\long\schedule_sfx.json
```

## 1. Estrazione
```
mkdir C:\Users\farig\Downloads\valencia_work & tar -xf C:\Users\farig\Downloads\valencia_pod.tar -C C:\Users\farig\Downloads\valencia_work
```

## 2. Controllo fotogrammi del pod
```
dir /b C:\Users\farig\Downloads\valencia_work\full_r\*.jpg | find /c ".jpg" & dir /b C:\Users\farig\Downloads\valencia_work
```
Deve stampare **7345**, poi `full_r plan_day.json years.json`. Numero diverso: fermati.

## 3. Anni del pod = anni dell'overlay
```
cd /d C:\Users\farig\Downloads\city3d && python -X utf8 montaggio\check_years_pod.py valencia C:\Users\farig\Downloads\valencia_work\years.json
```
Deve finire con `OK: overlay e video hanno gli stessi anni.` `DIVERSI`: fermati e scrivi in chat.

## 4. Ricostruzione (la parte lunga, circa 40-100 min [stima, mai misurata sui fotogrammi veri])
```
cd /d C:\Users\farig\Downloads\city3d && python -X utf8 tools\render_sparse.py fill C:\Users\farig\Downloads\valencia_work\plan_day.json C:\Users\farig\Downloads\valencia_work\full_r C:\Users\farig\Downloads\valencia_work\full --jobs 2
```
Deve finire con `finale: 15840/15840 fotogrammi`. Se si interrompe rilancia la stessa riga. Avanzamento, da un'altra finestra: `dir /b C:\Users\farig\Downloads\valencia_work\full\*.jpg | find /c ".jpg"`.

## 5. Video senza grafica
```
ffmpeg -y -framerate 24 -i C:\Users\farig\Downloads\valencia_work\full\%05d.jpg -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p C:\Users\farig\Downloads\valencia_work\valencia_full.mp4
```
Controllo (`nb_frames=15840`, `duration=660.000000`, 1920x1080):
```
ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames,width,height -show_entries format=duration -of default=nw=1 C:\Users\farig\Downloads\valencia_work\valencia_full.mp4
```

## 6. Audio
```
dir "C:\Users\farig\Downloads\Waking to Reality - Unicorn Heads.mp3" "C:\Users\farig\Downloads\Monument - TrackTribe.mp3"
```
Devono comparire i 2 file (altrimenti manda `dir C:\Users\farig\Downloads\*.mp3`). Poi:
```
cd /d C:\Users\farig\Downloads\city3d && python -X utf8 montaggio\sfx_kit.py valencia --A "C:\Users\farig\Downloads\Waking to Reality - Unicorn Heads.mp3" --B "C:\Users\farig\Downloads\Monument - TrackTribe.mp3" --story cities\valencia\orbit\long\story_montaggio.json --schedule cities\valencia\orbit\long\schedule_sfx.json --out C:\Users\farig\Downloads\valencia_work
```
Deve finire con `ok ...valencia_audio.m4a: 660.0 s ... -14.0 LUFS`.

## 7. Grafica e montaggio finale
La grafica arriva dalla chat in 2 file: `valencia_overlay_1.webm` (fotogrammi 0-7999) e `valencia_overlay_2.webm` (8000-15839), circa 21 MB l'uno. Scaricali e mettili in `C:\Users\farig\Downloads\valencia_work`. Unione:
```
cd /d C:\Users\farig\Downloads\valencia_work && (echo file valencia_overlay_1.webm)>list.txt && (echo file valencia_overlay_2.webm)>>list.txt && ffmpeg -y -f concat -safe 0 -i list.txt -c copy valencia_overlay.webm
```
Montaggio (30-60 min [stima]):
```
cd /d C:\Users\farig\Downloads\valencia_work && ffmpeg -y -i valencia_full.mp4 -c:v libvpx-vp9 -i valencia_overlay.webm -i valencia_audio.m4a -filter_complex "[0:v]eq=contrast=1.03:saturation=1.08[b];[1:v][b]scale2ref=flags=lanczos[o][b2];[b2][o]overlay=format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 18 -c:a copy -shortest -movflags +faststart valencia_finale.mp4
```
Controllo (`duration=660.0...`; se è più corta scrivi in chat):
```
ffprobe -v error -show_entries format=duration -of default=nw=1 C:\Users\farig\Downloads\valencia_work\valencia_finale.mp4
```

## 8. LIGHT a parti (da mandare in chat)
```
cd /d C:\Users\farig\Downloads\valencia_work && ffmpeg -y -i valencia_finale.mp4 -vf scale=640:360 -c:v libx264 -preset fast -crf 28 -c:a aac -b:a 64k -force_key_frames "expr:gte(t,n_forced*180)" -f segment -segment_time 180 -reset_timestamps 1 valencia_light_%02d.mp4
```
Deve creare 4 file (`dir valencia_light_*.mp4`): i primi tre da 3 min, l'ultimo da 2.

## Provato / non provato
Provato su Linux con file sintetici: `fill` (96 fotogrammi 1920x1080), `sfx_kit` con mp3 sintetiche dai nomi veri, unione overlay, montaggio e taglio LIGHT su un tratto, piano = 7.345 fotogrammi. Non provato: Windows, i fotogrammi veri del pod, le musiche vere.
