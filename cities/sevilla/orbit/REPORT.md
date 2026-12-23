# Siviglia Long, camera alta, regole story_first (23/12)

kit.view_gate OK, kit.regia_check story_first OK (con `--schedule`). GO: `GO_POD_LONG.md`, pod non lanciato.

## Cosa c'e'
- 660 s, 15.840 fotogrammi, parte dal 1248, niente notte, recap 20 s (627,5-647,5 s). 70 cartelli, 26 con kind umano. Schedule: `long/schedule_long.json`, `piano_step6.json`.
- Titolo: "Seville: The City That Moved Its River (1248-2026)" (ES in metadata_sevilla.md).
- Fatti nuovi: S70-S97 in `cities/sevilla/story.json` (citazioni controllate sul testo Wikipedia EN/ES). Leggende e tradizioni dette come tali.
- Tetti: opt-in `style.roof_mix` (terrazze piane, tono per isolato, cortili), muri piu' bianchi. Confronto: `qa/tetti_prima_dopo.jpg`. Senza la chiave le altre citta' sono invariate.
- Opt-in `lm_recap` nello schedule: nel recap i monumenti rinascono con la citta'.
- Rigenera: `export PYTHONPATH=.; python cities/sevilla/orbit/make_orbit.py`.

## Controlli
- regia_check senza `--schedule` legge `schedule_sevilla.json` (drone, obsoleto) e resta rosso.
- Sullo schedule del pod, soglie vecchie di regia_check: "camera ferma" in 7 tratti (il giro e' lento); `qa/schedule_check.py`: 0.
- Edifici sull'acqua 0 per anno, overlap_fix --check 0 (dati preparati come sul pod).
- Fogli `qa/sheet_00..21.jpg` ogni 2,5 s (480x270, senza overlay), foglio `qa/proprietario.jpg`.

## Aperto
- Tempo pod non misurato. Overlay, LIGHT e `kit/qa_light.py` dopo il render.
- Commit di render solo sul branch.
