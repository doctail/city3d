# Rotterdam LONG: render rado 600 s. **BOZZA: il GO lo da' la chat dopo l'ok del proprietario.** Il GO NON e' dato. Pod non acceso.

Commit di render FISSO: `ba02976` (run.sh: pacchetto `${CITY}_pod.tar`, era `lyon_pod.tar` fisso; il resto identico a `955bf6e`). I file `go_long.sh`, `avanza_long.sh`, `contact_apertura.sh`, questo .md stanno nel commit dopo (solo `delivery/`, fuori dal diff-check). Schedule `cities/rotterdam/orbit/long/schedule_long.json` (600 s, lens 35, notte dal fotogramma 12961), `piano.json` passo 4, pieni 0-20 s e 530-600 s. Sul pod: giorno 5.463 + notte 1.320 = **6.783** fotogrammi veri (6.662 del piano + 121 di raccordo del subset), 1080p, 8 campioni, 1 processo (PAR=1: PAR>1 mai misurato), NOFILL=1 (il pod produce solo i fotogrammi veri + `rotterdam_pod.tar`; ricostruzione, tramonto e video in locale), NOCOVER=1 (copertine a fine, vedi 5).

## Lista obbligatoria CLAUDE.md (stato VERO)
1. Decisioni ATTIVE nei file: **PARZIALE.** Verificato nei file: `water_z -0.25`, `tree_scale 1.8-3.2`, `block_trees 0`, `park_trees 0.006`, `river_width Nieuwe Maas 400`, `land_from_buildings true`, nessuna chiave navi in `city_rotterdam.json`; `story.json` dice `duration 700`/`night_t 640` ma il render usa la schedule via `SCHED_OVR` (600 s, notte 540 s): committata e coperta dal diff-check (`orbit/long`). NON verificato qui: le decisioni su navi/popolazioni in Nodum (da confrontare dalla chat con questi valori).
2. Fotogrammi veri per epoca, edifici sull'acqua = 0: **FATTO sulla prova 1** (36 fotogrammi, 18/12; `ACQUA_ALBERI.md`: centroidi su acqua 0 in 1340/1500/1800/1900/1950/1990/2026). Monumenti assenti nella prova 1 (landmarks.json.gz mancante): corretto in `ed6b5ff`, verificato sui frame. **NON rifatto sul PIN attuale**: la regia di apertura (camera bassa sul borgo 1340-1500) e' nuova e MAI renderizzata: per questo c'e' il checkpoint di apertura (sez. 3).
3. Il proprietario vede 6 fotogrammi: **inviati, ok NON ancora dato.**
4. Costo con base misurata: **FATTO per il tempo/fotogramma** (2,46 s, prova 1, 8 campioni, A40, 1080p); scena Long NON misurata (prova: ~3 min con 36 fotogrammi; Long = 2 scene, giorno e notte). Stima sotto.
5. Commit su main + diff-check: **fatto** (PIN `ba02976`; `go_long.sh` fa `merge-base --is-ancestor` e `git diff --quiet` su run.sh, build_render.py, kit, tools, city_rotterdam.json, hist/harbours_rotterdam.py, data_rotterdam_src, story.json, models, orbit/long). Controllo costo oggetti (`costo_cambi.py`, passo 3c di run.sh) eseguito in locale: 156.507 cambi, max 1.323 in un fotogramma, ~0,52 h (budget 1,0 h): passa.

## Costo [Likely, stima]
6.783 x 2,46 s = 4,64 h di render + 2 costruzioni scena (giorno e notte, non misurate sul Long, ~3-15 min ciascuna) = **~5-5,5 h di A40, circa 2,5-3 EUR a 0,5-0,6 EUR/h** (prezzo vero all'accensione). Se dopo 15 min di regime i s/fotogramma superano 3,5, scrivere in chat.

## 1. Lancio (una riga nel terminale del pod; si ferma da sola)
```
cd /workspace && { [ -d city3d ] || git clone -q https://github.com/doctail/city3d; } && cd city3d && git fetch -q origin && git checkout -q main && git pull -q --ff-only && bash cities/rotterdam/delivery/go_long.sh
```
Controlli: GPU A40 + `cuInit = 0`, banner `BANNER: <hash> ...` (deve contenere il commit di main dopo `ba02976`), PIN antenato, diff-check, **STOP se `out/full_r`/`out/night_r` esistono (rilancio)**, `nohup ... < /dev/null &` (il `&` e' solo sul nohup), `pgrep`. Banner dopo 3-8 min:
```
cd /workspace/city3d && grep -a -E "VERSIONE|fotogrammi|uso:|MANCANO|STOP|rror" full.log | cut -c1-200
```
Atteso: `VERSIONE: <hash> | schedule cities/rotterdam/orbit/long/schedule_long.json: 600 s, lens 35`, `fotogrammi 14400, notte dal fotogramma 12961, nomi %05d`, `uso: OPTIX`. Altro: fermarsi e mandare la riga in chat.

## 2. Avanzamento (una riga ogni 60 s: fatti/6.783, s/fotogramma, fine stimata; si ferma da sola)
```
bash /workspace/city3d/cities/rotterdam/delivery/avanza_long.sh
```
`-` = scena in costruzione (normale i primi minuti; dopo 45 min senza fotogrammi avvisa). Il log e' binario: sempre `grep -a`.

## 3. CHECKPOINT DI APERTURA (non e' un nuovo GO: il render CONTINUA mentre la chat guarda; si ferma solo con lo STOP della chat)
Appena `out/full_r` ha qualche centinaio di fotogrammi (0-20 s = 480 pieni; 0-60 s = fotogrammi <= 1440, 830 veri), in un secondo terminale:
```
bash /workspace/city3d/cities/rotterdam/delivery/contact_apertura.sh
```
Fa un foglio 8x6 (48 fotogrammi campionati fra quelli pronti <= 1440, escluso l'ultimo in scrittura): `out/cs_apertura.jpg` + elenco `out/cs_apertura.txt` (ordine = numero fotogramma, tempo = n/24). Scaricare entrambi da Jupyter e mandarli in chat; si puo' rilanciare con `... contact_apertura.sh 480` per i soli 20 s. Costa pochi secondi di CPU, niente RAM sensibile.
**Criterio di STOP (la chat guarda 0-60 s, borgo 1340-1500):** va BENE solo se in tutti i fotogrammi: il borgo e' inquadrato (non mare, non campagna vuota); gli edifici si vedono (non solo terreno); nessun cielo o acqua vuoti a piena inquadratura; nessun clipping a terra (camera dentro il terreno o dentro un edificio); i fotogrammi al passaggio 1340 -> 1500 (~53 s) mostrano il borgo che cresce. Basta UN difetto ripetuto in piu' fotogrammi consecutivi = STOP.
**Se STOP (solo dalla chat):** `pkill -f run.sh; pkill -f build_render; sleep 5`, poi **`rm -rf /workspace/city3d/out/full_r /workspace/city3d/out/night_r`**. NON rilanciare `go_long.sh` (fermerebbe da solo se le cartelle restano) e nessun'altra riga a mano: correzione in locale, nuovo commit, nuovo PIN, nuova sessione annunciata col costo. Se OK: la chat scrive "checkpoint ok" e non si fa nulla.

## 4. In caso di errore (OOM, `Killed`, `Traceback`, processo morto, `GIORNO INCOMPLETO`/`NOTTE INCOMPLETA`)
Non toccare nulla, non spegnere: mandare in chat `pgrep -fa run.sh; grep -a -E "STOP|INCOMPLETO|ERRORE|rror|Killed|Traceback" /workspace/city3d/full.log | tail -8 | cut -c1-200; free -g | sed -n 2p`. **NON rilanciare `go_long.sh`**. La ripresa e' una sola riga decisa dalla chat (i fotogrammi gia' fatti si saltano; la scena si ricostruisce):
```
cd /workspace/city3d && nohup env CITY=rotterdam PAR=1 NOCOVER=1 NOFILL=1 BPYV=5.3.1 SAMPLES=8 SPARSE=cities/rotterdam/orbit/long/piano.json SCHED_OVR=cities/rotterdam/orbit/long/schedule_long.json bash run.sh full >> full.log 2>&1 < /dev/null &
```
(il `&` riguarda solo il nohup). Un errore PRIMA del primo fotogramma, o con `out/full_r` corrotto: `rm -rf out/full_r out/night_r` e nuova sessione, mai la riga di ripresa.

## 5. Fine e spegnimento
Fatto quando: `full.log` finisce con `=== FINITO` senza `rror`/`INCOMPLETO` (il passo 5/5 crea il tar) e
```
cd /workspace/city3d/out && ls -l rotterdam_pod.tar years.json && ls full_r | grep -c jpg && ls night_r | grep -c jpg && tar -tf rotterdam_pod.tar | grep -c jpg
```
mostra 5.463 e 1.320 jpg e un tar con 6.783 jpg. Copertine (opzionale, ~10-15 min, DOPO il render, mai in parallelo alla scena: la RAM di 2 scene non e' misurata; se compare `Killed` si salta e si estraggono dal video in locale):
```
cd /workspace/city3d && CITY=rotterdam BPYV=5.3.1 SCHED_OVR=cities/rotterdam/orbit/long/schedule_long.json bash run.sh cover > cover.log 2>&1 < /dev/null; ls -l out/rotterdam_cover_*.jpg
```
**Si spegne SOLO quando** (1) FINITO senza errori, (2) scaricati da Jupyter (city3d/out) `rotterdam_pod.tar` (~GB, dimensione uguale a `ls -l`), `years.json`, `rotterdam_cover_*.jpg` se fatte, `full.log` e incollato in chat l'esito del comando sopra, (3) solo allora Terminate (non Stop).

## Dopo (chat, in locale)
`tools/render_sparse.py fill` (ricostruzione), tramonto/crepuscolo `dusk.py`, video, montaggio con `years.json`, versione LIGHT spezzata e controllo fotogrammi prima di dire ok.

## 6. RIFACIMENTO APERTURA (22/12, dopo il render finito; SOLO dopo il GO della chat; non cancella `out/full_r` ne' `out/night_r`)
Cambia solo la camera dei primi 36 s e di 4 whip (68, 73, 93, 100 s): `orbit/long/schedule_long*.json` (QA in `orbit/QA_REGIA.md`), `piano.json` 6.971. Commit fisso `6627e6d` (main). Da rendere: **748 fotogrammi** (218-865 + 4 whip da 25) in `out/apertura_r`, 1 scena. Costo [Likely]: scena ~3 min + 748 x 2,46 s = ~34 min di A40, ~0,3 EUR.
Lancio (una riga; si ferma da sola se GPU/commit/diff-check non vanno o se `out/apertura_r` esiste):
```
cd /workspace/city3d && git fetch -q origin && git checkout -q main && git pull -q --ff-only && bash cities/rotterdam/delivery/go_apertura.sh
```
Avanzamento (una riga ogni 30 s, si ferma da sola): `bash /workspace/city3d/cities/rotterdam/delivery/avanza_apertura.sh`
Banner dopo 3-8 min: `cd /workspace/city3d && grep -a -E "VERSIONE|fotogrammi|uso:|STOP|rror" apertura.log | cut -c1-200`
Fine: `apertura.log` finisce con `=== APERTURA FINITA: 748 fotogrammi`. Contact sheet 8x6 per la chat (uno ogni 13 fra 9 e 36 s): `bash /workspace/city3d/cities/rotterdam/delivery/contact_apertura_nuovi.sh` -> `out/cs_apertura_nuovi.jpg` e `.txt` da scaricare.
**SOLO DOPO OK DELLA CHAT** (una volta sola; sovrascrive 439 fotogrammi di `out/full_r` e ne aggiunge 309; il tar ha poi 7.092 jpg):
```
cd /workspace/city3d/out && cp apertura_r/*.jpg full_r/ && ls full_r | grep -c jpg
```
```
cd /workspace/city3d/out && tar -cf rotterdam_pod.tar full_r night_r plan_day.json plan_night.json years.json && ls -l rotterdam_pod.tar && tar -tf rotterdam_pod.tar | grep -c jpg
```
Atteso: sovrascrive 439 fotogrammi di `full_r` e ne aggiunge 309 nuovi: `full_r` = 5.463 + 309 = 5.772; il tar = 5.772 + 1.320 = 7.092 jpg. Il piano nuovo e' `orbit/long/piano.json` (6.971 fotogrammi renderizzati).
