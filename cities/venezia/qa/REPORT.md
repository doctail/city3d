# QA venezia

Generato da `python -m kit.qa` il 2026-12-24 08:21. Esito complessivo: **WARN**

| Sezione | Esito |
|---|---|
| a) Story e fonti | WARN |
| b) DATA | PASS |
| c) Densita' storica | WARN |
| d) Corridoi vuoti | WARN |
| e) Costo e schedule | WARN |

## a) Story e fonti

- **PASS** chiavi city
- **PASS** 64 fonti
- **PASS** date con fonte
- **WARN** date fuori dall'intervallo del video
  - history.water[0] Stazione Marittima port: 9999; history.water[1] Stazione Marittima port: 9999; history.water[2] Stazione Marittima port: 9999; history.water[3] Stazione Marittima port: 9999; history.water[4] Stazione Marittima port: 9999; history.water[5] Sant'Elena reclaimed land: 9999; history.water[6] Sant'Elena reclaimed land: 9999; history.water[7] Sant'Elena reclaimed land: 9999

## b) DATA

- **PASS** cartella DATA
  - data_venezia
- **PASS** buildings.json
  - 38347 voci
- **PASS** roads.json
  - 15496 voci
- **PASS** hist.json
  - 23384 voci
- **PASS** land.json
  - 1152 voci
- **PASS** landmarks.json
  - 3035 voci
- **PASS** dem.npz
- **PASS** anni edifici (38347)
  - senza anno 0, anno 0 (segnaposto): 0, dopo 2026: 0, prima di 900 (compaiono all'inizio): 34, d<=y: 0, ring<3: 0
- **PASS** hist (23384 predecessori)
  - senza y/d 0, d<y 0, nati dopo 2026: 0
- **PASS** anni strade (15496 nastri)
  - senza anno 0, dopo 2026: 0; visibili all'inizio 1149, nel 1800 8377

## c) Densita' storica

- **WARN** Rialto market island nel 900
  - 413 edifici vivi (16/ha, copertura 16%) contro 369 (15/ha, copertura 60%) nel 2026: rapporto 1.12
- **PASS** Rialto market island nel 1500
  - 996 edifici vivi (39/ha, copertura 55%) contro 369 (15/ha, copertura 60%) nel 2026: rapporto 2.70
- **PASS** Rialto market island nel 1800
  - 573 edifici vivi (23/ha, copertura 58%) contro 369 (15/ha, copertura 60%) nel 2026: rapporto 1.55
- **WARN** San Marco nel 900
  - 986 edifici vivi (15/ha, copertura 17%) contro 2191 (34/ha, copertura 64%) nel 2026: rapporto 0.45
- **PASS** San Marco nel 1500
  - 3759 edifici vivi (59/ha, copertura 60%) contro 2191 (34/ha, copertura 64%) nel 2026: rapporto 1.72
- **PASS** San Marco nel 1800
  - 2868 edifici vivi (45/ha, copertura 63%) contro 2191 (34/ha, copertura 64%) nel 2026: rapporto 1.31
- **WARN** Olivolo and Castello east nel 900
  - 581 edifici vivi (8/ha, copertura 10%) contro 219 (3/ha, copertura 22%) nel 2026: rapporto 2.65
- **PASS** Olivolo and Castello east nel 1500
  - 972 edifici vivi (14/ha, copertura 23%) contro 219 (3/ha, copertura 22%) nel 2026: rapporto 4.44
- **PASS** Olivolo and Castello east nel 1800
  - 535 edifici vivi (8/ha, copertura 24%) contro 219 (3/ha, copertura 22%) nel 2026: rapporto 2.44
- **PASS** Castello nel 1500
  - 2670 edifici vivi (29/ha, copertura 41%) contro 991 (11/ha, copertura 44%) nel 2026: rapporto 2.69
- **PASS** Castello nel 1800
  - 1428 edifici vivi (16/ha, copertura 43%) contro 991 (11/ha, copertura 44%) nel 2026: rapporto 1.44
- **PASS** San Polo nel 1500
  - 1329 edifici vivi (40/ha, copertura 55%) contro 403 (12/ha, copertura 59%) nel 2026: rapporto 3.30
- **PASS** San Polo nel 1800
  - 772 edifici vivi (23/ha, copertura 57%) contro 403 (12/ha, copertura 59%) nel 2026: rapporto 1.92
- **PASS** Santa Croce nel 1500
  - 1164 edifici vivi (27/ha, copertura 39%) contro 614 (14/ha, copertura 43%) nel 2026: rapporto 1.90
- **PASS** Santa Croce nel 1800
  - 866 edifici vivi (20/ha, copertura 41%) contro 614 (14/ha, copertura 43%) nel 2026: rapporto 1.41
- **PASS** Dorsoduro nel 1500
  - 2346 edifici vivi (28/ha, copertura 41%) contro 579 (7/ha, copertura 44%) nel 2026: rapporto 4.05
- **PASS** Dorsoduro nel 1800
  - 1037 edifici vivi (13/ha, copertura 43%) contro 579 (7/ha, copertura 44%) nel 2026: rapporto 1.79
- **PASS** Cannaregio south nel 1500
  - 1905 edifici vivi (35/ha, copertura 53%) contro 610 (11/ha, copertura 56%) nel 2026: rapporto 3.12
- **PASS** Cannaregio south nel 1800
  - 1017 edifici vivi (19/ha, copertura 56%) contro 610 (11/ha, copertura 56%) nel 2026: rapporto 1.67
- **PASS** Cannaregio north nel 1500
  - 1201 edifici vivi (25/ha, copertura 34%) contro 466 (10/ha, copertura 38%) nel 2026: rapporto 2.58
- **PASS** Cannaregio north nel 1800
  - 772 edifici vivi (16/ha, copertura 36%) contro 466 (10/ha, copertura 38%) nel 2026: rapporto 1.66
- **PASS** Arsenal quarter nel 1500
  - 254 edifici vivi (12/ha, copertura 25%) contro 68 (3/ha, copertura 26%) nel 2026: rapporto 3.74
- **PASS** Arsenal quarter nel 1800
  - 129 edifici vivi (6/ha, copertura 26%) contro 68 (3/ha, copertura 26%) nel 2026: rapporto 1.90
- **PASS** Giudecca nel 1800
  - 584 edifici vivi (9/ha, copertura 27%) contro 386 (6/ha, copertura 26%) nel 2026: rapporto 1.51
- **PASS** San Giorgio Maggiore nel 1500
  - 89 edifici vivi (6/ha, copertura 16%) contro 39 (3/ha, copertura 22%) nel 2026: rapporto 2.28
- **PASS** San Giorgio Maggiore nel 1800
  - 65 edifici vivi (4/ha, copertura 22%) contro 39 (3/ha, copertura 22%) nel 2026: rapporto 1.67
- **PASS** Murano nel 1500
  - 2075 edifici vivi (18/ha, copertura 25%) contro 798 (7/ha, copertura 26%) nel 2026: rapporto 2.60
- **PASS** Murano nel 1800
  - 1204 edifici vivi (11/ha, copertura 26%) contro 798 (7/ha, copertura 26%) nel 2026: rapporto 1.51

## d) Corridoi vuoti

- **WARN** 900: 7 aree vuote allungate
  - #1 211x30 m a (45.43893,12.33269); #2 150x22 m a (45.43668,12.35835); #3 120x25 m a (45.43618,12.35817); #4 261x45 m a (45.43506,12.35568); #5 179x37 m a (45.43484,12.35945); #6 293x64 m a (45.43263,12.35228) — corridoi_900.png
- **WARN** 900: 1 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #8 207x20 m a (45.43377,12.35028)
- **WARN** 1000: 10 aree vuote allungate
  - #1 337x48 m a (45.46138,12.34729); #2 919x225 m a (45.45829,12.35167); #3 536x113 m a (45.45641,12.35827); #4 226x37 m a (45.43744,12.32918); #5 122x24 m a (45.43620,12.35817); #6 242x38 m a (45.43517,12.35563) — corridoi_1000.png
- **WARN** 1000: 4 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #11 344x18 m a (45.43024,12.32324); #12 273x20 m a (45.44410,12.32780); #13 238x20 m a (45.44114,12.32217); #14 231x27 m a (45.45993,12.35617)
- **WARN** 1800: 8 aree vuote allungate
  - #1 337x48 m a (45.46138,12.34729); #2 129x30 m a (45.46113,12.35515); #3 129x14 m a (45.45945,12.35359); #4 123x24 m a (45.43620,12.35817); #5 124x14 m a (45.43605,12.31782); #6 264x27 m a (45.43517,12.35561) — corridoi_1800.png
- **WARN** 1900: 9 aree vuote allungate
  - #1 337x48 m a (45.46138,12.34729); #2 129x30 m a (45.46113,12.35515); #3 129x14 m a (45.45945,12.35359); #4 179x40 m a (45.44048,12.31930); #5 123x24 m a (45.43620,12.35817); #6 125x14 m a (45.43605,12.31782) — corridoi_1900.png
- **WARN** 1950: 9 aree vuote allungate
  - #1 337x48 m a (45.46138,12.34729); #2 129x30 m a (45.46113,12.35515); #3 129x14 m a (45.45945,12.35359); #4 179x40 m a (45.44048,12.31930); #5 123x24 m a (45.43620,12.35817); #6 125x14 m a (45.43605,12.31782) — corridoi_1950.png

## e) Costo e schedule

- **PASS** costo dei cambi (3 s)
  - oggetti citta' 4061, cambi in tutto il video 196491, max in un fotogramma 348 (~4 s), costo dei soli cambi ~0.65 h (budget 1.0 h)
- **WARN** ritmo: nessun vuoto > 15 s senza stimolo nuovo
  - vuoto massimo 17.5 s (443-460 s); 6 oltre 15 s: 128-143, 200-215, 222-238, 358-373, 406-422, 443-460
- **PASS** ritmo: anni/s per minuto
  - 0:00  2.71 | 1:00  1.97 | 2:00  2.38 | 3:00  1.66 | 4:00  1.55 | 5:00  1.55 | 6:00  1.39 | 7:00  2.03 | 8:00  1.58 | 9:00  1.21 | 10:00  0.73
- **PASS** 11 soste ben formate
- **PASS** soste ordinate e non sovrapposte
- **PASS** didascalie "Titolo (data)"
- **PASS** soste e cartelli sugli anni della story (0,01)
- **PASS** evento forte entro 45 s
  - primo a 38.3 s

## Immagini

![corridoi_900.png](corridoi_900.png)
![corridoi_1000.png](corridoi_1000.png)
![corridoi_1800.png](corridoi_1800.png)
![corridoi_1900.png](corridoi_1900.png)
![corridoi_1950.png](corridoi_1950.png)
