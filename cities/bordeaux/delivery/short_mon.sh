#!/bin/bash
# Bordeaux: 3 Short "monumento che si costruisce" (8 s, 192 fotogrammi l'uno) sulla GPU del pod, gia' finiti (MP4 1080x1920).
set -e
cd /workspace/city3d
apt-get install -y -qq fontconfig fonts-dejavu-core >/dev/null
pip install -q uv
[ -x /workspace/blm/bin/python ] || uv venv -q -p 3.13 /workspace/blm
uv pip install -q -p /workspace/blm/bin/python bpy==5.1.2 shapely pillow
OUT=/workspace/city3d/out/bordeaux_short_mon
short() {
  echo "== $1 $(date +%T)"
  /workspace/blm/bin/python tools/monument_short/short.py bordeaux "$@" --out $OUT 2>&1 | grep -a --line-buffered -E "MONUMENTO|fotogramma|VIDEO|ERRORE|rror" | while read -r l; do
    echo "$l"; case "$l" in *"| CPU") echo "ERRORE: render su CPU, fermo"; pkill -f "tools/monument_short/short.py" ;; esac
  done
}
short "Grosse Cloche"
short "Column of the Girondins"
short "Cathedral of Saint-Andre+Tour Pey-Berland"
[ "$(ls $OUT/*.mp4 | wc -l)" = 3 ] && tar -cf out/bordeaux_short_mon.tar -C $OUT . && echo "PRONTO bordeaux_short_mon.tar $(date +%T)" || echo "ERRORE: short incompleti"
