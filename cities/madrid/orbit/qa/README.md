foglio_1..11: fotogrammi veri 640x360 (bpy CPU, 8 campioni, scena intera) della schedule story_first, in ordine di tempo.
foglio_12..13: fotogrammi rifatti dopo le correzioni (incendio e rudere dell'Alcazar, prima stazione, recap; il 628 s e' precedente alla correzione del recap fisso).
Gate: `python -m kit.regia_check madrid --schedule ../long/schedule_long.json`; `python -m kit.view_gate <schedule> data_madrid`; `PYTHONPATH=. python cities/madrid/orbit/qa_regia.py`; `python -m kit gate madrid --water-only`.
