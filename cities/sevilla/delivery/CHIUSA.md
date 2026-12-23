# Siviglia: CHIUSA (23/12/2026)
Long + 2 Short (Giralda, fiume) caricati su YouTube dal proprietario. Titolo: Seville: The City That Moved Its River | 778 Years in a 3D Timelapse.
Gate qa_light con overlay: NON eseguito. regia_check: tempo morto 627-648 s (recap) e camera ferma >8 s in 7 tratti, non corretti.

## Montaggio Long usato (cmd, da C:\Users\farig\Downloads)
Ingressi: sevilla_full.mp4, sevilla_overlay.webm, i due mp3 (nomi in Nodum RULES), sevilla_fx.m4a (`sfx_kit.py sevilla --fx-only`).
Colore: eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07
Musica: A 0-248,6; B dal secondo 5 a 245,6-480,1 (volume 0,62); A dal secondo 30 a 477,1-660. Comando completo in GO_POD_LONG.md sez. 5 (audio) e sotto.

```
ffmpeg -y -i sevilla_full.mp4 -c:v libvpx-vp9 -i sevilla_overlay.webm -i "Waking to Reality - Unicorn Heads.mp3" -i "Monument - TrackTribe.mp3" -i sevilla_fx.m4a -filter_complex "[0:v]eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07[b];[b][1:v]overlay=format=auto,format=yuv420p[v];[2:a]asplit=2[a1][a2];[a1]atrim=0:248.6,asetpts=PTS-STARTPTS,afade=t=out:st=245.6:d=3[s1];[3:a]atrim=5:239.5,asetpts=PTS-STARTPTS,afade=t=in:d=3,afade=t=out:st=231.5:d=3,volume=0.62,adelay=245600:all=1[s2];[a2]atrim=30:212.9,asetpts=PTS-STARTPTS,afade=t=in:d=3,afade=t=out:st=174.9:d=8,adelay=477100:all=1[s3];[s1][s2][s3]amix=inputs=3:duration=longest:normalize=0,volume=0.82[m];[m][4:a]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]" -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k -t 660 -movflags +faststart sevilla_finale.mp4
```
