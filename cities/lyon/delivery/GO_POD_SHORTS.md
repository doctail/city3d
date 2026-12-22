# GO pod SHORTS Lione (Timelapse Cities) — GO DATO dal proprietario (22/12/2026). 3 Short.
**Prima riga onesta:** serve un secondo pod: il tar del Long contiene solo fotogrammi con la camera del Long; gli Short hanno camera, crop e formato 1080x1920 diversi. Tempo e costo sul pod NON misurati (stima sotto). `b64fa92` sotto = HEAD di `main` al momento del GO (da fissare allora; il diff-check parte da li').

## Cosa si renderizza
3 Short 1080x1920, 24 fps, 8 campioni, BPYV=5.3.1, solo giorno, render rado passo 2 (1-49 e 911-960 completi) + ricostruzione sul pod:
1. `partdieu` (camera **v2**, `schedule_partdieu_v2.json`): 960 fotogrammi (40 s), piano `piano_partdieu_v2.json` = **529 veri**.
2. `saintjean` (cantiere 1180-1476): 960 fotogrammi (40 s), `piano_saintjean.json` = **529 veri**.
3. `lyon2000` (citta' intera): 768 fotogrammi (32 s), `piano_lyon2000_step2.json` = **409 veri**.
Totale **1.467 fotogrammi veri**.

## Lista obbligatoria: stato onesto
1. Decisioni attive: stessi dati e `--city city_lyon.json` del Long (il pod scarica `main` al commit `b64fa92`). [Likely] da ricontrollare sul banner.
2. Acqua: `kit gate lyon --water-only` PASS (516 campioni, 0 m2); centroidi su acqua = 0 per partdieu (1975-76) e saintjean (1328). **lyon2000: 1 edificio con il centroide sull'acqua dal 1977 in poi, NON identificato** (probabile molo o ponte) [Guessing]. Rischio accettato col GO.
3. Fotogrammi veri visti dal proprietario: SI, 4 per Short a 540x960 (`cities/lyon/orbit/qa/short_*_prego_4fotogrammi.jpg`), ok dato il 22/12. Non a 1080x1920.
4. Costo: tempo per fotogramma misurato **in locale** (CPU, 540x960): 3,0-4,3 s. **Sul pod NON misurato** per questi Short; base Lione = Long 1,04 s a fotogramma effettivo (PAR=3, 1080p); base NYC Short 2,1 s/fotogramma a 12 campioni.
5. Commit su `main`: `b64fa92`; diff-check aggiornato ai file di questo GO.

## Tempo e costo [stima, NON misurata sul pod per questi Short]
1.467 render x 1,0-2,1 s = 0,4-0,85 h; costruzione scena con crop 3-8 min x 3; ricostruzione 3-6 min x 3; setup pod nuovo 10-20 min. **Totale ~0,9-1,6 h di pod = circa 0,4-1,0 USD** (0,4-0,6 USD/h).

## 1. Incolla nel terminale del pod (SOLO DOPO IL GO; si ferma da solo se qualcosa non va)
~~~
cat > /workspace/go_lyon_shorts.sh <<'EOF'
cd /workspace
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
[ "$CU" = "0" ] || { echo "STOP: GPU non utilizzabile (cuInit=$CU). Termina il pod e cambia host."; exit 2; }
[ -d city3d ] || git clone -q https://github.com/doctail/city3d
cd city3d && git fetch -q origin && git checkout -q main && git pull -q --ff-only || { echo "STOP: git pull fallito"; exit 3; }
git log -1 --oneline
git merge-base --is-ancestor b64fa92 HEAD || { echo "STOP: manca il commit b64fa92 (codice vecchio)."; exit 3; }
git diff --quiet b64fa92 HEAD -- build_render.py gputest.py kit tools hist_lyon.py city_lyon.json data_lyon_src cities/lyon/story.json cities/lyon/orbit/shorts/schedule_partdieu_v2.json cities/lyon/orbit/shorts/schedule_saintjean.json cities/lyon/orbit/shorts/schedule_lyon2000.json cities/lyon/orbit/shorts/piano_partdieu_v2.json cities/lyon/orbit/shorts/piano_saintjean.json cities/lyon/orbit/shorts/piano_lyon2000_step2.json cities/lyon/orbit/shorts/go_shorts_lyon.sh || { echo "STOP: i file di render sono cambiati dopo il GO. Chiedere in chat."; exit 4; }
nohup env BPYV=5.3.1 SAMPLES=8 bash cities/lyon/orbit/shorts/go_shorts_lyon.sh > /workspace/city3d/shorts.log 2>&1 &
sleep 10
pgrep -f go_shorts_lyon >/dev/null && echo "lanciato" || { echo "ERRORE: non partito"; tail -5 /workspace/city3d/shorts.log; exit 6; }
EOF
bash /workspace/go_lyon_shorts.sh
~~~
Subito dopo manda in chat: `pgrep -fa go_shorts; tail -5 /workspace/city3d/shorts.log`

## 2. Banner (dopo 3-8 min)
~~~
cd /workspace/city3d && grep -E "bpy|device=|SHORT|STOP|ERRORE|INCOMPLETO|render 1|rror" shorts.log | cut -c1-200
~~~
Deve mostrare `bpy 5.3.1`, `device=OPTIX` (o CUDA), `SHORT partdieu: render rado`, `[build] render 1 -> 960 1080x1920 8 campioni`. Altro: fermare e mandare la riga in chat.

## 3. Avanzamento (una riga al minuto, si ferma da sola)
~~~
cd /workspace/city3d; S=$(date +%s); while :; do pgrep -f go_shorts_lyon >/dev/null || { echo "FERMO o FINITO: processo assente"; tail -3 shorts.log | cut -c1-160; break; }; [ $(( $(date +%s)-S )) -gt 1800 ] && ! grep -q '\[build\] render' shorts.log && { echo "FERMO: dopo 30 min nessuna riga [build] render"; tail -5 shorts.log; break; }; echo "$(date +%H:%M) partdieu $(ls out/short_partdieu_r 2>/dev/null|grep -c jpg)/529 saintjean $(ls out/short_saintjean_r 2>/dev/null|grep -c jpg)/529 lyon2000 $(ls out/short_lyon2000_r 2>/dev/null|grep -c jpg)/409 | $(tail -1 shorts.log|cut -c1-70)"; sleep 60; done
~~~

## 4. Fine e spegnimento
Spegni il pod SOLO quando in `shorts.log` compare `FINITO` (3 righe `SHORT_FATTO`: partdieu 960/960, saintjean 960/960, lyon2000 768/768) E hai scaricato `out/lyon_shorts.tar` in `C:\Users\farig\Downloads`. Se compare `INCOMPLETO`, `ERRORE` o `STOP`: manda la riga in chat e NON spegnere (rilanciare lo stesso blocco riprende).

## 5. Dopo il pod (sul PC, da `C:\Users\farig\Downloads`; serve Pillow, gia' in DOPO_POD passo 0)
~~~
mkdir C:\Users\farig\Downloads\lyon_shorts & tar -xf C:\Users\farig\Downloads\lyon_shorts.tar -C C:\Users\farig\Downloads\lyon_shorts
~~~
Per ogni Short (partdieu, saintjean, lyon2000; musica A = Waking, nome esatto tra virgolette):
~~~
cd /d C:\Users\farig\Downloads\city3d && python -X utf8 cities\lyon\orbit\shorts\overlay_short.py partdieu C:\Users\farig\Downloads\lyon_shorts\lyon_short_partdieu.mp4 C:\Users\farig\Downloads\lyon_shorts\lyon_short_partdieu_final.mp4 "C:\Users\farig\Downloads\Waking to Reality - Unicorn Heads.mp3"
~~~
(stessa riga con `saintjean` e `lyon2000`). Poi guardare i `_light` e i fotogrammi (uno ogni 2-3 s) prima dell'ok. Rischi noti: ricostruzione di `lyon2000` a passo 2 non verificata (se sbava: passo 1 per quello Short = ~768 fotogrammi veri, +0,15 h); la corona della Part-Dieu e' un blocco squadrato.
