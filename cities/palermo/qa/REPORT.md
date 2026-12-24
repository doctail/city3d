# QA palermo

Generato da `python -m kit.qa` il 2026-12-24 12:54. Esito complessivo: **WARN**

| Sezione | Esito |
|---|---|
| a) Story e fonti | WARN |
| b) DATA | PASS |
| c) Densita' storica | PASS |
| d) Corridoi vuoti | WARN |
| e) Costo e schedule | PASS |

## a) Story e fonti

- **PASS** chiavi city
- **PASS** 35 fonti
- **PASS** date con fonte
- **WARN** date fuori dall'intervallo del video
  - history.water[0] Inner harbor filled in 1591: 9999; history.water[1] Modern piers 1: 9999; history.water[2] Modern piers 2: 9999; history.water[3] Modern piers 3: 9999; history.water[4] Modern piers 4: 9999; history.water[5] Modern piers 5: 9999; history.water[6] Modern piers 6: 9999; history.water[7] Modern piers 7: 9999

## b) DATA

- **PASS** cartella DATA
  - data_palermo
- **PASS** buildings.json
  - 85201 voci
- **PASS** roads.json
  - 15763 voci
- **PASS** hist.json
  - 9267 voci
- **PASS** land.json
  - 19 voci
- **PASS** landmarks.json
  - 847 voci
- **PASS** dem.npz
- **PASS** anni edifici (85201)
  - senza anno 0, anno 0 (segnaposto): 0, dopo 2026: 0, prima di -734 (compaiono all'inizio): 0, d<=y: 0, ring<3: 0
- **PASS** hist (9267 predecessori)
  - senza y/d 0, d<y 0, nati dopo 2026: 0
- **PASS** anni strade (15763 nastri)
  - senza anno 0, dopo 2026: 0; visibili all'inizio 59, nel 1800 3832

## c) Densita' storica

- **PASS** Paleapolis nel -734
  - 691 edifici vivi (32/ha, copertura 35%) contro 340 (16/ha, copertura 45%) nel 2026: rapporto 2.03
- **PASS** Paleapolis nel 1500
  - 732 edifici vivi (34/ha, copertura 46%) contro 340 (16/ha, copertura 45%) nel 2026: rapporto 2.15
- **PASS** Paleapolis nel 1800
  - 680 edifici vivi (32/ha, copertura 47%) contro 340 (16/ha, copertura 45%) nel 2026: rapporto 2.00
- **PASS** Neapolis nel 1500
  - 1386 edifici vivi (48/ha, copertura 54%) contro 755 (26/ha, copertura 61%) nel 2026: rapporto 1.84
- **PASS** Neapolis nel 1800
  - 1091 edifici vivi (37/ha, copertura 59%) contro 755 (26/ha, copertura 61%) nel 2026: rapporto 1.45
- **PASS** Kalsa nel 1500
  - 1230 edifici vivi (44/ha, copertura 49%) contro 564 (20/ha, copertura 51%) nel 2026: rapporto 2.18
- **PASS** Kalsa nel 1800
  - 963 edifici vivi (34/ha, copertura 50%) contro 564 (20/ha, copertura 51%) nel 2026: rapporto 1.71
- **PASS** Arab suburbs 1 nel 1500
  - 8321 edifici vivi (41/ha, copertura 48%) contro 4176 (20/ha, copertura 54%) nel 2026: rapporto 1.99
- **PASS** Arab suburbs 1 nel 1800
  - 7174 edifici vivi (35/ha, copertura 51%) contro 4176 (20/ha, copertura 54%) nel 2026: rapporto 1.72
- **PASS** Monreale nel 1500
  - 329 edifici vivi (14/ha, copertura 15%) contro 49 (2/ha, copertura 17%) nel 2026: rapporto 6.71
- **PASS** Monreale nel 1800
  - 329 edifici vivi (14/ha, copertura 15%) contro 49 (2/ha, copertura 17%) nel 2026: rapporto 6.71

## d) Corridoi vuoti

- **WARN** -734: 1 aree vuote allungate
  - #1 275x64 m a (38.11375,13.35372) — corridoi_-734.png
- **WARN** -734: 1 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #2 274x26 m a (38.11203,13.35461)
- **WARN** -634: 1 aree vuote allungate
  - #1 275x64 m a (38.11375,13.35372) — corridoi_-634.png
- **WARN** -634: 1 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #2 274x26 m a (38.11203,13.35461)
- **WARN** 1800: 2 aree vuote allungate
  - #1 125x28 m a (38.12055,13.35781); #2 121x21 m a (38.08297,13.29001) — corridoi_1800.png
- **WARN** 1800: 6 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #3 325x55 m a (38.08272,13.29081); #4 278x27 m a (38.11192,13.35466); #5 278x19 m a (38.11409,13.36923); #6 250x27 m a (38.11789,13.36875); #7 246x24 m a (38.11040,13.36804)
- **WARN** 1900: 3 aree vuote allungate
  - #1 124x29 m a (38.12055,13.35781); #2 276x65 m a (38.11379,13.35372); #3 121x21 m a (38.08297,13.29001) — corridoi_1900.png
- **WARN** 1900: 6 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #4 325x55 m a (38.08272,13.29081); #5 278x19 m a (38.11409,13.36923); #6 275x27 m a (38.11190,13.35466); #7 256x25 m a (38.11037,13.36808); #8 246x28 m a (38.11786,13.36875)
- **WARN** 1950: 3 aree vuote allungate
  - #1 124x29 m a (38.12055,13.35781); #2 278x64 m a (38.11379,13.35372); #3 121x21 m a (38.08297,13.29001) — corridoi_1950.png

## e) Costo e schedule

- **PASS** costo dei cambi (2 s)
  - oggetti citta' 1036, cambi in tutto il video 34432, max in un fotogramma 511 (~6 s), costo dei soli cambi ~0.11 h (budget 1.0 h)
- **PASS** ritmo: nessun vuoto > 15 s senza stimolo nuovo
  - vuoto massimo 14.4 s (288-302 s)
- **PASS** ritmo: anni/s per minuto
  - 0:00  7.63 | 1:00 10.29 | 2:00  9.92 | 3:00  3.62 | 4:00  1.31 | 5:00  5.81 | 6:00  1.50 | 7:00  3.38 | 8:00  0.53 | 9:00  1.25 | 10:00  0.75
- **PASS** 9 soste ben formate
- **PASS** soste ordinate e non sovrapposte
- **PASS** didascalie "Titolo (data)"
- **PASS** soste e cartelli sugli anni della story (0,01)
- **PASS** evento forte entro 45 s
  - primo a 25.2 s

## Immagini

![corridoi_-734.png](corridoi_-734.png)
![corridoi_-634.png](corridoi_-634.png)
![corridoi_1800.png](corridoi_1800.png)
![corridoi_1900.png](corridoi_1900.png)
![corridoi_1950.png](corridoi_1950.png)
