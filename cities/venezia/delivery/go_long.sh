#!/bin/bash
# Venezia LONG: 660 s, 15.840 fotogrammi TUTTI veri, 1080p, 8 campioni. Si ferma con "STOP:" o "ERRORE:".
{
PIN=9196067
cd /workspace/city3d || { echo "STOP: /workspace/city3d non c'e'"; exit 1; }
echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0. Termina il pod e cambia regione/host."; exit 2; }
echo "BANNER: $(git log -1 --oneline)"
git merge-base --is-ancestor $PIN HEAD || { echo "STOP: manca il commit $PIN"; exit 3; }
FILES="run.sh build_render.py kit tools city_venezia.json hist_venezia.py data_venezia_src cities/venezia/story.json cities/venezia/models schedule_venezia.json"
git diff --quiet $PIN HEAD -- $FILES && git diff --quiet HEAD -- $FILES || { echo "STOP: i file di render non sono quelli del commit $PIN. Scrivere in chat."; exit 4; }
pgrep -f "run.sh full" >/dev/null && { echo "STOP: un render e' gia' attivo"; exit 5; }
[ -e out/full ] && echo "out/full esiste: RIPRENDE dai fotogrammi mancanti"
rm -rf data_venezia
nohup env CITY=venezia NOCOVER=1 BPYV=5.3.1 SAMPLES=8 bash run.sh full > /workspace/city3d/full.log 2>&1 < /dev/null &
sleep 60
if pgrep -f "run.sh full" >/dev/null; then echo "lanciato (commit $PIN)"; else echo "ERRORE: il render si e' fermato"; grep -a . /workspace/city3d/full.log | tail -15 | cut -c1-200; exit 6; fi
exit 0
}
