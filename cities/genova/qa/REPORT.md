# QA genova

Generato da `python -m kit.qa` il 2026-12-23 09:21. Esito complessivo: **WARN**

| Sezione | Esito |
|---|---|
| a) Story e fonti | WARN |
| b) DATA | PASS |
| c) Densita' storica | PASS |
| d) Corridoi vuoti | WARN |
| e) Costo e schedule | PASS |
| f) Fotogrammi locali | PASS |

## a) Story e fonti

- **PASS** chiavi city
- **PASS** 37 fonti
- **PASS** date con fonte
- **WARN** date fuori dall'intervallo del video
  - history.walls[3] New Walls (Mura Nuove): 99999; history.water[0] Inner harbour quays: 9999; history.water[1] Inner harbour quays: 9999; history.water[2] Inner harbour quays: 9999; history.water[3] Inner harbour quays: 9999; history.water[4] Inner harbour quays: 9999; history.water[5] Inner harbour quays: 9999; history.water[6] Inner harbour quays: 9999

## b) DATA

- **PASS** cartella DATA
  - data_genova
- **PASS** buildings.json
  - 45956 voci
- **PASS** roads.json
  - 18728 voci
- **PASS** hist.json
  - 5408 voci
- **PASS** land.json
  - 15 voci
- **PASS** landmarks.json
  - 932 voci
- **PASS** dem.npz
- **PASS** anni edifici (45956)
  - senza anno 0, anno 0 (segnaposto): 0, dopo 2026: 0, prima di -500 (compaiono all'inizio): 0, d<=y: 0, ring<3: 0
- **PASS** hist (5408 predecessori)
  - senza y/d 0, d<y 0, nati dopo 2026: 0
- **PASS** anni strade (18728 nastri)
  - senza anno 0, dopo 2026: 0; visibili all'inizio 111, nel 1800 1553

## c) Densita' storica

- **PASS** Castello oppidum nel -500
  - 746 edifici vivi (37/ha, copertura 43%) contro 317 (16/ha, copertura 46%) nel 2026: rapporto 2.35
- **PASS** Castello oppidum nel 1500
  - 728 edifici vivi (37/ha, copertura 44%) contro 317 (16/ha, copertura 46%) nel 2026: rapporto 2.30
- **PASS** Castello oppidum nel 1800
  - 570 edifici vivi (29/ha, copertura 45%) contro 317 (16/ha, copertura 46%) nel 2026: rapporto 1.80
- **PASS** Roman Genua by the cove nel 1500
  - 585 edifici vivi (49/ha, copertura 67%) contro 262 (22/ha, copertura 72%) nel 2026: rapporto 2.23
- **PASS** Roman Genua by the cove nel 1800
  - 447 edifici vivi (37/ha, copertura 70%) contro 262 (22/ha, copertura 72%) nel 2026: rapporto 1.71
- **PASS** Early medieval city (inside the 9th century walls) nel 1500
  - 573 edifici vivi (50/ha, copertura 61%) contro 263 (23/ha, copertura 70%) nel 2026: rapporto 2.18
- **PASS** Early medieval city (inside the 9th century walls) nel 1800
  - 445 edifici vivi (39/ha, copertura 63%) contro 263 (23/ha, copertura 70%) nel 2026: rapporto 1.69
- **PASS** The Borgo, walled in 1155 nel 1500
  - 493 edifici vivi (43/ha, copertura 52%) contro 220 (19/ha, copertura 57%) nel 2026: rapporto 2.24
- **PASS** The Borgo, walled in 1155 nel 1800
  - 356 edifici vivi (31/ha, copertura 55%) contro 220 (19/ha, copertura 57%) nel 2026: rapporto 1.62
- **PASS** Fourteenth century enlargement (Pre and Carignano slopes) nel 1500
  - 681 edifici vivi (42/ha, copertura 46%) contro 360 (22/ha, copertura 57%) nel 2026: rapporto 1.89
- **PASS** Fourteenth century enlargement (Pre and Carignano slopes) nel 1800
  - 583 edifici vivi (36/ha, copertura 47%) contro 360 (22/ha, copertura 57%) nel 2026: rapporto 1.62
- **PASS** Eastern slope of Sant'Andrea and Piccapietra nel 1500
  - 692 edifici vivi (44/ha, copertura 44%) contro 128 (8/ha, copertura 51%) nel 2026: rapporto 5.41
- **PASS** Eastern slope of Sant'Andrea and Piccapietra nel 1800
  - 635 edifici vivi (41/ha, copertura 45%) contro 128 (8/ha, copertura 51%) nel 2026: rapporto 4.96
- **PASS** Sampierdarena village nel 1800
  - 737 edifici vivi (36/ha, copertura 42%) contro 148 (7/ha, copertura 42%) nel 2026: rapporto 4.98
- **PASS** Boccadasse fishing village nel 1500
  - 81 edifici vivi (13/ha, copertura 16%) contro 76 (12/ha, copertura 16%) nel 2026: rapporto 1.07
- **PASS** Boccadasse fishing village nel 1800
  - 82 edifici vivi (13/ha, copertura 16%) contro 76 (12/ha, copertura 16%) nel 2026: rapporto 1.08
- **PASS** Sestri Ponente village nel 1500
  - 708 edifici vivi (34/ha, copertura 44%) contro 230 (11/ha, copertura 48%) nel 2026: rapporto 3.08
- **PASS** Sestri Ponente village nel 1800
  - 705 edifici vivi (33/ha, copertura 44%) contro 230 (11/ha, copertura 48%) nel 2026: rapporto 3.07

## d) Corridoi vuoti

- **WARN** centro storico molto grande: raster limitato a 10 km
- **WARN** -500: 1 corridoi accettati (FAIL -> WARN)
  - #0 129x24 m a (44.40389,8.92970) — modern street shape on the Castello hill; accepted
- **WARN** -500: 1 aree vuote allungate
  - #1 395x33 m a (44.40480,8.92794) — corridoi_-500.png
- **WARN** -500: 1 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #2 444x27 m a (44.40530,8.92875)
- **WARN** -400: 1 corridoi accettati (FAIL -> WARN)
  - #0 129x24 m a (44.40389,8.92970) — modern street shape on the Castello hill; accepted
- **WARN** -400: 1 aree vuote allungate
  - #1 395x33 m a (44.40480,8.92794) — corridoi_-400.png
- **WARN** -400: 1 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #2 444x27 m a (44.40530,8.92875)
- **WARN** 1800: 3 corridoi accettati (FAIL -> WARN)
  - #0 207x21 m a (44.41145,8.88964) — modern avenues of Sampierdarena not filled by gutting; accepted, to check in the light render; #0 263x22 m a (44.41011,8.89354) — modern avenues of Sampierdarena not filled by gutting; accepted, to check in the light render; #0 347x31 m a (44.41006,8.88758) — modern avenues of Sampierdarena not filled by gutting; accepted, to check in the light render
- **WARN** 1800: 4 aree vuote allungate
  - #1 121x22 m a (44.41647,8.92507); #2 152x28 m a (44.41107,8.89527); #3 136x15 m a (44.40726,8.92736); #4 354x32 m a (44.40454,8.92794) — corridoi_1800.png
- **WARN** 1800: 3 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #5 615x49 m a (44.40628,8.92870); #6 347x25 m a (44.41028,8.88801); #7 215x20 m a (44.41151,8.88843)
- **WARN** 1900: 1 corridoi accettati (FAIL -> WARN)
  - #0 346x31 m a (44.41006,8.88758) — modern avenues of Sampierdarena not filled by gutting; accepted, to check in the light render
- **WARN** 1900: 1 aree vuote allungate
  - #1 340x40 m a (44.40454,8.92794) — corridoi_1900.png
- **WARN** 1900: 4 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #2 614x50 m a (44.40628,8.92870); #3 333x26 m a (44.41030,8.88793); #4 256x31 m a (44.41145,8.88871); #5 248x22 m a (44.41011,8.89341)
- **WARN** 1950: 2 aree vuote allungate
  - #1 127x26 m a (44.41004,8.88878); #2 340x40 m a (44.40454,8.92794) — corridoi_1950.png

## e) Costo e schedule

- **PASS** costo dei cambi (2 s)
  - oggetti citta' 1780, cambi in tutto il video 56891, max in un fotogramma 1004 (~12 s), costo dei soli cambi ~0.19 h (budget 1.0 h)
- **PASS** ritmo: nessun vuoto > 15 s senza stimolo nuovo
  - vuoto massimo 14.6 s (334-348 s)
- **PASS** ritmo: anni/s per minuto
  - 0:00  7.81 | 1:00  9.69 | 2:00  7.75 | 3:00  2.42 | 4:00  2.18 | 5:00  3.60 | 6:00  2.05 | 7:00  2.78 | 8:00  0.95 | 9:00  2.30 | 10:00  0.57
- **PASS** 9 soste ben formate
- **PASS** soste ordinate e non sovrapposte
- **PASS** didascalie "Titolo (data)"
- **PASS** soste e cartelli sugli anni della story (0,01)
- **PASS** evento forte entro 45 s
  - primo a 36.0 s

## f) Fotogrammi locali

- **PASS** render locale: 8 fotogrammi in 176 s
  - cities/genova/qa/render.log
- **PASS** foglio contatti
  - cities/genova/qa/contact.jpg: guardalo prima del pod (strade come nastri chiari, centro pieno)

## Immagini

![corridoi_-500.png](corridoi_-500.png)
![corridoi_-400.png](corridoi_-400.png)
![corridoi_1800.png](corridoi_1800.png)
![corridoi_1900.png](corridoi_1900.png)
![corridoi_1950.png](corridoi_1950.png)
![contact.jpg](contact.jpg)
