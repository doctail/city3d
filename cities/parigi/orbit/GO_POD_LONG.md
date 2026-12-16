# GO pod: Parigi Long camera alta (Timelapse Cities) — IN ATTESA del via del proprietario
Commit di render: `c8f4e9b` (su `main`, pushato). Il pod fa `git pull` su main, controlla che c8f4e9b ci sia e che i file di render non siano cambiati dopo.
Render rado, passo 8, 5 campioni, 1080p: 4.566 fotogrammi veri di giorno (1-16.080) + 166 di notte (15.961-17.280) = 4.732 render su 17.280; gli altri si ricostruiscono sul pod (minterpolate). Schedule 720 s, lens 35, 24 fps, notte dal fotogramma 15.841, 17 zoom su monumento (3 s dentro, 3 s fuori) sempre completi, primi 20 s sempre completi.
Dati: scompattati da `data_parigi_src` nel clone pulito = identici byte per byte ai dati dei miei fotogrammi di prova (ponti, mura, stazioni + 20 monumenti a profilo).
Tempo [stima NON misurata sul pod]: 3,8-4,6 h (base e limiti in `REPORT_GO.md`). Dopo 15 min dai primi fotogrammi scrivo la misura; se supera ~2,8 s l'uno si abbassa SAMPLES prima di andare avanti.

## 1. Incolla nel terminale del pod (si ferma da solo se qualcosa non va)
```
cat > /workspace/go_par_long.sh <<'EOF'
cd /workspace
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
[ "$CU" = "0" ] || { echo "STOP: GPU non utilizzabile (cuInit=$CU). Termina il pod e cambia host."; exit 2; }
[ -d city3d ] || git clone -q https://github.com/doctail/city3d
cd city3d && git fetch -q origin && git checkout -q main && git pull -q --ff-only || { echo "STOP: git pull fallito"; exit 3; }
git log -1 --oneline
git merge-base --is-ancestor c8f4e9b HEAD || { echo "STOP: manca il commit c8f4e9b (codice vecchio)."; exit 3; }
git diff --quiet c8f4e9b HEAD -- run.sh build_render.py gputest.py dusk.py pack.sh kit tools hist_parigi.py city_parigi.json data_parigi_src cities/parigi/story.json cities/parigi/models cities/parigi/orbit/long || { echo "STOP: i file di render sono cambiati dopo il GO. Chiedere in chat."; exit 4; }
for f in cities/parigi/orbit/long/schedule_long.json cities/parigi/orbit/long/schedule_long_night.json cities/parigi/orbit/long/piano_step8.json; do [ -s $f ] || { echo "STOP: manca $f"; exit 5; }; done
rm -rf out/full out/full_r out/night out/night_r out/mix 2>/dev/null
nohup env CITY=parigi NOCOVER=1 BPYV=5.3.1 SAMPLES=5 SPARSE=cities/parigi/orbit/long/piano_step8.json SCHED_OVR=cities/parigi/orbit/long/schedule_long.json bash run.sh full > /workspace/city3d/full.log 2>&1 &
sleep 10
pgrep -f "run.sh full" >/dev/null && echo "lanciato" || { echo "ERRORE: non partito"; tail -5 /workspace/city3d/full.log; exit 6; }
EOF
bash /workspace/go_par_long.sh
```
Subito dopo manda in chat l'output di: `pgrep -fa run.sh; tail -5 /workspace/city3d/full.log`

## 2. Banner (dopo 3-8 min)
```
cd /workspace/city3d && grep -E "VERSIONE|fotogrammi|uso:|MANCANO|STOP|costo|render 1|rror" full.log | cut -c1-200
```
Deve mostrare: `VERSIONE: c8f4e9b o successivo ... | schedule cities/parigi/orbit/long/schedule_long.json: 720 s, lens 35`; `fotogrammi 17280, notte dal fotogramma 15841, nomi %05d`; `uso: OPTIX`; `[build] render 1 -> 16080 1920x1080 5 campioni`. Una riga diversa o mancante (lens 32, 678 s, 6 o 8 campioni, CPU): fermare e mandarla in chat. Il `[costo]` dei cambi attesa: ~249.000 cambi in tutto, max 7.249 in un fotogramma.

## 3. Avanzamento (una riga ogni 60 s, si ferma da sola)
```
cd /workspace/city3d; S=$(date +%s); while :; do pgrep -f "run.sh full" >/dev/null || { echo "FERMO: run.sh non esiste piu'"; tail -3 full.log; break; }; [ $(( $(date +%s)-S )) -gt 2400 ] && ! grep -q '\[build\] render' full.log && { echo "FERMO: dopo 40 min nessuna riga [build] render"; tail -5 full.log; break; }; D=$(ls out/full_r 2>/dev/null|grep -c jpg); N=$(ls out/night_r 2>/dev/null|grep -c jpg); R=$(find out/full_r out/night_r -name '*.jpg' -mmin -5 2>/dev/null|wc -l); echo "$(date +%H:%M) giorno $D/4566 notte $N/166 ultimi5min $R"; tail -1 full.log|cut -c1-110; sleep 60; done
```
(I primi 15-30 min senza fotogrammi sono la costruzione della scena, ~12 min in locale; la notte la ricostruisce da capo.)

## 4. Fine e spegnimento
Spegni il pod SOLO quando in `full.log` compare `FINITO` E hai scaricato `out/parigi_full.mp4` e `out/years.json`. Se compare `GIORNO INCOMPLETO` o `ERRORE` o `FERMO`: manda la riga in chat e NON spegnere (rilanciare lo stesso blocco riprende da dove era).

## 5. Dopo il render (in locale, non sul pod)
1. Confronta `years.json` del pod con `montaggio/years_parigi.json` (17.280 fotogrammi) e ricalcola i capitoli se differiscono.
2. `python3 montaggio/kit_city.py parigi --schedule cities/parigi/orbit/long/schedule_long.json` (years/eventi/labels/labs sono gia' nel commit), poi `bash montaggio/ov_kit.sh parigi long` (overlay, riprende dai pezzi fatti). Marchio solo nelle schede finali (dopo ~540 s).
3. Audio: `python3 montaggio/sfx_kit.py parigi --A <musica A> --B <musica B> --schedule cities/parigi/orbit/long/schedule_long.json`.
4. Montaggio finale: due righe ffmpeg come in `cities/nyc/delivery/MONTAGGIO.md` (nomi `parigi_full.mp4`, `parigi_overlay_1/2.webm`, `parigi_audio.m4a`).
5. Copertine estratte dal video; versione LIGHT in parti e fogli di controllo prima dell'ok. Poi gli Short dei monumenti (`cities/parigi/orbit/SHORTS_PIANO.md`).
