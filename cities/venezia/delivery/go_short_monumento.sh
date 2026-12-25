#!/bin/bash
# Venezia: 3 Short "monumento che si costruisce" (8 s, 192 fotogrammi l'uno, su plastico). Il GO lo da' la chat.
# Si mette in coda DOPO il Long sullo stesso pod; lavora in una copia separata, non tocca il render del Long.
{
PIN=e9651a7
cd /workspace/city3d || { echo "STOP: /workspace/city3d non c'e'"; exit 1; }
pgrep -f "run.sh full" >/dev/null || [ -s out/venezia_full.mp4 ] || { echo "STOP: prima lancia il Long"; exit 2; }
pgrep -f short_mon.sh >/dev/null && { echo "STOP: gli Short sono gia' in coda"; exit 5; }
git fetch -q origin && { [ -d /workspace/city3d_short ] || git worktree add -q --detach /workspace/city3d_short $PIN; } || { echo "STOP: manca il commit $PIN"; exit 3; }
git -C /workspace/city3d_short checkout -q $PIN || { echo "STOP: copia separata non aggiornata"; exit 3; }
cat > /workspace/short_mon.sh <<'EOS'
set -e
while pgrep -f "run.sh full" >/dev/null; do sleep 60; done
[ -s /workspace/city3d/out/venezia_full.mp4 ] || { echo "ERRORE: il Long non e' finito, Short non partiti"; exit 1; }
cd /workspace/city3d_short
apt-get update -qq >/dev/null
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg fontconfig fonts-dejavu-core libxrender1 libxi6 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxext6 >/dev/null
pip install -q uv
[ -x /workspace/blm/bin/python ] || uv venv -q -p 3.13 /workspace/blm
uv pip install -q -p /workspace/blm/bin/python bpy==5.1.2 shapely pillow numpy
OUT=/workspace/city3d/out/venezia_short_mon
short() {
  echo "== $1 $(date +%T)"
  /workspace/blm/bin/python tools/monument_short/short.py venezia "$@" --context basamento --out $OUT 2>&1 | grep -a --line-buffered -E "MONUMENTO|fotogramma|VIDEO|ERRORE|rror" | while read -r l; do
    echo "$l"; case "$l" in *"| CPU") echo "ERRORE: render su CPU, fermo"; pkill -f "tools/monument_short/short.py" ;; esac
  done
}
short "St Mark's Basilica+St Mark's Gothic crown" --azimut 180
short "Doge's Palace+Doge's Palace west wing+Doge's Palace canal wing"
short "Santa Maria della Salute" --azimut 65
[ "$(ls $OUT/*.mp4 | wc -l)" = 3 ] && tar -cf /workspace/city3d/out/venezia_short_mon.tar -C $OUT . && echo "PRONTO venezia_short_mon.tar $(date +%T)" || echo "ERRORE: short incompleti"
EOS
nohup bash /workspace/short_mon.sh > /workspace/city3d/short_mon.log 2>&1 < /dev/null &
sleep 10
if pgrep -f short_mon.sh >/dev/null; then echo "in coda (commit $PIN)"; else echo "ERRORE: non partito"; tail -15 short_mon.log | cut -c1-200; exit 6; fi
exit 0
}
