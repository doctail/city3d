#!/bin/bash
# Una riga ogni 60 s: fotogrammi fatti / 6.783 (5.463 giorno + 1.320 notte; il piano dice 6.662 + 121 estremi di raccordo), s/fotogramma, fine stimata. Si ferma da sola.
cd /workspace/city3d || exit 1
TOT=6783; S0=$(date +%s)
while :; do
  pgrep -f "run.sh full" >/dev/null || { echo "FERMO: run.sh non c'e' piu'"; grep -a -E "FINITO|STOP|INCOMPLETO|ERRORE|rror|Killed" full.log | tail -5 | cut -c1-200; break; }
  D=$(ls out/full_r 2>/dev/null | grep -c jpg); N=$(ls out/night_r 2>/dev/null | grep -c jpg); T=$((D+N))
  R=$(find out/full_r out/night_r -name '*.jpg' -mmin -5 2>/dev/null | wc -l)
  if [ "$R" -gt 0 ]; then SF=$(awk "BEGIN{printf \"%.2f\", 300/$R}"); ETA=$(( (TOT-T)*300/R/60 )); else SF="-"; ETA="-"; fi
  echo "$(date +%H:%M) fotogrammi $T/$TOT (giorno $D/5463, notte $N/1320) | $SF s/fotogramma (ultimi 5 min: $R) | fine tra ~$ETA min | $(grep -a 'fotogramma' full.log | tail -1 | cut -c1-70)"
  [ $(( $(date +%s)-S0 )) -gt 2700 ] && [ "$T" -eq 0 ] && { echo "ATTENZIONE: 45 min senza fotogrammi: scrivere in chat"; tail -3 full.log | cut -c1-200; }
  sleep 60
done
