# QA toulouse

Generato da `python -m kit.qa` il 2026-12-25 08:30. Esito complessivo: **WARN**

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
  - 7052 voci
- **PASS** land.json
  - 130 voci
- **PASS** landmarks.json
  - 501 voci
- **PASS** dem.npz
- **PASS** anni edifici (174342)
  - senza anno 0, anno 0 (segnaposto): 0, dopo 2026: 0, prima di -10 (compaiono all'inizio): 0, d<=y: 0, ring<3: 0
- **PASS** hist (7052 predecessori)
  - senza y/d 0, d<y 0, nati dopo 2026: 0
- **PASS** anni strade (275125 nastri)
  - senza anno 0, dopo 2026: 0; visibili all'inizio 2511, nel 1800 5119

## c) Densita' storica

- **PASS** Roman city nel -10
  - 4286 edifici vivi (52/ha, copertura 58%) contro 2020 (24/ha, copertura 65%) nel 2026: rapporto 2.12
- **PASS** Roman city nel 1500
  - 4344 edifici vivi (53/ha, copertura 59%) contro 2020 (24/ha, copertura 65%) nel 2026: rapporto 2.15
- **PASS** Roman city nel 1800
  - 3977 edifici vivi (48/ha, copertura 62%) contro 2020 (24/ha, copertura 65%) nel 2026: rapporto 1.97
- **PASS** Bourg Saint-Sernin nel 1500
  - 1402 edifici vivi (44/ha, copertura 56%) contro 719 (23/ha, copertura 57%) nel 2026: rapporto 1.95
- **PASS** Bourg Saint-Sernin nel 1800
  - 1378 edifici vivi (44/ha, copertura 56%) contro 719 (23/ha, copertura 57%) nel 2026: rapporto 1.92
- **PASS** Saint-Cyprien nel 1500
  - 1192 edifici vivi (38/ha, copertura 39%) contro 632 (20/ha, copertura 43%) nel 2026: rapporto 1.89
- **PASS** Saint-Cyprien nel 1800
  - 1183 edifici vivi (37/ha, copertura 39%) contro 632 (20/ha, copertura 43%) nel 2026: rapporto 1.87

## d) Corridoi vuoti

- **PASS** -10: nessun corridoio vuoto
  - corridoi_-10.png
- **PASS** 90: nessun corridoio vuoto
  - corridoi_90.png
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
  - oggetti citta' 699, cambi in tutto il video 25337, max in un fotogramma 274 (~3 s), costo dei soli cambi ~0.08 h (budget 1.0 h)
- **WARN** ritmo: nessun vuoto > 15 s senza stimolo nuovo
  - vuoto massimo 18.1 s (354-372 s); 3 oltre 15 s: 268-285, 309-324, 354-372
- **PASS** ritmo: anni/s per minuto
  - 0:00  3.00 | 1:00  5.10 | 2:00  5.47 | 3:00  4.60 | 4:00  2.30 | 5:00  2.52 | 6:00  3.22 | 7:00  3.32 | 8:00  1.91 | 9:00  1.55 | 10:00  0.95
- **PASS** 9 soste ben formate
- **PASS** soste ordinate e non sovrapposte
- **PASS** didascalie "Titolo (data)"
- **PASS** soste e cartelli sugli anni della story (0,01)
- **PASS** evento forte entro 45 s
  - primo a 23.9 s

## f) Fotogrammi locali

- **PASS** render locale: 8 fotogrammi in 1277 s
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
