# Montaggio Chicago (cmd Windows, una riga per comando)
In `C:\Users\farig\Downloads`. Il Long resta com'e' (nessun re-render). Filtro colore del canale (saturazione 0,80).

## Overlay in due parti (solo se hai scaricato chicago_overlay_0.webm e _1.webm)
```
cd /d C:\Users\farig\Downloads && (echo file chicago_overlay_0.webm& echo file chicago_overlay_1.webm)>ov.txt && ffmpeg -y -f concat -i ov.txt -c copy chicago_overlay.webm
```

## Long
File: chicago_full.mp4 (pod), chicago_overlay.webm e chicago_fx.m4a (consegne/chicago), le due musiche. Uscita: chicago_finale.mp4 (512 s).
```
cd /d C:\Users\farig\Downloads && ffmpeg -y -i chicago_full.mp4 -c:v libvpx-vp9 -i chicago_overlay.webm -i "Waking to Reality - Unicorn Heads.mp3" -i "Monument - TrackTribe.mp3" -i chicago_fx.m4a -filter_complex "[0:v]eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07[b];[b][1:v]overlay=format=auto,format=yuv420p[v];[2:a]atrim=0:263,asetpts=PTS-STARTPTS,afade=t=out:st=260:d=3[s1];[3:a]atrim=0:251.5,asetpts=PTS-STARTPTS,afade=t=in:d=3,afade=t=out:st=247:d=4.5,volume=0.62,adelay=260000:all=1[s2];[s1][s2]amix=inputs=2:duration=longest:normalize=0,volume=0.82[m];[m][4:a]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]" -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k -t 512 -movflags +faststart chicago_finale.mp4
```

## 3 Short
File: chicago_short_mon.tar (pod), chicago_short_fx.m4a (consegne/chicago), le due musiche. Uscita: chicago_short_875_north_michigan.mp4, chicago_short_marina_city.mp4, chicago_short_willis_tower.mp4.
Equivale a `montaggio/short_audio.py`, senza Python, con il filtro colore.
```
cd /d C:\Users\farig\Downloads && tar -xf chicago_short_mon.tar && ffmpeg -y -i hancock_center_short.mp4 -i marina_city_short.mp4 -i willis_tower_short.mp4 -ss 30 -i "Waking to Reality - Unicorn Heads.mp3" -ss 39 -i "Monument - TrackTribe.mp3" -ss 48 -i "Waking to Reality - Unicorn Heads.mp3" -i chicago_short_fx.m4a -filter_complex "[0:v]eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07,format=yuv420p[v0];[1:v]eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07,format=yuv420p[v1];[2:v]eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07,format=yuv420p[v2];[3:a]atrim=0:8,asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:d=0.15,afade=t=out:st=7.7:d=0.3[m0];[4:a]atrim=0:8,asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:d=0.15,afade=t=out:st=7.7:d=0.3[m1];[5:a]atrim=0:8,asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:d=0.15,afade=t=out:st=7.7:d=0.3[m2];[6:a]asplit=3[f0][f1][f2];[m0][f0]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a0];[m1][f1]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a1];[m2][f2]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a2]" -map "[v0]" -map "[a0]" -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k -t 8 -movflags +faststart chicago_short_875_north_michigan.mp4 -map "[v1]" -map "[a1]" -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k -t 8 -movflags +faststart chicago_short_marina_city.mp4 -map "[v2]" -map "[a2]" -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k -t 8 -movflags +faststart chicago_short_willis_tower.mp4
```
