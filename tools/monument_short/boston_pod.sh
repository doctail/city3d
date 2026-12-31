#!/usr/bin/env bash
# 3 Short di Boston dentro la scena del Long: preparazione dati, render di TUTTI i fotogrammi (passate giorno, tramonto, notte), scritte, mp4, tar.
# Sul pod (dalla radice di city3d): bash tools/monument_short/boston_pod.sh   (stesso ambiente bpy del Long: /workspace/bl)
# Prova locale: PY=python DEV=CPU RES="540 960" bash tools/monument_short/boston_pod.sh --test
# Riprende da dove si e' fermato (i fotogrammi gia' scritti non si rifanno). Si ferma se la GPU non c'e' (build_render esce 3).
set -euo pipefail
cd "$(dirname "$0")/../.."
PY=${PY:-/workspace/bl/bin/python}; DEV=${DEV:-OPTIX}; RES=${RES:-1080 1920}; OUT=${OUT:-out/short_bo}
TEST=${1:-}
mkdir -p data_boston "$OUT/day" "$OUT/sunset" "$OUT/night"
for g in data_boston_src/*.gz; do b=$(basename "$g" .gz); [ -s "data_boston/$b" ] || gunzip -c "$g" > "data_boston/$b"; done
echo ok > data_boston/land_v3.ok
[ -s data_boston/hist.json ] || { "$PY" -m kit.hist_kit build boston data_boston && PY="$PY" sh cities/boston/qa/fix/restore_after_build.sh; }
ARGS=$("$PY" tools/monument_short/boston_scene.py sched "$OUT" $TEST)
echo "== render Short: $RES, dispositivo $DEV (3 passate di luce: giorno, tramonto, notte)"
for L in day sunset night; do
  echo "== passata $L"
  PRUNE=1 "$PY" build_render.py -- data_boston "$OUT/$L" $ARGS --only "$(cat "$OUT/only_$L.txt")" --res $RES --samples 8 --device "$DEV" \
    --schedule "$OUT/sched.json" --city city_boston.json --light $L 2>&1 | tee "$OUT/render_$L.log" | grep -a --line-buffered -E "GPU|lm_ground|impalcature|fotogramma|FATTO|ERRORE|rror"
done
if [ "$TEST" = "--test" ]; then "$PY" tools/monument_short/boston_scene.py sheet "$OUT" "$OUT/foglio.jpg"; exit 0; fi
"$PY" tools/monument_short/boston_scene.py finish "$OUT"
tar -cf out/boston_short_mon.tar -C "$OUT/mp4" .
echo "PRONTO out/boston_short_mon.tar"
