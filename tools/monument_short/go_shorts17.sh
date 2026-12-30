#!/bin/bash
# 17 Short "monumento che si costruisce" in un giro solo sulla GPU del pod. Uso: bash go_shorts17.sh <commit>
# Gli MP4 escono finiti (1080x1920 con testi). Rilanciato dopo un'interruzione riprende dai fotogrammi gia' fatti.
{
PIN=${1:?manca il commit}
cd /workspace/city3d || { echo "STOP: /workspace/city3d non c'e'"; exit 1; }
echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
[ "$CU" = "0" ] || { echo "STOP: GPU non utilizzabile. Termina il pod e cambia host."; exit 2; }
pgrep -f "short\.py|short17\.sh|run\.sh" >/dev/null && { echo "STOP: su questo pod sta gia' girando un render."; exit 5; }
git checkout -q $PIN || { echo "STOP: manca il commit $PIN"; exit 3; }
echo "BANNER: $(git log -1 --oneline)"
cat > /workspace/short17.sh <<'EOS'
cd /workspace/city3d || exit 1
apt-get update -qq >/dev/null
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg fontconfig fonts-dejavu-core libxrender1 libxi6 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxext6 >/dev/null
pip install -q uv
[ -x /workspace/blm/bin/python ] || uv venv -q -p 3.13 /workspace/blm
uv pip install -q -p /workspace/blm/bin/python bpy==5.1.2 shapely pillow || { echo "ERRORE: installazione fallita"; exit 1; }
OUT=/workspace/city3d/out/shorts17
rm -f /workspace/no_gpu
short() {
  [ -f /workspace/no_gpu ] && return
  echo "== $1: $2 $(date +%T)"
  /workspace/blm/bin/python tools/monument_short/short.py "$1" "$2" "${@:3}" --out $OUT/$1 2>&1 | grep -a --line-buffered -E "^MONUMENTO|^\[fotogramma\]|^VIDEO|^ERRORE|Traceback|Error:" | while read -r l; do
    echo "$l"; case "$l" in *"| CPU") echo "ERRORE: render su CPU, fermo"; touch /workspace/no_gpu; pkill -f "tools/monument_short/short.py" ;; esac
  done
}
short roma "Colosseum"
short roma "Pantheon" --azimut 90
short roma "St Peter's Basilica" --azimut 0
short parigi "Eiffel Tower"
short parigi "Notre-Dame"
short parigi "Arc de Triomphe"
short nyc "Empire State Building"
short nyc "Chrysler Building"
short sevilla "Giralda+Belfry of the Giralda"
short sevilla "Torre del Oro+Golden Tower of 1760"
short lyon "Basilica of Fourvière"
short lyon "Saint-Jean Cathedral"
short rotterdam "Euromast"
short rotterdam "Witte Huis"
short pittsburgh "Cathedral of Learning"
short marseille "Marseille Cathedral (Major)"
short copenhagen "Marble Church"
N=$(find $OUT -name "*_short.mp4" 2>/dev/null | wc -l)
tar -cf out/shorts17.tar -C $OUT $(cd $OUT && find . -name "*_short.mp4")
if [ "$N" = 17 ]; then echo "PRONTO out/shorts17.tar $(date +%T)"; else echo "INCOMPLETO: $N video su 17 (nel tar quelli fatti)"; fi
EOS
nohup bash /workspace/short17.sh > /workspace/city3d/short17.log 2>&1 < /dev/null &
sleep 20
pgrep -f short17.sh >/dev/null || { echo "ERRORE: non partito"; tail -15 short17.log | cut -c1-200; exit 6; }
echo "lanciato (commit $PIN). Avanzamento qui sotto; Ctrl+C chiude solo la vista, il render continua."
last=0; fermo=0
while true; do
  sleep 60
  now=$(stat -c %s short17.log)
  echo "$(date +%T) | $(grep -c '^VIDEO' short17.log)/17 video | $(grep '^== ' short17.log | tail -1) | $(grep '^\[fotogramma\]' short17.log | tail -1)"
  grep -E "^(PRONTO|INCOMPLETO|ERRORE)" short17.log && break
  pgrep -f short17.sh >/dev/null || { echo "FERMO: processo finito senza PRONTO"; tail -15 short17.log | cut -c1-200; break; }
  if [ "$now" = "$last" ]; then fermo=$((fermo+1)); else fermo=0; last=$now; fi
  [ $fermo -ge 15 ] && { echo "FERMO: nessun avanzamento da 15 minuti"; break; }
done
exit 0
}
