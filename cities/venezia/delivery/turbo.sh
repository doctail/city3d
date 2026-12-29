#!/bin/bash
# Venezia, render GIA' IN CORSO: aggiunge 2 processi sulla stessa GPU, senza fermare il primo.
# I 2 aiutanti fanno i due terzi finali; i loro fotogrammi finiti passano in out/full, il primo li salta.
# Uso: bash turbo.sh   (resta in background; log in /workspace/turbo.log)
{
cd /workspace/city3d || exit 1
if [ "$1" != "--bg" ]; then
  pgrep -f "turbo\.sh --bg" >/dev/null && { echo "turbo gia' attivo"; tail -5 /workspace/turbo.log; exit 0; }
  nohup bash "$0" --bg > /workspace/turbo.log 2>&1 < /dev/null &
  echo "turbo avviato: seguo il log (Ctrl+C ferma solo la vista)"; exec tail -n +1 -f --pid=$! /workspace/turbo.log
fi
M=$(pgrep -f "build_render\.py -- [^ ]+ out/full " | head -1)
[ -n "$M" ] || { echo "STOP: il render principale non c'e', non faccio niente"; exit 1; }
mapfile -d '' CMD < /proc/$M/cmdline; mapfile -d '' ENVV < /proc/$M/environ
I=-1; J=-1; for i in "${!CMD[@]}"; do [ "${CMD[$i]}" = "out/full" ] && I=$i; [ "${CMD[$i]}" = "--frames" ] && J=$i; done
[ $I -ge 0 ] && [ $J -ge 0 ] || { echo "STOP: comando non riconosciuto"; exit 1; }
TOT=${CMD[$((J+2))]}; C=$(ls out/full | grep -c '\.jpg$'); S=$(( (TOT-C)/3 ))
[ $S -gt 600 ] || { echo "STOP: mancano pochi fotogrammi, non conviene"; exit 0; }
A=$((C+S+1)); B=$((C+2*S+1)); H=()
mem_ok() {   # VRAM e RAM del container bastano per un processo in piu'?
  local vf rss lim cur mt
  vf=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)
  rss=$(awk '/VmRSS/{print $2*1024}' /proc/$M/status)
  lim=$(cat /sys/fs/cgroup/memory.max /sys/fs/cgroup/memory/memory.limit_in_bytes 2>/dev/null | head -1); cur=$(cat /sys/fs/cgroup/memory.current /sys/fs/cgroup/memory/memory.usage_in_bytes 2>/dev/null | head -1)
  mt=$(awk '/MemTotal/{printf "%.0f", $2*1024}' /proc/meminfo); case "$lim" in ''|max) lim=$mt;; esac; [ "$lim" -gt "$mt" ] && lim=$mt
  echo "VRAM libera ${vf} MiB | processo principale $(( rss/1073741824 )) GB RAM | RAM libera $(( (lim-${cur:-0})/1073741824 )) GB"
  [ "$vf" -gt 14000 ] && [ $(( lim-${cur:-0} )) -gt $(( rss*13/10 )) ]
}
helper() {   # n primo ultimo
  local c=("${CMD[@]}"); c[$I]=out/turbo_$1; c[$((J+1))]=$2; c[$((J+2))]=$3; mkdir -p out/turbo_$1
  env -i "${ENVV[@]}" "${c[@]}" > out/turbo_$1.log 2>&1 &
  P=$!; H+=($P); echo 1000 > /proc/$P/oom_score_adj 2>/dev/null   # se manca memoria muore lui, non il principale
  echo "aiutante $1: fotogrammi $2-$3 (pid $P) $(date +%T)"
}
move() { find out/turbo_1 out/turbo_2 -name '*.jpg' -size +0 -mmin +1 -exec mv -n -t out/full {} + 2>/dev/null; }
mem_ok || { echo "STOP: memoria insufficiente, resta 1 processo"; exit 0; }
helper 1 $A $((B-1))
for k in $(seq 90); do sleep 10; ls out/turbo_1/*.jpg >/dev/null 2>&1 && break; kill -0 $P 2>/dev/null || break; done
if ls out/turbo_1/*.jpg >/dev/null 2>&1 && kill -0 $P 2>/dev/null; then
  if mem_ok; then helper 2 $B $TOT; else echo "memoria: resto con 2 processi"; fi
else echo "ERRORE: l'aiutante 1 non renderizza"; tail -5 out/turbo_1.log | cut -c1-200; fi
k=0
while kill -0 $M 2>/dev/null; do
  sleep 30; move; k=$((k+1))
  if [ $((k%10)) -eq 0 ]; then
    R=$(find out/full out/turbo_1 out/turbo_2 -name '*.jpg' -mmin -5 2>/dev/null | wc -l); D=$(find out/full out/turbo_1 out/turbo_2 -name '*.jpg' 2>/dev/null | wc -l)
    V=0; for p in "${H[@]}"; do kill -0 $p 2>/dev/null && V=$((V+1)); done
    echo "$(date +%H:%M) $D/$TOT | ultimi 5 min $R | fine Long tra ~$(( R>0 ? (TOT-D)*5/R : -1 )) min | aiutanti vivi $V"
  fi
done
for p in "${H[@]}"; do kill $p 2>/dev/null; done
echo "render principale finito: aiutanti chiusi $(date +%T). Questo log finisce qui: gli Short proseguono, controlla all.log per PRONTO"
exit 0
}
