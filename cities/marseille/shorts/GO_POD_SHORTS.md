# GO pod: Marsiglia, 2 Short (Timelapse Cities)
Commit di render: `9611093` (su `main`, pushato). Il pod fa `git pull` su main e controlla che `9611093` ci sia e che i file di render non siano cambiati dopo.
**Prima riga onesta:** tempo e costo sul pod NON misurati (stima sotto); nulla e' stato lanciato.

## Cosa si renderizza
2 Short 1080x1920, 24 fps, 26 s = 624 fotogrammi l'uno, giorno: `cmacgm` (CMA CGM Tower, citta' al 2006), `mucem` (MuCEM, citta' al 2013). Un monumento per Short, citta' ferma all'anno, monumento che cresce con `lm_year`, camera alta con zoom d'apertura, giro e spinta finale. Render rado passo 2 (primi 3 s completi): **350 fotogrammi veri per Short, 700 in tutto**, ricostruiti sul pod (minterpolate). 8 campioni, BPYV=5.3.1, crop 4,8 km attorno al monumento. Niente notte, niente incendi, niente copertine.

## Lista obbligatoria (verificata sui file)
1. Decisioni attive: `city_marseille.json` (navi `traffic.json`, look, ground_tint, exposure -1,0) come il Long; base rocciosa Fort Saint-Jean presente (`grep "rock base"`, controllata dal blocco). Dati preparati come sul pod (`hist_kit build` + `restore_after_build.sh`): fotogrammi identici (differenza 0,00) a quelli del test locale [Certain].
2. Acqua: `kit gate marseille --water-only --pod-data` = WARN, 0 FAIL; i 2 monumenti **0 m2 su acqua** in tutti i campioni (CMA 3, MuCEM 2 campioni); l'unico WARN e' King Rene's Tower (non in questi Short). `../gate/monument_water.csv`. Nave vista in MuCEM; in CMA il mare compare solo nei primi secondi.
3. Fotogrammi veri: `qa/frames_4_1080x1920.jpg` (2 per Short, t=9 s e t=22 s, 1080x1920, schedule definitivi). Il proprietario li vede prima del GO.
4. Costo: base **NYC Short misurata sul pod 2,1 s/fotogramma a 12 campioni**; qui locale CPU 1080x1920, 6 campioni: 21-27 s/fotogramma (2 processi in parallelo), scena con crop ~75 s. Ricostruzione del rado misurata: **33,0 dB (CMA) e 37,3 dB (MuCEM)**, entrambi gli Short [Certain, 2 campioni].
5. Commit su `main`: SI (`9611093`), diff-check dei file di render sotto (eseguito in locale: pulito).

## Tempo e costo [stima, NON misurata sul pod]
700 render x 1,4-2,1 s = 0,3-0,4 h; scena con crop 3-8 min x 2; ricostruzione 2-4 min x 2; setup (pacchetti, bpy, dati) 10-20 min. **Totale 0,6-1,2 h di pod.** Se dopo 15 min i primi fotogrammi superano ~3 s l'uno, scrivo in chat.

**Overlay MuCEM:** il contatore anni NON compare (il modello e' un solo blocco che appare nel 2013): l'overlay mostra "2013 / OPENED TO THE PUBLIC" fisso. Nel CMA il contatore degli anni c'e' (2006-2011).

## 1. Incolla nel terminale del pod (si ferma da solo se qualcosa non va)
```
cat > /workspace/go_mrs_shorts.sh <<'EOF'
cd /workspace
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
[ "$CU" = "0" ] || { echo "STOP: GPU non utilizzabile (cuInit=$CU). Termina il pod e cambia host."; exit 2; }
[ -d city3d ] || git clone -q https://github.com/doctail/city3d
cd city3d && git fetch -q origin && git checkout -q main && git pull -q --ff-only || { echo "STOP: git pull fallito"; exit 3; }
git log -1 --oneline
git merge-base --is-ancestor 9611093 HEAD || { echo "STOP: manca il commit 9611093 (codice vecchio)."; exit 3; }
git diff --quiet 9611093 HEAD -- run.sh build_render.py gputest.py kit tools hist_marseille.py city_marseille.json data_marseille_src cities/marseille/story.json cities/marseille/traffic.json cities/marseille/ground_tint.png cities/marseille/ground_tint.json cities/marseille/palette.json cities/marseille/qa/fix cities/marseille/shorts/cmacgm cities/marseille/shorts/mucem cities/marseille/shorts/go_shorts_marseille.sh || { echo "STOP: i file di render sono cambiati dopo il GO. Chiedere in chat."; exit 4; }
grep -q "rock base" cities/marseille/story.json || { echo "STOP: nella story manca la base rocciosa"; exit 5; }
nohup env BPYV=5.3.1 SAMPLES=8 bash cities/marseille/shorts/go_shorts_marseille.sh > /workspace/city3d/shorts.log 2>&1 &
sleep 10
pgrep -f go_shorts_marseille >/dev/null && echo "lanciato" || { echo "ERRORE: non partito"; tail -5 /workspace/city3d/shorts.log; exit 6; }
EOF
bash /workspace/go_mrs_shorts.sh
```
Subito dopo manda in chat l'output di: `pgrep -fa go_shorts; tail -5 /workspace/city3d/shorts.log`

## 2. Banner (dopo 3-8 min)
```
cd /workspace/city3d && grep -E "bpy|device=|SHORT|STOP|ERRORE|INCOMPLETO|render 1|costo|rror" shorts.log | cut -c1-200
```
Deve mostrare `bpy 5.3.1`, `device=OPTIX` (o CUDA), `SHORT cmacgm: render rado`, `[build] render 1 -> 624 1080x1920 8 campioni`. Altro (CPU, 5.2.2, 6 campioni): fermare e mandare la riga in chat.

## 3. Avanzamento (una riga al minuto, si ferma da sola)
```
cd /workspace/city3d; S=$(date +%s); while :; do pgrep -f go_shorts_marseille >/dev/null || { echo "FERMO o FINITO: processo assente"; tail -3 shorts.log | cut -c1-160; break; }; [ $(( $(date +%s)-S )) -gt 1800 ] && ! grep -q '\[build\] render' shorts.log && { echo "FERMO: dopo 30 min nessuna riga [build] render"; tail -5 shorts.log; break; }; echo "$(date +%H:%M) cmacgm $(ls out/short_cmacgm_r 2>/dev/null|grep -c jpg)/350 mucem $(ls out/short_mucem_r 2>/dev/null|grep -c jpg)/350 | $(tail -1 shorts.log|cut -c1-70)"; sleep 60; done
```
(Per ogni Short i primi minuti senza fotogrammi sono la costruzione della scena.)

## 4. Fine e spegnimento
Spegni il pod SOLO quando in `shorts.log` compare `FINITO` (2 righe `SHORT_FATTO ... 624/624`) E hai scaricato **`out/marseille_shorts.tar`** (2 mp4 pieni + 2 `_light`). Se compare `INCOMPLETO`, `ERRORE` o `STOP`: manda la riga in chat e NON spegnere (rilanciare lo stesso blocco riprende).

## 5. Dopo il pod (sul PC)
Per ogni Short: `python cities/marseille/shorts/overlay_short.py <slug> marseille_short_<slug>.mp4 marseille_short_<slug>_final.mp4 waking.mp3` (titolo, anno/data, barra, scheda finale TIMELAPSE CITIES, musica Waking). Poi guardare i `_light` e i fotogrammi (uno ogni 2-3 s) prima dell'ok. Metadati: `METADATA.md`.
