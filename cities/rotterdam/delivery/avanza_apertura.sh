#!/bin/bash
# Una riga ogni 30 s: fotogrammi fatti / 748 (scena ~3 min poi ~2,5 s a fotogramma). Si ferma da sola.
cd /workspace/city3d || exit 1
while :; do
  D=$(ls out/prova out/apertura_r 2>/dev/null | grep -c '\.jpg$')
  if pgrep -f "run.sh prova|apertura_run.sh" >/dev/null; then echo "$(date +%H:%M:%S) fotogrammi $D/748 | $(grep -a 'fotogramma' apertura.log | tail -1 | cut -c1-70)"; else echo "FERMO: $(grep -a -E 'APERTURA|STOP|rror|Killed|Traceback' apertura.log | tail -3 | cut -c1-200)"; break; fi
  sleep 30
done
