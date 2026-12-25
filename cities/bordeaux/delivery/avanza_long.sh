#!/bin/bash
# Una riga ogni 60 s: fotogrammi fatti / 15.840, s/fotogramma, fine stimata. Si ferma da sola.
cd /workspace/city3d || exit 1
TOT=15840; S0=$(date +%s)
while :; do
  pgrep -f "run.sh full" >/dev/null || { if grep -a -q "FINITO" full.log && [ -s out/bordeaux_full.mp4 ]; then echo "FINITO: scaricare out/bordeaux_full.mp4 e out/years.json"; else echo "FERMO: run.sh non c'e' piu' e il render non e' finito"; grep -a -E "STOP|INCOMPLET|ERRORE|rror|Killed" full.log | tail -8 | cut -c1-200; fi; break; }
  if [ $(( $(date +%s)-S0 )) -gt 900 ] && ! grep -a -q "\[build\]" full.log; then echo "FERMO: 15 min senza righe [build]: scrivere in chat"; break; fi
  T=$(ls out/full 2>/dev/null | grep -c jpg)
  R=$(find out/full -name '*.jpg' -mmin -5 2>/dev/null | wc -l)
  if [ "$R" -gt 0 ]; then SF=$(awk "BEGIN{printf \"%.2f\", 300/$R}"); ETA=$(( (TOT-T)*300/R/60 )); else SF="-"; ETA="-"; fi
  echo "$(date +%H:%M) fotogrammi $T/$TOT | $SF s/fotogramma | fine tra ~$ETA min"
  [ $(( $(date +%s)-S0 )) -gt 2700 ] && [ "$T" -eq 0 ] && echo "ATTENZIONE: 45 min senza fotogrammi: scrivere in chat"
  sleep 60
done
