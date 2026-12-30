#!/bin/bash
# Venezia: ferma il render, lo fa ripartire dai fotogrammi fatti e aggiunge i 2 processi di turbo.sh.
{
cd /workspace/city3d || exit 1
[ -s /workspace/venezia_all.sh ] && [ -s /workspace/turbo.sh ] || { echo "STOP: mancano venezia_all.sh o turbo.sh, non fermo niente"; exit 1; }
echo "fotogrammi gia' fatti: $(ls out/full | grep -c '\.jpg$')"
pkill -f "turbo\.sh --bg"; pkill -f "venezia_all\.sh"; pkill -f "run\.sh full"; pkill -f "build_render\.py"
for k in $(seq 30); do pgrep -f "build_render\.py|run\.sh full|venezia_all\.sh" >/dev/null || break; sleep 2; done
pgrep -f "build_render\.py|run\.sh full|venezia_all\.sh" >/dev/null && { echo "ERRORE: non si ferma, manda in chat"; exit 2; }
find out/full -name '*.jpg' -size 0 -delete
echo "fermato. Riparto $(date +%T)"
nohup bash /workspace/venezia_all.sh > all.log 2>&1 < /dev/null &
for k in $(seq 90); do pgrep -f "build_render\.py -- [^ ]+ out/full " >/dev/null && break; sleep 10; done
pgrep -f "build_render\.py -- [^ ]+ out/full " >/dev/null || { echo "ERRORE: non partito"; tail -8 all.log full.log | cut -c1-200; exit 3; }
echo "lanciato: render principale ripartito"
exec bash /workspace/turbo.sh
}
