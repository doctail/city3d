# QA sanfrancisco

Generato da `python -m kit.qa` il 2026-12-29 14:05. Esito complessivo: **WARN**

| Sezione | Esito |
|---|---|
| a) Story e fonti | WARN |
| b) DATA | WARN |
| c) Densita' storica | WARN |
| d) Corridoi vuoti | WARN |
| e) Costo e schedule | WARN |

## a) Story e fonti

- **PASS** chiavi city
- **PASS** 47 fonti
- **PASS** date con fonte
- **WARN** date fuori dall'intervallo del video
  - history.water[0] Yerba Buena Cove, inner fill: 9999; history.water[1] Yerba Buena Cove, outer fill: 9999; history.water[2] Mission Bay fill, north: 9999; history.water[3] Mission Bay fill, south: 9999; history.water[4] Marina fill for the 1915 fair: 9999; history.water[5] Treasure Island: 9999

## b) DATA

- **PASS** cartella DATA
  - data_sanfrancisco
- **PASS** buildings.json
  - 177889 voci
- **PASS** roads.json
  - 16373 voci
- **PASS** hist.json
  - 76599 voci
- **PASS** land.json
  - 63 voci
- **PASS** landmarks.json
  - 769 voci
- **PASS** dem.npz
- **WARN** anni edifici (177889)
  - senza anno 0, anno 0 (segnaposto): 0, dopo 2026: 5, prima di 1849 (compaiono all'inizio): 2, d<=y: 0, ring<3: 0
- **WARN** hist (76599 predecessori)
  - senza y/d 0, d<y 299, nati dopo 2026: 0
- **WARN** anni strade (16373 nastri)
  - senza anno 0, dopo 2026: 4; visibili all'inizio 174, nel 1800 8

## c) Densita' storica

- **PASS** Presidio quadrangle nel 1849
  - 47 edifici vivi (6/ha, copertura 21%) contro 22 (3/ha, copertura 13%) nel 2026: rapporto 2.14
- **WARN** Mission Dolores settlement nel 1849
  - 149 edifici vivi (10/ha, copertura 13%) contro 276 (18/ha, copertura 42%) nel 2026: rapporto 0.54
- **PASS** Yerba Buena village nel 1849
  - 702 edifici vivi (20/ha, copertura 28%) contro 568 (16/ha, copertura 55%) nel 2026: rapporto 1.24

## d) Corridoi vuoti

- **WARN** 1849: 1 aree vuote allungate
  - #1 172x38 m a (37.79602,-122.40737) — corridoi_1849.png
- **WARN** 1849: 4 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #2 333x58 m a (37.76450,-122.42723); #3 310x19 m a (37.79780,-122.40755); #4 302x27 m a (37.79269,-122.40482); #5 263x31 m a (37.79629,-122.40525)
- **WARN** 1900: 80 aree vuote allungate
  - #1 150x34 m a (37.80552,-122.41705); #2 143x20 m a (37.80364,-122.42085); #3 134x19 m a (37.80105,-122.40134); #4 255x48 m a (37.79989,-122.43271); #5 167x36 m a (37.79722,-122.39637); #6 372x55 m a (37.79532,-122.39377) — corridoi_1900.png
- **WARN** 1900: 44 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #81 4905x274 m a (37.77661,-122.41998); #82 2261x123 m a (37.77863,-122.43582); #83 2095x29 m a (37.79467,-122.39902); #84 1873x26 m a (37.75786,-122.41600); #85 1723x39 m a (37.75736,-122.40805)
- **WARN** 1949: 62 aree vuote allungate
  - #1 143x20 m a (37.80364,-122.42085); #2 177x32 m a (37.79924,-122.44771); #3 165x20 m a (37.79781,-122.45703); #4 722x47 m a (37.79523,-122.44712); #5 167x36 m a (37.79722,-122.39637); #6 285x30 m a (37.79537,-122.39414) — corridoi_1949.png
- **WARN** 1950: 59 aree vuote allungate
  - #1 143x20 m a (37.80364,-122.42085); #2 177x32 m a (37.79924,-122.44771); #3 165x20 m a (37.79781,-122.45703); #4 722x47 m a (37.79523,-122.44712); #5 167x36 m a (37.79722,-122.39637); #6 285x30 m a (37.79537,-122.39414) — corridoi_1950.png

## e) Costo e schedule

- **PASS** costo dei cambi (9 s)
  - oggetti citta' 3327, cambi in tutto il video 189073, max in un fotogramma 979 (~12 s), costo dei soli cambi ~0.63 h (budget 1.0 h)
- **WARN** nessuna sosta nello schedule

## Immagini

![corridoi_1849.png](corridoi_1849.png)
![corridoi_1900.png](corridoi_1900.png)
![corridoi_1949.png](corridoi_1949.png)
![corridoi_1950.png](corridoi_1950.png)
