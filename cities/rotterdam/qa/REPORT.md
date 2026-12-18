# QA rotterdam

Generato da `python -m kit.qa` il 2026-12-18 08:59. Esito complessivo: **FAIL**

| Sezione | Esito |
|---|---|
| a) Story e fonti | PASS |
| b) DATA | WARN |
| c) Densita' storica | FAIL |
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

- **FAIL** Rotte dam core nel 1340
  - 0 edifici vivi (0/ha, copertura 0%) contro 491 (18/ha, copertura 65%) nel 2026: rapporto 0.00
- **WARN** Rotte dam core nel 1500
  - 434 edifici vivi (16/ha, copertura 16%) contro 491 (18/ha, copertura 65%) nel 2026: rapporto 0.88
- **WARN** Rotte dam core nel 1800
  - 824 edifici vivi (30/ha, copertura 31%) contro 491 (18/ha, copertura 65%) nel 2026: rapporto 1.68
- **FAIL** Schiedam nel 1340
  - 174 edifici vivi (2/ha, copertura 1%) contro 3620 (33/ha, copertura 33%) nel 2026: rapporto 0.05
- **WARN** Schiedam nel 1500
  - 2243 edifici vivi (20/ha, copertura 16%) contro 3620 (33/ha, copertura 33%) nel 2026: rapporto 0.62
- **PASS** Schiedam nel 1800
  - 4230 edifici vivi (38/ha, copertura 29%) contro 3620 (33/ha, copertura 33%) nel 2026: rapporto 1.17
- **FAIL** Delfshaven nel 1500
  - 243 edifici vivi (6/ha, copertura 6%) contro 1131 (30/ha, copertura 27%) nel 2026: rapporto 0.21
- **PASS** Delfshaven nel 1800
  - 1216 edifici vivi (32/ha, copertura 27%) contro 1131 (30/ha, copertura 27%) nel 2026: rapporto 1.08
- **PASS** Overschie nel 1800
  - 707 edifici vivi (14/ha, copertura 10%) contro 926 (19/ha, copertura 16%) nel 2026: rapporto 0.76
- **FAIL** Charlois nel 1800
  - 55 edifici vivi (0/ha, copertura 0%) contro 1434 (7/ha, copertura 12%) nel 2026: rapporto 0.04

## d) Corridoi vuoti

- **PASS** 1340: nessun corridoio vuoto
  - corridoi_1340.png
- **WARN** 1440: 1 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #1 304x41 m a (51.92255,4.47884)
- **PASS** 1440: nessun corridoio vuoto
  - corridoi_1440.png
- **WARN** 1800: 2 aree vuote allungate
  - #1 270x32 m a (51.91991,4.47978); #2 128x28 m a (51.92025,4.48103) — corridoi_1800.png
- **WARN** 1800: 3 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #3 482x37 m a (51.92137,4.47884); #4 273x20 m a (51.94261,4.42708); #5 200x26 m a (51.90963,4.45091)
- **WARN** 1900: 3 aree vuote allungate
  - #1 270x32 m a (51.91991,4.47978); #2 128x28 m a (51.92025,4.48103); #3 152x18 m a (51.91918,4.47919) — corridoi_1900.png
- **WARN** 1900: 3 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #4 483x35 m a (51.92137,4.47908); #5 273x20 m a (51.94261,4.42708); #6 200x26 m a (51.90963,4.45091)
- **WARN** 1950: 3 aree vuote allungate
  - #1 133x25 m a (51.92182,4.48021); #2 136x16 m a (51.92168,4.47520); #3 141x27 m a (51.92002,4.47567) — corridoi_1950.png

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
