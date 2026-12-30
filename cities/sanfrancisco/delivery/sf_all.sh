#!/bin/bash
# San Francisco, tutto sul pod: preparazione, build + post_build, Long 11.760 fotogrammi (PAR=3), LIGHT in 5 parti,
# 2 Short verticali della citta', 2 copertine, un tar. Lo lancia go_sf.sh (non a mano). Rilanciato, riprende dai fotogrammi mancanti.
cd /workspace/city3d || exit 1
export PY=${PY:-/workspace/bl/bin/python}
fail(){ echo "ERRORE: $*"; exit 1; }
rm -f out/sanfrancisco_tutto.tar; mkdir -p out
if [ ! -f out/prep.ok ]; then
  echo "== PREP $(date +%T)"
  apt-get update -qq >/dev/null; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg libxrender1 libxi6 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxext6 fonts-dejavu >/dev/null
  pip install -q uv
  [ -x $PY ] || uv venv -q -p 3.13 /workspace/bl
  uv pip install -q -p $PY bpy==5.3.1 shapely requests pyshp pyproj scipy pillow numpy || fail "pacchetti Python"
  rm -rf data_sanfrancisco; mkdir -p data_sanfrancisco
  for g in data_sanfrancisco_src/*.gz; do gunzip -c $g > data_sanfrancisco/$(basename $g .gz) || fail "dati $g"; done
  echo ok > data_sanfrancisco/land_v3.ok
  echo "== BUILD $(date +%T)"
  $PY -m kit build sanfrancisco > out/build.log 2>&1 || { tail -5 out/build.log | cut -c1-200; fail "kit build"; }
  $PY cities/sanfrancisco/tools/post_build.py > out/post_build.log 2>&1 || { tail -5 out/post_build.log | cut -c1-200; fail "post_build"; }
  grep -a "post_build" out/post_build.log
  PYTHONPATH=. $PY cities/sanfrancisco/shorts/make_shorts.py || fail "schedule degli Short"
  echo ok > out/prep.ok
fi
DEV=$($PY gputest.py | grep DEVICE= | cut -d= -f2); echo "uso: $DEV"
[ "$DEV" = "OPTIX" ] || [ "$DEV" = "CUDA" ] || fail "nessuna GPU funzionante"
echo "== LONG $(date +%T)"
env CITY=sanfrancisco PAR=3 PAR_SKIP_PREP=1 PY=$PY DEV=$DEV SAMPLES=8 bash par_render.sh || fail "Long non finito"
[ -s out/sanfrancisco_full.mp4 ] && [ -s out/years.json ] || fail "manca sanfrancisco_full.mp4"
ffmpeg -loglevel error -y -i out/sanfrancisco_full.mp4 -vf scale=640:360 -c:v libx264 -preset fast -b:v 700k -g 48 out/sanfrancisco_light.mp4 || fail "light"
rm -rf out/consegna; mkdir -p out/consegna out/short1 out/short2 out/cover
ffmpeg -loglevel error -y -i out/sanfrancisco_light.mp4 -c copy -f segment -segment_time 110 -reset_timestamps 1 -segment_start_number 1 out/consegna/sanfrancisco_light_parte%d.mp4 || fail "light a parti"
echo "== SHORT $(date +%T)"
short(){ $PY build_render.py -- data_sanfrancisco out/short$1 --frames 1 576 --res 1080 1920 --samples 8 --device $DEV --schedule schedule_sanfrancisco_short$1.json --city city_sanfrancisco_short.json > out/short$1.log 2>&1; }
short 1 & P1=$!; short 2 & P2=$!; wait $P1 || fail "Short 1 (out/short1.log)"; wait $P2 || fail "Short 2 (out/short2.log)"
for n in 1 2; do
  [ "$(ls out/short$n/*.jpg | wc -l)" = 576 ] || fail "Short $n incompleto"
  ffmpeg -loglevel error -y -framerate 24 -pattern_type glob -i "out/short$n/*.jpg" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p out/consegna/sanfrancisco_short$n.mp4 || fail "video Short $n"
done
$PY cities/sanfrancisco/shorts/overlay_short.py out/consegna || fail "testi degli Short"
echo "== COPERTINE $(date +%T)"
rm -rf out/cover; mkdir -p out/cover/h out/cover/v
$PY build_render.py -- data_sanfrancisco out/cover/h --frames 1 1 --res 1920 1080 --samples 64 --device $DEV --schedule schedule_sanfrancisco_cover.json --city city_sanfrancisco.json > out/cover_h.log 2>&1 || fail "copertina"
$PY build_render.py -- data_sanfrancisco out/cover/v --frames 1 1 --res 1080 1920 --samples 64 --device $DEV --schedule schedule_sanfrancisco_cover_v.json --city city_sanfrancisco.json > out/cover_v.log 2>&1 || fail "copertina verticale"
$PY cities/sanfrancisco/shorts/thumb.py out/cover/h/*.jpg out/consegna/sanfrancisco_copertina.jpg || fail "composizione copertina"
$PY cities/sanfrancisco/shorts/thumb.py out/cover/v/*.jpg out/consegna/sanfrancisco_copertina_short.jpg || fail "composizione copertina verticale"
cp schedule_sanfrancisco.json out/consegna/
tar -cf out/sanfrancisco_tutto.tar -C out sanfrancisco_full.mp4 years.json -C consegna . || fail "tar (disco pieno?)"
echo "PRONTO sanfrancisco_tutto.tar $(date +%T)"
tar -tvf out/sanfrancisco_tutto.tar | awk '{print "  " $NF " " $3}'
