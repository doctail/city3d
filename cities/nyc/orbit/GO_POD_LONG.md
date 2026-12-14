# GO pod: NYC Long camera alta (Timelapse Cities)
Commit di render FISSO: `fa83a04` (branch `claude/wonderful-goodall-kk1b22`). Mai `git pull` su main.
Render rado: 7.116 fotogrammi veri su 16.800 (giorno 6.377 + notte 739); gli altri si ricostruiscono sul pod (minterpolate) prima del video. Schedule 700 s, 24 fps, notte dal fotogramma 14.161, 20 monumenti con zoom (3 s dentro, 2 s di fasi, 3 s fuori).
Misurato in locale: orbita con anni che corrono 35 dB a 1 su 4, sosta con anno fermo 31 dB (indistinguibili); zoom e primi 20 s SEMPRE completi. Fotogrammi di controllo delle epoche (1640-2026): centrati sulla citta', 0 mare vuoto.
Tempo [Guessing, non misurato a 1080p/8 campioni]: 3,5-5 h tra render, 2 scene (giorno e notte, ~30 min l'una) e ricostruzione. Dopo 15 min dai primi fotogrammi guardo i s/fotogramma e ti dico.

## 1. Incolla nel terminale del pod (si ferma da solo se qualcosa non va)
```
cat > /workspace/go_long.sh <<'EOF'
cd /workspace
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
[ "$CU" = "0" ] || { echo "STOP: GPU non utilizzabile (cuInit=$CU). Termina il pod e cambia host."; exit 2; }
[ -d city3d ] || git clone -q https://github.com/doctail/city3d
cd city3d && git fetch -q origin claude/wonderful-goodall-kk1b22 && git checkout -q fa83a04 || { echo "STOP: commit fa83a04 non trovato"; exit 3; }
git log -1 --oneline
rm -rf out/full out/full_r out/night out/night_r out/mix 2>/dev/null
nohup env CITY=nyc NOCOVER=1 BPYV=5.3.1 SAMPLES=8 SPARSE=cities/nyc/orbit/long/piano.json SCHED_OVR=cities/nyc/orbit/long/schedule_long.json bash run.sh full > /workspace/city3d/full.log 2>&1 &
sleep 10
pgrep -f "run.sh full" >/dev/null && echo "lanciato" || { echo "ERRORE: non partito"; tail -5 /workspace/city3d/full.log; exit 4; }
EOF
bash /workspace/go_long.sh
```
Subito dopo manda in chat l'output di: `pgrep -fa run.sh; tail -5 /workspace/city3d/full.log`

## 2. Avanzamento (una riga ogni 60 s, si ferma da sola)
```
cd /workspace/city3d; S=$(date +%s); while :; do pgrep -f "run.sh full" >/dev/null || { echo "FERMO: run.sh non esiste piu'"; tail -3 full.log; break; }; [ $(( $(date +%s)-S )) -gt 900 ] && ! grep -q '\[build\]' full.log && { echo "FERMO: dopo 15 min nessuna riga [build]"; tail -5 full.log; break; }; D=$(ls out/full_r 2>/dev/null|grep -c jpg); N=$(ls out/night_r 2>/dev/null|grep -c jpg); R=$(find out/full_r out/night_r -name '*.jpg' -mmin -5 2>/dev/null|wc -l); echo "$(date +%H:%M) giorno $D/6377 notte $N/739 ultimi5min $R"; tail -1 full.log|cut -c1-110; sleep 60; done
```
(I primi 30+ min senza fotogrammi sono la costruzione della scena: normale.)

## 3. Fine
Quando compare `FINITO` scarica `out/nyc_full.mp4` e `out/years.json`, poi spegni il pod. Se compare `GIORNO INCOMPLETO` o `ERRORE`: manda la riga in chat e non spegnere.
