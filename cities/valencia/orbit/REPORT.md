# Valencia Long, story_first (23/12/2026): nessun GO scritto

**view_gate OK** su `schedule_valencia.json` (= `long/schedule_long.json`) con dati completi (hist + filtro valencia); regia_check story_first OK; qa_regia VERDE; gate LIGHT con overlay: esito in QA_LIGHT_valencia.md; acqua 0 FAIL; edifici sull'acqua 0 (18 anni campione).

## Regia
660 s, 15.840 fotogrammi, si parte dal 1238, niente notte, recap 627-647 s. 74 voci, titolo "Valencia Moved Its River". Fonti S60-S76 lette solo nei riassunti di ricerca.

## Rifare
`python3 hist_valencia.py <data> && python3 tools/valencia_hist_filter.py <data> && PYTHONPATH=. python3 cities/valencia/orbit/make_orbit.py <data>`, poi copiare `long/schedule_long.json` in `schedule_valencia.json`. Montaggio: `make_montaggio.py`.
Monumenti: `data_valencia_src/landmarks.json.gz` rigenerato (il pod usa quello).

## Correzioni del gate LIGHT (23/12)
Inquadrature scritte per tempo in fondo a `make_orbit.py` (blocco c): primi 30 s in movimento, Porta di Ferro da vicino (modello arricchito in `tools/valencia_profiles.py`), Hemisferic fermo per la sua scheda, piazza del convento prima del mare, alluvione tenuta nella scheda del 1961 e poi Plan Sur con il nuovo alveo in quadro.
Gate LIGHT: VERDE (22 fogli, uno ogni 2,5 s).

## Secondo giro: Plan Sur e primi 20 s
- Edifici "spariti" nella vista larga: nel render non c'è culling né LOD né foschia sugli edifici (tutti i 38.235 caricati). È il dato: nel 1961 sono nati 17.434 edifici catastali + 4.125 predecessori (il catasto ha l'anno dell'edificio attuale; il demolito è coperto solo in parte da hist), e verso sud c'era davvero huerta. Alla distanza di prima (5,9 km da sud) si vedeva quasi solo la parte rada.
- Plan Sur: camera su centro + nuovo alveo (5,5 km, az -45→-65); cantiere che avanza a 14 tratti 1964-68,9 (`tools/valencia_plansur.py`, scrive in story.json history.water: argini ocra, scavo scuro), acqua dal 22/12/1969; vecchio letto asciutto 1970-85 in ghiaia (`drybed` in build_render.py).
- Primi 20 s: città con il Turia in quadro; qa_regia (d) conta solo il mare (x > 3 km), non il fiume.

## Note
- L'overlay mostra solo la prima riga di ogni card: la prima riga deve reggere da sola.
- Piena 1957: `flood_rough` 0.9 in city_valencia.json toglie i riflessi bianchi (default 0.25 invariato per le altre città).
- LIGHT: `out/light_valencia/` (non in git), 1 fotogramma/s, overlay a metà risoluzione, senza audio.
- `kit.regia_check` stampa ancora tratti "camera ferma" (soglie 150/300 m in 8 s, tarate sul drone): il giro qui è 0,9 gradi/s; qa_regia (b, in azimut) non ne trova.
- Il "tempo morto" 627-648 è il recap.
- Fuori da questo giro: copertine, Short, audio (mp3 non nel repo), tempo per fotogramma sul pod non misurato.
