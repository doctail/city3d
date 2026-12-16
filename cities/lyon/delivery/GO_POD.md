# GO pod: Lione Long camera alta (Timelapse Cities) — PRONTO
Commit di render FISSO: `b5f60e6` (su main). Mai `git pull` su main: il GO fa `checkout` di quel commit.
Render rado passo 4, `--full 0:40 550:700`: 7.002 fotogrammi veri (giorno 5.922 + notte 1.080) su 14.400; schedule 600 s, 24 fps, notte dal fotogramma 13.201, 1080p, 8 campioni. SENZA ricostruzione sul pod (`NOFILL=1`): il pod produce solo i fotogrammi veri e un unico pacchetto `lyon_pod.tar`; ricostruzione, tramonto e video si fanno in locale.
Copertine: `NOCOVER=1`, si estraggono dal video in locale.

## Checklist obbligatoria (CLAUDE.md)
1. Decisioni attive nei file che il pod scarica: VERDE (schedule_long.json duration 600, night_t 550, lens 35, 60 schede; piano.json passo 4, 6.881 veri; run.sh md5 9d07f078; clone pulito del commit: file presenti e md5 uguali al diff-check in PREGO.md; POD PARITY 0 differenze).
2. Fotogrammi veri per epoca, edifici sull'acqua: VERDE con riserva cosmetica (0 baricentri sull'acqua da -43 al 1850, 1-3 edifici di riva residui dal 1900; strisce color crema nel fiume restano, non corrette). Schede e notte guardate fotogramma per fotogramma.
3. Il proprietario vede i fotogrammi: fogli in `cities/lyon/orbit/qa/` (preGO_1_antico, preGO_2_moderno, preGO_3_oggi, inizio_1_0-40s, schede_1, schede_2, notte_finale); "scrivi il go" del proprietario dopo i fogli.
4. Costo con base misurata: ROSSO PARZIALE dichiarato sotto (Lione con questo schedule non e' mai stato misurato sul pod; base = locale 33,8-37,4 s/fotogramma CPU e Lione vecchio sul pod 1,23 s/fotogramma).
5. Commit su main e diff-check aggiornato: VERDE (md5 in `cities/lyon/orbit/PREGO.md`, verificati da clone pulito).

## Stima [Likely, non misurata sul pod]
Orbita ~1,1 s/fotogramma sul pod (locale 0,89 x il Lione vecchio, che sul pod faceva 1,23): 7.002 x 1,1 = ~2,1 h + ~1 h di costruzione scena (giorno e notte, 2 processi) = ~3,1-3,2 h. NYC e' costata 1,5 volte la stima: possibile ~4,6 h. A 0,39-0,6 $/h: ~1,2-2,8 $ (prezzo vero = quello all'accensione). NON misurato: ricostruzione locale (minterpolate, ~1 s/fotogramma su ~7.400 fotogrammi, fuori dal pod). Dopo 15 min dai primi fotogrammi guardo i s/fotogramma e ti dico.

## 1. Incolla nel terminale del pod (si ferma da solo se qualcosa non va)
```
cat > /workspace/go_lione.sh <<'EOS'
cd /workspace
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
[ "$CU" = "0" ] || { echo "STOP: GPU non utilizzabile (cuInit=$CU). Termina il pod e cambia host."; exit 2; }
[ -d city3d ] || git clone -q https://github.com/doctail/city3d
cd city3d && git fetch -q origin main && git checkout -q b5f60e6d2e6c46ecaaffadd3311bc292bc8dce30 || { echo "STOP: commit b5f60e6 non trovato"; exit 3; }
echo "BANNER: $(git log -1 --oneline)  (deve iniziare con b5f60e6)"
rm -rf out/full out/full_r out/night out/night_r out/mix 2>/dev/null
nohup env CITY=lyon NOCOVER=1 NOFILL=1 BPYV=5.3.1 SAMPLES=8 SPARSE=cities/lyon/orbit/long/piano.json SCHED_OVR=cities/lyon/orbit/long/schedule_long.json bash run.sh full > /workspace/city3d/full.log 2>&1 &
sleep 10
pgrep -f "run.sh full" >/dev/null && echo "lanciato" || { echo "ERRORE: non partito"; tail -5 /workspace/city3d/full.log; exit 4; }
EOS
bash /workspace/go_lione.sh
```
Subito dopo manda in chat l'output di: `pgrep -fa run.sh; grep -E "VERSIONE|fotogrammi|uso:" /workspace/city3d/full.log`
Deve mostrare: `VERSIONE: b5f60e6 ... | schedule cities/lyon/orbit/long/schedule_long.json: 600 s, lens 35`, `fotogrammi 14400, notte dal fotogramma 13201, nomi %05d`, `uso: OPTIX`. Se manca o differisce: non proseguire.

## 2. Avanzamento (una riga ogni 60 s, si ferma da sola)
```
cd /workspace/city3d; S=$(date +%s); while :; do pgrep -f "run.sh full" >/dev/null || { echo "FERMO: run.sh non esiste piu'"; tail -3 full.log; break; }; [ $(( $(date +%s)-S )) -gt 900 ] && ! grep -q '\[build\]' full.log && { echo "FERMO: dopo 15 min nessuna riga [build]"; tail -5 full.log; break; }; D=$(ls out/full_r 2>/dev/null|grep -c jpg); N=$(ls out/night_r 2>/dev/null|grep -c jpg); R=$(find out/full_r out/night_r -name '*.jpg' -mmin -5 2>/dev/null|wc -l); echo "$(date +%H:%M) giorno $D/5922 notte $N/1080 ultimi5min $R"; tail -1 full.log|cut -c1-110; sleep 60; done
```
I primi ~30 min senza fotogrammi sono la costruzione della scena (di nuovo ~30 min per la notte): normale.

## 3. Fine e spegnimento
Spegni il pod SOLO quando `full.log` finisce con `FINITO` e `out/lyon_pod.tar` esiste (`ls -lh /workspace/city3d/out/lyon_pod.tar; tail -2 /workspace/city3d/full.log`). Scarica `out/lyon_pod.tar` (contiene full_r, night_r, plan_day.json, plan_night.json, years.json) e verifica che la dimensione scaricata sia uguale; poi Terminate.
Se compare `GIORNO INCOMPLETO`, `NOTTE INCOMPLETA` o `ERRORE`: manda la riga in chat e NON spegnere (rilanciare lo stesso comando riprende dai fotogrammi fatti). Protocollo: `lanciato` = partito; `ERRORE: non partito` = fermati; `FERMO: ...` = manda la riga in chat.
Nessun file esce da `out/` del pod se non `lyon_pod.tar`; nel repo non si committa nulla del render.

## 4. Dopo il pod (in locale)
1. `tar -xf lyon_pod.tar -C out`; `python3 tools/render_sparse.py fill out/plan_day.json out/full_r out/full --jobs 4` e idem per la notte (`plan_night.json`, `night_r` -> `night`); tramonto con `dusk.py`; video con ffmpeg (`lyon_full.mp4`). Copertine estratte dal video.
2. Overlay sullo schedule da 600 s: cancella e rigenera `montaggio/years_lyon.json`, `eventi_lyon.json`, `labels_lyon.json` (`labels_cam.py`), `labs_lyon.json`; `python3 montaggio/kit_city.py lyon --schedule cities/lyon/orbit/long/schedule_long.json`; `bash montaggio/ov_kit.sh lyon`.
3. Audio: `python3 montaggio/sfx_kit.py lyon --A waking.mp3 --B monument.mp3 --schedule cities/lyon/orbit/long/schedule_long.json` (il proprietario carica `years.json` e le due musiche).
4. Versione LIGHT spezzata in parti per la chat, fotogrammi guardati ogni 2-3 s prima di dire ok.
