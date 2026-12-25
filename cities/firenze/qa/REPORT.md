# QA firenze

Generato da `python -m kit.qa` il 2026-12-25 09:30. Esito complessivo: **WARN**

| Sezione | Esito |
|---|---|
| a) Story e fonti | PASS |
| b) DATA | PASS |
| c) Densita' storica | PASS |
| d) Corridoi vuoti | WARN |
| e) Costo e schedule | WARN |

## a) Story e fonti

- **PASS** chiavi city
- **PASS** 73 fonti
- **PASS** date con fonte

## b) DATA

- **PASS** cartella DATA
  - data_firenze
- **PASS** buildings.json
  - 108790 voci
- **PASS** roads.json
  - 25500 voci
- **PASS** hist.json
  - 20129 voci
- **PASS** land.json
  - 13 voci
- **PASS** landmarks.json
  - 10020 voci
- **PASS** dem.npz
- **PASS** anni edifici (108790)
  - senza anno 0, anno 0 (segnaposto): 0, dopo 2026: 0, prima di -59 (compaiono all'inizio): 0, d<=y: 0, ring<3: 0
- **PASS** hist (20129 predecessori)
  - senza y/d 0, d<y 0, nati dopo 2026: 0
- **PASS** anni strade (25500 nastri)
  - senza anno 0, dopo 2026: 0; visibili all'inizio 326, nel 1800 19236

## c) Densita' storica

- **PASS** Roman Florentia inside the walls nel -59
  - 1035 edifici vivi (56/ha, copertura 62%) contro 1181 (64/ha, copertura 92%) nel 2026: rapporto 0.88
- **PASS** Roman Florentia inside the walls nel 1500
  - 1597 edifici vivi (87/ha, copertura 100%) contro 1181 (64/ha, copertura 92%) nel 2026: rapporto 1.35
- **PASS** Roman Florentia inside the walls nel 1800
  - 1379 edifici vivi (75/ha, copertura 100%) contro 1181 (64/ha, copertura 92%) nel 2026: rapporto 1.17
- **PASS** Roman suburbs nel 1500
  - 3813 edifici vivi (78/ha, copertura 85%) contro 2997 (61/ha, copertura 86%) nel 2026: rapporto 1.27
- **PASS** Roman suburbs nel 1800
  - 3236 edifici vivi (66/ha, copertura 89%) contro 2997 (61/ha, copertura 86%) nel 2026: rapporto 1.08
- **PASS** Early medieval town (Carolingian and 1078 walls) nel 1500
  - 2364 edifici vivi (88/ha, copertura 98%) contro 1804 (67/ha, copertura 98%) nel 2026: rapporto 1.31
- **PASS** Early medieval town (Carolingian and 1078 walls) nel 1800
  - 2012 edifici vivi (75/ha, copertura 103%) contro 1804 (67/ha, copertura 98%) nel 2026: rapporto 1.12
- **PASS** Communal city of 1172-1175 nel 1500
  - 5625 edifici vivi (69/ha, copertura 78%) contro 4462 (55/ha, copertura 81%) nel 2026: rapporto 1.26
- **PASS** Communal city of 1172-1175 nel 1800
  - 4748 edifici vivi (58/ha, copertura 83%) contro 4462 (55/ha, copertura 81%) nel 2026: rapporto 1.06
- **PASS** Oltrarno suburbs nel 1500
  - 1193 edifici vivi (34/ha, copertura 50%) contro 1356 (38/ha, copertura 60%) nel 2026: rapporto 0.88
- **PASS** Oltrarno suburbs nel 1800
  - 1373 edifici vivi (39/ha, copertura 60%) contro 1356 (38/ha, copertura 60%) nel 2026: rapporto 1.01
- **PASS** Arnolfo ring, right bank nel 1500
  - 15482 edifici vivi (50/ha, copertura 54%) contro 10982 (35/ha, copertura 57%) nel 2026: rapporto 1.41
- **PASS** Arnolfo ring, right bank nel 1800
  - 13688 edifici vivi (44/ha, copertura 56%) contro 10982 (35/ha, copertura 57%) nel 2026: rapporto 1.25
- **PASS** Arnolfo ring, Oltrarno nel 1500
  - 3138 edifici vivi (36/ha, copertura 37%) contro 3121 (36/ha, copertura 42%) nel 2026: rapporto 1.01
- **PASS** Arnolfo ring, Oltrarno nel 1800
  - 3276 edifici vivi (37/ha, copertura 41%) contro 3121 (36/ha, copertura 42%) nel 2026: rapporto 1.05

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

- **PASS** costo dei cambi (3 s)
  - oggetti citta' 2366, cambi in tutto il video 70553, max in un fotogramma 1644 (~20 s), costo dei soli cambi ~0.24 h (budget 1.0 h)
- **WARN** ritmo: nessun vuoto > 15 s senza stimolo nuovo
  - vuoto massimo 15.0 s (49-64 s); 1 oltre 15 s: 49-64
- **PASS** ritmo: anni/s per minuto
  - 0:00  4.22 | 1:00 10.98 | 2:00  4.64 | 3:00  2.75 | 4:00  1.37 | 5:00  1.67 | 6:00  1.54 | 7:00  1.61 | 8:00  3.55 | 9:00  1.45 | 10:00  0.98
- **PASS** 10 soste ben formate
- **PASS** soste ordinate e non sovrapposte
- **PASS** didascalie "Titolo (data)"
- **PASS** soste e cartelli sugli anni della story (0,01)
- **PASS** evento forte entro 45 s
  - primo a 34.2 s

## Immagini

![corridoi_-59.png](corridoi_-59.png)
![corridoi_41.png](corridoi_41.png)
![corridoi_1800.png](corridoi_1800.png)
![corridoi_1900.png](corridoi_1900.png)
![corridoi_1950.png](corridoi_1950.png)
