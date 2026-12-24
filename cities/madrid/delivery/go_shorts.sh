#!/bin/bash
# Tutto in { }: bash legge lo script intero prima del cambio di commit.
{
# Madrid: 3 Short verticali in una sola scena (2016 fotogrammi 1080x1920, TUTTI renderizzati, 8 campioni). Il GO lo da' la chat.
# Si ferma con "STOP:" o "ERRORE:" (exit diverso da 0) se GPU, commit, file o rilancio non vanno.
PIN=d0f9192
cd /workspace/city3d || { echo "STOP: /workspace/city3d non c'e'"; exit 1; }
echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0. Termina il pod e cambia regione/host."; exit 2; }
pgrep -f "run.sh (full|shorts)" >/dev/null && { echo "STOP: su questo pod sta gia' girando un render."; exit 5; }
git checkout -q $PIN || { echo "STOP: manca il commit $PIN"; exit 3; }
echo "BANNER: $(git log -1 --oneline)"
for f in buildings land parks roads dem landmarks; do ls data_madrid_src/$f.*.gz >/dev/null 2>&1 || { echo "STOP: manca data_madrid_src/$f"; exit 4; }; done
[ -e out/shortall ] && { echo "STOP: out/shortall esiste: e' un RILANCIO. NON rilanciare: scrivere in chat."; exit 5; }
rm -rf data_madrid   # si rigenera da data_madrid_src
nohup bash -c "env CITY=madrid BPYV=5.3.1 SAMPLES=8 SCHED_OVR=cities/madrid/orbit/shorts/schedule_shorts.json bash run.sh shorts && cd out && N=\$(ls shortall/*.jpg | wc -l) && [ \$N = 2016 ] && tar -cf madrid_shorts.tar madrid_shortall.mp4 madrid_shortall_light.mp4 && echo PRONTO madrid_shorts.tar || echo ERRORE: short incompleti" > /workspace/city3d/shorts.log 2>&1 < /dev/null &
sleep 60
if pgrep -f "run.sh shorts" >/dev/null; then echo "lanciato (commit $PIN)"; else echo "ERRORE: il render si e' fermato"; grep -a . /workspace/city3d/shorts.log | tail -15 | cut -c1-200; exit 6; fi
exit 0
}
