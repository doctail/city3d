# QA sanfrancisco

Generato da `python -m kit.qa` il 2026-12-29 12:39. Esito complessivo: **FAIL**

| Sezione | Esito |
|---|---|
| a) Story e fonti | WARN |
| b) DATA | PASS |
| c) Densita' storica | PASS |
| d) Corridoi vuoti | FAIL |
| e) Costo e schedule | WARN |
| f) Fotogrammi locali | PASS |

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
  - senza anno 0, dopo 2026: 0; visibili all'inizio 260, nel 1800 51

## c) Densita' storica

- **PASS** Presidio quadrangle nel 1849
  - 151 edifici vivi (10/ha, copertura 22%) contro 34 (2/ha, copertura 11%) nel 2026: rapporto 4.44
- **PASS** Mission Dolores settlement nel 1849
  - 1299 edifici vivi (30/ha, copertura 42%) contro 898 (20/ha, copertura 43%) nel 2026: rapporto 1.45
- **PASS** Yerba Buena village nel 1849
  - 1283 edifici vivi (37/ha, copertura 51%) contro 568 (16/ha, copertura 55%) nel 2026: rapporto 2.26

## d) Corridoi vuoti

- **WARN** 1849: 3 aree vuote allungate
  - #1 340x33 m a (37.79792,-122.45950); #2 168x21 m a (37.79783,-122.45702); #3 392x50 m a (37.79738,-122.45755) — corridoi_1849.png
- **WARN** 1849: 3 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #4 541x47 m a (37.76423,-122.42738); #5 367x67 m a (37.79816,-122.45775); #6 333x18 m a (37.79242,-122.40481)
- **FAIL** 1900: 1 corridoi con forma di strada moderna (niente case, niente nastro)
  - #1 185x39 m a (37.78549,-122.39508) — corridoi_1900.png
- **WARN** 1900: 70 aree vuote allungate
  - #2 143x33 m a (37.80550,-122.41704); #3 141x19 m a (37.80364,-122.42086); #4 1043x73 m a (37.79617,-122.44632); #5 340x33 m a (37.79792,-122.45950); #6 168x21 m a (37.79783,-122.45702); #7 132x32 m a (37.79812,-122.43659) — corridoi_1900.png
- **WARN** 1900: 35 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #72 4891x254 m a (37.77493,-122.41827); #73 3915x157 m a (37.78254,-122.43607); #74 2064x21 m a (37.75828,-122.41677); #75 1887x26 m a (37.79282,-122.40506); #76 1712x38 m a (37.75739,-122.40934)
- **WARN** 1949: 67 aree vuote allungate
  - #1 141x19 m a (37.80364,-122.42086); #2 179x34 m a (37.79922,-122.44773); #3 168x16 m a (37.79917,-122.45605); #4 168x21 m a (37.79783,-122.45702); #5 727x49 m a (37.79523,-122.44713); #6 183x11 m a (37.79765,-122.39627) — corridoi_1949.png
- **WARN** 1950: 67 aree vuote allungate
  - #1 141x19 m a (37.80364,-122.42086); #2 179x34 m a (37.79922,-122.44773); #3 168x16 m a (37.79917,-122.45605); #4 168x21 m a (37.79783,-122.45702); #5 727x49 m a (37.79523,-122.44713); #6 183x11 m a (37.79765,-122.39627) — corridoi_1950.png

## e) Costo e schedule

- **PASS** costo dei cambi (8 s)
  - oggetti citta' 1575, cambi in tutto il video 79930, max in un fotogramma 705 (~8 s), costo dei soli cambi ~0.27 h (budget 1.0 h)
- **WARN** nessuna sosta nello schedule

## f) Fotogrammi locali

- **PASS** render locale: 3 fotogrammi in 266 s
  - cities/sanfrancisco/qa/render.log
- **PASS** foglio contatti
  - cities/sanfrancisco/qa/contact.jpg: guardalo prima del pod (strade come nastri chiari, centro pieno)

## Immagini

![corridoi_1849.png](corridoi_1849.png)
![corridoi_1900.png](corridoi_1900.png)
![corridoi_1949.png](corridoi_1949.png)
![corridoi_1950.png](corridoi_1950.png)
![contact.jpg](contact.jpg)
