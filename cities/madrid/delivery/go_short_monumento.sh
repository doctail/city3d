#!/bin/bash
# Tutto in { }: bash legge lo script intero prima del cambio di commit.
{
# Madrid: 3 Short "monumento che si costruisce" (8 s, 192 fotogrammi l'uno) sulla GPU del pod. Il GO lo da' la chat.
# Ogni Short esce gia' finito (MP4 1080x1920 con testi): sul PC non serve montaggio.
PIN=cc8e50b
echo "STOP: modelli Palazzo e Bernabeu non approvati. Chiedere in chat."; exit 9
cd /workspace/city3d || { echo "STOP: /workspace/city3d non c'e'"; exit 1; }
echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
[ "$CU" = "0" ] || { echo "STOP: GPU non utilizzabile. Termina il pod e cambia host."; exit 2; }
pgrep -f "short\.py|run\.sh" >/dev/null && { echo "STOP: su questo pod sta gia' girando un render."; exit 5; }
git checkout -q $PIN || { echo "STOP: manca il commit $PIN"; exit 3; }
echo "BANNER: $(git log -1 --oneline)"
cat > /workspace/short_mon.sh <<'EOF'
set -e
cd /workspace/city3d
apt-get update -qq >/dev/null
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg fontconfig fonts-dejavu-core libxrender1 libxi6 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxext6 >/dev/null
pip install -q uv
[ -x /workspace/blm/bin/python ] || uv venv -q -p 3.13 /workspace/blm
uv pip install -q -p /workspace/blm/bin/python bpy==5.1.2 shapely pillow
OUT=/workspace/city3d/out/madrid_short_mon
short() {
  echo "== $1 $(date +%T)"
  /workspace/blm/bin/python tools/monument_short/short.py madrid "$@" --out $OUT 2>&1 | grep -a --line-buffered -E "MONUMENTO|fotogramma|VIDEO|ERRORE|rror" | while read -r l; do
    echo "$l"; case "$l" in *"| CPU") echo "ERRORE: render su CPU, fermo"; pkill -f "tools/monument_short/short.py" ;; esac
  done
}
short "Almudena Cathedral"
short "Royal Palace" --context basamento --azimut 90
short "Santiago Bernabéu Stadium" --context basamento --azimut 195
[ "$(ls $OUT/*.mp4 | wc -l)" = 3 ] && tar -cf out/madrid_short_mon.tar -C $OUT . && echo "PRONTO madrid_short_mon.tar $(date +%T)" || echo "ERRORE: short incompleti"
EOF
nohup bash /workspace/short_mon.sh > /workspace/city3d/short_mon.log 2>&1 < /dev/null &
sleep 30
if pgrep -f short_mon.sh >/dev/null; then echo "lanciato (commit $PIN)"; else echo "ERRORE: non partito"; tail -15 short_mon.log | cut -c1-200; exit 6; fi
exit 0
}
