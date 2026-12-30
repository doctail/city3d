# Venezia: dopo il pod (PC Windows, cmd)

In Download: venezia_tutto.tar, venezia_overlay_1.webm, venezia_overlay_2.webm, le due musiche.
Una riga sola:
```
(if not exist C:\Users\farig\Downloads\venezia_work md C:\Users\farig\Downloads\venezia_work) && cd /d C:\Users\farig\Downloads\venezia_work && tar -xf C:\Users\farig\Downloads\venezia_tutto.tar && curl.exe -L -o city3d.zip https://github.com/doctail/city3d/archive/refs/heads/main.zip && tar -xf city3d.zip && cd city3d-main && python -X utf8 montaggio\check_years_pod.py venezia C:\Users\farig\Downloads\venezia_work\years.json && python -X utf8 montaggio\sfx_kit.py venezia --A "C:\Users\farig\Downloads\Waking to Reality - Unicorn Heads.mp3" --B "C:\Users\farig\Downloads\Monument - TrackTribe.mp3" --out C:\Users\farig\Downloads\venezia_work && cd /d C:\Users\farig\Downloads\venezia_work && (echo file C:/Users/farig/Downloads/venezia_overlay_1.webm)>list.txt && (echo file C:/Users/farig/Downloads/venezia_overlay_2.webm)>>list.txt && ffmpeg -y -f concat -safe 0 -i list.txt -c copy venezia_overlay.webm && ffmpeg -y -i venezia_full.mp4 -c:v libvpx-vp9 -i venezia_overlay.webm -i venezia_audio.m4a -filter_complex "[1:v][0:v]scale2ref=flags=lanczos[o][b];[b][o]overlay=format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 18 -c:a copy -movflags +faststart venezia_finale.mp4 && ffmpeg -y -i venezia_finale.mp4 -vf scale=640:360 -c:v libx264 -preset fast -crf 28 -c:a aac -b:a 64k -force_key_frames "expr:gte(t,n_forced*110)" -f segment -segment_time 110 -reset_timestamps 1 light_grafica_%d.mp4 && ffprobe -v error -show_entries format=duration -of default=nw=1 venezia_finale.mp4
```
Fine: duration=660.000000; venezia_work\venezia_finale.mp4; light_grafica_*.mp4 da mandare in chat.

Short (audio + copertine), dopo il tar:
```
cd /d C:\Users\farig\Downloads\venezia_work && tar -xf C:\Users\farig\Downloads\venezia_tutto.tar && curl.exe -L -o city3d.zip https://github.com/doctail/city3d/archive/refs/heads/main.zip && tar -xf city3d.zip && python -X utf8 city3d-main\montaggio\short_audio.py "C:\Users\farig\Downloads\Waking to Reality - Unicorn Heads.mp3" "C:\Users\farig\Downloads\Monument - TrackTribe.mp3"
```
