# QA toulouse

Generato da `python -m kit.qa` il 2026-12-25 10:12. Esito complessivo: **WARN**

| Sezione | Esito |
|---|---|
| a) Story e fonti | PASS |
| b) DATA | PASS |
| c) Densita' storica | PASS |
| d) Corridoi vuoti | WARN |
| e) Costo e schedule | WARN |
| f) Fotogrammi locali | PASS |

## a) Story e fonti

- **PASS** chiavi city
- **PASS** 28 fonti
- **PASS** date con fonte

## b) DATA

- **PASS** cartella DATA
  - ../w/data_toulouse
- **PASS** buildings.json
  - 174342 voci
- **PASS** roads.json
  - 275125 voci
- **PASS** hist.json
  - 7053 voci
- **PASS** land.json
  - 130 voci
- **PASS** landmarks.json
  - 500 voci
- **PASS** dem.npz
- **PASS** anni edifici (174342)
  - senza anno 0, anno 0 (segnaposto): 0, dopo 2026: 0, prima di -10 (compaiono all'inizio): 0, d<=y: 0, ring<3: 0
- **PASS** hist (7053 predecessori)
  - senza y/d 0, d<y 0, nati dopo 2026: 0
- **PASS** anni strade (275125 nastri)
  - senza anno 0, dopo 2026: 0; visibili all'inizio 827, nel 1800 5119

## c) Densita' storica

- **PASS** First Tolosa nel -10
  - 1362 edifici vivi (54/ha, copertura 62%) contro 707 (28/ha, copertura 68%) nel 2026: rapporto 1.93
- **PASS** First Tolosa nel 1500
  - 1395 edifici vivi (56/ha, copertura 64%) contro 707 (28/ha, copertura 68%) nel 2026: rapporto 1.97
- **PASS** First Tolosa nel 1800
  - 1257 edifici vivi (50/ha, copertura 64%) contro 707 (28/ha, copertura 68%) nel 2026: rapporto 1.78
- **PASS** Roman city nel 1500
  - 4356 edifici vivi (53/ha, copertura 59%) contro 2010 (24/ha, copertura 66%) nel 2026: rapporto 2.17
- **PASS** Roman city nel 1800
  - 3967 edifici vivi (48/ha, copertura 62%) contro 2010 (24/ha, copertura 66%) nel 2026: rapporto 1.97
- **PASS** Bourg Saint-Sernin nel 1500
  - 1411 edifici vivi (45/ha, copertura 55%) contro 728 (23/ha, copertura 57%) nel 2026: rapporto 1.94
- **PASS** Bourg Saint-Sernin nel 1800
  - 1386 edifici vivi (44/ha, copertura 55%) contro 728 (23/ha, copertura 57%) nel 2026: rapporto 1.90
- **PASS** Saint-Cyprien nel 1500
  - 1192 edifici vivi (38/ha, copertura 39%) contro 632 (20/ha, copertura 43%) nel 2026: rapporto 1.89
- **PASS** Saint-Cyprien nel 1800
  - 1183 edifici vivi (37/ha, copertura 39%) contro 632 (20/ha, copertura 43%) nel 2026: rapporto 1.87

## d) Corridoi vuoti

- **WARN** -10: 1 aree vuote allungate
  - #1 131x23 m a (43.59739,1.44300) — corridoi_-10.png
- **WARN** 90: 1 aree vuote allungate
  - #1 931x153 m a (43.60291,1.44528) — corridoi_90.png
- **WARN** 1800: 3 aree vuote allungate
  - #1 132x22 m a (43.60671,1.43809); #2 353x33 m a (43.59703,1.43657); #3 120x29 m a (43.59701,1.44161) — corridoi_1800.png
- **WARN** 1800: 2 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #4 421x46 m a (43.59712,1.43144); #5 312x27 m a (43.60926,1.44476)
- **WARN** 1900: 2 aree vuote allungate
  - #1 139x26 m a (43.60669,1.43806); #2 353x33 m a (43.59703,1.43657) — corridoi_1900.png
- **WARN** 1900: 2 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #3 430x45 m a (43.59710,1.43144); #4 323x28 m a (43.60928,1.44479)
- **WARN** 1950: 2 aree vuote allungate
  - #1 139x26 m a (43.60669,1.43806); #2 353x33 m a (43.59703,1.43657) — corridoi_1950.png

## e) Costo e schedule

- **PASS** costo dei cambi (7 s)
  - oggetti citta' 806, cambi in tutto il video 30643, max in un fotogramma 271 (~3 s), costo dei soli cambi ~0.10 h (budget 1.0 h)
- **WARN** ritmo: nessun vuoto > 15 s senza stimolo nuovo
  - vuoto massimo 17.1 s (273-290 s); 2 oltre 15 s: 273-290, 339-354
- **PASS** ritmo: anni/s per minuto
  - 0:00  3.00 | 1:00  5.01 | 2:00  5.12 | 3:00  4.20 | 4:00  2.65 | 5:00  3.12 | 6:00  3.09 | 7:00  3.32 | 8:00  1.92 | 9:00  1.55 | 10:00  0.95
- **PASS** 9 soste ben formate
- **PASS** soste ordinate e non sovrapposte
- **PASS** didascalie "Titolo (data)"
- **PASS** soste e cartelli sugli anni della story (0,01)
- **PASS** evento forte entro 45 s
  - primo a 24.5 s

## f) Fotogrammi locali

- **PASS** render locale: 8 fotogrammi in 1120 s
  - cities/toulouse/qa/render.log
- **PASS** foglio contatti
  - cities/toulouse/qa/contact.jpg: guardalo prima del pod (strade come nastri chiari, centro pieno)

## Immagini

![corridoi_-10.png](corridoi_-10.png)
![corridoi_90.png](corridoi_90.png)
![corridoi_1800.png](corridoi_1800.png)
![corridoi_1900.png](corridoi_1900.png)
![corridoi_1950.png](corridoi_1950.png)
![contact.jpg](contact.jpg)
