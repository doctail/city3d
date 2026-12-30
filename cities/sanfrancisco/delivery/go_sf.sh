#!/bin/bash
# San Francisco, comando unico (Long + 2 Short + copertine). Il GO lo da' la chat.
# Rilanciare lo stesso comando e' sicuro: se gira mostra l'avanzamento, se si e' fermato riprende dai fotogrammi mancanti.
# Tutto in { }: bash legge lo script intero prima del cambio di commit.
{
PIN=9fc074655dc0329dc259cffd4248f8d1a59d3a52
cd /workspace/city3d || { echo "STOP: /workspace/city3d non c'e'"; exit 1; }
if ! pgrep -f "sf_all\.sh" >/dev/null; then
  echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
  CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
  nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0. Termina il pod e cambia regione/host."; exit 2; }
  [ "$(git rev-parse HEAD)" = "$(git rev-parse -q --verify $PIN^{commit})" ] || git checkout -q -f $PIN || { echo "STOP: manca il commit $PIN (branch non caricato su GitHub?)"; exit 3; }
  echo "BANNER: $(git log -1 --oneline)"
  [ "$(git rev-parse HEAD)" = "$(git rev-parse $PIN)" ] || { echo "STOP: banner diverso dal commit $PIN"; exit 3; }
  for f in cities/sanfrancisco/delivery/sf_all.sh cities/sanfrancisco/tools/post_build.py cities/sanfrancisco/shorts/make_shorts.py cities/sanfrancisco/shorts/overlay_short.py cities/sanfrancisco/shorts/thumb.py par_render.sh pack.sh run.sh gputest.py build_render.py city_sanfrancisco.json hist_sanfrancisco.py data_sanfrancisco_src/buildings.json.gz data_sanfrancisco_src/dem.npz.gz data_sanfrancisco_src/land.json.gz data_sanfrancisco_src/parks.json.gz data_sanfrancisco_src/roads.json.gz; do
    [ -s $f ] || { echo "STOP: manca $f"; exit 4; }; done
  [ -e out/full ] || [ -n "$(ls -d out/par_day_* 2>/dev/null)" ] && echo "render precedente trovato: RIPRENDE dai fotogrammi mancanti" || rm -f out/prep.ok
  nohup bash cities/sanfrancisco/delivery/sf_all.sh > all.log 2>&1 < /dev/null &
  sleep 60
  if pgrep -f "sf_all\.sh" >/dev/null; then echo "lanciato (commit $PIN)"; else echo "ERRORE: non partito"; tail -12 all.log | cut -c1-200; exit 6; fi
else echo "gia' in corso: mostro l'avanzamento"; fi
echo "-- Ctrl+C ferma solo questo avanzamento, non il render --"
S0=$(date +%s); LAST=0; LASTT=$S0
while :; do
  if ! pgrep -f "sf_all\.sh" >/dev/null; then
    if grep -a -q "^PRONTO" all.log; then
      sed -n '/^PRONTO/,$p' all.log
      echo "FINITO: scarica /workspace/city3d/out/sanfrancisco_tutto.tar. Controlla la dimensione sul tuo PC, POI Terminate del pod."
    else
      echo "FERMO: non finito. NON terminare il pod, manda in chat queste righe:"; grep -a -h -E "STOP|INCOMPLET|ERRORE|rror|Killed" all.log out/par_*.log out/short*.log 2>/dev/null | tail -8 | cut -c1-200
    fi
    break
  fi
  # fotogrammi scritti in tutto (Long nei tratti par_day_*, poi uniti in out/full; Short)
  T=$(find out/full out/par_day_* -maxdepth 1 -name '*.jpg' -size +0 2>/dev/null | wc -l); SH=$(find out/short1 out/short2 -name '*.jpg' 2>/dev/null | wc -l)
  R=$(find out/par_day_* out/full -maxdepth 1 -name '*.jpg' -mmin -5 2>/dev/null | wc -l)
  STEP=$(grep -a "^== " all.log | tail -1)
  if [ "$R" -gt 0 ] && [ "$T" -lt 15840 ]; then SF=$(awk "BEGIN{printf \"%.2f\", 300/$R}"); ETA=$(( (15840-T)*300/R/60 )); else SF="-"; ETA="-"; fi
  echo "$(date +%H:%M) $STEP | Long $T/15840 | $SF s/fotogramma | fine Long tra ~$ETA min | Short $SH/1152"
  NOW=$(date +%s); DONE=$((T+SH)); [ $DONE -ne $LAST ] && { LAST=$DONE; LASTT=$NOW; }
  [ $DONE -eq 0 ] && [ $((NOW-S0)) -gt 3600 ] && { echo "FERMO: 60 min senza fotogrammi: scrivi in chat"; break; }
  [ $DONE -gt 0 ] && [ $((NOW-LASTT)) -gt 2400 ] && { echo "FERMO: 40 min senza fotogrammi nuovi: scrivi in chat"; break; }
  sleep 60
done
exit 0
}
