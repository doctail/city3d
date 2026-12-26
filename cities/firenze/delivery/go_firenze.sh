#!/bin/bash
# Tutto in { }: bash legge lo script intero prima del cambio di commit.
{
# Firenze: Long (15.840 fotogrammi 1920x1080, 3 processi) + copertine + 3 Short (8 s, 1080x1920, stessa scena del Long; passate giorno/tramonto/notte, 831 fotogrammi, con impalcature),
# un solo lancio sul pod. Il GO lo da' la chat.
PIN=3f7b0e5
mkdir -p /workspace; cd /workspace || exit 1
echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0. Termina il pod e cambia host."; exit 2; }
free -g | awk '/Mem:/{print "RAM GB", $2}'; df -h /workspace | tail -1
pgrep -f "job_firenze\.sh|par_render|build_render|firenze_pod" >/dev/null && { echo "STOP: render gia' in corso"; exit 5; }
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
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg fonts-dejavu-core libxrender1 libxi6 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxext6 >/dev/null
pip install -q uv
[ -x /workspace/bl/bin/python ] || uv venv -q -p 3.13 /workspace/bl
uv pip install -q -p /workspace/bl/bin/python bpy==5.2.2 shapely requests pyshp pyproj scipy pillow numpy
SOK=0
bash tools/monument_short/firenze_pod.sh && SOK=1 || echo "ERRORE: Short non finiti (vedi out/short_fi/render.log)"
[ $LOK = 1 ] && [ $SOK = 1 ] && echo "=== TUTTO FINITO" || echo "ERRORE: INCOMPLETO (Long ok=$LOK, Short ok=$SOK)"
EOJ
cat > /workspace/avanza.sh <<'EOA'
cd /workspace/city3d; T0=$(date +%s); TS=0
while :; do
  grep -aq "=== TUTTO FINITO" full.log && { echo FINITO; break; }
  pgrep -f job_firenze.sh >/dev/null || { echo "FERMO: processo non attivo"; tail -15 full.log | cut -c1-200; break; }
  if grep -aq "^=== SHORT" full.log; then
    [ $TS -eq 0 ] && TS=$(date +%s)
    D=$(find out/short_fi/day out/short_fi/sunset out/short_fi/night -name '*.jpg' 2>/dev/null | wc -l); R=$(find out/short_fi/day out/short_fi/sunset out/short_fi/night -name '*.jpg' -mmin -5 2>/dev/null | wc -l)
    Q=$(find out/short_fi/day out/short_fi/sunset out/short_fi/night -name '*.jpg' -mmin -40 2>/dev/null | wc -l)   # ogni passata ricostruisce la scena: pause lunghe normali
    [ $(( $(date +%s)-TS )) -gt 2700 ] && [ $Q -eq 0 ] && [ $D -lt 831 ] && { echo "FERMO: Short senza fotogrammi nuovi"; tail -10 full.log | cut -c1-200; break; }
    echo "$(date +%H:%M) SHORT $D/831 ultimi5min $R ETA_min $(( R>0 ? (831-D)*5/R : -1 ))"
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
