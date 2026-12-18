# QA rotterdam

Generato da `python -m kit.qa` il 2026-12-18 09:20. Esito complessivo: **WARN**

| Sezione | Esito |
|---|---|
| a) Story e fonti | PASS |
| b) DATA | WARN |
| c) Densita' storica | WARN |
| d) Corridoi vuoti | WARN |
| e) Costo e schedule | WARN |

## a) Story e fonti

- **PASS** chiavi city
- **PASS** 32 fonti
- **PASS** date con fonte

## b) DATA

- **PASS** cartella DATA
  - data_rotterdam
- **PASS** buildings.json
  - 268466 voci
- **PASS** roads.json
  - 185018 voci
- **PASS** hist.json
  - 264990 voci
- **PASS** land.json
  - 1004 voci
- **PASS** landmarks.json
  - 937 voci
- **WARN** dem.npz
  - manca: citta' piatta
- **PASS** anni edifici (268466)
  - senza anno 0, anno 0 (segnaposto): 0, dopo 2026: 0, prima di 1340 (compaiono all'inizio): 4, d<=y: 0, ring<3: 0
- **WARN** hist (264990 predecessori)
  - senza y/d 0, d<y 10, nati dopo 2026: 0
- **PASS** anni strade (185018 nastri)
  - senza anno 0, dopo 2026: 0; visibili all'inizio 90, nel 1800 9998

## c) Densita' storica

- **WARN** Rotte dam core nel 1340
  - 52 edifici vivi (12/ha, copertura 9%) contro 69 (16/ha, copertura 26%) nel 2026: rapporto 0.75
- **WARN** Rotte dam core nel 1500
  - 50 edifici vivi (11/ha, copertura 9%) contro 69 (16/ha, copertura 26%) nel 2026: rapporto 0.72
- **WARN** Rotte dam core nel 1800
  - 54 edifici vivi (12/ha, copertura 10%) contro 69 (16/ha, copertura 26%) nel 2026: rapporto 0.78
- **PASS** Schiedam nel 1340
  - 173 edifici vivi (33/ha, copertura 26%) contro 237 (46/ha, copertura 49%) nel 2026: rapporto 0.73
- **PASS** Schiedam nel 1500
  - 336 edifici vivi (65/ha, copertura 47%) contro 237 (46/ha, copertura 49%) nel 2026: rapporto 1.42
- **PASS** Schiedam nel 1800
  - 307 edifici vivi (59/ha, copertura 47%) contro 237 (46/ha, copertura 49%) nel 2026: rapporto 1.30
- **PASS** Delfshaven nel 1500
  - 236 edifici vivi (34/ha, copertura 32%) contro 253 (37/ha, copertura 35%) nel 2026: rapporto 0.93
- **PASS** Delfshaven nel 1800
  - 264 edifici vivi (38/ha, copertura 35%) contro 253 (37/ha, copertura 35%) nel 2026: rapporto 1.04
- **PASS** Overschie nel 1800
  - 707 edifici vivi (14/ha, copertura 10%) contro 926 (19/ha, copertura 16%) nel 2026: rapporto 0.76
- **PASS** Charlois nel 1800
  - 1086 edifici vivi (25/ha, copertura 23%) contro 966 (22/ha, copertura 24%) nel 2026: rapporto 1.12

## d) Corridoi vuoti

- **PASS** 1340: nessun corridoio vuoto
  - corridoi_1340.png
- **PASS** 1440: nessun corridoio vuoto
  - corridoi_1440.png
- **PASS** 1800: nessun corridoio vuoto
  - corridoi_1800.png
- **WARN** 1900: 1 aree vuote allungate
  - #1 161x19 m a (51.94021,4.43330) — corridoi_1900.png
- **PASS** 1950: nessun corridoio vuoto
  - corridoi_1950.png

## e) Costo e schedule

- **PASS** costo dei cambi (7 s)
  - oggetti citta' 3505, cambi in tutto il video 136680, max in un fotogramma 1325 (~16 s), costo dei soli cambi ~0.46 h (budget 1.0 h)
- **WARN** durata diversa dalla story
  - 326.6 contro 700
- **WARN** nessuna sosta nello schedule

## Immagini

![corridoi_1340.png](corridoi_1340.png)
![corridoi_1440.png](corridoi_1440.png)
![corridoi_1800.png](corridoi_1800.png)
![corridoi_1900.png](corridoi_1900.png)
![corridoi_1950.png](corridoi_1950.png)
