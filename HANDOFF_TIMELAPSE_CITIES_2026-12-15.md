# HANDOFF Timelapse Cities (15/12/2026) — da leggere all'inizio della prossima chat

Timelapse Cities e' il nuovo canale: sostituisce Year Built e Ledger of Cities (ordine del proprietario, 11/12/2026).

## Durata e Short (ordine del proprietario, 30/12/2026, dopo Firenze) — prevale su ogni testo precedente
- **Durata del Long: nessuna durata fissa.** La decide il contenuto: circa 10-11 s per cartello (Firenze: 60 cartelli, 660 s) + recap 20 s; il video e' piu' corto o piu' lungo secondo quello che c'e' da dire. Niente cartelli riempitivi per allungare, niente tagli per stare in una cifra. `regia.duration` = `"auto"` (o assente) => `round(n_cartelli*10.7+20)`; un numero solo se il proprietario lo chiede. Fotogrammi (durata x 24), costo pod, soglie dello script GO, musica e capitoli si calcolano sulla durata reale.
- **Short: SEMPRE dentro la scena vera della citta' del Long** (metodo `tools/monument_short/firenze_scene.py` + `firenze_pod.sh`), MAI su sfondo nero o su plastico (`--context basamento` vietato), MAI con case inventate al posto della citta'. Notte -> costruzione di giorno con impalcature -> tramonto -> notte, in loop, 8 s, 1080x1920, tutti i fotogrammi, **sul pod insieme al Long**; nessun link al Long; poi montaggio audio (`montaggio/short_audio.py`) e copertine. L'eccezione "Short in locale" e' abolita.

Firenze chiusa e pubblicata su YouTube (30/12/2026): `cities/firenze/delivery/CHIUSA.md`. Le righe sotto su Short ESB/`short_geo.py` sono storiche.

## Formula nuova (provata su New York)
- **Long**: camera alta che gira piano (0,9 gradi/s, quota 1.400 m), anni che corrono; sulle voci con monumento zoom esponenziale dentro (3 s), SOSTA con anno della citta' FERMO e il monumento che cresce con le sue fasi (`lm_year`), zoom fuori (3 s). Niente voli: causa del mal di mare del vecchio NYC (81% in volo).
- **Short**: un monumento, un video (primo: Empire State, 44 s, 1056 fotogrammi, citta' ferma al 1930). I prossimi piu' veloci (~34 s).
- Codice: `kit/regia_kit.py` (`regia.camera = "orbit_high"`, opzioni `orbit`: `deg_s, alt, el, zoom_in, zoom_out, hold_min, c_path`), `build_render.py` (`lm_year`), `kit/landmarks_kit.py` (`profile_stack`), `tools/render_sparse.py`.
- `c_path` = `[[anno, x, y], ...]`: il centro del giro segue la citta' che cresce. SENZA c_path il giro resta sul punto di fondazione e a meta' video inquadra il mare (visto sul primo test).

## File NYC
- Schedule Long: `cities/nyc/orbit/long/` (piano.json, schedule_long.json, _night). Generatore: `cities/nyc/orbit/make_orbit.py` (duration 700, night_t 590, hold_min 2.0). **`out/` e' ignorato da git: i file per il pod vanno in una cartella tracciata** (errore del 14/12: il pod non trovava piano e schedule).
- GO pod: `cities/nyc/orbit/GO_POD_LONG.md` (commit fisso, `lanciato`/`ERRORE`, ciclo `FERMO`). `run.sh` ha `SPARSE`, `SCHED_OVR`, `BPYV`.
- Short ESB: `cities/nyc/shorts/esb/` (make_short.py, go_short_esb.sh, overlay_short.py, METADATA.md, cover_esb_1080x1920.jpg). `overlay_short.py in out [musica]`, trova da solo l'mp3 "Waking".
- Overlay/audio Long: `python3 montaggio/kit_city.py nyc --schedule <schedule>`, `bash montaggio/ov_kit.sh nyc`, `python3 montaggio/sfx_kit.py nyc --A waking.mp3 --B monument.mp3 --schedule <schedule>`. Per un nuovo schedule vanno RIFATTI: `years_<slug>.json` (cancellalo, si ricava), `eventi_<slug>.json` (cancellalo), `labels_<slug>.json` (`labels_cam.py`, 20 s), `labs_<slug>.json` (finestre dai `lm_year`: [t0-3, t1+3]). Le copie del NYC vecchio sono in `montaggio/_live_nyc/`. `subscribe_t` in `eventi` va messo in un tratto senza schede (NYC: 160 s).
- Metadata Long: `cities/nyc/orbit/METADATA_LONG.md`. Copertine: `cities/nyc/delivery/copertina/` (la v2: un solo fotogramma One WTC, "NEW YORK / 417 YEARS").
- Montaggio Windows: nyc_full.mp4 + nyc_overlay_1/2.webm + nyc_audio.m4a, due righe ffmpeg in `cities/nyc/delivery/MONTAGGIO.md`.

## Costi MISURATI (non stime)
- Short 1080x1920, 12 campioni, pod: ~2,1 s/fotogramma, ~37 min di render.
- **Long NYC: 7.116 fotogrammi veri su 16.800, 8 campioni, 1080p: 5 h 30 sul pod** (limite del proprietario: 4 h). La mia stima (3,5-5 h) era sbagliata per difetto. Divisione per fase non misurata (pod spento prima di leggere il log). Leve: passo 6 al posto di 4, ricostruzione (minterpolate) fuori dal pod, meno campioni. Il render rado: orbita con anni 35 dB, sosta 31 dB, zoom 17 dB (mai rado).
- Locale: ~3,3 s fissi + ~0,5 s per campione a fotogramma (CPU).

## Lezioni (14/12)
1. Prima del GO controlla da un CLONE PULITO del commit che ogni file richiesto esista (`git clone`, `git checkout <hash>`, `ls`).
2. L'overlay del Long si rifa' per ogni schedule nuovo (vedi sopra), altrimenti le schede non corrispondono agli anni.
3. Il proprietario non vuole domande con una risposta di default: decidi e dillo.
4. Il costo/tempo va misurato sul pod prima di promettere ore.

## Aperto
- NYC Long: montaggio finale sul PC del proprietario, poi controllo etichette dei monumenti durante lo zoom e scheda Subscribe (160 s). Capitoli da verificare su `years.json` vero (capitolo VI a 6:05).
- Short successivi (Chrysler, One WTC, Flatiron, Grand Central, Woolworth) da `cities/nyc/PIANO_LONG_SHORT.md`; sagome gia' pronte in `cities/nyc/models/`.
- Mancano: `kit` generalizzato per la camera alta su altre citta' (servono `c_path` e monumenti con sagoma); sagome vere solo dove c'e' un modello 3D pubblico (NYC: CityGML 2014).
- Nodum: `00 HQ/00 START` non ancora aggiornato per Timelapse Cities (nota "PIANO NYC Long alto + Short 2026-12-11" gia' aggiornata).

## Lezioni Parigi Long (17/12/2026): il tempo costa
- Il render vero e' a ~2,2 s/fotogramma anche senza cambi di scena (pavimento, A40, 5 campioni): la GPU con un solo processo e' sotto-usata. Da ora `PAR=3` in `run.sh` lancia 3 processi in parallelo sulla stessa GPU (blocchi contigui del piano); misurare `nvidia-smi dmon` nei primi minuti. Il passo 8 con 4.567 fotogrammi ha richiesto 3,7 h con 1 processo.
- Mai rilanciare lo script GO dopo un errore: cancella `out/full_r`. Per riprendere: solo la riga `nohup env ... bash run.sh full` (la scena si ricostruisce ogni volta, ~8 min).
- `FILLJOBS` ora 2 di base: `ffmpeg minterpolate` con 4 processi va in SIGSEGV sul pod.

## GATE LIGHT obbligatorio (17/12/2026, dopo Parigi: 3 video su 3 con difetti visibili non visti)
- `kit/qa_light.py make <citta> parti.mp4...` crea fogli da 12 fotogrammi (uno ogni 2,5 s, minutaggio scritto) e `QA_LIGHT_<citta>.md` con una riga per foglio. `check` e' rosso finche' una riga e' senza verdetto.
- La LIGHT va fatta CON overlay e montaggio finale (quella senza overlay non basta). Vietato dire "ok"/"controllato" senza gate verde; nel rapporto la prima riga dice esito del gate e quanti secondi NON sono stati guardati.
- Cercare sempre: mura/tracciati interrotti, isole o terreno sotto l'acqua, monumenti irriconoscibili durante la sosta, monumento chiave assente dalle inquadrature, blocchi sopra parchi, zoom su un incrocio.

## Genova CHIUSA (28/12/2026, ordine del proprietario)
- Consegna in `athens-properties/consegne/genova/` (GENOVA_CONSEGNA.md e METADATA_SHORTS.md in 6 lingue, copertina B). Video solo sul PC del proprietario; musiche in `C:\Users\farig\Downloads` (non chiederle).
- Short monumento: `tools/monument_short/` (modelli `modelli/genova_*.py`). Lanterna geolocalizzata: `short_geo.py` (coordinate, scala e costa vere; promontorio di San Benigno ricostruito).
- Lezioni: mai un monumento su fondo vuoto o isolotto inventato: geografia vera dal primo giro; niente bandiere con croce; consegna completa di traduzioni e capitoli al primo colpo.
- **Venezia e' gia' fatta** (proprietario). Prossime: Palermo, Firenze. **Ogni chat lavora al massimo UNA citta'.**
