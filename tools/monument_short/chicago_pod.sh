#!/usr/bin/env bash
# 3 Short di Chicago dentro la scena del Long: TUTTI i fotogrammi (passate giorno, tramonto, notte), scritte, mp4, tar.
# Sul pod (dalla radice di city3d), DOPO il Long (usa lo stesso data_chicago gia' preparato): bash tools/monument_short/chicago_pod.sh
# Prova locale: PY=python DEV=CPU RES="540 960" bash tools/monument_short/chicago_pod.sh --test
set -euo pipefail
cd "$(dirname "$0")/../.."
PY=${PY:-/workspace/bl/bin/python}; DEV=${DEV:-OPTIX}; RES=${RES:-1080 1920}; OUT=${OUT:-out/short_chi}
TEST=${1:-}
[ -s data_chicago/landmarks.json ] && [ -s data_chicago/buildings.json ] || { echo "ERRORE: data_chicago non pronto (prima: kit build chicago / Long)"; exit 2; }
mkdir -p "$OUT/day" "$OUT/sunset" "$OUT/night"
ARGS=$("$PY" tools/monument_short/chicago_scene.py sched "$OUT" $TEST)
for L in day sunset night; do
  echo "== passata $L"
  PRUNE=1 "$PY" build_render.py -- data_chicago "$OUT/$L" $ARGS --only "$(cat "$OUT/only_$L.txt")" --res $RES --samples 8 --device "$DEV" \
    --schedule "$OUT/sched.json" --city city_chicago.json --light $L 2>&1 | tee "$OUT/render_$L.log" | grep -a --line-buffered -E "GPU|lm_ground|impalcature|fotogramma|FATTO|ERRORE|rror"
done
if [ "$TEST" = "--test" ]; then "$PY" tools/monument_short/chicago_scene.py sheet "$OUT" "$OUT/foglio.jpg"; exit 0; fi
"$PY" tools/monument_short/chicago_scene.py finish "$OUT"
tar -cf out/chicago_short_mon.tar -C "$OUT/mp4" .
echo "PRONTO out/chicago_short_mon.tar"
