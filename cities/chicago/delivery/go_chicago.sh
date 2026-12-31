#!/bin/bash
# Chicago: Long (12.288 fotogrammi 1920x1080, 3 processi) + LIGHT + copertina + 3 Short (8 s, 1080x1920, stessa scena del Long). Comando unico sul pod A40.
# Il GO lo da' la chat. Rilanciare e' sicuro: riprende dai fotogrammi gia' scritti. Tutto in { }: bash legge lo script intero prima del cambio di commit.
{
PIN=ec01cf8
mkdir -p /workspace; cd /workspace || exit 1
echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0. Termina il pod e cambia host."; exit 2; }
free -g | awk '/Mem:/{print "RAM GB", $2}'; df -h /workspace | tail -1
pgrep -f "job_chicago\.sh|par_render|build_render|chicago_pod\.sh" >/dev/null && { echo "STOP: render gia' in corso"; exit 5; }
[ -d city3d ] || git clone -q https://github.com/doctail/city3d || { echo "ERRORE: clone fallito"; exit 3; }
cd city3d && git fetch -q origin && git checkout -q -f $PIN || { echo "ERRORE: commit $PIN non disponibile"; exit 3; }
echo "BANNER: $(git log -1 --oneline)"
cat > /workspace/job_chicago.sh <<'EOJ'
cd /workspace/city3d
echo "VERSIONE: $(git log -1 --oneline)"
echo "=== DATI $(date +%T)"
apt-get update -qq >/dev/null
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg fonts-dejavu-core libxrender1 libxi6 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxext6 >/dev/null
pip install -q uv
[ -x /workspace/bl/bin/python ] || uv venv -q -p 3.13 /workspace/bl
uv pip install -q -p /workspace/bl/bin/python bpy==5.2.2 shapely requests pyshp pyproj scipy pillow numpy
PY=/workspace/bl/bin/python
# monumenti + strade + incendio: stesso ordine del build in chat (senza, le torri non ci sono)
if [ ! -s data_chicago/dati.ok ]; then
  rm -rf data_chicago; mkdir data_chicago
  for g in data_chicago_src/*.gz; do gunzip -c "$g" > "data_chicago/$(basename "$g" .gz)"; done
  echo ok > data_chicago/land_v3.ok
  $PY -m kit.landmarks_kit build chicago data_chicago && $PY -m kit.hist_kit build chicago data_chicago && $PY -m kit.landmarks_kit build chicago data_chicago && echo ok > data_chicago/dati.ok || { echo "ERRORE: dati"; exit 1; }
fi
grep -q "Willis Tower" data_chicago/landmarks.json || { echo "ERRORE: monumenti mancanti"; exit 1; }
LOK=0
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 out/chicago_full.mp4 2>/dev/null | cut -d. -f1)
if [ "${DUR:-0}" -ge 511 ] && [ -s out/full/years.json ]; then LOK=1; echo "Long gia' pronto: saltato"
elif CITY=chicago PAR=${PAR:-3} bash par_render.sh; then LOK=1; CITY=chicago bash run.sh cover || echo "ERRORE: copertina"
else echo "ERRORE: Long non finito (gli Short partono lo stesso)"; fi
[ $LOK = 1 ] && ffmpeg -loglevel error -y -i out/chicago_full.mp4 -vf scale=640:360 -c:v libx264 -crf 26 -pix_fmt yuv420p out/chicago_light.mp4
echo "=== SHORT $(date +%T)"
SOK=0
bash tools/monument_short/chicago_pod.sh && SOK=1 || echo "ERRORE: Short non finiti (vedi out/short_chi/render_*.log)"
[ $LOK = 1 ] && [ $SOK = 1 ] && echo "=== TUTTO FINITO" || echo "ERRORE: INCOMPLETO (Long ok=$LOK, Short ok=$SOK)"
EOJ
nohup bash -c 'bash /workspace/job_chicago.sh 2>&1 | cat > /workspace/city3d/full.log' >/dev/null 2>&1 < /dev/null &
sleep 10
pgrep -f job_chicago.sh >/dev/null || { echo "ERRORE: non partito"; tail -20 full.log | cut -c1-200; exit 6; }
echo "lanciato (commit $PIN). Avanzamento qui sotto ogni minuto; Ctrl+C non ferma il render."
T0=$(date +%s); TS=0
while :; do
  grep -aq "=== TUTTO FINITO" full.log && { echo FINITO; ls -lh out/chicago_full.mp4 out/chicago_light.mp4 out/full/years.json out/chicago_short_mon.tar; ls out/*cover* out/*copertina* 2>/dev/null; echo "Scarica i file, controlla le dimensioni sul PC, POI Terminate."; break; }
  pgrep -f job_chicago.sh >/dev/null || { echo "FERMO: non terminare il pod, manda in chat:"; tail -15 full.log | cut -c1-200; break; }
  E=$(( $(date +%s)-T0 ))
  if grep -aq "^=== SHORT" full.log; then
    D=$(find out/short_chi/day out/short_chi/sunset out/short_chi/night -name '*.jpg' 2>/dev/null | wc -l); R=$(find out/short_chi -name '*.jpg' -mmin -5 2>/dev/null | wc -l)
    echo "$(date +%H:%M) SHORT $D/831 ultimi5min $R ETA_min $(( R>0 ? (831-D)*5/R : -1 ))"
  else
    D=$(find out/par_day_* out/full -name '*.jpg' 2>/dev/null | wc -l); R=$(find out/par_day_* out/full -name '*.jpg' -mmin -5 2>/dev/null | wc -l)
    [ $E -gt 2400 ] && [ $R -eq 0 ] && [ $D -lt 12288 ] && echo "ATTENZIONE: nessun fotogramma da 5 min, manda in chat le ultime righe di full.log"
    echo "$(date +%H:%M) LONG $D/12288 ultimi5min $R ETA_min $(( R>0 ? (12288-D)*5/R : -1 ))"
  fi
  sleep 60
done
exit 0
}
