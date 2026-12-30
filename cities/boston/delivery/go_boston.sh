#!/usr/bin/env bash
# Boston, comando unico sul pod A40 (Long + LIGHT). Il GO lo da' la chat. Rilanciare e' sicuro: riprende dai fotogrammi mancanti.
{
PIN=f5ed11011e7605e2b537fa50ef7426f78da2c2e0
cd /workspace || exit 1
if ! pgrep -f "run.sh full" >/dev/null; then
  nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
  python3 -c "import ctypes,sys;r=ctypes.CDLL('libcuda.so.1').cuInit(0);print('cuInit =',r);sys.exit(r!=0)" || { echo "STOP: GPU non pronta, cambia pod"; exit 2; }
  cd city3d || exit 1
  git fetch -q origin && git checkout -q -f $PIN || { echo "STOP: manca il commit $PIN"; exit 3; }
  echo "BANNER: $(git log -1 --oneline)"
  ls out/full/*.jpg >/dev/null 2>&1 || rm -rf data_boston
  unset SPARSE NOFILL STOP_AVG SEG
  nohup env CITY=boston BPYV=5.3.1 NOCOVER=1 LIGHT=1 bash run.sh full > full.log 2>&1 < /dev/null &
  sleep 20; pgrep -f "run.sh full" >/dev/null && echo lanciato || { echo "ERRORE: non partito"; tail -8 full.log; exit 4; }
  cd ..
fi
L=/workspace/city3d/full.log; NF=12360
while :; do
  N=$(ls /workspace/city3d/out/full 2>/dev/null | grep -c jpg)
  M=$(grep -aE "fotogramma [0-9]+:" $L | tail -200 | awk '{split($4,t,"s");s+=t[1];k++} END{if(k) printf "%.2f", s/k}')
  echo "$(date +%H:%M) $(grep -a '^=== ' $L | tail -1 | cut -c1-60) | fotogrammi $N/$NF | ${M:--} s | ore rimaste $(awk -v n=$N -v m=${M:-0} -v f=$NF 'BEGIN{printf "%.1f",(f-n)*m/3600}')"
  if ! pgrep -f "run.sh full" >/dev/null; then
    grep -a -q "FINITO" $L && { ls -lh /workspace/city3d/out/boston_full.mp4 /workspace/city3d/out/boston_light.mp4 /workspace/city3d/out/years.json; echo "PRONTO: scarica i tre file, controlla la dimensione sul PC, POI Terminate."; } || { echo "FERMO: non terminare il pod, manda in chat:"; tail -8 $L | cut -c1-200; }
    break
  fi
  sleep 60
done
exit 0
}
