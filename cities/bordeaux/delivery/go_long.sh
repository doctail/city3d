#!/bin/bash
# Bordeaux: LONG e poi 3 Short. Long: tutti i 15.840 fotogrammi (660 s, niente SPARSE), 1080p, 8 campioni. Il GO lo da' la chat.
# Si ferma con "STOP:" o "ERRORE:" (exit diverso da 0) se GPU, commit, file o lancio non vanno.
PIN=7f99a03
cd /workspace/city3d || { echo "STOP: /workspace/city3d non c'e'"; exit 1; }
echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0. Termina il pod e cambia regione/host."; exit 2; }
echo "BANNER: $(git log -1 --oneline)"
git merge-base --is-ancestor $PIN HEAD || { echo "STOP: manca il commit $PIN"; exit 3; }
FILES="run.sh pack.sh gputest.py build_render.py kit tools city_bordeaux.json hist_bordeaux.py data_bordeaux_src cities/bordeaux/story.json schedule_bordeaux.json tools/monument_short"
git diff --quiet $PIN HEAD -- $FILES || { echo "STOP: i file di render sono cambiati dopo $PIN. Chiedere in chat."; exit 4; }
git diff --quiet HEAD -- $FILES || { echo "STOP: file di render modificati a mano sul pod. Chiedere in chat."; exit 4; }
for f in buildings land parks roads dem landmarks; do ls data_bordeaux_src/$f.*.gz >/dev/null 2>&1 || { echo "STOP: manca data_bordeaux_src/$f"; exit 4; }; done
{ [ -e out/full ] || pgrep -f "run.sh full|short_mon" >/dev/null; } && { echo "STOP: out/full esiste o un render e' attivo: e' un RILANCIO. NON rilanciare: scrivere in chat."; exit 5; }
rm -rf data_bordeaux   # si rigenera da data_bordeaux_src
nohup bash -c "env CITY=bordeaux NOCOVER=1 SAMPLES=8 bash run.sh full > full.log 2>&1 && bash cities/bordeaux/delivery/short_mon.sh > short_mon.log 2>&1" > /dev/null 2>&1 < /dev/null &
sleep 60
if pgrep -f "run.sh full" >/dev/null; then echo "lanciato (commit $PIN)"; else echo "ERRORE: non partito"; grep -a . /workspace/city3d/full.log | tail -15 | cut -c1-200; exit 6; fi
