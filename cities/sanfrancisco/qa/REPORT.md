# QA sanfrancisco

Generato da `python -m kit.qa` il 2026-12-29 11:53. Esito complessivo: **WARN**

| Sezione | Esito |
|---|---|
| a) Story e fonti | WARN |
| b) DATA | PASS |
| c) Densita' storica | PASS |
| d) Corridoi vuoti | WARN |
| e) Costo e schedule | WARN |

## a) Story e fonti

- **PASS** chiavi city
- **PASS** 48 fonti
- **PASS** date con fonte
- **WARN** date fuori dall'intervallo del video
  - history.water[0] Yerba Buena Cove, inner fill: 9999; history.water[1] Yerba Buena Cove, outer fill: 9999; history.water[2] Mission Bay fill, north: 9999; history.water[3] Mission Bay fill, south: 9999; history.water[4] Marina fill for the 1915 fair: 9999; history.water[5] Treasure Island: 9999

## b) DATA

- **PASS** cartella DATA
  - data_sanfrancisco
- **PASS** buildings.json
  - 177889 voci
- **PASS** roads.json
  - 16378 voci
- **PASS** hist.json
  - 77579 voci
- **PASS** land.json
  - 63 voci
- **PASS** landmarks.json
  - 218 voci
- **PASS** dem.npz
- **PASS** anni edifici (177889)
  - senza anno 0, anno 0 (segnaposto): 0, dopo 2026: 0, prima di 1849 (compaiono all'inizio): 2, d<=y: 0, ring<3: 0
- **PASS** hist (77579 predecessori)
  - senza y/d 0, d<y 0, nati dopo 2026: 0
- **PASS** anni strade (16378 nastri)
  - senza anno 0, dopo 2026: 0; visibili all'inizio 45, nel 1800 19

## c) Densita' storica

- **PASS** Presidio quadrangle nel 1849
  - 151 edifici vivi (10/ha, copertura 22%) contro 34 (2/ha, copertura 11%) nel 2026: rapporto 4.44
- **PASS** Mission Dolores settlement nel 1849
  - 1299 edifici vivi (30/ha, copertura 42%) contro 898 (20/ha, copertura 43%) nel 2026: rapporto 1.45
- **PASS** Yerba Buena village nel 1849
  - 1283 edifici vivi (37/ha, copertura 51%) contro 568 (16/ha, copertura 55%) nel 2026: rapporto 2.26

## d) Corridoi vuoti

- **WARN** 1849: 4 aree vuote allungate
  - #1 665x100 m a (37.76405,-122.42663); #2 206x17 m a (37.76655,-122.42536); #3 233x30 m a (37.76412,-122.42522); #4 191x13 m a (37.76309,-122.42509) — corridoi_1849.png
- **WARN** 1900: 2 corridoi accettati (FAIL -> WARN)
  - #0 142x19 m a (37.78233,-122.44648) — modern street through Western Addition blocks; accepted; #0 179x31 m a (37.76906,-122.40911) — wide SoMa street; accepted
- **WARN** 1900: 20 aree vuote allungate
  - #1 2694x568 m a (37.79182,-122.40772); #2 612x104 m a (37.80145,-122.43318); #3 180x21 m a (37.80174,-122.42566); #4 926x32 m a (37.79362,-122.39197); #5 4797x965 m a (37.76742,-122.41952); #6 170x23 m a (37.78332,-122.44757) — corridoi_1900.png
- **WARN** 1900: 6 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #21 4803x46 m a (37.77712,-122.42011); #22 1563x33 m a (37.78117,-122.43395); #23 1389x18 m a (37.79463,-122.39386); #24 1249x51 m a (37.76344,-122.40618); #25 538x27 m a (37.78171,-122.44586)
- **WARN** 1949: 60 aree vuote allungate
  - #1 2828x485 m a (37.79182,-122.40993); #2 576x56 m a (37.80141,-122.43311); #3 182x20 m a (37.80174,-122.42563); #4 248x33 m a (37.80062,-122.43791); #5 505x46 m a (37.80004,-122.44275); #6 3483x744 m a (37.78258,-122.43463) — corridoi_1949.png
- **WARN** 1950: 60 aree vuote allungate
  - #1 2829x485 m a (37.79182,-122.40993); #2 572x56 m a (37.80141,-122.43311); #3 182x20 m a (37.80174,-122.42563); #4 248x33 m a (37.80062,-122.43791); #5 505x46 m a (37.80004,-122.44275); #6 3486x745 m a (37.78258,-122.43463) — corridoi_1950.png

## e) Costo e schedule

- **PASS** costo dei cambi (8 s)
  - oggetti citta' 1575, cambi in tutto il video 79930, max in un fotogramma 705 (~8 s), costo dei soli cambi ~0.27 h (budget 1.0 h)
- **WARN** nessuna sosta nello schedule

## Immagini

![corridoi_1849.png](corridoi_1849.png)
![corridoi_1900.png](corridoi_1900.png)
![corridoi_1949.png](corridoi_1949.png)
![corridoi_1950.png](corridoi_1950.png)
