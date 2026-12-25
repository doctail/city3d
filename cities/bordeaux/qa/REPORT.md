# QA bordeaux

Generato da `python -m kit.qa` il 2026-12-25 07:53. Esito complessivo: **FAIL**

| Sezione | Esito |
|---|---|
| a) Story e fonti | PASS |
| b) DATA | FAIL |
| e) Costo e schedule | FAIL |

## a) Story e fonti

- **PASS** chiavi city
- **PASS** 49 fonti
- **PASS** date con fonte

## b) DATA

- **FAIL** cartella DATA assente
  - /home/user/city3d/data_bordeaux

## e) Costo e schedule

- **FAIL** city_bordeaux.json mancante
  - python -m kit.city_json <slug>
- **FAIL** schedule_bordeaux.json mancante
  - lancia la regia (python -m kit build)
