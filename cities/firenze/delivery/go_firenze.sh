#!/bin/bash
# Tutto in { }: bash legge lo script intero prima del cambio di commit.
{
# Firenze: Long (15.840 fotogrammi 1920x1080, 3 processi) + copertine + 3 Short monumento (192 fotogrammi l'uno),
# un solo lancio sul pod. Il GO lo da' la chat.
PIN=7981530
mkdir -p /workspace; cd /workspace || exit 1
echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0. Termina il pod e cambia host."; exit 2; }
free -g | awk '/Mem:/{print "RAM GB", $2}'; df -h /workspace | tail -1
pgrep -f "job_firenze\.sh|par_render|build_render|short\.py" >/dev/null && { echo "STOP: render gia' in corso"; exit 5; }
[ -d city3d ] || git clone -q https://github.com/doctail/city3d || { echo "ERRORE: clone fallito"; exit 3; }
cd city3d && git fetch -q origin && git checkout -q $PIN || { echo "ERRORE: commit $PIN non disponibile"; exit 3; }
echo "BANNER: $(git log -1 --oneline)"
cat > /workspace/job_firenze.sh <<'EOJ'
cd /workspace/city3d
echo "VERSIONE: $(git log -1 --oneline)"
LOK=0
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 out/firenze_full.mp4 2>/dev/null | cut -d. -f1)
if [ "${DUR:-0}" -ge 659 ] && [ -s out/years.json ]; then LOK=1; echo "Long gia' pronto: saltato"
elif CITY=firenze PAR=${PAR:-3} bash par_render.sh; then LOK=1; CITY=firenze bash run.sh cover || echo "ERRORE: copertina"
else echo "ERRORE: Long non finito (gli Short partono lo stesso)"; fi
echo "=== SHORT $(date +%T)"
apt-get update -qq >/dev/null
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg fontconfig fonts-dejavu-core libxrender1 libxi6 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxext6 >/dev/null
pip install -q uv
[ -x /workspace/blm/bin/python ] || uv venv -q -p 3.13 /workspace/blm
uv pip install -q -p /workspace/blm/bin/python bpy==5.1.2 shapely pillow numpy
OUT=/workspace/city3d/out/firenze_short_mon
rm -f /workspace/short_cpu
short() {
  [ -f /workspace/short_cpu ] && return
  echo "== SHORT $1 $(date +%T)"
  /workspace/blm/bin/python tools/monument_short/short.py firenze "$@" --out $OUT 2>&1 | grep -a --line-buffered -E "MONUMENTO|fotogramma|VIDEO|ERRORE|rror" | while read -r l; do
    echo "$l"; case "$l" in *"| CPU") echo "ERRORE: render Short su CPU, fermo"; touch /workspace/short_cpu; pkill -f "tools/monument_short/short.py" ;; esac
  done
}
short "Florence Cathedral+Brunelleschi's Dome+Giotto's Campanile" --gia "Baptistery of San Giovanni" --azimut 232 --zoom 0.9
short "Palazzo Vecchio+Torre di Arnolfo+David" --reale "David=0.4" --piazza 40 --azimut 160
short "Ponte Vecchio" --context fiume --azimut 308 --zoom 1.08
NS=$(ls $OUT/*.mp4 2>/dev/null | wc -l)
[ "$NS" = 3 ] && tar -cf out/firenze_short_mon.tar -C $OUT . && echo "PRONTO firenze_short_mon.tar"
[ $LOK = 1 ] && [ "$NS" = 3 ] && echo "=== TUTTO FINITO" || echo "ERRORE: INCOMPLETO (Long ok=$LOK, Short $NS/3)"
EOJ
cat > /workspace/avanza.sh <<'EOA'
cd /workspace/city3d; T0=$(date +%s); TS=0
while :; do
  grep -aq "=== TUTTO FINITO" full.log && { echo FINITO; break; }
  pgrep -f job_firenze.sh >/dev/null || { echo "FERMO: processo non attivo"; tail -15 full.log | cut -c1-200; break; }
  if grep -aq "^=== SHORT" full.log; then
    [ $TS -eq 0 ] && TS=$(date +%s)
    D=$(find out/short -path '*/frames/f_????.png' 2>/dev/null | wc -l); R=$(find out/short -path '*/frames/f_????.png' -mmin -5 2>/dev/null | wc -l)
    [ $(( $(date +%s)-TS )) -gt 1200 ] && [ $R -eq 0 ] && [ $D -lt 576 ] && { echo "FERMO: Short senza fotogrammi nuovi"; tail -10 full.log | cut -c1-200; break; }
    echo "$(date +%H:%M) SHORT $D/576 ultimi5min $R ETA_min $(( R>0 ? (576-D)*5/R : -1 ))"
  else
    E=$(( $(date +%s)-T0 )); B=$(cat out/par_day_*.log 2>/dev/null | grep -ac '\[build\]')
    D=$(find out/par_day_* out/full -name '*.jpg' 2>/dev/null | wc -l); R=$(find out/par_day_* out/full -name '*.jpg' -mmin -5 2>/dev/null | wc -l)
    [ $E -gt 900 ] && [ $B -eq 0 ] && [ $D -lt 15840 ] && { echo "FERMO: dopo 15 min nessuna riga [build]"; break; }
    [ $E -gt 2400 ] && [ $R -eq 0 ] && [ $D -lt 15840 ] && { echo "FERMO: nessun fotogramma nuovo da 5 min"; break; }
    echo "$(date +%H:%M) LONG $D/15840 ultimi5min $R ETA_min $(( R>0 ? (15840-D)*5/R : -1 ))"
  fi
  sleep 60
done
EOA
nohup bash -c 'bash /workspace/job_firenze.sh 2>&1 | cat > /workspace/city3d/full.log' >/dev/null 2>&1 < /dev/null &
sleep 10
if pgrep -f job_firenze.sh >/dev/null; then echo "lanciato (commit $PIN)"; else echo "ERRORE: non partito"; tail -20 full.log | cut -c1-200; exit 6; fi
exit 0
}
