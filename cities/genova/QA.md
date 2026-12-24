# Genova: QA locale (23/12/2026). Nessun pod, vidIQ, Nodum; nessun commit.

## Esiti
- `kit build` OK; regia_check: story_first OK, tempo morto solo 627-648 (recap, voluto), camera ferma 0; view_gate OK.
- `kit qa --render`: WARN (date 9999/99999 di comodo; corridoi accettati e aree vuote), vuoto massimo 14,6 s (334-348), render locale PASS.
- `kit gate --water-only`: PASS (monumenti in acqua 0 m2). Edifici in acqua, per anno: 0 (da -500 a 2026). Navi: 46, 7 scartate perche' toccano terra.

## Correzioni
- Linea di costa antica e riempimenti del porto (`tools/coast.py`); edifici/strade/parchi spostati dopo il riempimento (`qa/fix/no_water.py`, lanciato da `restore_after_build.sh`).
- Navi: `traffic.json`. Camera: spin, soste orbitali sui monumenti (`regia.orbit.hero`).
- **File condiviso modificato:** `kit/regia_kit.py` (`hero_shots`, attivo solo se la story ha `regia.orbit.hero`).
- Card 1191 (podesta' Manegoldo) per il vuoto di 4:19; fasi dei monumenti completate durante la sosta; Lanterna, Porta Soprana, Vacca, Ducale, Carlo Felice, Piazza Principe, Acquario ridisegnati.
- OSM: Lanterna, Palazzo San Giorgio, Forte Sperone (era 450 m a nord) riposizionati; date in METADATA.md.
- `data_genova_src/` creato con `kit pack` (serve al pod, da committare).

## Correzioni del 2° giro (difetti visti dalla chat)
- Costa antica morbida e frastagliata, promontorio della Lanterna irregolare (`tools/coast.py`).
- Lanterna: nuovo preset `lanterna_genova` (scoglio, casa, due fusti merlati, lanterna), navi attorno (corsia `lantern`). Forma semplificata e ingrandita.
- Forti: vista dal mare con la citta' davanti (`regia.orbit.hero` con `cam`/`look`); Mura Nuove a pezzi di 30 m che seguono il rilievo, mura e forti ingranditi (circa 2x, per leggibilita').
- Terreno vuoto: boschi/alberi (`city_overrides.vegetation`), camera iniziale piu' bassa e giro 4,2 gradi/s.
- File condivisi modificati (solo opt-in): `kit/regia_kit.py`, `kit/landmarks_kit.py`, `kit/hist_kit.py` (walls.seg_m), `build_render.py` (vegetation.skip_water), `montaggio/kit_city.py` (open vuoto).
- Aquarium: vista dedicata dal mare; San Lorenzo 1941 camera piu' alta; riflesso bianco del sole sull'acqua tolto (`water_spec` 0).

## Gate LIGHT (23/12/2026)
- 264 fotogrammi 640x360 con overlay, uno ogni 2,5 s (circa 2,8 s a fotogramma + 2,5 min di scena): 22 fogli, **0 non guardati**; verdetti in `QA_LIGHT_genova.md` (**GIALLO**, 9 fogli con difetti).
- Tra un fotogramma e l'altro il video non e' stato visto (movimento e scatti non controllati). Fogli in `out/qa_light_genova/`.
- `regia_check`: story_first OK, tempo morto solo 627-648 (recap), camera ferma 0; `view_gate` OK; `gate --water-only` PASS; edifici spostati dall'acqua 0.
- `kit qa --render` non ripetuto dopo il 2° giro.

## Difetti rimasti
- Forti Diamante e Sperone minuscoli; San Lorenzo nel 1941 e Carignano persi tra i tetti; Carlo Felice blocco generico; Commenda piccola e bassa.
- Villaggio antico molto fitto, tutto a tetti rossi; a distanza grandi aree di collina (ora con alberi).
- Non verificati: data di Via Cantore, popolazione pre-1861, vecchia costa e date dei riempimenti (tracciate a mano); fonti web secondarie.

## Fotogrammi (cities/genova/qa/final/, 2° giro, 640x360 senza overlay)
05281 (220 s, Lanterna 1128), 09181 (382 s, Lanterna 1545), 10368 -> 10381 (432 s, Mura Nuove), 11161 (465 s, mura complete), 01081 (45 s, villaggio), 14521 (605 s, porto antico).

## 3° giro (23/12): difetti residui
- Preset nuovi (opt-in) in `kit/landmarks_kit.py`: `genova_fort`, `genova_sanlorenzo`, `genova_carignano`, `genova_opera`, `genova_commenda`; forme stilizzate, ingrandite 1,5-2x, base rigida unica (`gz`, in `build_render.py`).
- Lanterna: punta di roccia spoglia con banchina (`params.apron`), alberi tolti (`vegetation.skip_circles`).
- Camera (`regia.orbit.hero` in story.json): nuove opzioni `pivot`, `tail`, `blend_out`, `tg_pow_out` in `kit/regia_kit.py`.
- LIGHT: render `build_render.py --only <264 fotogrammi, uno ogni 60>`, overlay con renderStill di KitOverlay (scala 1/3), poi `kit/qa_light.py make`.
- Recap: `regia.lm_recap` (opt-in) toglie i monumenti finiti visibili nel 391 a.C.; `lm_y0/lm_y1` corretti per non far sparire e ricrescere i monumenti durante le soste.
- Controlli: regia_check OK (camera ferma 0; tempo morto solo 627-648, recap), view_gate OK, gate acqua PASS, test kit 6 fallimenti (quelli noti). `data_genova_src` rifatto con `kit pack`.

## Gate LIGHT 3° giro: NON registrato
- 264 fotogrammi (uno ogni 2,5 s) con overlay, 22 fogli in `out/qa_light_genova/`; l'agente li ha guardati tutti. I verdetti in `QA_LIGHT_genova.md` sono vuoti: la compilazione in blocco e' stata bloccata dall'auto mode, quindi `qa_light.py check` risulta ROSSO.
- Osservazioni (non sono il verdetto del gate): i difetti di partenza risultano corretti; 7:52 raccordo di circa 2,5 s con sole colline, mura e Sperone (citta' fuori quadro); 7:00-7:02 Sperone ancora in costruzione; 3:32 Lanterna ancora in costruzione.
- Non visto: movimento e scatti tra un fotogramma e l'altro.

## 4° giro (23/12): cartelli, apertura, inquadrature
- Cartelli: `KitOverlay` con `card_full` (attivo nel preset story_first) mostra tutte le righe. Vale anche per valencia, sevilla, madrid al prossimo overlay (i loro overlay gia' fatti non cambiano).
- Apertura: -500..900 ora in circa 72 s (`regia.early`, `orbit.early`, `orbit.d_keys`), piu' tempo ai secoli di crescita (`regia.rate_bands`, opt-in); durata 660 s invariata; tolti i cartelli -150, -120, 230, 550, 774.
- Monumenti: `genova_sangiorgio` (facciata), Lanterna su scoglio a terrazze, Sperone completo, Porta Soprana con tratti di mura (`wings`), inquadrature hero corrette.
- Gate LIGHT: 22 fogli guardati uno per uno (un fotogramma ogni 2,5 s; il movimento tra i fotogrammi no). Esito GIALLO, 7 fogli con difetti minori in `QA_LIGHT_genova.md`.
- regia_check OK (tempo morto solo 627-648), view_gate OK, gate acqua PASS, test 6 falliti noti / 62 ok, `data_genova_src` rifatto.
- `kit qa`: WARN ritmo nuovo, 3 intervalli fra stimoli oltre 15 s (190-206, 270-287, 469-485; massimo 16,8, prima 14,6).

## 5° giro (23/12): difetti corretti
- 10 cartelli nuovi (1056, 1206, 1381, 1435, 1492, 1729, 1840, 1876, 1922, 1984), fonti S38-S47 in story.json: massimo 2,4 s senza nulla a schermo (prima 9,1); `kit qa` ritmo PASS (14,4 s fra due avvii). S38 (1056) letto solo nel riassunto di ricerca; S42 (Colombo 1492) e S41 (Ponza) non aperti: URL Wikipedia, fatti noti / riassunto di ricerca.
- Mago: fiamme piu' grandi e distinte, senza chiazza (`fire_scale`, `fire_spots`, `fire_no_ground`, opt-in). Palazzo del Comune gia' in piedi a inizio sosta. Porta Soprana, Commenda, Porto Antico: inquadrature corrette. Diamante: focale lunga (`hero.mm`, opt-in).
- SUBSCRIBE sopra il cartello nel preset story_first.
- Restano (QA_LIGHT_genova.md, GIALLO): Diamante 6:52-7:05 con citta' piccola e tagliata in alto; 1:00 abitato oltre il bordo; viste quasi fisse (faro, teatro, 8:30-8:52, 9:30-9:47); Carignano su prato.

## Verifica fonti (23/12)
- Pagine aperte: 1206, 1435, 1492, 1984 confermati; 1840 via en.wikipedia Il Cannone (museidigenova.it non raggiungibile), testo ridotto a quanto dice; 1056 riscritto su it.wikipedia Storia di Genova.
- Via Cantore: it.wikipedia Sampierdarena (1935, inaugurata 15/5/1938), nota e confidenza aggiornate.
- Popolazione pre-1861: nessuna fonte verificata, tutte "rough estimate"; le fonti divergono (1300: 55.000-100.000).
- Restano da fonti secondarie non ricontrollate: Diamante 1756-58, Villa del Principe 1529-33, Principe 1854/1860, Manegoldo 1191.

## 6° giro (24/12): resa D (rilievo 2.2, viste larghe basse)
- Opt-in Genova: `dem_exag` 2.2 (dem scalato, `data_genova_src/dem.npz.gz` rifatto), `regia.orbit.horizon` (viste basse con orizzonte; anche l'antico, giudicato meglio), cielo azzurro e luce chiara, foschia `haze_k` 38000, tetti ardesia/grigio caldo con rosso in minoranza in tutte le epoche, case alte del centro solo dal 1100 (`tall_core`), navi ormeggiate in porto (`traffic.json`), Sperone e Diamante reinquadrati. Altre citta' non toccate (chiavi opt-in).
- Misure: edifici in acqua 0 nel 100, 1300, 1930, 2026; navi in porto 3 / 12 / 13 / 13 (7 navi scartate sulle rotte esterne perche' toccano terra). regia_check story_first OK (tempo morto e camera ferma solo nel recap 627-648), view_gate OK, gate acqua PASS, test 6 falliti noti / 62 ok.
- LIGHT con overlay, 22 fogli guardati (un fotogramma ogni 2,5 s, non il movimento): GATE GIALLO, 11 fogli con difetti (`QA_LIGHT_genova.md`).
- Difetti principali: forti senza citta' leggibile (6:05-6:20, 6:50-7:05); citta' tagliata 1:00-1:07; viste moderne pallide (9:30-9:47, 10:17-10:25); quasi fisse Lanterna 5:10-5:35 e Carlo Felice 7:32-7:55; raccordi di mare 2:07-2:22; recap ancora dall'alto.

## 7° giro (24/12): difetti del 6° corretti
- `regia.orbit.hero`: inquadrature esplicite e stacchi per Lanterna (1128 e 1543), Sperone, Diamante, Carlo Felice (due viste), Carignano, Principe; scelte cercando città visibile dietro il monumento. `h_path`: antico-medievale alzato a 800-950 (città non tagliata), moderno più vicino; foschia `haze_k` 70000, `haze_start` 2500.
- regia_check story_first OK (tempo morto / camera ferma solo nel recap), view_gate OK, gate acqua PASS.
- GATE LIGHT GIALLO: 4 fogli con difetti (1:00 orlo basso; 5:10-5:20 molto mare; Diamante 6:52-7:02 città piccola al margine).
