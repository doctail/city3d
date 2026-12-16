# Marsiglia Long, formula Timelapse Cities (camera alta rotante)

Branch `yb/marseille-orbit`. La regia "vantage" (yb/marseille-vantage) e' scartata. Nessun GO_POD scritto, nulla lanciato sul pod.

## Cosa c'e'
- `make_orbit.py` (adattato da NYC): duration 620, night_t 605, deg_s 0,9, el 38, zoom 3 s dentro / 3 s fuori, hold_min 2, `c_path` (centro che segue la citta': porto -> nord-est), `alt_path` (quota 450 m nel 600 a.C. -> 2300 m nel 2026; NYC resta a quota fissa 1400), `terrain_z`.
- `long/schedule_long.json` + `_night.json`, `long/piano.json` (render rado step 4), `long/piano_step6.json`. Cartella tracciata da git.
- `qa/sheet_00..10.jpg` (310 fotogrammi, uno ogni 2 s, 480x270, 4 campioni, CPU locale), `qa/schedule_check.py/.txt`, `gate/DOSSIER.md`.
- Modifiche al kit, tutte opt-in o neutre per NYC: `regia_kit.py` (orbit.alt_path, orbit.terrain_z con DEM, `zoom_t` nello schedule, anno esatto per tutta la durata di un cartello), `tools/render_sparse.py` (ingresso/uscita di ogni zoom sempre completi).

## Durata: 620 s, non 678 (necessita')
A 678 s la QA di regia dava 5 intervalli senza scheda > 10 s (13-18 s, anni che corrono a 15 anni/s fra le schede antiche). A 620 resta un solo intervallo (12,1 s, anni 470-739) oltre al rewind iniziale. Per tornare a 678: cambiare `duration`/`night_t` in make_orbit.py (si riaprono 4 intervalli di 13-18 s). Le schede sono quelle della story (52 + 15 soste), non ne ho inventate.

## QA su fotogrammi veri (tutti guardati)
- Citta' sempre in quadro, nessuna campagna vuota, rewind iniziale (0-8 s) sulla citta'. Mare medio 11%; oltre il 25% solo negli zoom sui monumenti costieri (Re Rene', Fort Saint-Jean, transizione dall'Hotel de Ville: 28-40% per 2-3 s ciascuno) [Certain, misurato sui pixel].
- Nessuna schermata ferma > 10 s fuori dalle soste: il giro e' continuo; l'anno resta fermo (55% del tempo) solo sulle schede/soste, come da formula.
- Schede: 6 con monumento come bersaglio hanno lo zoom; 58 sono schede d'insieme (zone senza bersaglio 3D nella story: la camera inquadra la citta' di quell'anno). Limite dichiarato.
- Zoom su 15 soste: Saint-Victor, Re Rene', Fort Saint-Jean (x2), Hotel de Ville, Vieille Charite, Gare Saint-Charles, Notre-Dame de la Garde, Cattedrale, Stade Velodrome (x3), Cite Radieuse, CMA CGM, MuCEM. Fort Saint-Nicolas, Euromediterranee, Rue Imperiale, Transporter Bridge: nessuna sagoma/zoom (area o fuoco: inquadratura d'insieme).
- Sagome: solo quelle gia' nel kit (landmarks.json di Marsiglia), nessuna nuova. Notre-Dame de la Garde sulla collina: bug trovato e corretto (camera sotto il rilievo, ora `terrain_z`).
- Edifici sull'acqua (`qa/water_count.py`): 0 fino al 1900; 6 (1943-1950), 12 (1990), 17 (2026) piccole strutture su moli OSM, come nel GO precedente. Navi visibili nelle epoche antiche e moderne.
- `kit gate`: 0 FAIL (R2 distanza mediana 1764 m, pitch p95 38 gradi, 0 voli). Resta WARN solo branch non pushato/modifiche non committate (prima del commit). `kit qa`: WARN date di story oltre il 2026 (porto, preesistente).
- Test kit (pytest): 5 falliti prima e dopo le mie modifiche (mancano data_valencia e fixture Copenaghen), nessuna regressione nuova.

## Pod: fotogrammi veri e leve (NON misurato sul pod)
- Totale 14.880 fotogrammi (620 s, notte dal 14.521). Render rado step 4: **6.017 veri (40%)**; step 6: **5.029 (34%)**. Zoom (15) e primi 20 s e coda dalla notte sempre completi; senza campioni la differenza e' il costo per fotogramma.
- Locale: scena 9 min (CPU), ~2 s/fotogramma a 480x270 4 campioni. Pod: basi che ho, nessuna per questa scena con navi e look nuovi: Marsiglia 0,8 s/fotogramma (16/11, [Guessing] a 1080p), NYC 2,8 s/fotogramma tutto compreso (5 h 30 per 7.116 veri). Con 6.017 veri: 2,4 h (base 0,8 + 2 scene da 30 min) fino a 4,7 h (base NYC). Con step 6 (5.029): 2,2-3,9 h. Per stare nelle 4 h: step 6, 8 campioni o meno, ricostruzione fuori dal pod. [Guessing] fino a misura sul pod.
- Comando (da usare nel GO, non scritto): `CITY=marseille NOCOVER=1 SAMPLES=8 SPARSE=cities/marseille/orbit/long/piano.json SCHED_OVR=cities/marseille/orbit/long/schedule_long.json bash run.sh full`.
- Overlay/audio da rifare per il nuovo schedule (years/eventi/labels/labs, vedi HANDOFF 15/12). Primo intervallo senza scheda 0-15,7 s e' il rewind + titolo.
