# Lione Long camera alta: preparazione e stima pod (16/12/2026) — NESSUN GO, nessun pod acceso

## Cosa c'e' (tracciato su git)
- `cities/lyon/orbit/make_orbit.py`: regia `orbit_high` (0,9 gradi/s, quota 1.400 m, zoom 3 s dentro/fuori, `hold_min` 2,0, anno cittadino fermo nella sosta del monumento, `lm_year` con fasi). `c_path` da Fourviere (-43) a Presqu'ile (1500-1800) a riva sinistra/Part-Dieu (1900-2026). Voci nuove con monumento (Ainay, Saint-Nizier, Hotel de Ville, Hotel-Dieu, Opera, Palais de Justice, Tour metallique, Tour Oxygene, Incity) + 12 schede senza monumento nel buco 177-1107 (date da S2, non rilette, conf medium/low).
- `cities/lyon/orbit/long/`: `schedule_long.json`, `schedule_long_night.json`, `piano.json` (render rado passo 4), `regia.txt`.
- Durata **610 s** (non 700): con 700 s la corsa degli anni nel periodo 177-1107 restava >10 s senza schede; a 610 s il tempo morto e' <10 s ovunque tranne la coda notturna (vedi sotto). Il QA di regia e' fatto dalla chat prima del GO.

## QA di regia (`kit.regia_check`, misurato)
- Tempo morto >10 s: **0** dal secondo 13 al 560. Resta 560-598 s: sono la notte finale + CTA + fonti (come NYC 586-688); lo schedule non ha schede li' (la scheda Subscribe va messa li', `subscribe_t` in `eventi`).
- "Camera ferma >8 s con anno +10": il controllo segnala l'orbita lenta (bersaglio dello sguardo che si sposta <150 m in 8 s). **Stesso esito sul Long NYC** gia' approvato (11 tratti): il controllo non e' fatto per `orbit_high`; la camera ruota sempre a 0,9 gradi/s. Non e' stato inventato un controllo nuovo.
- Anni/s massimi 9,85.
- Rewind e primi 20 s: fotogrammi 73 (t=3 s, 2026: Part-Dieu e la citta') e 217 (t=9 s, -43: Fourviere/Saona) guardati: inquadrano la citta' e il fiume, non il mare.

## Fotogrammi controllati (render locale CPU crop, 960x540, 6 campioni)
Fogli contatto in `cities/lyon/orbit/qa/` (`long_epoche_*`, `long_monumenti_*`). Giudizio onesto:
- Buoni: anfiteatro romano, Part-Dieu (cilindro che cresce), Oxygene, Incity, Opera, Confluences (nuvola grigia con fianchi blu).
- Deboli (monumento piccolo o a blocco): Fourviere (lastra pallida sulla collina), Hotel de Ville e Hotel-Dieu (blocchi grigi), Saint-Jean e Saint-Nizier (scatole a gradoni, torri/guglie non leggibili), Tour metallique (4 gambe piene, quasi invisibile in 2 s), Palais de Justice (fuori centro).
- Corretto in corso d'opera: il kit mandava la camera DENTRO le colline (fotogrammi neri su Teatro, Anfiteatro, Fourviere, Tour metallique): `regia_kit.py` orbit ora usa il DEM (bersaglio sopra il suolo, elevazione alzata finche' la camera e' >=45 m sopra il terreno). Se `data_<slug>/dem.npz` manca, nulla cambia. [Non verificato su NYC: da rigenerare e confrontare prima di toccare lo schedule NYC.]

## Stima pod (NON c'e' misura di Lione con questo schedule)
Misurato:
- NYC Long: 7.116 fotogrammi veri / 16.800, 1080p, 8 campioni, 5 h 30 sul pod (costruzione scena giorno+notte inclusa).
- Lione vecchio (Year Built, regia drone): 13.560 fotogrammi in 4 h 37 di render vero = 1,23 s/fotogramma + ~30 min di costruzione scena per processo.
- Lione qui, locale CPU con crop: 6-8 s/fotogramma a 960x540 (3,3 s fissi + 0,5 s/campione), fotogrammi veri da fare: **6.697 su 14.640** (46%). La scena SENZA crop in locale non e' finita in 25 min (collo di bottiglia ancora da capire); sul pod la vecchia Lione impiegava ~30 min.
Stime [Likely, non misurate]:
- Per scala dal vecchio Lione: 6.697 x 1,23 s = 2,3 h + 2 scene (giorno, notte) ~1 h = **~3,3 h**.
- Per scala da NYC (5,5 h / 7.116 x 6.697): **~5,2 h**.
- Intervallo da dichiarare: **3,3-5,2 h**; l'orbita alta vede molta piu' citta' per fotogramma del drone, quindi il valore alto e' piu' probabile. Limite del proprietario 4 h: **non garantito**; leve: passo 6, meno campioni, ricostruzione fuori dal pod. Da misurare sui primi 15 min del pod prima di promettere.
- Costo in euro: non calcolato (tariffa oraria del pod non nei file letti).

## Cosa manca prima di un GO
1. Monumenti deboli (sopra): Fourviere/Saint-Jean/Saint-Nizier/Tour metallique non sono presentabili come "dettaglio monumenti" senza un secondo passaggio di modellazione.
2. Overlay/audio per il nuovo schedule (`years_lyon.json`, `eventi_lyon.json`, `labels_lyon.json`, `labs_lyon.json`): da rifare come da handoff; non fatto.
3. Il QA in locale a 960x540 e' con crop: i fotogrammi a citta' intera 2026 dall'alto non sono stati renderizzati (scena intera troppo lenta in locale).
4. Dati da riestrarre su OSM se si vuole il dettaglio: Saint-Jean (way 136200148 senza altezze), Saint-Nizier (60801683), Ainay (82254733), Tour metallique (45144233): servono `height`/`building:part` che OSM non ha; fonti documentali da leggere.
5. Verifica della data/`conf` delle nuove schede (S2 Wikipedia non riletta in questa sessione).
