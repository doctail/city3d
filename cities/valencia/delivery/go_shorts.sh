#!/bin/bash
# Valencia: 2 Short verticali (624 + 624 fotogrammi 1080x1920, 8 campioni). Il GO lo da' la chat.
# Si ferma con "STOP:" o "ERRORE:" (exit diverso da 0) se GPU, commit, file o rilancio non vanno.
PIN=d34f0e3
cd /workspace/city3d || { echo "STOP: /workspace/city3d non c'e'"; exit 1; }
echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0. Termina il pod e cambia regione/host."; exit 2; }
echo "BANNER: $(git log -1 --oneline)"
git merge-base --is-ancestor $PIN HEAD || { echo "STOP: manca il commit $PIN (codice vecchio o branch non unito)."; exit 3; }
FILES="run.sh build_render.py kit tools city_valencia.json hist_valencia.py data_valencia_src cities/valencia/story.json cities/valencia/models schedule_valencia_short1.json schedule_valencia_short2.json :(exclude)kit/tests :(exclude)kit/view_gate.py :(exclude)kit/regia_kit.py :(exclude)kit/regia_check.py :(exclude)kit/REGIA_STORY_FIRST.md"
git diff --quiet $PIN HEAD -- $FILES || { echo "STOP: i file di render sono cambiati dopo $PIN. Chiedere in chat."; exit 4; }
git diff --quiet HEAD -- $FILES || { echo "STOP: file di render modificati a mano sul pod. Chiedere in chat."; exit 4; }
for f in buildings land parks roads dem landmarks; do ls data_valencia_src/$f.*.gz >/dev/null 2>&1 || { echo "STOP: manca data_valencia_src/$f"; exit 4; }; done
{ [ -e out/short1 ] || [ -e out/short2 ] || pgrep -f "run.sh shorts" >/dev/null; } && { echo "STOP: out/short1|2 esiste o un render e' attivo: e' un RILANCIO. NON rilanciare: scrivere in chat la riga di errore."; exit 5; }
rm -rf data_valencia   # si rigenera da data_valencia_src
nohup bash -c "env CITY=valencia BPYV=5.3.1 SAMPLES=8 bash run.sh shorts && cd out && N1=\$(ls short1/*.jpg | wc -l) N2=\$(ls short2/*.jpg | wc -l) && [ \$N1 = 624 ] && [ \$N2 = 624 ] && tar -cf valencia_shorts.tar valencia_short1.mp4 valencia_short2.mp4 valencia_short1_light.mp4 valencia_short2_light.mp4 && echo PRONTO valencia_shorts.tar || echo ERRORE: short incompleti" > /workspace/city3d/shorts.log 2>&1 < /dev/null &
sleep 60
if pgrep -f "run.sh shorts" >/dev/null; then echo "lanciato (commit $PIN)"; else echo "ERRORE: il render si e' fermato"; grep -a . /workspace/city3d/shorts.log | tail -15 | cut -c1-200; exit 6; fi
