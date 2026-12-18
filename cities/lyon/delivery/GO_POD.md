# GO pod: Lione Long camera alta (Timelapse Cities) — PRONTO (rifatto 17/12 con PAR=3)
Commit di render FISSO: `fdf608b` (su main; ha `PAR=N` in run.sh e `render_sparse.py only --part/--of`). Sostituisce `b5f60e6`: per Lione i fotogrammi sono gli stessi (checklist 1). Mai `git pull` su main: il GO fa `checkout` di quel commit.
Render rado passo 4, `--full 0:40 550:700`: 7.002 fotogrammi veri (giorno 5.922 + notte 1.080) su 14.400; schedule 600 s, 24 fps, notte dal fotogramma 13.201, 1080p, 8 campioni. SENZA ricostruzione sul pod (`NOFILL=1`): il pod produce solo i fotogrammi veri e un unico pacchetto `lyon_pod.tar`; ricostruzione, tramonto e video in locale. Copertine: `NOCOVER=1`.
`PAR=3`: 3 processi sulla stessa GPU, ognuno un blocco contiguo di 1.974 fotogrammi (giorno) e 360 (notte); ogni processo ricostruisce la scena (partenza sfalsata di 20 s).

## Checklist obbligatoria (CLAUDE.md)
1. Decisioni attive nei file che il pod scarica: VERDE. Con `fdf608b`: `schedule_long.json` (duration 600, night_t 550, lens 35), `piano.json` passo 4 (6.881 veri; sul pod 5.922+1.080), `build_render.py`, `kit/regia_kit.py`, `kit/hist_kit.py`, `data_lyon_src`, `cities/lyon/orbit/long` byte-identici a `b5f60e6`; cambiano solo `run.sh` (PAR, FILLJOBS 2) e `tools/render_sparse.py` (`--part/--of`, ripresa del fill). Copertura PAR=1/2/3 verificata (giorno e notte: unione = piano, 0 buchi, 0 doppioni). md5 in `cities/lyon/orbit/PREGO.md`; clone pulito: file presenti e md5 uguali; POD PARITY 0 differenze.
2. Fotogrammi veri per epoca, edifici sull'acqua: VERDE con riserva cosmetica (invariato: 0 baricentri sull'acqua da -43 al 1850, 1-3 edifici di riva dal 1900; strisce crema nel fiume non corrette).
3. Il proprietario vede i fotogrammi: fogli in `cities/lyon/orbit/qa/`; "scrivi il go" dato; PAR non cambia nessuna immagine (checklist 1 e prova pixel in PREGO.md).
4. Costo con base misurata: GIALLO. Base misurata = 2,2 s/fotogramma (Parigi, A40, 5 campioni, 1 processo) e NYC 2,8 s inclusa la costruzione (8 campioni). Lione col nuovo schedule NON e' mai stato misurato sul pod; il guadagno di PAR=3 NON e' misurato (ne' su Lione ne' altrove). Stima sotto.
5. Commit su main e diff-check aggiornato: VERDE (`PREGO.md`, verificato da clone pulito).

## Stima (sostituisce la vecchia di 1,1 s/fotogramma, sbagliata)
Base: 7.002 x 2,2-2,6 s (2,2 misurata a 5 campioni; a 8 campioni piu' vicina a 2,6) = 4,3-5,1 h di render + 0,3-1 h di costruzione scena (giorno e notte) [Lione vecchio ~30 min per processo; Parigi ~8 min sul pod: incerto].
- **1 processo: ~5,3 h (4,6-6,1 h)** [Likely, stessa base che per NYC ha dato 5,5 h]. A 0,39-0,6 $/h: ~1,8-3,7 $.
- **PAR=3: ~3,5 h (2,4-4,4 h)** [IPOTESI, NON misurata]: assume che con 1 processo la GPU sia sotto-usata e che 3 processi diano 1,5-2x sul render. Se la GPU e' gia' piena il guadagno e' ~1x (come 1 processo). A 0,39-0,6 $/h: ~0,9-2,6 $. Il prezzo vero e' quello all'accensione.
Dopo ~15 min dai primi fotogrammi leggo la velocita' vera e dico il tempo.

## 1. Incolla nel terminale del pod (si ferma da solo se qualcosa non va)
```
cat > /workspace/go_lione.sh <<'EOS'
cd /workspace
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
[ "$CU" = "0" ] || { echo "STOP: GPU non utilizzabile (cuInit=$CU). Termina il pod e cambia host."; exit 2; }
[ -d city3d ] || git clone -q https://github.com/doctail/city3d
cd city3d && git fetch -q origin main && git checkout -q fdf608b1198257817e0b85a8d2ef5544c8757894 || { echo "STOP: commit fdf608b non trovato"; exit 3; }
echo "BANNER: $(git log -1 --oneline)  (deve iniziare con fdf608b)"
[ -d out/full_r ] && { echo "STOP: out/full_r esiste: e' un RILANCIO. Non rilanciare questo script: per riprendere solo la riga nohup (sezione 2)."; exit 5; }
nohup env CITY=lyon PAR=3 NOCOVER=1 NOFILL=1 BPYV=5.3.1 SAMPLES=8 SPARSE=cities/lyon/orbit/long/piano.json SCHED_OVR=cities/lyon/orbit/long/schedule_long.json bash run.sh full > /workspace/city3d/full.log 2>&1 &
sleep 10
pgrep -f "run.sh full" >/dev/null && echo "lanciato" || { echo "ERRORE: non partito"; tail -5 /workspace/city3d/full.log; exit 4; }
EOS
bash /workspace/go_lione.sh
```
Subito dopo manda in chat l'output di: `pgrep -fa run.sh; grep -E "VERSIONE|fotogrammi|uso:" /workspace/city3d/full.log`
Deve mostrare: `VERSIONE: fdf608b ... | schedule cities/lyon/orbit/long/schedule_long.json: 600 s, lens 35`, `fotogrammi 14400, notte dal fotogramma 13201, nomi %05d`, `uso: OPTIX`. Se manca o differisce: non proseguire.

## 2. Controllo GPU e memoria (3-4 min dopo i primi fotogrammi in `out/full_r`; prima la GPU e' ferma: costruzione scena)
```
cd /workspace/city3d; ls out/full_r | wc -l; pgrep -fc build_render; nvidia-smi dmon -s um -c 10; nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader; free -g | sed -n 2p; grep -ciE "out of memory|OOM|Killed|Traceback" full.log
```
Lettura: `sm` medio sopra ~85% = GPU piena, PAR=3 lavora; sotto ~50% con 3 processi = guadagno piccolo. `pgrep -fc build_render` deve dare 3 (o piu' righe di shell, conta i python: 3). VRAM: 3 processi con questa scena (3,4 M vertici, ~2 GB RAM a processo) NON verificabili in locale (qui solo CPU, nessuna GPU): stima [Likely] <= 4 GB per processo, ~12 GB in tutto, largo su A40 (48 GB), stretto su una 16 GB. Allarme: `memory.used` oltre il 90% di `memory.total`, ultima cifra del grep > 0, o un processo in meno.
**Fallback (OOM/ERRORE/processo morto)**: `pkill -f run.sh; pkill -f build_render; sleep 5`, poi SOLO questa riga (riprende dai fotogrammi fatti, quelli esistenti si saltano; mai rilanciare `go_lione.sh`):
```
cd /workspace/city3d && nohup env CITY=lyon PAR=2 NOCOVER=1 NOFILL=1 BPYV=5.3.1 SAMPLES=8 SPARSE=cities/lyon/orbit/long/piano.json SCHED_OVR=cities/lyon/orbit/long/schedule_long.json bash run.sh full >> full.log 2>&1 &
```
Se anche PAR=2 da' OOM: stessa riga con `PAR=1`.

## 3. Avanzamento (una riga ogni 60 s, con tempo stimato; si ferma da sola)
```
cd /workspace/city3d; S=$(date +%s); while :; do pgrep -f "run.sh full" >/dev/null || { echo "FERMO: run.sh non esiste piu'"; tail -3 full.log; break; }; [ $(( $(date +%s)-S )) -gt 2700 ] && ! grep -q 'fotogramma' full.log && { echo "FERMO: dopo 45 min nessun fotogramma"; tail -5 full.log; break; }; D=$(ls out/full_r 2>/dev/null|grep -c jpg); N=$(ls out/night_r 2>/dev/null|grep -c jpg); R=$(find out/full_r out/night_r -name '*.jpg' -mmin -5 2>/dev/null|wc -l); E=$([ $R -gt 0 ] && echo $(( (7002-D-N)*5/R )) || echo ?); echo "$(date +%H:%M) giorno $D/5922 notte $N/1080 ultimi5min $R ETA_min $E"; tail -1 full.log|cut -c1-110; sleep 60; done
```
I primi 10-30 min senza fotogrammi sono la costruzione della scena (di nuovo per la notte): normale.
Soglie su "ultimi5min", a regime (dopo la costruzione scena). Riferimento 1 processo: 2,2 s = 136 fotogrammi/5 min; 2,6 s = 115.
- **>= 190**: PAR=3 funziona (>= 1,5x): avanti.
- **140-189**: guadagno piccolo ma positivo: avanti, guarda l'ETA.
- **< 140 per 3 letture di fila (15 min)**: PAR=3 non batte 1 processo: manda in chat la riga e l'output di `dmon`; non rilanciare (ogni rilancio ricostruisce la scena).
- **< 100 per 3 letture**, oppure `ETA_min` > 240 dopo 30 min di fotogrammi, oppure OOM/ERRORE/processo morto: manda la riga in chat, non spegnere, fallback sopra.
I valori valgono per il giorno; la notte (da fotogramma 13.321, dopo una nuova costruzione scena senza fotogrammi) non e' misurata.

## 4. Fine e spegnimento
Spegni il pod SOLO quando `full.log` finisce con `FINITO` e `out/lyon_pod.tar` esiste (`ls -lh /workspace/city3d/out/lyon_pod.tar; tail -2 /workspace/city3d/full.log`). Scarica `out/lyon_pod.tar` (contiene full_r, night_r, plan_day.json, plan_night.json, years.json) e verifica che la dimensione scaricata sia uguale; poi Terminate.
Se compare `GIORNO INCOMPLETO`, `NOTTE INCOMPLETA` o `ERRORE`: manda la riga in chat e NON spegnere (la riga `nohup` del fallback riprende dai fotogrammi fatti). Protocollo: `lanciato` = partito; `ERRORE: non partito` = fermati; `FERMO: ...` = manda la riga in chat.
Nessun file esce da `out/` del pod se non `lyon_pod.tar`; nel repo non si committa nulla del render.

## 5. Dopo il pod (in locale)
1. `tar -xf lyon_pod.tar -C out`; `python3 tools/render_sparse.py fill out/plan_day.json out/full_r out/full --jobs 2` e idem per la notte (`plan_night.json`, `night_r` -> `night`); tramonto con `dusk.py`; video con ffmpeg (`lyon_full.mp4`). Copertine estratte dal video. (`--jobs` 2: minterpolate con 4 va in SIGSEGV.)
2. Overlay sullo schedule da 600 s: cancella e rigenera `montaggio/years_lyon.json`, `eventi_lyon.json`, `labels_lyon.json` (`labels_cam.py`), `labs_lyon.json`; `python3 montaggio/kit_city.py lyon --schedule cities/lyon/orbit/long/schedule_long.json`; `bash montaggio/ov_kit.sh lyon`.
3. Audio: `python3 montaggio/sfx_kit.py lyon --A waking.mp3 --B monument.mp3 --schedule cities/lyon/orbit/long/schedule_long.json` (il proprietario carica `years.json` e le due musiche).
4. Versione LIGHT spezzata in parti per la chat, fotogrammi guardati ogni 2-3 s prima di dire ok.
