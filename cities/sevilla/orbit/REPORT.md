# Siviglia Long, camera alta (Timelapse Cities): GO pod pronto, pod non lanciato

**kit.view_gate OK** (giorno e notte), dopo il merge di origin/main. GO: `GO_POD_LONG.md` (commit 6c5880b).

## Cosa c'e'
- 585 s, 14040 fotogrammi, notte da 570 s. Schedule: `long/schedule_long.json`, `_night`, `piano_step6.json`.
- Rigenera: `export PYTHONPATH=.; /home/user/bl/bin/python cities/sevilla/orbit/make_orbit.py`.
- Difetti corretti: piazza dell'Encarnacion libera (`qa/fix/water_fix.py`), alluvioni 1961/1963 visibili (sagome schematiche in `story.history.floods`), niente campi vuoti su Maestranza e Plaza de Espana, canale della Cartuja in campo, rewind con prima sosta a 9,8 s, notte piu' chiara.
- Modelli Sketchfab (Giralda, Torre del Oro) con attribuzioni CC BY in metadata_sevilla.md.
- Montaggio: years/eventi/labels/labs rifatti su questa regia; audio a playlist copre 585 s.

## QA
- `qa/schedule_check.py`: nessun tratto >10 s senza scheda/sosta/zoom, anno mai indietro.
- `kit.regia_check` (soglie per story_first): sulla schedule orbit camera lenta in 7 tratti; sullo schedule drone in radice tempo morto 453-498 s e camera ferma in 6 tratti.
- Case dentro monumenti e corpi grandi: 0 (`qa/fix/overlap_fix.py ... --check`).
- Edifici sull'acqua: 0 per ogni anno (`qa/water_count.py`, anche da clone pulito).
- Fogli `qa/sheet_00..18.jpg` (ogni 2,5 s) rifatti su clone pulito; `sheet_night.jpg`; foglio proprietario `qa/proprietario.jpg`.

## Aperto
- Tempo pod non misurato (stima 2,5 h, alta 4,7 h se PAR=3 non aiuta).
- Overlay completo, LIGHT e gate `kit/qa_light.py`: dopo il render.
- Commit di render solo sul branch, non su main.
- es.hispanopedia.com non raggiungibile dalla rete della sessione: dato dei 552 ha letto solo da estratti di ricerca.
