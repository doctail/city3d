# Roma: montaggio finale (Windows `cmd`, senza .bat), LIGHT spezzata

Video del pod: `roma_full.mp4` = 1920x1080, 24 fps, 15.840 fotogrammi = 660,0 s (11:00), senza overlay/musica. Nessun cold open (R14): il finale dura 660 s e i capitoli di `CONSEGNA_YOUTUBE.md` valgono cosi' come sono, nessuna finestra `-ss`.

## 0. PRIMA dell'overlay (chat/agente, locale) - BLOCCO TROVATO
`montaggio/labels_roma.json` (posizione a schermo dei nomi dei monumenti) e' del VECCHIO Roma: 6.529 fotogrammi (272 s, camera a tagli). Il video nuovo ha 15.840 fotogrammi: senza rifarlo le etichette finiscono a 4:32 o stanno sul punto sbagliato. `kit montaggio` NON lo rigenera (e questa consegna non tocca `montaggio/`). Da fare una volta, con un Python che ha `bpy` (`pip install bpy`, ~LESSONS Roma):
```
python montaggio/labels_cam.py schedule_roma.json montaggio/landmarks_roma.json montaggio/labels_roma.json
```
`years_roma.json` (15.840 fotogrammi) ed `eventi_roma.json` (82 carte, 8 capitoli, 22 soste) sono invece gia' del render vero.

## 1. Overlay + audio (chat/agente, locale, musica del proprietario)
```
python -m kit montaggio roma --A waking.mp3 --B monument.mp3 --overlay
```
Produce `out/roma_overlay.webm` (~1 h su CPU) e `out/roma_audio.m4a` (musica A "Waking to Reality" -> B "Monument", effetti dalle soste, -14 LUFS). Controllo obbligatorio prima di inviare (R14 e lezione Lione): fotogrammi fermi a ogni inizio capitolo (0:12, 2:04, 4:47, 7:19, 7:44, 8:26, 8:51, 9:29), a ogni carta, i primi 12 s secondo per secondo (titolo a schermo a 9,5 s e capitolo I a 12,9 s: cercare testi sovrapposti), gli ultimi 15 s (CTA 647,5-652 s, fonti 652-660 s), contact sheet; cercare testo sovrapposto, sull'HUD o tagliato ai bordi. Il taglio musicale A->B cade a meta' video (~5:30) coperto dalla sosta piu' vicina [Likely, lo decide `sfx_kit.py`]. Se l'overlay supera ~30 MB e va diviso per l'invio: `ffmpeg -y -i roma_overlay.webm -c copy -f segment -segment_time 330 -reset_timestamps 1 roma_overlay_%d.webm` (provato: alpha e conteggio fotogrammi si conservano) e il proprietario lo riunisce con la riga sotto.

## 2. Unione sul PC del proprietario (cmd, una riga). Cartella con `roma_full.mp4`, `roma_overlay.webm`, `roma_audio.m4a`; ffmpeg nel PATH
Se l'overlay e' diviso in 2 parti (`roma_overlay_0.webm`, `roma_overlay_1.webm`), PRIMA questa riga:
```
(echo file roma_overlay_0.webm)>list.txt && (echo file roma_overlay_1.webm)>>list.txt && ffmpeg -y -f concat -safe 0 -i list.txt -c copy roma_overlay.webm
```
Poi l'unione (identica a `montaggio/monta_kit.sh`; contrasto 1,04 e saturazione 1,10 come il vecchio Roma, "render gia' saturo"; il default del kit e' 1,03/1,08: differenza minima, scelta da confermare su un fotogramma):
```
ffmpeg -y -i roma_full.mp4 -c:v libvpx-vp9 -i roma_overlay.webm -i roma_audio.m4a -filter_complex "[0:v]eq=contrast=1.04:saturation=1.10[b];[1:v][b]scale2ref=flags=lanczos[o][b2];[b2][o]overlay=format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 18 -c:a copy -shortest -movflags +faststart roma_finale.mp4
```
Esce `roma_finale.mp4` (660 s). Provata la sintassi con video/overlay/audio di prova (ffmpeg 6.1): esce senza errori. Controllare a 0:12 (cap. I), 2:39 (Colosseo), 4:50 (Alarico), 8:51 (capitale), 10:32 (Giubileo) e il finale.

## 3. Tre scatti per la miniatura
Una riga per cmd, dal `roma_full.mp4` scaricato (NON dal finale con overlay): vedi `COPERTINA.md` sezione 2 (fotogrammi n=376, 4142, 15839 = 753 a.C. / 120 d.C. / 2026, ricavati da `years_roma.json`).

## 4. LIGHT finale spezzata (CLAUDE.md 26/11: 640x360, stesso montaggio con overlay, parti da 2 minuti da mandare alla chat)
Dopo il punto 2, stessa cartella, una riga per cmd:
```
ffmpeg -y -i roma_finale.mp4 -vf scale=640:360 -c:v libx264 -preset veryfast -crf 28 -force_key_frames "expr:gte(t,n_forced*120)" -c:a aac -b:a 64k -f segment -segment_time 120 -reset_timestamps 1 -segment_start_number 1 roma_light_%d.mp4
```
Esce `roma_light_1.mp4` ... `roma_light_6.mp4` (5 da 120 s + 1 da 60 s, ognuna di pochi MB). Provata su un finale di prova: parti da 120 s, tagli netti. La chat guarda un fotogramma ogni 2-3 s di ogni parte prima di dire "ok" (regola LIGHT). Controlli di regia da fare su queste parti: nessuna scheda mancante per piu' di ~10 s, camera ferma >8 s con anno che avanza >10 anni (WARN noti dal gate: 8-22 s rewind, 26-51 s, 99-133 s, 470-496 s), la camera su citta' e non su mare nei primi 20 s.
