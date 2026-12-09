# Copenaghen: SHORT (44 s, tutto il video accelerato)

## Command (Windows cmd, una riga, nella cartella con copenhagen_full.mp4 e copenhagen_audio.m4a)
ffmpeg -y -ss 12.9 -t 632 -i copenhagen_full.mp4 -i copenhagen_audio.m4a -filter_complex "[0:v]setpts=PTS/14.4,fps=24,eq=contrast=1.03:saturation=1.08,split[s1][s2];[s1]scale=-2:1920,crop=1080:1920,boxblur=40:5,eq=brightness=-0.12[bg];[s2]scale=1080:608:flags=lanczos[fg];[bg][fg]overlay=0:656,format=yuv420p[v];[1:a]atrim=20:64,asetpts=PTS-STARTPTS,afade=t=in:d=1,afade=t=out:st=42:d=2[a]" -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k -t 44 -movflags +faststart copenhagen_short.mp4

Non eseguita (qui non c'e' il copenhagen_full.mp4 vero): e' il comando di Pittsburgh con i tempi di Copenaghen. 12,9 s = inizio del 1167; 632 s di video (fino a 644,9 s, prima della notte che parte a 645 s) a 14,4x = 43,9 s. Layout: video 16:9 sopra una copia sfocata. Nessun testo (nessun overlay short per questo video). Musica: 0:20-1:04 dell'audio del lungo (traccia A "Waking to Reality"), con dissolvenze.

## Title
859 Years of Copenhagen in 44 Seconds (Every Real Building) #shorts

## Description
Copenhagen grows in 3D, from Bishop Absalon's fortress in 1167 to the harbor city of today, one real building at a time. 859 years in 44 seconds.

Full video (11 min, NO AI, every building in its recorded year): [link to the full video]

Which city should grow next? Tell me in the comments.

#shorts #copenhagen #timelapse #citygrowth #3d #history

## Tags
copenhagen, copenhagen history, copenhagen timelapse, city growth, 3d city timelapse, city timelapse, bishop absalon, urban growth, before and after, no ai

## Pinned comment
Full 11-minute version, with every date and source: [link to the full video] . Find your building and tell me its year!

## Settings
Non per bambini. Video correlato: il lungo di Copenaghen. Musica: Waking to Reality (Unicorn Heads), YouTube Audio Library.
