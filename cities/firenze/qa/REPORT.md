# QA firenze

Generato da `python -m kit.qa` il 2026-12-24 20:43. Esito complessivo: **WARN**

| Sezione | Esito |
|---|---|
| a) Story e fonti | PASS |
| b) DATA | PASS |
| c) Densita' storica | PASS |
| d) Corridoi vuoti | WARN |
| e) Costo e schedule | WARN |

## a) Story e fonti

- **PASS** chiavi city
- **PASS** 72 fonti
- **PASS** date con fonte

## b) DATA

- **PASS** cartella DATA
  - data_firenze
- **PASS** buildings.json
  - 108790 voci
- **PASS** roads.json
  - 25500 voci
- **PASS** hist.json
  - 20001 voci
- **PASS** land.json
  - 13 voci
- **PASS** landmarks.json
  - 8392 voci
- **PASS** dem.npz
- **PASS** anni edifici (108790)
  - senza anno 0, anno 0 (segnaposto): 0, dopo 2026: 0, prima di -59 (compaiono all'inizio): 0, d<=y: 0, ring<3: 0
- **PASS** hist (20001 predecessori)
  - senza y/d 0, d<y 0, nati dopo 2026: 0
- **PASS** anni strade (25500 nastri)
  - senza anno 0, dopo 2026: 0; visibili all'inizio 326, nel 1800 19236

## c) Densita' storica

- **PASS** Roman Florentia inside the walls nel -59
  - 994 edifici vivi (54/ha, copertura 61%) contro 1204 (65/ha, copertura 96%) nel 2026: rapporto 0.83
- **PASS** Roman Florentia inside the walls nel 1500
  - 1521 edifici vivi (83/ha, copertura 96%) contro 1204 (65/ha, copertura 96%) nel 2026: rapporto 1.26
- **PASS** Roman Florentia inside the walls nel 1800
  - 1354 edifici vivi (74/ha, copertura 98%) contro 1204 (65/ha, copertura 96%) nel 2026: rapporto 1.12
- **PASS** Roman suburbs nel 1500
  - 3700 edifici vivi (76/ha, copertura 83%) contro 3021 (62/ha, copertura 88%) nel 2026: rapporto 1.22
- **PASS** Roman suburbs nel 1800
  - 3212 edifici vivi (66/ha, copertura 89%) contro 3021 (62/ha, copertura 88%) nel 2026: rapporto 1.06
- **PASS** Early medieval town (Carolingian and 1078 walls) nel 1500
  - 2258 edifici vivi (84/ha, copertura 95%) contro 1828 (68/ha, copertura 101%) nel 2026: rapporto 1.24
- **PASS** Early medieval town (Carolingian and 1078 walls) nel 1800
  - 1988 edifici vivi (74/ha, copertura 102%) contro 1828 (68/ha, copertura 101%) nel 2026: rapporto 1.09
- **PASS** Communal city of 1172-1175 nel 1500
  - 5487 edifici vivi (67/ha, copertura 77%) contro 4455 (55/ha, copertura 81%) nel 2026: rapporto 1.23
- **PASS** Communal city of 1172-1175 nel 1800
  - 4693 edifici vivi (57/ha, copertura 82%) contro 4455 (55/ha, copertura 81%) nel 2026: rapporto 1.05
- **PASS** Oltrarno suburbs nel 1500
  - 1240 edifici vivi (35/ha, copertura 54%) contro 986 (28/ha, copertura 59%) nel 2026: rapporto 1.26
- **PASS** Oltrarno suburbs nel 1800
  - 1029 edifici vivi (29/ha, copertura 58%) contro 986 (28/ha, copertura 59%) nel 2026: rapporto 1.04
- **PASS** Arnolfo ring, right bank nel 1500
  - 15334 edifici vivi (49/ha, copertura 54%) contro 10835 (35/ha, copertura 57%) nel 2026: rapporto 1.42
- **PASS** Arnolfo ring, right bank nel 1800
  - 13558 edifici vivi (44/ha, copertura 55%) contro 10835 (35/ha, copertura 57%) nel 2026: rapporto 1.25
- **PASS** Arnolfo ring, Oltrarno nel 1500
  - 3193 edifici vivi (36/ha, copertura 39%) contro 2753 (31/ha, copertura 41%) nel 2026: rapporto 1.16
- **PASS** Arnolfo ring, Oltrarno nel 1800
  - 2934 edifici vivi (34/ha, copertura 41%) contro 2753 (31/ha, copertura 41%) nel 2026: rapporto 1.07

## d) Corridoi vuoti

- **PASS** -59: nessun corridoio vuoto
  - corridoi_-59.png
- **PASS** 41: nessun corridoio vuoto
  - corridoi_41.png
- **WARN** 1800: 12 aree vuote allungate
  - #1 137x34 m a (43.78165,11.25756); #2 131x30 m a (43.78093,11.25064); #3 133x27 m a (43.78022,11.24816); #4 131x16 m a (43.77668,11.24927); #5 147x22 m a (43.77403,11.24987); #6 309x31 m a (43.77327,11.24144) — corridoi_1800.png
- **WARN** 1800: 5 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #13 1041x33 m a (43.78017,11.25316); #14 551x38 m a (43.76922,11.27017); #15 297x43 m a (43.77572,11.24905); #16 276x27 m a (43.77356,11.24166); #17 260x23 m a (43.77991,11.25375)
- **WARN** 1900: 13 aree vuote allungate
  - #1 132x32 m a (43.78165,11.25751); #2 178x14 m a (43.78055,11.24659); #3 131x30 m a (43.78093,11.25064); #4 146x22 m a (43.77843,11.24557); #5 131x16 m a (43.77668,11.24927); #6 147x22 m a (43.77403,11.24987) — corridoi_1900.png
- **WARN** 1900: 5 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #14 1073x35 m a (43.78017,11.25271); #15 561x38 m a (43.76929,11.27017); #16 297x43 m a (43.77572,11.24905); #17 282x27 m a (43.77358,11.24161); #18 261x23 m a (43.77991,11.25375)
- **WARN** 1950: 14 aree vuote allungate
  - #1 132x32 m a (43.78165,11.25751); #2 178x14 m a (43.78055,11.24659); #3 131x30 m a (43.78093,11.25064); #4 146x22 m a (43.77843,11.24557); #5 131x16 m a (43.77668,11.24927); #6 147x22 m a (43.77403,11.24987) — corridoi_1950.png

## e) Costo e schedule

- **PASS** costo dei cambi (6 s)
  - oggetti citta' 2365, cambi in tutto il video 71143, max in un fotogramma 1643 (~20 s), costo dei soli cambi ~0.24 h (budget 1.0 h)
- **WARN** ritmo: nessun vuoto > 15 s senza stimolo nuovo
  - vuoto massimo 15.0 s (500-515 s); 1 oltre 15 s: 500-515
- **PASS** ritmo: anni/s per minuto
  - 0:00  4.45 | 1:00 10.77 | 2:00  5.07 | 3:00  2.29 | 4:00  1.37 | 5:00  1.67 | 6:00  1.53 | 7:00  1.57 | 8:00  3.53 | 9:00  1.52 | 10:00  0.98
- **PASS** 10 soste ben formate
- **PASS** soste ordinate e non sovrapposte
- **PASS** didascalie "Titolo (data)"
- **PASS** soste e cartelli sugli anni della story (0,01)
- **PASS** evento forte entro 45 s
  - primo a 35.1 s

## Immagini

![corridoi_-59.png](corridoi_-59.png)
![corridoi_41.png](corridoi_41.png)
![corridoi_1800.png](corridoi_1800.png)
![corridoi_1900.png](corridoi_1900.png)
![corridoi_1950.png](corridoi_1950.png)
