#!/bin/bash
# Rotterdam LONG: render rado 600 s (piano.json: 5.463 fotogrammi giorno + 1.320 notte = 6.783). BOZZA: il GO lo da' la chat.
# Lanciato da GO_LONG.md. Si ferma da solo se GPU/commit/diff-check non vanno o se out/full_r esiste (= rilancio: vietato).
PIN=ba02976
cd /workspace/city3d || exit 1
echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0. Termina il pod e cambia regione/host."; exit 2; }
echo "BANNER: $(git log -1 --oneline)"
git merge-base --is-ancestor $PIN HEAD || { echo "STOP: manca il commit $PIN (codice vecchio)."; exit 3; }
git diff --quiet $PIN HEAD -- run.sh build_render.py kit tools city_rotterdam.json hist_rotterdam.py harbours_rotterdam.py data_rotterdam_src cities/rotterdam/story.json cities/rotterdam/models cities/rotterdam/orbit/long || { echo "STOP: i file di render sono cambiati dopo $PIN. Chiedere in chat."; exit 4; }
{ [ -e out/full_r ] || [ -e out/night_r ]; } && { echo "STOP: out/full_r o out/night_r esiste: e' un RILANCIO. NON rilanciare questo script: scrivere in chat la riga di errore."; exit 5; }
nohup env CITY=rotterdam PAR=1 NOCOVER=1 NOFILL=1 BPYV=5.3.1 SAMPLES=8 SPARSE=cities/rotterdam/orbit/long/piano.json SCHED_OVR=cities/rotterdam/orbit/long/schedule_long.json bash run.sh full > /workspace/city3d/full.log 2>&1 < /dev/null &
sleep 10
pgrep -f "run.sh full" >/dev/null && echo "lanciato (commit $PIN)" || { echo "ERRORE: non partito"; tail -5 /workspace/city3d/full.log; exit 6; }
