Fotogrammi veri 640x360 (bpy CPU, 8 campioni) della schedule `../long/schedule_long.json`.
`foglio_epoche_1-4`: rewind, primi 20 s, epoche 860-2026. In `foglio_epoche_2` i ponti sono a meta' crescita e in posizione vecchia e il Prado ha il tetto vecchio:
lo stato finale di ponti, Prado e Atocha e' in `foglio_ponti_prado_atocha` (rifatto con --crop).
Gate: `PYTHONPATH=. python cities/madrid/orbit/qa_regia.py`; `python -m kit qa madrid`; `python -m kit gate madrid --water-only` (0 FAIL, 0 m2).
