# Copenaghen: montaggio finale (Windows `cmd`, senza .bat)
Nessun cold open. Render: 15.840 fotogrammi = 660 s; years del pod (`years_8.json`, 15.721 fotogrammi) +119 tenuti a 2026 in `montaggio/years_copenhagen.json`.
Nella stessa cartella: `copenhagen_full.mp4` (render del pod), `copenhagen_overlay.webm` (45,8 MB, 660 s), `copenhagen_audio.m4a` (14,9 MB, 660 s, -13,9 LUFS).
Musica: A "Waking to Reality" (Unicorn Heads) da 0; B "Monument" (TrackTribe) da 5:35,3 (coperto dal fuoco 1794); ritorno ad A a 9:27,8 (coperto dall'Opera House).

## Unione finale: copenhagen_finale.mp4 (una riga)
```
ffmpeg -y -i copenhagen_full.mp4 -c:v libvpx-vp9 -i copenhagen_overlay.webm -i copenhagen_audio.m4a -filter_complex "[0:v]eq=contrast=1.03:saturation=1.08[b];[1:v][b]scale2ref=flags=lanczos[o][b2];[b2][o]overlay=format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 18 -c:a copy -shortest -movflags +faststart copenhagen_finale.mp4
```
Non provata sul `copenhagen_full.mp4` vero (qui c'e' solo la versione light). Composizione overlay+light verificata a 29, 340 e 603 s.
