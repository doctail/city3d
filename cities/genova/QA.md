# Genova: QA locale (23/12/2026). Nessun pod, vidIQ, Nodum; nessun commit.

## Esiti
- `kit build` OK; regia_check: story_first OK, tempo morto solo 627-648 (recap, voluto), camera ferma 0; view_gate OK.
- `kit qa --render`: WARN (date 9999/99999 di comodo; corridoi accettati e aree vuote), vuoto massimo 14,6 s (334-348), render locale PASS.
- `kit gate --water-only`: PASS (monumenti in acqua 0 m2). Edifici in acqua, per anno: 0 (da -500 a 2026). Navi: 46, 7 scartate perche' toccano terra.
- **NON fatto:** gate LIGHT (`kit/qa_light.py`, un foglio ogni 2,5 s con overlay). Guardati solo fotogrammi a campione: gran parte del video non e' stata vista.

## Correzioni
- Linea di costa antica e riempimenti del porto (`tools/coast.py`); edifici/strade/parchi spostati dopo il riempimento (`qa/fix/no_water.py`, lanciato da `restore_after_build.sh`).
- Navi: `traffic.json`. Camera: spin, soste orbitali sui monumenti (`regia.orbit.hero`).
- **File condiviso modificato:** `kit/regia_kit.py` (`hero_shots`, attivo solo se la story ha `regia.orbit.hero`).
- Card 1191 (podesta' Manegoldo) per il vuoto di 4:19; fasi dei monumenti completate durante la sosta; Lanterna, Porta Soprana, Vacca, Ducale, Carlo Felice, Piazza Principe, Acquario ridisegnati.
- OSM: Lanterna, Palazzo San Giorgio, Forte Sperone (era 450 m a nord) riposizionati; date in METADATA.md.
- `data_genova_src/` creato con `kit pack` (serve al pod, da committare).

## Difetti rimasti
- I monumenti crescono durante la sosta: nei primi secondi non sono ancora completi (in `qa/contact.jpg` il Palazzo Ducale 1291 non si vede; a 305 s si).
- Villaggio del -500 molto fitto e tutto a tetti rossi (limite R15, segue la densita' attuale).
- Palazzo San Giorgio e Acquario sono volumi semplici; navi piccole e rade; strade come chiazze chiare vicino al porto.
- Non verificati: data di Via Cantore, popolazione pre-1861, vecchia costa e date dei riempimenti (tracciate a mano); fonti web secondarie.

## Fotogrammi (cities/genova/qa/final/)
00720 (30 s, villaggio), 05832 (243 s, Porta Soprana), 07320 (305 s, Palazzo Ducale), 09240 (385 s, Lanterna e navi), 10368 (432 s, Forte Sperone), 14976 (624 s, porto moderno).
