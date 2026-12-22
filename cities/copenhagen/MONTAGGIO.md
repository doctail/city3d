# Copenaghen: montaggio finale (Windows `cmd`, senza .bat)
Nessun cold open. Render: 15.840 fotogrammi = 660 s; years del pod (`years_8.json`, 15.721 fotogrammi) +119 tenuti a 2026 in `montaggio/years_copenhagen.json`.
Nella stessa cartella: `copenhagen_full.mp4` (render del pod), `copenhagen_overlay.webm` (45,8 MB, 660 s), `copenhagen_audio.m4a` (14,9 MB, 660 s, -13,9 LUFS).
Musica: A "Waking to Reality" (Unicorn Heads) da 0; B "Monument" (TrackTribe) da 5:35,3 (coperto dal fuoco 1794); ritorno ad A a 9:27,8 (coperto dall'Opera House).

## Unione finale: copenhagen_finale.mp4 (una riga)
```
ffmpeg -y -i copenhagen_full.mp4 -c:v libvpx-vp9 -i copenhagen_overlay.webm -i copenhagen_audio.m4a -filter_complex "[0:v]eq=contrast=1.03:saturation=1.08[b];[1:v][b]scale2ref=flags=lanczos[o][b2];[b2][o]overlay=format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 18 -c:a copy -shortest -movflags +faststart copenhagen_finale.mp4
```
Non provata sul `copenhagen_full.mp4` vero (qui c'e' solo la versione light). Composizione overlay+light verificata a 29, 340 e 603 s.

## Short (28 s, 1080x1920): copenhagen_short_finale.mp4 (una riga)
File nella cartella: `copenhagen_full.mp4`, `copenhagen_short_overlay.webm` (1,7 MB), `copenhagen_short_audio.m4a` (0,7 MB). Prende dal secondo 10,5 al 654 del video, accelerato (SP = 26,5/643,5 = 0,04118), ultimo fotogramma fermo 1,5 s, 16:9 su copia sfocata. (`monta_kit.bat` non va: `set /a` non accetta il 10,5.)
```
ffmpeg -y -ss 10.5 -t 643.5 -i copenhagen_full.mp4 -c:v libvpx-vp9 -i copenhagen_short_overlay.webm -i copenhagen_short_audio.m4a -filter_complex "[0:v]setpts=PTS*0.04118,fps=24,tpad=stop_mode=clone:stop_duration=1.5,eq=contrast=1.03:saturation=1.08,split[s1][s2];[s1]scale=-2:1920,crop=1080:1920,boxblur=40:5,eq=brightness=-0.12[bg];[s2]scale=1080:608[fg];[bg][fg]overlay=0:656[m];[m][1:v]overlay=format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 18 -c:a copy -t 28 -movflags +faststart copenhagen_short_finale.mp4
```
Provata qui su `copenhagen_light` (4 parti concatenate): 1080x1920, 28,0 s, titolo, anno e popolazione corretti. Non provata sul `copenhagen_full.mp4` vero.
