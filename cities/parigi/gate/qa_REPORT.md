# QA parigi

Generato da `python -m kit.qa` il 2026-12-16 13:59. Esito complessivo: **FAIL**

| Sezione | Esito |
|---|---|
| a) Story e fonti | PASS |
| b) DATA | WARN |
| c) Densita' storica | FAIL |
| d) Corridoi vuoti | FAIL |
| e) Costo e schedule | PASS |

## a) Story e fonti

- **PASS** chiavi city
- **PASS** 215 fonti
- **PASS** date con fonte

## b) DATA

- **PASS** cartella DATA
  - data_parigi
- **PASS** buildings.json
  - 239538 voci
- **PASS** roads.json
  - 293856 voci
- **PASS** hist.json
  - 253257 voci
- **PASS** land.json
  - 63 voci
- **PASS** landmarks.json
  - 1908 voci
- **PASS** dem.npz
- **PASS** anni edifici (239538)
  - senza anno 0, anno 0 (segnaposto): 0, dopo 2026: 0, prima di 1190 (compaiono all'inizio): 0, d<=y: 0, ring<3: 0
- **WARN** hist (253257 predecessori)
  - senza y/d 0, d<y 156, nati dopo 2026: 0
- **WARN** anni strade (293856 nastri)
  - senza anno 0, dopo 2026: 778; visibili all'inizio 1904, nel 1800 36561

## c) Densita' storica

- **PASS** Paris core of 1190: Cite (Île de la Cité) nel 1190
  - 1469 edifici vivi (23/ha, copertura 30%) contro 822 (13/ha, copertura 47%) nel 2026: rapporto 1.79
- **PASS** Paris core of 1190: Cite (Île de la Cité) nel 1500
  - 1621 edifici vivi (26/ha, copertura 46%) contro 822 (13/ha, copertura 47%) nel 2026: rapporto 1.97
- **PASS** Paris core of 1190: Cite (Île de la Cité) nel 1800
  - 1851 edifici vivi (30/ha, copertura 55%) contro 822 (13/ha, copertura 47%) nel 2026: rapporto 2.25
- **PASS** Paris core of 1190: Grève / Saint-Gervais nel 1190
  - 1443 edifici vivi (32/ha, copertura 40%) contro 551 (12/ha, copertura 47%) nel 2026: rapporto 2.62
- **PASS** Paris core of 1190: Grève / Saint-Gervais nel 1500
  - 1525 edifici vivi (34/ha, copertura 40%) contro 551 (12/ha, copertura 47%) nel 2026: rapporto 2.77
- **PASS** Paris core of 1190: Grève / Saint-Gervais nel 1800
  - 1672 edifici vivi (37/ha, copertura 53%) contro 551 (12/ha, copertura 47%) nel 2026: rapporto 3.03
- **FAIL** Paris core of 1190: Saint-Germain-des-Prés nel 1190
  - 13 edifici vivi (1/ha, copertura 1%) contro 324 (22/ha, copertura 61%) nel 2026: rapporto 0.04
- **WARN** Paris core of 1190: Saint-Germain-des-Prés nel 1500
  - 189 edifici vivi (13/ha, copertura 25%) contro 324 (22/ha, copertura 61%) nel 2026: rapporto 0.58
- **PASS** Paris core of 1190: Saint-Germain-des-Prés nel 1800
  - 355 edifici vivi (24/ha, copertura 49%) contro 324 (22/ha, copertura 61%) nel 2026: rapporto 1.10
- **PASS** Paris core of 1190: Sainte-Geneviève nel 1190
  - 130 edifici vivi (11/ha, copertura 29%) contro 164 (13/ha, copertura 54%) nel 2026: rapporto 0.79
- **PASS** Paris core of 1190: Sainte-Geneviève nel 1500
  - 148 edifici vivi (12/ha, copertura 31%) contro 164 (13/ha, copertura 54%) nel 2026: rapporto 0.90
- **PASS** Paris core of 1190: Sainte-Geneviève nel 1800
  - 208 edifici vivi (17/ha, copertura 53%) contro 164 (13/ha, copertura 54%) nel 2026: rapporto 1.27
- **FAIL** Paris core of 1190: Saint-Marcel nel 1190
  - 0 edifici vivi (0/ha, copertura 0%) contro 190 (13/ha, copertura 45%) nel 2026: rapporto 0.00
- **FAIL** Paris core of 1190: Saint-Marcel nel 1500
  - 0 edifici vivi (0/ha, copertura 0%) contro 190 (13/ha, copertura 45%) nel 2026: rapporto 0.00
- **FAIL** Paris core of 1190: Saint-Marcel nel 1800
  - 5 edifici vivi (0/ha, copertura 0%) contro 190 (13/ha, copertura 45%) nel 2026: rapporto 0.03
- **FAIL** Paris core of 1190: Saint-Martin-des-Champs nel 1190
  - 4 edifici vivi (1/ha, copertura 0%) contro 80 (10/ha, copertura 62%) nel 2026: rapporto 0.05
- **PASS** Paris core of 1190: Saint-Martin-des-Champs nel 1500
  - 272 edifici vivi (34/ha, copertura 63%) contro 80 (10/ha, copertura 62%) nel 2026: rapporto 3.40
- **PASS** Paris core of 1190: Saint-Martin-des-Champs nel 1800
  - 273 edifici vivi (34/ha, copertura 63%) contro 80 (10/ha, copertura 62%) nel 2026: rapporto 3.41
- **PASS** Inside the Philip Augustus wall (1190-1213) nel 1500
  - 6314 edifici vivi (27/ha, copertura 40%) contro 3615 (15/ha, copertura 56%) nel 2026: rapporto 1.75
- **PASS** Inside the Philip Augustus wall (1190-1213) nel 1800
  - 7513 edifici vivi (32/ha, copertura 54%) contro 3615 (15/ha, copertura 56%) nel 2026: rapporto 2.08
- **PASS** Inside the Charles V wall (1356-1383), right bank nel 1500
  - 10183 edifici vivi (19/ha, copertura 37%) contro 8152 (15/ha, copertura 59%) nel 2026: rapporto 1.25
- **PASS** Inside the Charles V wall (1356-1383), right bank nel 1800
  - 12854 edifici vivi (24/ha, copertura 57%) contro 8152 (15/ha, copertura 59%) nel 2026: rapporto 1.58
- **PASS** Louis XIII wall quarters (1633-1636), west right bank nel 1800
  - 782 edifici vivi (12/ha, copertura 40%) contro 769 (12/ha, copertura 57%) nel 2026: rapporto 1.02
- **WARN** Inside the Farmers-General wall (1784-1791) nel 1800
  - 19421 edifici vivi (5/ha, copertura 13%) contro 42453 (12/ha, copertura 47%) nel 2026: rapporto 0.46

## d) Corridoi vuoti

- **WARN** centro storico molto grande: raster limitato a 10 km
- **WARN** 1190: 1 aree vuote allungate
  - #1 1394x332 m a (48.85138,2.34638) — corridoi_1190.png
- **WARN** 1190: 1 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #2 330x20 m a (48.84597,2.34873)
- **WARN** 1290: 3 aree vuote allungate
  - #1 201x15 m a (48.85637,2.34026); #2 522x29 m a (48.85125,2.35178); #3 346x79 m a (48.85039,2.34114) — corridoi_1290.png
- **WARN** 1290: 3 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #4 419x22 m a (48.85612,2.34021); #5 285x21 m a (48.85440,2.34064); #6 215x22 m a (48.84653,2.34851)
- **WARN** 1800: 7 aree vuote allungate
  - #1 3104x614 m a (48.85207,2.37213); #2 348x30 m a (48.85849,2.33376); #3 201x49 m a (48.85484,2.32688); #4 714x28 m a (48.85082,2.35315); #5 147x29 m a (48.84970,2.32503); #6 137x26 m a (48.84852,2.33808) — corridoi_1800.png
- **WARN** 1800: 27 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #8 776x20 m a (48.85831,2.33417); #9 761x26 m a (48.85518,2.31566); #10 712x50 m a (48.84892,2.32317); #11 690x44 m a (48.83066,2.32691); #12 661x36 m a (48.85216,2.37284)
- **FAIL** 1900: 4 corridoi con forma di strada moderna (niente case, niente nastro)
  - #1 1020x90 m a (48.86142,2.30168); #2 274x26 m a (48.82046,2.32366); #3 224x27 m a (48.81972,2.32716); #4 170x30 m a (48.81642,2.34534) — corridoi_1900.png
- **WARN** 1900: 72 aree vuote allungate
  - #5 137x23 m a (48.86946,2.37614); #6 462x19 m a (48.86450,2.37068); #7 127x26 m a (48.86224,2.31460); #8 820x18 m a (48.85898,2.37147); #9 249x16 m a (48.86162,2.32358); #10 194x21 m a (48.86113,2.29245) — corridoi_1900.png
- **WARN** 1900: 87 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #77 3243x221 m a (48.83790,2.33846); #78 2288x207 m a (48.85109,2.31042); #79 1504x28 m a (48.85608,2.33046); #80 1299x50 m a (48.81190,2.35834); #81 1240x47 m a (48.84116,2.36880)
- **FAIL** 1950: 12 corridoi con forma di strada moderna (niente case, niente nastro)
  - #1 630x99 m a (48.84483,2.27539); #2 179x21 m a (48.84311,2.37521); #3 864x210 m a (48.82703,2.29917); #4 274x26 m a (48.82046,2.32366); #5 224x27 m a (48.81972,2.32716); #6 411x43 m a (48.81845,2.33174) — corridoi_1950.png
- **WARN** 1950: 218 aree vuote allungate
  - #13 120x23 m a (48.87172,2.37412); #14 509x19 m a (48.86472,2.37052); #15 167x15 m a (48.86300,2.30646); #16 540x22 m a (48.86157,2.29728); #17 415x29 m a (48.86267,2.30643); #18 127x26 m a (48.86224,2.31460) — corridoi_1950.png

## e) Costo e schedule

- **PASS** costo dei cambi (19 s)
  - oggetti citta' 12534, cambi in tutto il video 249183, max in un fotogramma 7249 (~87 s), costo dei soli cambi ~0.83 h (budget 1.0 h)
- **PASS** ritmo: nessun vuoto > 15 s senza stimolo nuovo
  - vuoto massimo 13.0 s (403-416 s)
- **PASS** ritmo: anni/s per minuto
  - 0:00 12.97 | 1:00  4.75 | 2:00  1.70 | 3:00  2.00 | 4:00  0.82 | 5:00  0.38 | 6:00  0.43 | 7:00  0.57 | 8:00  0.56 | 9:00  0.88 | 10:00  0.88 | 11:00  0.00
- **PASS** 10 soste ben formate
- **PASS** soste ordinate e non sovrapposte
- **PASS** didascalie "Titolo (data)"
- **PASS** soste e cartelli sugli anni della story (0,01)
- **PASS** evento forte entro 45 s
  - primo a 15.7 s
- **PASS** notte
  - night_t=660.0, schedule_long_night.json ok

## Immagini

![corridoi_1190.png](corridoi_1190.png)
![corridoi_1290.png](corridoi_1290.png)
![corridoi_1800.png](corridoi_1800.png)
![corridoi_1900.png](corridoi_1900.png)
![corridoi_1950.png](corridoi_1950.png)
