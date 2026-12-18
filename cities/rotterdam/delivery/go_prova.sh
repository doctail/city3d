#!/bin/bash
# Rotterdam: sessione pod UNICA di anteprima (prova di 36 fotogrammi veri). Lanciata da GO_POD.md. Si ferma da sola se qualcosa non va.
PIN=__COMMIT__
cd /workspace/city3d || exit 1
echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0. Termina il pod e cambia regione/host."; exit 2; }
git log -1 --oneline
git merge-base --is-ancestor $PIN HEAD || { echo "STOP: manca il commit $PIN (codice vecchio)."; exit 3; }
git diff --quiet $PIN HEAD -- run.sh build_render.py kit tools city_rotterdam.json hist_rotterdam.py harbours_rotterdam.py data_rotterdam_src cities/rotterdam/story.json cities/rotterdam/models cities/rotterdam/orbit/long || { echo "STOP: i file di render sono cambiati dopo $PIN. Chiedere in chat."; exit 4; }
rm -rf out/prova
nohup env CITY=rotterdam BPYV=5.3.1 SCHED_OVR=cities/rotterdam/orbit/long/schedule_long.json FRAMES=248,320,392,2619,2691,2763,6269,6341,6413,8379,8451,8523,11389,11461,11533,13304,13376,13448,15073,15145,15217,9303,9351,9399,11850,11898,11946,13388,13436,13484,14091,14139,14187,14466,14514,14562 bash run.sh prova > /workspace/city3d/full.log 2>&1 &
sleep 10; pgrep -f "run.sh prova" >/dev/null && echo "lanciato, pid $!" || { echo "ERRORE: non partito"; tail -5 full.log; exit 5; }
