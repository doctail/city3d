#!/bin/bash
# Rotterdam: sessione pod UNICA di anteprima (prova di 42 fotogrammi veri). Lanciata da GO_POD.md. Si ferma da sola se qualcosa non va.
PIN=8cdddaa
cd /workspace/city3d || exit 1
echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0. Termina il pod e cambia regione/host."; exit 2; }
git log -1 --oneline
git merge-base --is-ancestor $PIN HEAD || { echo "STOP: manca il commit $PIN (codice vecchio)."; exit 3; }
git diff --quiet $PIN HEAD -- run.sh build_render.py kit tools city_rotterdam.json hist_rotterdam.py harbours_rotterdam.py data_rotterdam_src cities/rotterdam/story.json cities/rotterdam/models cities/rotterdam/orbit/long || { echo "STOP: i file di render sono cambiati dopo $PIN. Chiedere in chat."; exit 4; }
rm -rf out/prova
nohup env CITY=rotterdam BPYV=5.3.1 SCHED_OVR=cities/rotterdam/orbit/long/schedule_long.json FRAMES=241,313,385,1277,1349,1421,3848,3920,3992,5979,6051,6123,8969,9041,9113,10909,10981,11053,12658,12730,12802,6837,6969,7089,9375,9507,9627,10908,11040,11160,11608,11740,11860,11983,12115,12235,481,625,817,913,1105,1393 bash run.sh prova > /workspace/city3d/full.log 2>&1 &
sleep 10; pgrep -f "run.sh prova" >/dev/null && echo "lanciato, pid $!" || { echo "ERRORE: non partito"; tail -5 full.log; exit 5; }
