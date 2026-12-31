#!/bin/bash
# San Francisco, correzioni del Long (31 dic): rende SOLO i tratti di fix_ranges.txt (fotogrammi "da a"), fa una clip per
# tratto e un tar. Lo lancia go_fix.sh. Rilanciato, riprende dai fotogrammi mancanti.
# Prova locale: ROOT=. PY=... DEV=CPU RES="320 180" PAR=1 RANGES=/percorso/prova.txt bash cities/sanfrancisco/delivery/fix_all.sh
cd "${ROOT:-/workspace/city3d}" || exit 1
export PY=${PY:-/workspace/bl/bin/python}
RES=${RES:-1920 1080}; PAR=${PAR:-3}; SM=${SAMPLES:-8}; D=cities/sanfrancisco/delivery
RANGES=${RANGES:-$D/fix_ranges.txt}
fail(){ echo "ERRORE: $*"; exit 1; }
mkdir -p out/fix/frames out/fix/consegna; rm -f out/sanfrancisco_fix.tar
if [ ! -f out/fix/prep.ok ]; then
  echo "== PREP $(date +%T)"
  if [ -z "${NO_APT:-}" ]; then
    apt-get update -qq >/dev/null; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg libxrender1 libxi6 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxext6 fonts-dejavu >/dev/null
    pip install -q uv
    [ -x $PY ] || uv venv -q -p 3.13 /workspace/bl
    uv pip install -q -p $PY bpy==5.3.1 shapely requests pyshp pyproj scipy pillow numpy || fail "pacchetti Python"
  fi
  rm -rf data_sanfrancisco; mkdir -p data_sanfrancisco
  for g in data_sanfrancisco_src/*.gz; do gunzip -c $g > data_sanfrancisco/$(basename $g .gz) || fail "dati $g"; done
  echo ok > data_sanfrancisco/land_v3.ok
  echo "== BUILD $(date +%T)"
  $PY -m kit build sanfrancisco > out/fix/build.log 2>&1 || { tail -5 out/fix/build.log | cut -c1-200; fail "kit build"; }
  $PY cities/sanfrancisco/tools/post_build.py > out/fix/post_build.log 2>&1 || { tail -5 out/fix/post_build.log | cut -c1-200; fail "post_build"; }
  $PY cities/sanfrancisco/tools/fix_long.py > out/fix/fix_long.log 2>&1 || { tail -5 out/fix/fix_long.log | cut -c1-200; fail "fix_long"; }
  grep -a "fix_long" out/fix/fix_long.log
  echo ok > out/fix/prep.ok
fi
DEV=${DEV:-$($PY gputest.py | grep DEVICE= | cut -d= -f2)}; echo "uso: $DEV"
[ -n "${NO_APT:-}" ] || [ "$DEV" = "OPTIX" ] || [ "$DEV" = "CUDA" ] || fail "nessuna GPU funzionante"
TOT=$(awk '{n+=$2-$1+1} END{print n}' $RANGES); echo $TOT > out/fix/tot
echo "== RENDER $(date +%T) $TOT fotogrammi"
# PAR processi, ognuno con una fetta della lista; --frames 1 11760 = stessi nomi a 5 cifre per tutti
ALL=$(awk '{for(f=$1;f<=$2;f++)print f}' $RANGES); PIDS=""
for k in $(seq 1 $PAR); do
  ONLY=$(echo "$ALL" | awk -v k=$k -v p=$PAR -v n=$TOT 'NR>int((k-1)*n/p) && NR<=int(k*n/p)' | paste -sd,)
  $PY build_render.py -- data_sanfrancisco out/fix/frames --frames 1 11760 --only $ONLY --res $RES --samples $SM --denoiser ${DENOISER:-auto} --device $DEV --schedule schedule_sanfrancisco.json --city city_sanfrancisco.json > out/fix/render_$k.log 2>&1 &
  PIDS="$PIDS $!"; sleep 2
done
BAD=0; for p in $PIDS; do wait $p || BAD=1; done
[ $BAD = 0 ] || { grep -a -h -E "Error|Traceback|Killed" out/fix/render_*.log | tail -5 | cut -c1-200; fail "render (rilancia: riprende)"; }
echo "== CLIP $(date +%T)"
rm -f out/fix/consegna/*; i=0
while read a b; do
  i=$((i+1)); n=$((b-a+1)); c=$(printf "out/fix/consegna/fix_%02d.mp4" $i)
  for f in $(seq $a $b); do p=$(printf "out/fix/frames/%05d" $f); [ -s $p.jpg ] || [ -s $p.png ] || fail "manca il fotogramma $f"; [ -s $p.jpg ] || ffmpeg -nostdin -loglevel error -y -i $p.png -q:v 2 $p.jpg || fail "png $f"; done
  ffmpeg -nostdin -loglevel error -y -framerate 24 -start_number $a -i out/fix/frames/%05d.jpg -frames:v $n -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p $c || fail "clip $i"
done < $RANGES
$PY $D/monta_fix.py $RANGES > out/fix/consegna/monta_fix.txt || fail "riga di montaggio"
tar -cf out/sanfrancisco_fix.tar -C out/fix/consegna . || fail "tar"
echo "PRONTO sanfrancisco_fix.tar $(date +%T)"
tar -tvf out/sanfrancisco_fix.tar | awk '{print "  " $NF " " $3}'
