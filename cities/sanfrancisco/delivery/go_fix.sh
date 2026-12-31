#!/bin/bash
# San Francisco, SOLO i tratti corretti del Long (pod NUOVO). Il GO lo da' la chat.
# Rilanciare lo stesso comando e' sicuro: se gira mostra l'avanzamento, se si e' fermato riprende dai fotogrammi mancanti.
# Tutto in { }: bash legge lo script intero prima del cambio di commit.
{
PIN=d5f24a627b86216866d69b9876793b7c73bbd71f
cd /workspace/city3d || { echo "STOP: /workspace/city3d non c'e'"; exit 1; }
if ! pgrep -f "fix_all\.sh" >/dev/null; then
  echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
  CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
  nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0. Termina il pod e cambia regione/host."; exit 2; }
  git checkout -q -f $PIN || { echo "STOP: manca il commit $PIN (branch non caricato su GitHub?)"; exit 3; }
  echo "BANNER: $(git log -1 --oneline)"
  [ "$(git rev-parse HEAD)" = "$(git rev-parse $PIN)" ] || { echo "STOP: banner diverso dal commit $PIN"; exit 3; }
  for f in cities/sanfrancisco/delivery/fix_all.sh cities/sanfrancisco/delivery/fix_ranges.txt cities/sanfrancisco/delivery/monta_fix.py cities/sanfrancisco/tools/fix_long.py cities/sanfrancisco/tools/post_build.py tools/monument_short/short_sf.py build_render.py gputest.py city_sanfrancisco.json schedule_sanfrancisco.json data_sanfrancisco_src/buildings.json.gz data_sanfrancisco_src/dem.npz.gz data_sanfrancisco_src/land.json.gz data_sanfrancisco_src/parks.json.gz; do
    [ -s $f ] || { echo "STOP: manca $f"; exit 4; }; done
  nohup bash cities/sanfrancisco/delivery/fix_all.sh > fix.log 2>&1 < /dev/null &
  sleep 60
  if pgrep -f "fix_all\.sh" >/dev/null; then echo "lanciato (commit $PIN)"; else echo "ERRORE: non partito"; tail -12 fix.log | cut -c1-200; exit 6; fi
else echo "gia' in corso: mostro l'avanzamento"; fi
echo "-- Ctrl+C ferma solo questo avanzamento, non il render --"
S0=$(date +%s); LAST=0; LASTT=$S0
while :; do
  if ! pgrep -f "fix_all\.sh" >/dev/null; then
    if grep -a -q "^PRONTO" fix.log; then
      sed -n '/^PRONTO/,$p' fix.log
      echo "FINITO: scarica /workspace/city3d/out/sanfrancisco_fix.tar. Controlla la dimensione sul tuo PC, POI Terminate del pod."
    else
      echo "FERMO: non finito. NON terminare il pod, manda in chat queste righe:"; grep -a -h -E "STOP|ERRORE|rror|Killed" fix.log out/fix/*.log 2>/dev/null | tail -8 | cut -c1-200
    fi
    break
  fi
  TOT=$(cat out/fix/tot 2>/dev/null || echo 0)
  T=$(find out/fix/frames -name '*.jpg' -size +0 2>/dev/null | wc -l); [ $T -eq 0 ] && T=$(find out/fix/frames -name '*.png' -size +0 2>/dev/null | wc -l)
  R=$(find out/fix/frames -type f -mmin -5 2>/dev/null | wc -l)
  if [ "$R" -gt 0 ] && [ "$T" -lt "$TOT" ]; then SF=$(awk "BEGIN{printf \"%.2f\", 300/$R}"); ETA=$(( (TOT-T)*300/R/60 )); else SF="-"; ETA="-"; fi
  echo "$(date +%H:%M) $(grep -a '^== ' fix.log | tail -1) | fotogrammi $T/$TOT | $SF s/fotogramma | fine tra ~$ETA min"
  NOW=$(date +%s); [ $T -ne $LAST ] && { LAST=$T; LASTT=$NOW; }
  [ $T -eq 0 ] && [ $((NOW-S0)) -gt 3600 ] && { echo "FERMO: 60 min senza fotogrammi: scrivi in chat"; break; }
  [ $T -gt 0 ] && [ "$T" -lt "$TOT" ] && [ $((NOW-LASTT)) -gt 2400 ] && { echo "FERMO: 40 min senza fotogrammi nuovi: scrivi in chat"; break; }
  sleep 60
done
exit 0
}
