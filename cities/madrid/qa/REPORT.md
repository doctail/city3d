# QA madrid

Generato da `python -m kit.qa` il 2026-12-22 12:01. Esito complessivo: **WARN**

| Sezione | Esito |
|---|---|
| a) Story e fonti | PASS |
| b) DATA | PASS |
| c) Densita' storica | PASS |
| d) Corridoi vuoti | WARN |
| e) Costo e schedule | WARN |

## a) Story e fonti

- **PASS** chiavi city
- **PASS** 50 fonti
- **PASS** date con fonte

## b) DATA

- **PASS** cartella DATA
  - data_madrid
- **PASS** buildings.json
  - 120964 voci
- **PASS** roads.json
  - 434159 voci
- **PASS** hist.json
  - 62391 voci
- **PASS** land.json
  - 45 voci
- **PASS** landmarks.json
  - 868 voci
- **PASS** dem.npz
- **PASS** anni edifici (120964)
  - senza anno 0, anno 0 (segnaposto): 0, dopo 2026: 0, prima di 860 (compaiono all'inizio): 0, d<=y: 0, ring<3: 0
- **PASS** hist (62391 predecessori)
  - senza y/d 0, d<y 0, nati dopo 2026: 0
- **PASS** anni strade (434159 nastri)
  - senza anno 0, dopo 2026: 0; visibili all'inizio 0, nel 1800 25217

## c) Densita' storica

- **PASS** Mayrit: Muslim citadel and town nel 860
  - 258 edifici vivi (65/ha, copertura 75%) contro 24 (6/ha, copertura 40%) nel 2026: rapporto 10.75
- **PASS** Mayrit: Muslim citadel and town nel 1500
  - 325 edifici vivi (81/ha, copertura 92%) contro 24 (6/ha, copertura 40%) nel 2026: rapporto 13.54
- **PASS** Mayrit: Muslim citadel and town nel 1800
  - 42 edifici vivi (11/ha, copertura 37%) contro 24 (6/ha, copertura 40%) nel 2026: rapporto 1.75
- **PASS** Christian walled town nel 1500
  - 1200 edifici vivi (36/ha, copertura 45%) contro 364 (11/ha, copertura 50%) nel 2026: rapporto 3.30
- **PASS** Christian walled town nel 1800
  - 855 edifici vivi (26/ha, copertura 38%) contro 364 (11/ha, copertura 50%) nel 2026: rapporto 2.35
- **PASS** Medieval suburbs (arrabales) and the 15th-century wall nel 1800
  - 3462 edifici vivi (34/ha, copertura 53%) contro 1422 (14/ha, copertura 60%) nel 2026: rapporto 2.43
- **PASS** Habsburg Madrid inside Philip IV's wall (western part) nel 1800
  - 19330 edifici vivi (35/ha, copertura 49%) contro 7357 (13/ha, copertura 54%) nel 2026: rapporto 2.63

## d) Corridoi vuoti

- **PASS** 860: nessun corridoio vuoto
  - corridoi_860.png
- **PASS** 960: nessun corridoio vuoto
  - corridoi_960.png
- **WARN** 1800: 8 aree vuote allungate
  - #1 237x26 m a (40.42082,-3.69266); #2 570x96 m a (40.41849,-3.71409); #3 193x19 m a (40.41787,-3.69304); #4 437x90 m a (40.41306,-3.69219); #5 340x35 m a (40.41339,-3.69351); #6 134x33 m a (40.41227,-3.70444) — corridoi_1800.png
- **WARN** 1800: 8 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #9 2448x89 m a (40.41246,-3.70024); #10 609x40 m a (40.41147,-3.71784); #11 483x36 m a (40.42091,-3.71628); #12 476x27 m a (40.42844,-3.69972); #13 473x29 m a (40.42419,-3.71102)
- **WARN** 1900: 1 corridoi accettati (FAIL -> WARN)
  - #0 181x35 m a (40.40463,-3.67121) — single empty L-shaped lot in the outer Ensanche (Pacifico), 2.5 km from the centre and never a camera target: not a modern road through the old town
- **WARN** 1900: 52 aree vuote allungate
  - #1 156x16 m a (40.44597,-3.69287); #2 609x32 m a (40.44377,-3.69316); #3 262x46 m a (40.44358,-3.69476); #4 153x34 m a (40.44436,-3.68773); #5 130x18 m a (40.44226,-3.70996); #6 138x17 m a (40.44111,-3.69349) — corridoi_1900.png
- **WARN** 1900: 9 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #53 5628x444 m a (40.42157,-3.69521); #54 483x25 m a (40.39794,-3.68773); #55 308x23 m a (40.42357,-3.72176); #56 307x24 m a (40.41491,-3.67338); #57 304x29 m a (40.40995,-3.67418)
- **WARN** 1950: 54 aree vuote allungate
  - #1 156x16 m a (40.44597,-3.69287); #2 609x32 m a (40.44377,-3.69316); #3 262x46 m a (40.44358,-3.69476); #4 152x24 m a (40.44436,-3.68785); #5 128x17 m a (40.44302,-3.68945); #6 130x18 m a (40.44226,-3.70996) — corridoi_1950.png

## e) Costo e schedule

- **PASS** costo dei cambi (10 s)
  - oggetti citta' 1736, cambi in tutto il video 55028, max in un fotogramma 673 (~8 s), costo dei soli cambi ~0.18 h (budget 1.0 h)
- **PASS** drone: velocita' massima
  - 202 m/s (limite 250), mediana 13
- **PASS** drone: accelerazione massima
  - 95 m/s2 (limite 120), 99% 43
- **PASS** drone: jerk massimo
  - 85 m/s3 (limite 200), 99% 35
- **PASS** drone: distanza minima da terreno e tetti
  - 424 m (soglia 24); dal solo terreno 500 m
- **PASS** drone: discontinuita' (target 0, tagli dichiarati: 0)
  - 0 salti
- **PASS** drone: soste tolte per tempo
  - 0 tolte, 12 tenute, 0 solo sorvolate; hover 105 s, volo 489 s; 
- **PASS** drone: hover quasi fermo
  - v max in hover 8.2 m/s (soglia 12; esclusi 30% o 1,5 s a ogni estremo)
- **PASS** drone: voli con gli anni quasi fermi
  - nessun volo >= 12 s sotto 0,4 anni/s (fuori da apertura e finale)  [uniscili: trasforma una delle due soste vicine in cartello]
- **PASS** drone: monumenti visibili durante il loro hover
  - ogni monumento bersaglio ha il corpo costruito a meta' hover  [Confluences: il corpo compariva a fine hover]
- **PASS** drone: distanza della camera
  - mediana 1549 m equivalenti a 35 mm (obiettivo 32 mm); riferimenti: Copenaghen 1397, Parigi 1427, Madrid 2538, Lione 930 (giudicata troppo vicina); soglia 1200
- **PASS** drone: esattezza anni
  - soste: y0 e y1 esatti sulla finestra di hover; cartelli fuori hover esatti; cartelli durante un hover e voli: anni flessibili (il contatore scorre fra le voci)
- **PASS** drone: grafico del percorso
  - qa/drone_path.png
- **WARN** ritmo: nessun vuoto > 15 s senza stimolo nuovo
  - vuoto massimo 19.5 s (154-173 s); 5 oltre 15 s: 154-173, 385-401, 422-439, 458-476, 526-541
- **PASS** ritmo: anni/s per minuto
  - 0:00 13.65 | 1:00  6.30 | 2:00  2.45 | 3:00  1.46 | 4:00  1.15 | 5:00  0.69 | 6:00  0.42 | 7:00  0.62 | 8:00  0.51 | 9:00  0.06 | 10:00  0.01
- **PASS** 12 soste ben formate
- **PASS** soste ordinate e non sovrapposte
- **PASS** didascalie "Titolo (data)"
- **PASS** soste e cartelli sugli anni della story (0,01)
- **PASS** evento forte entro 45 s
  - primo a 15.7 s

## Immagini

![corridoi_860.png](corridoi_860.png)
![corridoi_960.png](corridoi_960.png)
![corridoi_1800.png](corridoi_1800.png)
![corridoi_1900.png](corridoi_1900.png)
![corridoi_1950.png](corridoi_1950.png)
