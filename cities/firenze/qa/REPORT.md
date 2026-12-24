# QA firenze

Generato da `python -m kit.qa` il 2026-12-24 10:34. Esito complessivo: **WARN**

| Sezione | Esito |
|---|---|
| a) Story e fonti | PASS |
| b) DATA | PASS |
| c) Densita' storica | PASS |
| d) Corridoi vuoti | WARN |
| e) Costo e schedule | WARN |

## a) Story e fonti

- **PASS** chiavi city
- **PASS** 68 fonti
- **PASS** date con fonte

## b) DATA

- **PASS** cartella DATA
  - data_firenze
- **PASS** buildings.json
  - 108790 voci
- **PASS** roads.json
  - 20952 voci
- **PASS** hist.json
  - 20134 voci
- **PASS** land.json
  - 13 voci
- **PASS** landmarks.json
  - 1843 voci
- **PASS** dem.npz
- **PASS** anni edifici (108790)
  - senza anno 0, anno 0 (segnaposto): 0, dopo 2026: 0, prima di -59 (compaiono all'inizio): 0, d<=y: 0, ring<3: 0
- **PASS** hist (20134 predecessori)
  - senza y/d 0, d<y 0, nati dopo 2026: 0
- **PASS** anni strade (20952 nastri)
  - senza anno 0, dopo 2026: 0; visibili all'inizio 176, nel 1800 16015

## c) Densita' storica

- **PASS** Roman Florentia inside the walls nel -59
  - 1001 edifici vivi (54/ha, copertura 61%) contro 455 (25/ha, copertura 78%) nel 2026: rapporto 2.20
- **PASS** Roman Florentia inside the walls nel 1500
  - 783 edifici vivi (43/ha, copertura 78%) contro 455 (25/ha, copertura 78%) nel 2026: rapporto 1.72
- **PASS** Roman Florentia inside the walls nel 1800
  - 623 edifici vivi (34/ha, copertura 80%) contro 455 (25/ha, copertura 78%) nel 2026: rapporto 1.37
- **PASS** Roman suburbs nel 1500
  - 2442 edifici vivi (50/ha, copertura 75%) contro 1731 (35/ha, copertura 78%) nel 2026: rapporto 1.41
- **PASS** Roman suburbs nel 1800
  - 1940 edifici vivi (40/ha, copertura 78%) contro 1731 (35/ha, copertura 78%) nel 2026: rapporto 1.12
- **PASS** Early medieval town (Carolingian and 1078 walls) nel 1500
  - 1212 edifici vivi (45/ha, copertura 79%) contro 771 (29/ha, copertura 80%) nel 2026: rapporto 1.57
- **PASS** Early medieval town (Carolingian and 1078 walls) nel 1800
  - 949 edifici vivi (35/ha, copertura 81%) contro 771 (29/ha, copertura 80%) nel 2026: rapporto 1.23
- **PASS** Communal city of 1172-1175 nel 1500
  - 4171 edifici vivi (51/ha, copertura 73%) contro 3086 (38/ha, copertura 76%) nel 2026: rapporto 1.35
- **PASS** Communal city of 1172-1175 nel 1800
  - 3349 edifici vivi (41/ha, copertura 76%) contro 3086 (38/ha, copertura 76%) nel 2026: rapporto 1.09
- **PASS** Oltrarno suburbs nel 1500
  - 1240 edifici vivi (35/ha, copertura 54%) contro 986 (28/ha, copertura 59%) nel 2026: rapporto 1.26
- **PASS** Oltrarno suburbs nel 1800
  - 1029 edifici vivi (29/ha, copertura 58%) contro 986 (28/ha, copertura 59%) nel 2026: rapporto 1.04
- **PASS** Arnolfo ring, right bank nel 1500
  - 14109 edifici vivi (45/ha, copertura 53%) contro 9427 (30/ha, copertura 56%) nel 2026: rapporto 1.50
- **PASS** Arnolfo ring, right bank nel 1800
  - 12205 edifici vivi (39/ha, copertura 55%) contro 9427 (30/ha, copertura 56%) nel 2026: rapporto 1.29
- **PASS** Arnolfo ring, Oltrarno nel 1500
  - 3088 edifici vivi (35/ha, copertura 40%) contro 2705 (31/ha, copertura 42%) nel 2026: rapporto 1.14
- **PASS** Arnolfo ring, Oltrarno nel 1800
  - 2825 edifici vivi (32/ha, copertura 42%) contro 2705 (31/ha, copertura 42%) nel 2026: rapporto 1.04

## d) Corridoi vuoti

- **PASS** -59: nessun corridoio vuoto
  - corridoi_-59.png
- **PASS** 41: nessun corridoio vuoto
  - corridoi_41.png
- **WARN** 1800: 1 corridoi accettati (FAIL -> WARN)
  - #0 509x96 m a (43.77966,11.24845) — rail yard of Santa Maria Novella station and the avenue beside it: opened after 1848, open ground before (gardens)
- **WARN** 1800: 10 aree vuote allungate
  - #1 137x34 m a (43.78165,11.25756); #2 131x16 m a (43.77668,11.24927); #3 148x21 m a (43.77403,11.24985); #4 309x31 m a (43.77327,11.24144); #5 132x29 m a (43.77194,11.26923); #6 121x20 m a (43.76873,11.27045) — corridoi_1800.png
- **WARN** 1800: 5 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #11 1032x35 m a (43.78017,11.25313); #12 551x38 m a (43.76922,11.27017); #13 298x44 m a (43.77572,11.24905); #14 276x27 m a (43.77356,11.24166); #15 260x23 m a (43.77991,11.25375)
- **WARN** 1900: 13 aree vuote allungate
  - #1 132x32 m a (43.78165,11.25751); #2 392x48 m a (43.78064,11.24930); #3 172x15 m a (43.78053,11.24661); #4 146x22 m a (43.77843,11.24557); #5 131x16 m a (43.77668,11.24927); #6 148x21 m a (43.77403,11.24985) — corridoi_1900.png
- **WARN** 1900: 5 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #14 1063x36 m a (43.78017,11.25273); #15 561x38 m a (43.76929,11.27017); #16 298x44 m a (43.77572,11.24905); #17 282x27 m a (43.77358,11.24161); #18 261x23 m a (43.77991,11.25375)
- **WARN** 1950: 14 aree vuote allungate
  - #1 132x32 m a (43.78165,11.25751); #2 388x56 m a (43.78064,11.24930); #3 172x15 m a (43.78053,11.24661); #4 146x22 m a (43.77843,11.24557); #5 131x16 m a (43.77668,11.24927); #6 148x21 m a (43.77403,11.24985) — corridoi_1950.png

## e) Costo e schedule

- **PASS** costo dei cambi (7 s)
  - oggetti citta' 2487, cambi in tutto il video 78006, max in un fotogramma 1571 (~19 s), costo dei soli cambi ~0.26 h (budget 1.0 h)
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
