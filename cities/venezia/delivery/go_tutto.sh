#!/bin/bash
# Venezia, un comando solo: Long (15.840 fotogrammi), LIGHT in 6 parti, 3 Short monumento, un tar. Mostra l'avanzamento.
# Rilanciare lo stesso comando e' sicuro: se gira mostra l'avanzamento, se si e' fermato riprende dai fotogrammi mancanti.
{
PIN=8681359
cd /workspace/city3d || { echo "STOP: /workspace/city3d non c'e'"; exit 1; }
if ! pgrep -f "venezia_all\.sh|run\.sh full|monument_short/short\.py" >/dev/null; then
  echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
  CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
  nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0. Termina il pod e cambia regione/host."; exit 2; }
  git checkout -q $PIN || { echo "STOP: manca il commit $PIN"; exit 3; }
  echo "BANNER: $(git log -1 --oneline)"
  [ -e out/full ] && echo "out/full esiste: RIPRENDE dai fotogrammi mancanti" || rm -rf data_venezia
  cat > /workspace/venezia_all.sh <<'EOS'
cd /workspace/city3d
rm -f out/venezia_tutto.tar
env CITY=venezia NOCOVER=1 LIGHT=1 BPYV=5.3.1 SAMPLES=8 bash run.sh full > full.log 2>&1 || { echo "ERRORE: il Long non e' finito"; exit 1; }
[ -s out/venezia_full.mp4 ] && [ -s out/years.json ] || { echo "ERRORE: manca venezia_full.mp4"; exit 1; }
echo "== LONG finito $(date +%T)"
rm -rf out/consegna; mkdir -p out/consegna
ffmpeg -loglevel error -y -i out/venezia_light.mp4 -c copy -f segment -segment_time 110 -reset_timestamps 1 -segment_start_number 1 out/consegna/venezia_light_parte%d.mp4 || echo "ERRORE: light non spezzata"
pip install -q uv
[ -x /workspace/blm/bin/python ] || uv venv -q -p 3.13 /workspace/blm
uv pip install -q -p /workspace/blm/bin/python bpy==5.1.2 shapely pillow numpy
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq fontconfig fonts-dejavu-core >/dev/null
short() {
  echo "== SHORT $1 $(date +%T)"
  /workspace/blm/bin/python tools/monument_short/short.py venezia "$@" --context basamento --out out/consegna 2>&1 | grep -a --line-buffered -E "MONUMENTO|fotogramma|VIDEO|ERRORE|rror" | while read -r l; do
    echo "$l"; case "$l" in *"| CPU") echo "ERRORE: Short su CPU, fermo"; pkill -f "tools/monument_short/short.py" ;; esac
  done
}
short "St Mark's Basilica+St Mark's Gothic crown" --azimut 180
short "Doge's Palace+Doge's Palace west wing+Doge's Palace canal wing"
short "Santa Maria della Salute" --azimut 65
N=$(ls out/consegna/*.mp4 2>/dev/null | grep -v light | wc -l)
tar -cf out/venezia_tutto.tar -C out venezia_full.mp4 years.json -C consegna . && echo "PRONTO venezia_tutto.tar (Short: $N/3) $(date +%T)" || echo "ERRORE: tar non creato (disco pieno?)"
EOS
  nohup bash /workspace/venezia_all.sh > all.log 2>&1 < /dev/null &
  sleep 30
  if pgrep -f "venezia_all\.sh" >/dev/null; then echo "lanciato (commit $PIN)"; else echo "ERRORE: non partito"; cat all.log | tail -10 | cut -c1-200; tail -10 full.log | cut -c1-200; exit 6; fi
  pgrep -af "run\.sh full" | head -2; tail -3 full.log | cut -c1-200
else echo "gia' in corso: mostro l'avanzamento"; fi
echo "-- Ctrl+C ferma solo questo avanzamento, non il render --"
S0=$(date +%s)
while :; do
  pgrep -f "venezia_all\.sh" >/dev/null || { grep -a -E "PRONTO|ERRORE" all.log | tail -4; grep -a -q PRONTO all.log && echo "FINITO: scarica out/venezia_tutto.tar, poi Terminate" || { echo "FERMO: non finito. NON terminare il pod, manda in chat queste righe:"; grep -a -E "STOP|INCOMPLET|ERRORE|rror|Killed" full.log all.log | tail -8 | cut -c1-200; }; break; }
  if grep -a -q "== LONG finito" all.log; then echo "$(date +%H:%M) Long ok | $(tail -1 all.log | cut -c1-120)"
  else
    T=$(ls out/full 2>/dev/null | grep -c jpg); R=$(find out/full -name '*.jpg' -mmin -5 2>/dev/null | wc -l)
    if [ "$R" -gt 0 ]; then SF=$(awk "BEGIN{printf \"%.2f\", 300/$R}"); ETA=$(( (15840-T)*300/R/60 )); else SF="-"; ETA="-"; fi
    echo "$(date +%H:%M) Long $T/15840 | $SF s/fotogramma | fine Long tra ~$ETA min"
    EL=$(( $(date +%s)-S0 ))
    [ $EL -gt 900 ] && ! grep -a -q "\[build\]" full.log && { echo "FERMO: dopo 15 min nessuna riga [build]: scrivi in chat"; break; }
    [ $EL -gt 2700 ] && [ "$T" -eq 0 ] && { echo "FERMO: 45 min senza fotogrammi: scrivi in chat"; break; }
  fi
  sleep 60
done
exit 0
}
