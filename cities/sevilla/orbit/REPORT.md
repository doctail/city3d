# Siviglia Long, camera alta (Timelapse Cities): pronta, senza overlay e senza GO pod

## Cosa c'e'
- 585 s, 14040 fotogrammi, notte da 570 s. Schedule: `long/schedule_long.json`, `_night`, `piano.json` (passo 4: 6030 render), `piano_step6.json` (5139).
- Rigenera: `export PYTHONPATH=.; /home/user/bl/bin/python cities/sevilla/orbit/make_orbit.py`.
- Camera: segue la citta' (opt-in `orbit.t_path` in kit/regia_kit.py), 17 zoom, soste con lm_year sui monumenti.
- Navi: `cities/sevilla/traffic.json` (42, 6 scartate). Edifici sull'acqua: 0 per ogni anno (`qa/water_count.py`).
- Acqua: opt-in `style.water_spec` in build_render.py (Siviglia 0.0, rough 0.35): tolta la striscia bianca di sole sul fiume.
- Modelli Sketchfab (Giralda, Torre del Oro) in `real_models` di tutte le schedule; attribuzioni CC BY in metadata_sevilla.md.
- `run.sh`: il vecchio post-processing Siviglia si salta se esiste story.json; `qa/fix/restore_after_build.sh` gira sul pod dopo il build.

## QA
- Regia (`qa/schedule_check.py`): unico tratto >10 s senza scheda = rewind 0-15,7 s; camera ferma >8 s con >10 anni: 0; anno mai indietro; distanza mediana 1397 m.
- Fogli `qa/sheet_00..18.jpg` (ogni 2,5 s, 480x270) + `sheet_night.jpg`: guardati tutti, 0 s saltati. sheet_05..11 rifatti dopo la correzione dell'acqua; gli altri sono precedenti alla correzione (cambia solo il riflesso).
- Giralda prima/dopo il 1558 e Torre del Oro 1760: scala, orientamento, appoggio ok.

## Difetti residui (nessuno corretto qui)
- Mercato dell'Encarnación (t 287-293): alcune case entrano nel tetto (pulizia sotto il landmark, sezione dell'altro agente).
- Plaza de España t 387-391 e Maestranza t 260: campo vuoto per pochi secondi prima che il monumento salga.
- Alamillo (t 507-513): all'inizio dello zoom solo il moncone del pilone; il ponte intero si vede circa a t 511.
- Notte (570-585 s) molto scura.
- Scheda "Centenario Bridge" tolta (ponte 4 km fuori campo).

## Da fare (coordinatore)
- Commit di TUTTI i file nuovi, compresi `cities/sevilla/models/` (glb in models/sketchfab, 6,8 MB), `traffic.json`, `qa/fix/`, `orbit/`, `tools/sevilla_profiles.py`: non sono in git e il pod clona.
- Overlay: years/labels/labs/eventi vanno rigenerati su questa schedule; poi LIGHT con overlay e gate `kit/qa_light.py` (NON fatto).
- Musica 511,5 s, video 585 s (avviso del kit). metadata_sevilla.md ha ancora capitoli e marchio vecchi.
- Costo pod: non misurato su Siviglia.
