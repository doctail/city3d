#!/bin/bash
# I due Short di Tolosa sul pod, DOPO il Long (stessa GPU, mai insieme). Lanciato da go_long.sh.
cd /workspace/city3d || exit 1
while pgrep -f "run.sh full" >/dev/null; do sleep 60; done
grep -a -q "=== FINITO" full.log || { echo "ERRORE: il Long non e' finito, Short non partiti"; exit 1; }
apt-get update -qq >/dev/null; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg fontconfig fonts-dejavu-core libxrender1 libxi6 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxext6 >/dev/null
pip install -q uv
[ -x /workspace/blm/bin/python ] || uv venv -q -p 3.13 /workspace/blm
uv pip install -q -p /workspace/blm/bin/python bpy==5.1.2 shapely pillow || { echo "ERRORE: installazione bpy 5.1.2"; exit 1; }
OUT=/workspace/city3d/out/shorts_toulouse
short() {
  echo "== $1 $(date +%T)"
  /workspace/blm/bin/python tools/monument_short/short_toulouse.py toulouse "$1" --azimut $2 --out $OUT 2>&1 | grep -a --line-buffered -E "^MONUMENTO|^\[fotogramma\]|^VIDEO|^ERRORE|Traceback|Error:" | while read -r l; do
    echo "$l"; case "$l" in *"| CPU") echo "ERRORE: Short su CPU, fermo"; pkill -f "tools/monument_short/short_toulouse.py" ;; esac
  done
}
short "Capitole" 180
short "Saint-Sernin+Saint-Sernin tower" 295
N=$(ls $OUT/*.mp4 2>/dev/null | wc -l)
[ "$N" = 2 ] && { tar -cf out/shorts_toulouse.tar -C $OUT .; echo "PRONTO out/shorts_toulouse.tar"; } || echo "ERRORE: $N Short su 2"
