#!/usr/bin/env bash
# Lione: 3 Short (partdieu v2 960 fotogrammi, saintjean 960, lyon2000 768), 1080x1920, render rado passo 2 + ricostruzione sul pod. UNA sessione, in sequenza.
# NON ANCORA DATO: vedi cities/lyon/delivery/GO_POD_SHORTS.md. Si ferma da solo (exit != 0) se qualcosa non va.
cd /workspace/city3d || { echo "ERRORE: manca /workspace/city3d"; exit 1; }
T0=$(date +%s); step(){ echo "=== $1 ($(( $(date +%s) - T0 ))s) ==="; }
step "pacchetti"; apt-get update -qq >/dev/null && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg libxrender1 libxi6 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxext6 >/dev/null
pip install -q uv; [ -x /workspace/bl/bin/python ] || uv venv -q -p 3.13 /workspace/bl
uv pip install -q -p /workspace/bl/bin/python bpy==${BPYV:-5.3.1} shapely requests pyshp pyproj scipy numpy pillow
PY=/workspace/bl/bin/python; $PY -c "import bpy;print('bpy',bpy.app.version_string)" | tee /dev/stderr | grep -q "bpy 5.3.1" || { echo "STOP: bpy non e' 5.3.1"; exit 2; }
DEV=$($PY gputest.py | tee /dev/stderr | grep DEVICE= | cut -d= -f2); echo "device=$DEV"
[ "$DEV" = "OPTIX" ] || [ "$DEV" = "CUDA" ] || { echo "STOP: nessuna GPU utilizzabile (device=$DEV). Termina il pod e cambia host."; exit 2; }
step "dati lyon (come run.sh)"; D=data_lyon; mkdir -p $D
for g in data_lyon_src/*.gz; do b=$(basename $g .gz); [ -s $D/$b ] || gunzip -c $g > $D/$b; done; echo ok > $D/land_v3.ok
[ -f hist_lyon.py ] || $PY -m kit.hist_kit make-stub lyon
[ -f city_lyon.json ] || $PY -m kit.city_json lyon
$PY hist_lyon.py $D || { echo "STOP: preparazione dati fallita"; exit 3; }
[ -s $D/roads.json ] || { echo "STOP: mancano le strade ($D/roads.json)"; exit 3; }
mkdir -p out
SH=cities/lyon/orbit/shorts
for S in partdieu saintjean lyon2000; do
  case $S in partdieu) CROP="520 -1621 2320 179"; NF=960; PL=$SH/piano_partdieu_v2.json; SCH=$SH/schedule_partdieu_v2.json;; saintjean) CROP="-1527 -1661 273 139"; NF=960; PL=$SH/piano_saintjean.json; SCH=$SH/schedule_saintjean.json;; lyon2000) CROP="-2600 -4300 2700 1500"; NF=768; PL=$SH/piano_lyon2000_step2.json; SCH=$SH/schedule_lyon2000.json;; esac
  [ -s $SCH ] && [ -s $PL ] || { echo "STOP: manca schedule o piano di $S"; exit 4; }
  step "SHORT $S: render rado ($(ls out/short_${S}_r/*.jpg 2>/dev/null | wc -l) gia' fatti), crop $CROP"
  mkdir -p out/short_${S}_r; find out/short_${S}_r -name "*.jpg" -size 0 -delete
  $PY build_render.py -- $D out/short_${S}_r --frames 1 $NF --only $($PY tools/render_sparse.py only $PL) --res 1080 1920 --samples ${SAMPLES:-8} --device $DEV --schedule $SCH --city city_lyon.json --crop $CROP 2>&1 | grep --line-buffered -E "\[build\]|Error|Traceback|rror|RRORE"
  NR=$($PY -c "import json;print(len(json.load(open('$PL'))['render']))"); ND=$(ls out/short_${S}_r/*.jpg 2>/dev/null | wc -l)
  [ "$ND" -ge "$NR" ] || { echo "INCOMPLETO $S: $ND/$NR fotogrammi. Rilancia lo stesso blocco (riprende) e manda la riga in chat."; exit 5; }
  step "SHORT $S: ricostruzione + mp4"
  $PY tools/render_sparse.py fill $PL out/short_${S}_r out/short_${S} --jobs 2 || { echo "ERRORE: ricostruzione $S"; exit 6; }
  ffmpeg -loglevel error -y -framerate 24 -i out/short_${S}/%04d.jpg -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p out/lyon_short_${S}.mp4
  ffmpeg -loglevel error -y -i out/lyon_short_${S}.mp4 -vf scale=540:-2 -b:v 2000k -pix_fmt yuv420p out/lyon_short_${S}_light.mp4
  echo "SHORT_FATTO $S $(ls out/short_${S}/*.jpg | wc -l)/$NF"
done
tar -cf out/lyon_shorts.tar -C out lyon_short_partdieu.mp4 lyon_short_saintjean.mp4 lyon_short_lyon2000.mp4 lyon_short_partdieu_light.mp4 lyon_short_saintjean_light.mp4 lyon_short_lyon2000_light.mp4 && ls -lh out/lyon_shorts.tar
step "FINITO"
