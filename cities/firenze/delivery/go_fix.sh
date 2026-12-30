#!/bin/bash
# Tutto in { }: bash legge lo script intero prima del cambio di commit.
{
# Firenze: rifa' SOLO 5 intervalli del Long (3323 fotogrammi 1920x1080, 8 campioni, 3 processi, denoise automatico = OptiX) col commit 3a2baa4.
# Uscita: out/firenze_fix.tar (cartella fix/ con i jpg numerati come nel video, 00001 = primo fotogramma). Il GO lo da' la chat.
PIN=3a2baa4
export W=${W:-/workspace}   # W diverso solo per le prove in locale
mkdir -p $W; cd $W || exit 1
echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0. Termina il pod e cambia host."; exit 2; }
free -g | awk '/Mem:/{print "RAM GB", $2}'; df -h $W | tail -1
pgrep -f "job_fix\.sh|job_firenze\.sh|par_render|build_render" >/dev/null && { echo "STOP: render gia' in corso"; exit 5; }
[ -d city3d ] || git clone -q https://github.com/doctail/city3d || { echo "ERRORE: clone fallito"; exit 3; }
cd city3d && git fetch -q origin && git checkout -q $PIN || { echo "ERRORE: commit $PIN non disponibile"; exit 3; }
echo "BANNER: $(git log -1 --oneline)"
cat > $W/job_fix.sh <<'EOJ'
cd $W/city3d
echo "VERSIONE: $(git log -1 --oneline)"
export CITY=firenze
# stessa preparazione del primo render (run.sh fino a cover(): pacchetti, bpy, dati, hist_firenze.py, prova GPU)
MODE=fix; source <(sed "s#/workspace#$W#g; /^cover(){/,\$d" run.sh; echo :)
cd $W/city3d; set +e
mkdir -p out/fix; find out/fix -name '*.jpg' -size 0 -delete
$PY - <<'PYEOF'
F = [f for a, b in ((8040, 8200), (10150, 12340), (13000, 13290), (13910, 14120), (15061, 15529)) for f in range(a, b + 1)]
assert len(F) == 3323
n = (len(F) + 2) // 3
for k in range(3): open(f'out/fix_list_{k}.txt', 'w').write(','.join(map(str, F[k * n:(k + 1) * n])))
open('out/fix_all.txt', 'w').write('\n'.join(f'{f:05d}.jpg' for f in F) + '\n')
PYEOF
echo "RENDER fix: 3323 fotogrammi, 3 processi, dispositivo $DEV"
P=()
for k in 0 1 2; do
  $PY build_render.py -- $D out/fix --frames 1 15840 --only $(cat out/fix_list_$k.txt) --res 1920 1080 --samples 8 --device $DEV --schedule $SCHED $CARGS > out/fix_$k.log 2>&1 &
  P+=($!); sleep 2
done
BAD=0; for k in 0 1 2; do wait ${P[$k]} || { echo "ERRORE: processo $k (vedi out/fix_$k.log)"; tail -5 out/fix_$k.log | cut -c1-200; BAD=1; }; done
M=0; while read n; do [ -s out/fix/$n ] && [ "$(tail -c 2 out/fix/$n | od -An -tx1 | tr -d ' ')" = "ffd9" ] || { M=$((M+1)); rm -f out/fix/$n; }; done < out/fix_all.txt
if [ $BAD = 0 ] && [ $M = 0 ]; then
  tar -cf out/firenze_fix.tar -C out --exclude=years.json fix && ls -l out/firenze_fix.tar && echo "=== TUTTO FINITO"
else echo "ERRORE: INCOMPLETO (mancano $M fotogrammi). Rilancia go_fix.sh: riprende da qui."; fi
EOJ
cat > $W/avanza.sh <<EOA
cd $W/city3d; T0=\$(date +%s)
while :; do
  grep -aq "=== TUTTO FINITO" full.log && { echo FINITO; break; }
  pgrep -f job_fix.sh >/dev/null || { echo "FERMO: processo non attivo"; tail -15 full.log | cut -c1-200; break; }
  E=\$(( \$(date +%s)-T0 )); B=\$(cat out/fix_[0-2].log 2>/dev/null | grep -ac '\\[build\\]')
  D=\$(find out/fix -name '*.jpg' 2>/dev/null | wc -l); R=\$(find out/fix -name '*.jpg' -mmin -5 2>/dev/null | wc -l)
  [ \$E -gt 900 ] && [ \$B -eq 0 ] && [ \$D -lt 3323 ] && { echo "FERMO: dopo 15 min nessuna riga [build]"; break; }
  [ \$E -gt 2700 ] && [ \$R -eq 0 ] && [ \$D -lt 3323 ] && { echo "FERMO: nessun fotogramma nuovo da 5 min"; break; }
  echo "\$(date +%H:%M) FIX \$D/3323 ultimi5min \$R ETA_min \$(( R>0 ? (3323-D)*5/R : -1 ))"
  sleep \${PASSO:-60}
done
EOA
: > full.log   # il log di un lancio precedente non deve far dire FINITO
nohup bash -c 'bash $W/job_fix.sh 2>&1 | cat > $W/city3d/full.log' >/dev/null 2>&1 < /dev/null &
sleep 10
if pgrep -f job_fix.sh >/dev/null; then echo "lanciato (commit $PIN)"; else echo "ERRORE: non partito"; tail -20 full.log | cut -c1-200; exit 6; fi
exit 0
}
