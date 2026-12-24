#!/bin/bash
# Madrid LONG: renderizza SOLO i fotogrammi non ancora fatti (nessuna interpolazione). Stesso commit del primo render.
# Tutto in un blocco { }: bash lo legge intero prima del cambio di commit.
{
PIN=4a72fda
cd /workspace/city3d || { echo "STOP: /workspace/city3d non c'e'"; exit 1; }
echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0. Termina il pod e cambia regione/host."; exit 2; }
{ [ -e out/full_r ] || pgrep -f "run.sh full" >/dev/null; } && { echo "STOP: out/full_r esiste o un render e' attivo: e' un RILANCIO. Scrivere in chat."; exit 5; }
sed 's/^TOT=8382/TOT=7460/; s/madrid_pod\.tar/madrid_mancanti.tar/g' cities/madrid/delivery/avanza_long.sh > /workspace/avanza_mancanti.sh
git checkout -q $PIN || { echo "STOP: manca il commit $PIN"; exit 3; }
echo "BANNER: $(git log -1 --oneline)"
rm -rf data_madrid
python3 - <<'PY' || { echo "STOP: piano non creato"; exit 4; }
import json
P = json.load(open('cities/madrid/orbit/long/piano.json')); done = set(P['render'])
P['render'] = [f for f in range(1, P['n'] + 1) if f not in done]
json.dump(P, open('/workspace/piano_mancanti.json', 'w')); print('fotogrammi mancanti:', len(P['render']))
PY
nohup bash -c "env CITY=madrid PAR=1 NOCOVER=1 NOFILL=1 BPYV=5.3.1 SAMPLES=8 SPARSE=/workspace/piano_mancanti.json SCHED_OVR=cities/madrid/orbit/long/schedule_long.json bash run.sh full && mv out/madrid_pod.tar out/madrid_mancanti.tar && echo PRONTO madrid_mancanti.tar || echo ERRORE: render incompleto" > full.log 2>&1 < /dev/null &
sleep 60
if pgrep -f "run.sh full" >/dev/null; then echo "lanciato (commit $PIN)"; else echo "ERRORE: il render si e' fermato"; grep -a . full.log | tail -15 | cut -c1-200; exit 6; fi
exit 0
}
