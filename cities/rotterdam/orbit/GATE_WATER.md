# Controllo R16 monumenti su acqua (18/12/2026)
Comando: `python3 -m kit gate rotterdam --water-only` (kit/monument_water.py, dati locali `data_rotterdam/`, land_close da city_rotterdam.json) -> **PASS**, 0 FAIL su 511 campioni anno-monumento (12 monumenti; `erasmusbrug` e `hef` esclusi dal gate perche' `water_ok: true`, ponti).

| landmark | anno | impronta m2 | su acqua m2 | % | esito |
|---|---|---|---|---|---|
| Maastoren | 2006.8 | 3346 | 19 | 0.6 | PASS |
| Maastoren | 2007.17-2007.18 (3 campioni) | 3351 | 19 | 0.6 | PASS |
| Maastoren | 2007.19-2026 (31 campioni) | 3351 | 20 | 0.6 | PASS |

Gli altri 476 campioni: 0 m2 su acqua (elenco: `python3 -m kit.monument_water rotterdam --out DIR` -> monument_water.csv).

Correzione: la prima esecuzione dava WARN (Maastoren 122 m2, 3.7%: impronta sul bordo della banchina). Il modello `models/maastoren.json` e' stato spostato di (+1.5, -2.0) m (campo `shift_xy`; `at`/`at_xy` aggiornati, nota nel JSON): 2.5 m, minimo trovato su una griglia da 0.5 m; il gate non e' stato toccato. Se `tools/rotterdam_profiles.py maastoren` rigenera il modello, riapplicare lo spostamento.
