# Marsiglia Long orbita alta: preparazione GO pod (nulla lanciato sul pod)

Commit di render: `c46fd6a` (merge di `yb/marseille-orbit` in `main`, pushato). GO: `cities/marseille/orbit/GO_POD_LONG.md`.

## Decisione: passo 6, 6 campioni
- Piano `long/piano_step6.json`: 4.910 fotogrammi veri di giorno (1-14.761) + 240 di notte (14.641-14.880) = 5.150 render su 14.880. Zoom (15), primi 20 s e coda dalla notte sempre completi. Il passo 4 darebbe 6.137 render.
- Campioni 6 (non 8): CPU locale 4 campioni 11,4 s, 8 campioni 17,8 s per fotogramma (frazione fissa ~5 s + ~1,6 s/campione): 6 campioni = ~0,82 del costo a 8.

## Misure locali (CPU 4 core, 1080p, stesso schedule, 4 fotogrammi veri)
- Marsiglia 8 campioni: antico (t=60 s, anno -260) 19,1 s; 1749 16,7 s; 1906 18,1 s; 2024 con zoom Stade Velodrome 17,2 s. Media 17,8 s. Costruzione scena 7-9 min.
- NYC con lo STESSO metodo (4 fotogrammi, 8 campioni, schedule NYC Long): 24,2 s a fotogramma, scena ~3 min. Rapporto per fotogramma Marsiglia/NYC = 0,74; scena Marsiglia ~2,7-3 volte NYC.
- Costo dei cambi (`tools/costo_cambi.py`): 0,11 h su budget 1,0 h, max 424 cambi in un fotogramma.

## Stima ore pod [stima NON misurata sul pod]
- Base NYC misurata sul pod: 5 h 30 per 7.116 render a 8 campioni = 2,78 s/fotogramma tutto compreso (render, 2 scene, ricostruzione).
- ALTA: 2,78 x 0,82 (6 campioni) = 2,3 s x 5.150 = 3,3 h, piu' fino a 30 min per scene piu' pesanti di NYC (giorno e notte) = **3,8 h**.
- BASSA: 2,78 x 0,74 x 0,82 = 1,7 s x 5.150 = **2,4 h**.
- Per confronto, passo 6 con 8 campioni darebbe 4,0 h come alta (al limite, scartato); passo 4 con 6 campioni 4,4 h (fuori).
- Pod: chiedero' la misura dopo 15 min dai primi fotogrammi.

## Controllo decisioni del proprietario (valori reali nei file del commit)
- Navi: `city_marseille.json` `ships` = `cities/marseille/traffic.json` (12 classi, 6 corsie, time_scale 2,0); `story.json` city.ships idem.
- Look: `story.json` city.look (palette, water_color, sun_color, exposure -1,0, saturation 1,7, sky_ramp...) e `city_marseille.json` style/exposure -1,0/view_transform Standard; rigenerato con `kit.city_json`: nessuna differenza dal file committato.
- Ground tint: `city_marseille.json` ground_tint png `cities/marseille/ground_tint.png` (526 KB presente), box +-12 km, scena Sentinel S2A_31TFH_20250629.
- Canale: `story.json` montaggio.channel = "Timelapse Cities" (kit_city lo mette in maiuscolo nelle schede finali).
- Campioni: `city_marseille.json` non ha `samples` (nessun tetto "lite"): SAMPLES=6 vale.

## Overlay e montaggio rifatti sullo schedule 620 s
- Cancellati e ricavati: `montaggio/years_marseille.json` (14.880 fotogrammi), `eventi_marseille.json` (soste; didascalie/capitoli/cta/fonti da `story_extras`); `subscribe_t` = 135 s (tratto 132,7-144,8 s senza schede, dura 5,2 s).
- `labels_marseille.json` rifatto con `labels_cam.py` (bpy 5.2.2, 20 s, 14.881 fotogrammi, 13 monumenti); `labs_marseille.json`: finestre [t0-3, t1+3] dai 11 `lm_year` + 4 finestre degli zoom senza fasi (Saint-Victor, Hotel de Ville, Vieille Charite, Cattedrale).
- `kit_city.py` OK (620 s, rewind 3,0-9,5 s, titolo 9,7 s, HUD fino a 607,5 s). `ov_kit.sh` provato su 31 fotogrammi (funziona); l'overlay completo (~1 h CPU) NON e' stato reso: non serve al pod, si fa dopo (GO sezione 5).
- Capitoli provvisori in `CONSEGNA_YOUTUBE.md` (6 lingue) ricalcolati su 620 s (10:20), Sources 10:12; tolta la voce "Rebuilding the Old Port" (a meno di 10 s da Radiant City). METADATA.md: 7:26 per il 1943.
- File per il pod/montaggio in cartelle tracciate: `cities/marseille/orbit/long/`, `montaggio/*_marseille.json`. `out/` resta ignorato e non serve.
- `run.sh`: il banner ora mostra lo schedule di `SCHED_OVR` (prima mostrava `schedule_marseille.json` da 678 s, fuorviante).

## Verifiche da clone pulito (git clone da GitHub, checkout c46fd6a)
- Tutti i file richiesti dal pod presenti (run.sh, build_render.py, kit/, tools/render_sparse.py e costo_cambi.py, city_marseille.json, story, traffic, ground_tint, palette, hist_marseille.py, data_marseille_src, long/schedule_long(+_night), piano_step6, montaggio/*_marseille.json).
- Dati come li prepara il pod (gunzip di data_marseille_src, `kit.hist_kit build`, `restore_after_build.sh`): `kit gate marseille --schedule ...long/schedule_long.json` = **0 FAIL, WARN** (POD PARITY PASS; contact sheet 28/28 fotogrammi veri; R2 distanza mediana 1764 m, pitch p95 38, 0 voli; solo WARN di stile/date e 2 WARN del banner dovuti al clone: HEAD staccato e file scritti dal gate).
- Nota: il gate del primo tentativo dava FAIL perche' nel clone mancavano i passi dati del pod (DATA assente, poi hist senza restore): non e' un problema del commit.
- Diff-check dei file di render fra c46fd6a e main (dopo i commit dei documenti): vedi il blocco GO, passo `git diff --quiet`; eseguito dal clone con esito pulito.

## NON verificato
- Tempo per fotogramma e ore sul pod (solo stima); `BPYV=5.3.1` (come il pod di NYC) mai provato con questa scena: le prove locali sono con 5.2.2, il look potrebbe differire di poco [Guessing].
- Resa GPU (OptiX) a 6 campioni; ricostruzione (minterpolate) della citta' di Marsiglia sul pod; 1943 e i moli (6-17 piccole strutture su acqua, come nel QA) gia' noti.
- Overlay completo, audio e montaggio finale non fatti; capitoli da ricontrollare su `years.json` del pod.
- `pytest` del kit: 5 falliti gia' prima (dati Valencia/Copenaghen mancanti), non toccati.
