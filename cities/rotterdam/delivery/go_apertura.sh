#!/bin/bash
# Rotterdam LONG: rifacimento dell'apertura 0-36 s + 4 whip (748 fotogrammi nuovi) in out/apertura_r. NON cancella out/full_r ne' out/night_r. Si ferma da solo se qualcosa non va.
PIN=6627e6d
cd /workspace/city3d || exit 1
echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0."; exit 2; }
echo "BANNER: $(git log -1 --oneline)"
git merge-base --is-ancestor $PIN HEAD || { echo "STOP: manca il commit $PIN (codice vecchio)."; exit 3; }
git diff --quiet $PIN HEAD -- run.sh build_render.py kit tools city_rotterdam.json hist_rotterdam.py harbours_rotterdam.py data_rotterdam_src cities/rotterdam/story.json cities/rotterdam/models cities/rotterdam/orbit/long || { echo "STOP: i file di render sono cambiati dopo $PIN. Chiedere in chat."; exit 4; }
[ -e out/apertura_r ] && { echo "STOP: out/apertura_r esiste: e' un RILANCIO. NON rilanciare: scrivere in chat."; exit 5; }
[ -d out/full_r ] || { echo "STOP: manca out/full_r (il render lungo non e' qui)."; exit 6; }
[ -e out/prova ] && mv out/prova out/prova_vecchia_$(date +%H%M)
nohup bash cities/rotterdam/delivery/apertura_run.sh > /dev/null 2>&1 < /dev/null &
sleep 10
pgrep -f "run.sh prova" >/dev/null && echo "lanciato (commit $PIN): 748 fotogrammi" || { echo "ERRORE: non partito"; tail -5 apertura.log; exit 7; }
