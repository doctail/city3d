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
