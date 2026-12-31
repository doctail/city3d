#!/bin/bash
# Bordeaux: rifa SOLO il recap (fotogrammi 15061-15840), con i monumenti che seguono l'anno (lm_recap). Il GO lo da' la chat.
{
PIN=661261a
cd /workspace/city3d || { echo "STOP: /workspace/city3d non c'e'"; exit 1; }
echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0."; exit 2; }
git merge-base --is-ancestor $PIN HEAD || { echo "STOP: manca il commit $PIN"; exit 3; }
git diff --quiet $PIN HEAD -- build_render.py kit tools city_bordeaux.json hist_bordeaux.py data_bordeaux_src schedule_bordeaux.json || { echo "STOP: file di render cambiati dopo $PIN"; exit 4; }
pgrep -f "run\.sh full|short_mon|recap_job" >/dev/null && { echo "STOP: su questo pod gira gia' un render."; exit 5; }
cat > /workspace/recap_job.sh <<'JOB'
set -e
cd /workspace/city3d
apt-get update -qq >/dev/null
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libxrender1 libxi6 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxext6 >/dev/null
pip install -q uv
[ -x /workspace/bl/bin/python ] || uv venv -q -p 3.13 /workspace/bl
uv pip install -q -p /workspace/bl/bin/python bpy==5.2.2 shapely requests pyshp pyproj scipy
PY=/workspace/bl/bin/python
rm -rf data_bordeaux out/recap; mkdir -p data_bordeaux out/recap
for g in data_bordeaux_src/*.gz; do gunzip -c $g > data_bordeaux/$(basename $g .gz); done; echo ok > data_bordeaux/land_v3.ok
$PY hist_bordeaux.py data_bordeaux
DEV=$($PY gputest.py | grep DEVICE= | cut -d= -f2); echo "uso: $DEV"
[ "$DEV" = "CPU" ] && { echo "ERRORE: nessuna GPU"; exit 1; }
$PY build_render.py -- data_bordeaux out/recap --frames 15061 15840 --res 1920 1080 --samples 8 --device $DEV --schedule schedule_bordeaux.json --city city_bordeaux.json 2>&1 | grep -a --line-buffered -E "\[build\]|Error|Traceback|rror|RRORE"
[ $(ls out/recap/*.jpg | wc -l) = 780 ] && tar -cf out/bordeaux_recap.tar -C out/recap . && echo "PRONTO bordeaux_recap.tar" || echo "ERRORE: fotogrammi mancanti"
JOB
nohup bash /workspace/recap_job.sh > /workspace/city3d/recap.log 2>&1 < /dev/null &
sleep 30
if pgrep -f recap_job >/dev/null; then echo "lanciato (commit $PIN)"; else echo "ERRORE: non partito"; tail -15 recap.log | cut -c1-200; exit 6; fi
exit 0
}
