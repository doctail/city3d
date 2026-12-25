# QA bordeaux

Generato da `python -m kit.qa` il 2026-12-25 09:24. Esito complessivo: **WARN**

| Sezione | Esito |
|---|---|
| a) Story e fonti | PASS |
| b) DATA | PASS |
| c) Densita' storica | PASS |
| d) Corridoi vuoti | WARN |
| e) Costo e schedule | PASS |

## a) Story e fonti

- **PASS** chiavi city
- **PASS** 49 fonti
- **PASS** date con fonte

## b) DATA

- **PASS** cartella DATA
  - data_bordeaux
- **PASS** buildings.json
  - 236103 voci
- **PASS** roads.json
  - 257473 voci
- **PASS** hist.json
  - 16914 voci
- **PASS** land.json
  - 103 voci
- **PASS** landmarks.json
  - 5790 voci
- **PASS** dem.npz
- **PASS** anni edifici (236103)
  - senza anno 0, anno 0 (segnaposto): 0, dopo 2026: 0, prima di 20 (compaiono all'inizio): 0, d<=y: 0, ring<3: 0
- **PASS** hist (16914 predecessori)
  - senza y/d 0, d<y 0, nati dopo 2026: 0
- **PASS** anni strade (257473 nastri)
  - senza anno 0, dopo 2026: 0; visibili all'inizio 1468, nel 1800 10442

## c) Densita' storica

- **PASS** Early Burdigala nel 20
  - 2273 edifici vivi (54/ha, copertura 64%) contro 2556 (61/ha, copertura 73%) nel 2026: rapporto 0.89
- **PASS** Early Burdigala nel 1500
  - 2505 edifici vivi (60/ha, copertura 65%) contro 2556 (61/ha, copertura 73%) nel 2026: rapporto 0.98
- **PASS** Early Burdigala nel 1800
  - 3104 edifici vivi (74/ha, copertura 71%) contro 2556 (61/ha, copertura 73%) nel 2026: rapporto 1.21
- **PASS** Roman expansion nel 1500
  - 8276 edifici vivi (51/ha, copertura 56%) contro 6307 (39/ha, copertura 61%) nel 2026: rapporto 1.31
- **PASS** Roman expansion nel 1800
  - 8753 edifici vivi (54/ha, copertura 58%) contro 6307 (39/ha, copertura 61%) nel 2026: rapporto 1.39
- **PASS** Saint-Seurin suburb nel 1500
  - 681 edifici vivi (70/ha, copertura 48%) contro 604 (62/ha, copertura 46%) nel 2026: rapporto 1.13
- **PASS** Saint-Seurin suburb nel 1800
  - 681 edifici vivi (70/ha, copertura 48%) contro 604 (62/ha, copertura 46%) nel 2026: rapporto 1.13
- **PASS** Saint-Eloi quarter nel 1500
  - 916 edifici vivi (61/ha, copertura 66%) contro 620 (41/ha, copertura 66%) nel 2026: rapporto 1.48
- **PASS** Saint-Eloi quarter nel 1800
  - 845 edifici vivi (56/ha, copertura 65%) contro 620 (41/ha, copertura 66%) nel 2026: rapporto 1.36
- **PASS** Saint-Michel and Sainte-Croix nel 1500
  - 2708 edifici vivi (55/ha, copertura 53%) contro 2157 (44/ha, copertura 54%) nel 2026: rapporto 1.26
- **PASS** Saint-Michel and Sainte-Croix nel 1800
  - 2622 edifici vivi (54/ha, copertura 51%) contro 2157 (44/ha, copertura 54%) nel 2026: rapporto 1.22
- **PASS** Chartrons nel 1800
  - 3197 edifici vivi (36/ha, copertura 43%) contro 1998 (22/ha, copertura 45%) nel 2026: rapporto 1.60
- **PASS** Tourny's new quarters nel 1800
  - 1860 edifici vivi (37/ha, copertura 44%) contro 1544 (31/ha, copertura 46%) nel 2026: rapporto 1.20

## d) Corridoi vuoti

- **WARN** 20: 1 aree vuote allungate
  - #1 139x16 m a (44.84237,-0.57207) — corridoi_20.png
- **WARN** 120: 2 aree vuote allungate
  - #1 258x23 m a (44.84387,-0.57592); #2 139x16 m a (44.84237,-0.57207) — corridoi_120.png
- **WARN** 120: 3 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #3 742x78 m a (44.84357,-0.57615); #4 564x76 m a (44.83571,-0.58015); #5 530x43 m a (44.83475,-0.57219)
- **WARN** 1800: 6 aree vuote allungate
  - #1 205x36 m a (44.85688,-0.57511); #2 136x31 m a (44.84932,-0.56976); #3 258x23 m a (44.84387,-0.57592); #4 139x16 m a (44.84237,-0.57207); #5 129x30 m a (44.84105,-0.59071); #6 207x38 m a (44.84025,-0.58800) — corridoi_1800.png
- **WARN** 1800: 8 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #7 1610x73 m a (44.84702,-0.57399); #8 759x87 m a (44.83930,-0.58651); #9 526x23 m a (44.83562,-0.57265); #10 512x67 m a (44.83586,-0.58195); #11 385x39 m a (44.83347,-0.56188)
- **WARN** 1900: 6 aree vuote allungate
  - #1 136x31 m a (44.84932,-0.56976); #2 258x23 m a (44.84387,-0.57592); #3 139x16 m a (44.84237,-0.57207); #4 415x39 m a (44.83868,-0.55091); #5 151x27 m a (44.83857,-0.55552); #6 394x92 m a (44.83725,-0.58430) — corridoi_1900.png
- **WARN** 1900: 11 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #7 1607x74 m a (44.84702,-0.57399); #8 761x72 m a (44.83779,-0.58605); #9 735x62 m a (44.84263,-0.55560); #10 683x61 m a (44.83611,-0.58126); #11 526x23 m a (44.83562,-0.57265)
- **WARN** 1950: 6 aree vuote allungate
  - #1 136x31 m a (44.84932,-0.56976); #2 258x23 m a (44.84387,-0.57592); #3 139x16 m a (44.84237,-0.57207); #4 168x39 m a (44.83899,-0.55091); #5 151x27 m a (44.83857,-0.55552); #6 394x92 m a (44.83725,-0.58430) — corridoi_1950.png

## e) Costo e schedule

- **PASS** costo dei cambi (8 s)
  - oggetti citta' 938, cambi in tutto il video 37055, max in un fotogramma 224 (~3 s), costo dei soli cambi ~0.12 h (budget 1.0 h)
- **PASS** ritmo: nessun vuoto > 15 s senza stimolo nuovo
  - vuoto massimo 13.4 s (139-152 s)
- **PASS** ritmo: anni/s per minuto
  - 0:00  3.17 | 1:00  9.47 | 2:00  7.48 | 3:00  3.92 | 4:00  1.65 | 5:00  2.51 | 6:00  1.15 | 7:00  1.63 | 8:00  1.20 | 9:00  1.10 | 10:00  0.17
- **PASS** 12 soste ben formate
- **PASS** soste ordinate e non sovrapposte
- **PASS** didascalie "Titolo (data)"
- **PASS** soste e cartelli sugli anni della story (0,01)
- **PASS** evento forte entro 45 s
  - primo a 32.7 s

## Immagini

![corridoi_20.png](corridoi_20.png)
![corridoi_120.png](corridoi_120.png)
![corridoi_1800.png](corridoi_1800.png)
![corridoi_1900.png](corridoi_1900.png)
![corridoi_1950.png](corridoi_1950.png)
