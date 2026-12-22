#!/bin/bash
# Rotterdam: rende SOLO i fotogrammi nuovi dell'apertura (748: 218-865 + 4 whip) in out/apertura_r. Non tocca out/full_r ne' out/night_r. Lanciato da go_apertura.sh.
cd /workspace/city3d || exit 1
FR=$(cat cities/rotterdam/delivery/apertura_frames.txt)
env CITY=rotterdam BPYV=5.3.1 SAMPLES=8 SCHED_OVR=cities/rotterdam/orbit/long/schedule_long.json FRAMES=$FR bash run.sh prova > apertura.log 2>&1
N=$(ls out/prova 2>/dev/null | grep -c '\.jpg$')
if [ "$N" -eq 748 ]; then
  for f in out/prova/*.jpg; do b=$(basename $f .jpg); [ ${#b} -lt 5 ] && mv $f out/prova/$(printf %05d $((10#$b))).jpg; done   # nomi a 5 cifre come out/full_r
  mv out/prova out/apertura_r && echo "=== APERTURA FINITA: 748 fotogrammi in out/apertura_r ===" >> apertura.log
else echo "=== APERTURA INCOMPLETA: $N/748 (out/prova resta com'e') ===" >> apertura.log; fi
