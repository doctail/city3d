#!/usr/bin/env bash
# 3 Short di Firenze dentro la scena del Long: preparazione dati, render di TUTTI i 576 fotogrammi (una sola scena), scritte, mp4, tar.
# Sul pod (dalla radice di city3d): bash tools/monument_short/firenze_pod.sh   (stesso ambiente bpy del Long: /workspace/bl)
# Prova locale: PY=python DEV=CPU RES="540 960" bash tools/monument_short/firenze_pod.sh --test
# Riprende da dove si e' fermato (i fotogrammi gia' scritti non si rifanno). Si ferma se la GPU non c'e' (build_render esce 3).
set -euo pipefail
cd "$(dirname "$0")/../.."
PY=${PY:-/workspace/bl/bin/python}; DEV=${DEV:-OPTIX}; RES=${RES:-1080 1920}; OUT=${OUT:-out/short_fi}
TEST=${1:-}
mkdir -p data_firenze "$OUT/frames"
for g in data_firenze_src/*.gz; do b=$(basename "$g" .gz); [ -s "data_firenze/$b" ] || gunzip -c "$g" > "data_firenze/$b"; done
echo ok > data_firenze/land_v3.ok
[ -s data_firenze/hist.json ] || "$PY" hist_firenze.py data_firenze
ARGS=$("$PY" tools/monument_short/firenze_scene.py sched "$OUT" $TEST)
echo "== render Short: $RES, dispositivo $DEV"
PRUNE=1 "$PY" build_render.py -- data_firenze "$OUT/frames" $ARGS --res $RES --samples 8 --device "$DEV" \
  --schedule "$OUT/sched.json" --city city_firenze.json 2>&1 | tee "$OUT/render.log" | grep -a --line-buffered -E "GPU|lm_ground|fotogramma|FATTO|ERRORE|rror"
if [ "$TEST" = "--test" ]; then "$PY" tools/monument_short/firenze_scene.py sheet "$OUT" "$OUT/foglio.jpg"; exit 0; fi
"$PY" tools/monument_short/firenze_scene.py finish "$OUT"
tar -cf out/firenze_short_mon.tar -C "$OUT/mp4" .
echo "PRONTO out/firenze_short_mon.tar"
