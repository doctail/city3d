#!/bin/bash
# Una riga ogni 60 s; si ferma da sola.
cd /workspace/city3d || exit 1
TOT=15840; S0=$(date +%s)
while :; do
  pgrep -f "run.sh full" >/dev/null || { if grep -a -q "=== FINITO" full.log && [ -s out/venezia_full.mp4 ]; then echo "FINITO: scaricare out/venezia_full.mp4, out/years.json, full.log"; else echo "FERMO: run.sh non c'e' piu' e il render non e' finito"; grep -a -E "STOP|INCOMPLET|ERRORE|rror|Killed" full.log | tail -8 | cut -c1-200; fi; break; }
  T=$(ls out/full 2>/dev/null | grep -c jpg)
  R=$(find out/full -name '*.jpg' -mmin -5 2>/dev/null | wc -l)
  if [ "$R" -gt 0 ]; then SF=$(awk "BEGIN{printf \"%.2f\", 300/$R}"); ETA=$(( (TOT-T)*300/R/60 )); else SF="-"; ETA="-"; fi
  echo "$(date +%H:%M) fotogrammi $T/$TOT | $SF s/fotogramma (ultimi 5 min) | fine tra ~$ETA min"
  EL=$(( $(date +%s)-S0 ))
  [ $EL -gt 900 ] && ! grep -a -q "\[build\]" full.log && { echo "FERMO: dopo 15 min nessuna riga [build] in full.log: scrivere in chat"; break; }
  [ $EL -gt 2700 ] && [ "$T" -eq 0 ] && { echo "FERMO: 45 min senza fotogrammi: scrivere in chat"; break; }
  sleep 60
done
