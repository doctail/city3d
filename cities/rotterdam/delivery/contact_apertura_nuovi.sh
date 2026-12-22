#!/bin/bash
# Contact sheet 8x6 dei fotogrammi NUOVI dell'apertura (uno ogni 13 fra 218 e 865 = 9-36 s) per la chat. Uso: bash contact_apertura_nuovi.sh  -> out/cs_apertura_nuovi.jpg + .txt
cd /workspace/city3d/out || exit 1
D=apertura_r; [ -d $D ] || D=prova
ls $D | grep '\.jpg$' | sort | awk -F. '$1+0>=218 && $1+0<=865' | awk 'NR%13==1' | head -48 > cs_apertura_nuovi.txt
while read f; do printf "file '%s'\nduration 1\n" "$PWD/$D/$f"; done < cs_apertura_nuovi.txt > /tmp/csn_list.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i /tmp/csn_list.txt -vf "scale=640:-1,tile=8x6" -frames:v 1 -q:v 3 cs_apertura_nuovi.jpg && wc -l < cs_apertura_nuovi.txt && ls -l cs_apertura_nuovi.jpg
