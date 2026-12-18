#!/usr/bin/env bash
# Short 2 NYC (corsa ai grattacieli), pod. Si lancia dal GO dopo `git checkout -q <hash>`. Stampa 'lanciato' solo se il processo c'e'.
cd /workspace/city3d || { echo "ERRORE: manca /workspace/city3d"; exit 1; }
T0=$(date +%s); step(){ echo "=== $1 ($(( $(date +%s) - T0 ))s) ==="; }
step "pacchetti"; apt-get update -qq >/dev/null && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg libxrender1 libxi6 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxext6 >/dev/null
pip install -q uv; [ -x /workspace/bl/bin/python ] || uv venv -q -p 3.13 /workspace/bl
uv pip install -q -p /workspace/bl/bin/python bpy==5.3.1 shapely requests pyshp pyproj scipy
PY=/workspace/bl/bin/python; $PY -c "import bpy;print('bpy',bpy.app.version_string)"
DEV=$($PY gputest.py | tee /dev/stderr | grep DEVICE= | cut -d= -f2); echo "device=$DEV"
[ "$DEV" = "OPTIX" ] || [ "$DEV" = "CUDA" ] || { echo "STOP: nessuna GPU utilizzabile (device=$DEV). Termina il pod e cambia host."; exit 2; }
step "dati nyc"; D=data_nyc; mkdir -p $D
for g in data_nyc_src/*.gz; do b=$(basename $g .gz); [ -s $D/$b ] || gunzip -c $g > $D/$b; done; echo ok > $D/land_v3.ok
[ -f hist_nyc.py ] || $PY -m kit.hist_kit make-stub nyc
[ -f city_nyc.json ] || $PY -m kit.city_json nyc
$PY -m kit.hist_kit build nyc $D && PY=$PY sh cities/nyc/qa/fix/restore_after_build.sh && $PY -m kit.landmarks_kit build nyc $D || { echo "STOP: preparazione dati fallita"; exit 3; }
SCH=cities/nyc/shorts/race/schedule_race.json
rm -rf out/short_race
step "render 816 fotogrammi 1080x1920 (un processo)"
nohup $PY build_render.py -- $D out/short_race --frames 1 816 --res 1080 1920 --samples ${SAMPLES:-12} --device $DEV --schedule $SCH --city city_nyc.json --crop -3400 -6200 1800 300 > full.log 2>&1 &
sleep 5
pgrep -f "build_render.py -- $D out/short_race" >/dev/null && echo "lanciato" || { echo "ERRORE: non partito"; tail -5 full.log; exit 4; }
