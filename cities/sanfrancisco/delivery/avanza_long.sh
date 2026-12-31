#!/bin/bash
# San Francisco, avanzamento (solo lettura): una riga ogni 60 s. Si ferma da sola; Ctrl+C non ferma il render.
cd /workspace/city3d || exit 1
TOT=11760; S0=$(date +%s)
while :; do
  if ! pgrep -f "sf_all\.sh" >/dev/null; then
    if grep -a -q "^PRONTO" all.log 2>/dev/null; then sed -n '/^PRONTO/,$p' all.log; echo "FINITO: scarica out/sanfrancisco_tutto.tar, controlla la dimensione, poi Terminate."
    else echo "FERMO: non finito. NON terminare il pod, manda in chat queste righe:"; grep -a -h -E "STOP|INCOMPLET|ERRORE|rror|Killed" all.log out/par_*.log out/short*.log 2>/dev/null | tail -8 | cut -c1-200; fi
    break
  fi
  T=$(find out/full out/par_day_* -maxdepth 1 -name '*.jpg' -size +0 2>/dev/null | wc -l)
  R=$(find out/full out/par_day_* -maxdepth 1 -name '*.jpg' -mmin -5 2>/dev/null | wc -l)
  SH=$(find out/short1 out/short2 -name '*.jpg' 2>/dev/null | wc -l)
  STEP=$(grep -a "^== " all.log | tail -1)
  if [ "$R" -gt 0 ] && [ "$T" -lt "$TOT" ]; then SF=$(awk "BEGIN{printf \"%.2f\", 300/$R}"); ETA=$(( (TOT-T)*300/R/60 )); else SF="-"; ETA="-"; fi
  echo "$(date +%H:%M) $STEP | Long $T/$TOT | $SF s/fotogramma | fine Long tra ~$ETA min | Short $SH/1152"
  [ $(( $(date +%s)-S0 )) -gt 2700 ] && [ "$T" -eq 0 ] && echo "ATTENZIONE: 45 min senza fotogrammi: scrivere in chat"
  sleep 60
done
