#!/bin/bash
# CHECKPOINT DI APERTURA: contact sheet (8x6 = 48 fotogrammi) dei fotogrammi 0-60 s (<= 1440) GIA' PRONTI. Non ferma il render. Uso: bash contact_apertura.sh [fotogramma_max=1440]
cd /workspace/city3d/out || exit 1
MAX=${1:-1440}
ls full_r 2>/dev/null | grep jpg | sort | awk -F. -v m=$MAX '$1+0<=m' | head -n -1 > /tmp/ap_all.txt   # esclude l'ultimo (puo' essere in scrittura)
N=$(wc -l < /tmp/ap_all.txt); [ "$N" -ge 2 ] || { echo "ancora pochi fotogrammi ($N): la scena si sta costruendo, riprova fra qualche minuto"; exit 1; }
S=$(( N/48 + 1 )); awk -v s=$S 'NR%s==1' /tmp/ap_all.txt | head -48 > /tmp/ap_sel.txt
cp /tmp/ap_sel.txt cs_apertura.txt
while read f; do printf "file '%s'\nduration 1\n" "$PWD/full_r/$f"; done < /tmp/ap_sel.txt > /tmp/ap_list.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i /tmp/ap_list.txt -vf "scale=640:-1,tile=8x6" -frames:v 1 -q:v 3 cs_apertura.jpg && echo "pronti $N fotogrammi (<= $MAX), campionati $(wc -l < /tmp/ap_sel.txt) ogni $S, ultimo n. $(tail -1 /tmp/ap_sel.txt | cut -d. -f1) = $(awk -v f=$(tail -1 /tmp/ap_sel.txt | cut -d. -f1) 'BEGIN{printf "%.1f", f/24}') s" && ls -l cs_apertura.jpg cs_apertura.txt
