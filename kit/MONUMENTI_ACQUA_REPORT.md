# Monuments on water: gate check and findings (16/12/2026)

Check: `python3 -m kit gate <slug> --water-only` (also in the full `kit gate`, section 3b of the DOSSIER, `monument_water.csv`). Code: `kit/monument_water.py`, test: `kit/tests/test_monument_water.py`.
Method: footprint of each landmark model alive in the year (+2 m) minus the render's land of that year (land.json closed with `land_close`, minus landphases/reclaim, plus phases active in [from, to) and born reclaim; rock bases are landphases). Samples: part birth/death years, phase/reclaim boundaries, every 50 years. Excluded: bridges, walls, water-coloured pool parts, landmarks with `"water_ok": true`.
FAIL > 5% of the footprint or > 150 m2; WARN 1-5%. Data: `--pod-data` (rebuilt like the pod: gunzip `data_<slug>_src` + `hist_<slug>.py`); Copenhagen measured on local `data_copenhagen`.

| city | result | worst cases (not corrected, as asked) |
|---|---|---|
| marseille | WARN, 0 FAIL (Saint-Jean 0 m2 after cba32ff; without the rock base: FAIL 3167 m2, 18.8%) | King Rene's Tower 14 m2 (3.6%) 1447-1650 |
| nyc | PASS (0 m2, 858 samples) | - |
| lyon | PASS (0 m2, 516 samples) | - |
| pittsburgh | PASS (0 m2, 409 samples) | - |
| roma | PASS (0 m2, 809 samples) | - |
| valencia | **FAIL** | Museu de les Ciencies 9235 m2 (25.1%) from 1999.6; Palau de les Arts 1438 m2 (12.9%) from 1999.1 (487 m2 earlier); Hemisferic 186 m2 (7.2%) 1998.18; Agora 246 m2 (4.6%) 2008.8; Oceanografic 45 m2 WARN |
| copenhagen | **FAIL** | Opera House 2569 m2 (14.8%) from 2004; Royal Playhouse 1006 m2 (12.4%) from 2005 |

Notes: Valencia and Copenhagen hits are modern waterfront/reflecting-pool buildings (City of Arts and Sciences, harbour opera): the cause may be a land polygon that is too coarse or a water body in land.json, not only the model; check with frames before correcting. The rest (sampled years, full per-year numbers) is in the CSV written by `--out DIR`.
