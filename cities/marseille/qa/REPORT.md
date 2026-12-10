# QA marseille

Generato da `python -m kit.qa` il 2026-12-09 12:28. Esito complessivo: **FAIL**

| Sezione | Esito |
|---|---|
| a) Story e fonti | WARN |
| b) DATA | PASS |
| c) Densita' storica | PASS |
| d) Corridoi vuoti | WARN |
| e) Costo e schedule | FAIL |

## a) Story e fonti

- **PASS** chiavi city
- **PASS** 40 fonti
- **PASS** date con fonte
- **WARN** date fuori dall'intervallo del video
  - history.water[0] Joliette docks: 2030; history.water[1] Joliette docks: 2030; history.water[2] Joliette docks: 2030; history.water[3] Lazaret and Arenc docks: 2030; history.water[4] Lazaret and Arenc docks: 2030; history.water[5] Lazaret and Arenc docks: 2030; history.water[6] Lazaret and Arenc docks: 2030; history.water[7] Northern docks and Digue du Large: 2030

## b) DATA

- **PASS** cartella DATA
  - data_marseille
- **PASS** buildings.json
  - 154128 voci
- **PASS** roads.json
  - 177736 voci
- **PASS** hist.json
  - 9589 voci
- **PASS** land.json
  - 134 voci
- **PASS** landmarks.json
  - 713 voci
- **PASS** dem.npz
- **PASS** anni edifici (154128)
  - senza anno 0, anno 0 (segnaposto): 0, dopo 2026: 0, prima di -600 (compaiono all'inizio): 0, d<=y: 0, ring<3: 0
- **PASS** hist (9589 predecessori)
  - senza y/d 0, d<y 0, nati dopo 2026: 0
- **PASS** anni strade (177736 nastri)
  - senza anno 0, dopo 2026: 0; visibili all'inizio 0, nel 1800 7735

## c) Densita' storica

- **PASS** Archaic Massalia (Saint-Laurent and Moulins hills) nel 1500
  - 1284 edifici vivi (57/ha, copertura 48%) contro 881 (39/ha, copertura 51%) nel 2026: rapporto 1.46
- **PASS** Archaic Massalia (Saint-Laurent and Moulins hills) nel 1800
  - 1359 edifici vivi (60/ha, copertura 52%) contro 881 (39/ha, copertura 51%) nel 2026: rapporto 1.54
- **PASS** Hellenistic Massalia (Saint-Laurent, Moulins and Carmes hills) nel 1500
  - 2594 edifici vivi (46/ha, copertura 44%) contro 1289 (23/ha, copertura 52%) nel 2026: rapporto 2.01
- **PASS** Hellenistic Massalia (Saint-Laurent, Moulins and Carmes hills) nel 1800
  - 2694 edifici vivi (48/ha, copertura 48%) contro 1289 (23/ha, copertura 52%) nel 2026: rapporto 2.09
- **PASS** Saint-Victor and the south shore nel 1500
  - 1181 edifici vivi (34/ha, copertura 40%) contro 527 (15/ha, copertura 50%) nel 2026: rapporto 2.24
- **PASS** Saint-Victor and the south shore nel 1800
  - 1018 edifici vivi (29/ha, copertura 47%) contro 527 (15/ha, copertura 50%) nel 2026: rapporto 1.93
- **PASS** Medieval Marseille (Ville haute and Ville basse) nel 1500
  - 3487 edifici vivi (40/ha, copertura 39%) contro 1748 (20/ha, copertura 45%) nel 2026: rapporto 1.99
- **PASS** Medieval Marseille (Ville haute and Ville basse) nel 1800
  - 3614 edifici vivi (41/ha, copertura 42%) contro 1748 (20/ha, copertura 45%) nel 2026: rapporto 2.07
- **PASS** Louis XIV extension (1666-1700) nel 1800
  - 3466 edifici vivi (43/ha, copertura 53%) contro 2679 (33/ha, copertura 56%) nel 2026: rapporto 1.29

## d) Corridoi vuoti

- **PASS** -600: nessun corridoio vuoto
  - corridoi_-600.png
- **PASS** -500: nessun corridoio vuoto
  - corridoi_-500.png
- **WARN** 1800: 6 aree vuote allungate
  - #1 217x49 m a (43.29936,5.36285); #2 133x16 m a (43.29860,5.37660); #3 206x24 m a (43.29820,5.38235); #4 329x18 m a (43.29603,5.37157); #5 179x39 m a (43.29518,5.37396); #6 168x29 m a (43.28969,5.36744) — corridoi_1800.png
- **WARN** 1800: 4 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #7 1556x69 m a (43.29722,5.37371); #8 492x42 m a (43.29838,5.36322); #9 369x18 m a (43.28944,5.36347); #10 340x23 m a (43.29784,5.37453)
- **WARN** 1900: 8 aree vuote allungate
  - #1 290x64 m a (43.29970,5.36475); #2 217x49 m a (43.29936,5.36285); #3 133x16 m a (43.29860,5.37660); #4 206x24 m a (43.29820,5.38235); #5 329x18 m a (43.29603,5.37157); #6 138x26 m a (43.29577,5.38309) — corridoi_1900.png
- **WARN** 1900: 5 viali larghi gia' visibili (se aperti sventrando: gutting)
  - #9 1540x73 m a (43.29720,5.37379); #10 588x74 m a (43.30428,5.36665); #11 492x42 m a (43.29838,5.36322); #12 372x18 m a (43.28944,5.36347); #13 344x24 m a (43.29784,5.37458)
- **WARN** 1950: 9 aree vuote allungate
  - #1 290x64 m a (43.29970,5.36475); #2 217x49 m a (43.29936,5.36285); #3 133x16 m a (43.29860,5.37660); #4 206x24 m a (43.29820,5.38235); #5 222x53 m a (43.29670,5.36404); #6 329x18 m a (43.29603,5.37157) — corridoi_1950.png

## e) Costo e schedule

- **PASS** costo dei cambi (6 s)
  - oggetti citta' 1272, cambi in tutto il video 34862, max in un fotogramma 424 (~5 s), costo dei soli cambi ~0.12 h (budget 1.0 h)
- **PASS** drone: velocita' relativa massima (vantage)
  - 0.560 distanze/s (limite 0.6), mediana 0.0044; assoluta max 837 m/s
- **PASS** drone: accelerazione relativa massima (vantage)
  - 0.850 distanze/s2 (limite 1.0), 99% 0.395
- **PASS** drone: jerk relativo massimo (vantage)
  - 2.051 distanze/s3 (limite 2.5), 99% 0.688
- **PASS** drone: distanza minima da terreno e tetti
  - 61 m (soglia 24); dal solo terreno 96 m
- **PASS** drone: discontinuita' (target 0, tagli dichiarati: 0)
  - 0 salti
- **PASS** drone: soste tolte per tempo
  - 0 tolte, 16 tenute, 0 solo sorvolate; hover 92 s, volo 555 s; 
- **PASS** drone: hover quasi fermo
  - non applicabile in modo vantage (la camera si muove sempre; vedi vantage: hover)
- **PASS** drone: voli con gli anni quasi fermi
  - nessun volo >= 12 s sotto 0,4 anni/s (fuori da apertura e finale)  [uniscili: trasforma una delle due soste vicine in cartello]
- **PASS** drone: monumenti visibili durante il loro hover
  - ogni monumento bersaglio ha il corpo costruito a meta' hover  [Confluences: il corpo compariva a fine hover]
- **PASS** drone: distanza della camera
  - mediana 3505 m equivalenti a 35 mm (obiettivo 32 mm); riferimenti: Copenaghen 1397, Parigi 1427, Madrid 2538, Lione 930 (giudicata troppo vicina); soglia 1200
- **PASS** drone: esattezza anni
  - soste: y0 e y1 esatti sulla finestra di hover; cartelli fuori hover esatti; cartelli durante un hover e voli: anni flessibili (il contatore scorre fra le voci)
- **PASS** drone: grafico del percorso
  - qa/drone_path.png
- **FAIL** vantage: citta' >= 35% del quadro (max 3 s consecutivi sotto, esclusi i primi anni)
  - quota media 0.54, p5 0.44; sotto soglia 4 s, tratto massimo 4.0 s ([(135.75, 135.75), (142.5, 142.5), (184.0, 187.75)]); primi anni/titolo sotto soglia 8 s
- **PASS** vantage: inclinazione p95 < 45 gradi
  - p95 36.0, max 36.0
- **PASS** vantage: rotta monotona (nessuna inversione)
  - arretramento massimo 37 m sull'asse; scarto laterale max 1384 m
- **FAIL** vantage: hover: evento sempre in quadro
  - 15/16 hover con l'evento in quadro per tutta la durata; The Saint-Jean quarter is dy 69%
- **PASS** vantage: nessun vuoto > 10 s senza scheda/hover
  - 0 vuoti: []
- **WARN** vantage: mare <= 30% del quadro
  - max 0.41; secondi sopra 30%: 11.0
- **WARN** vantage: camera mai quasi ferma (spostamento < 2% della distanza in 8 s, anno > 10)
  - 44 finestre da 8 s (primo/ultimo: [(76.0, 84.0, 0.019)][(166.0, 174.0, 0.019)])
- **PASS** ritmo: nessun vuoto > 15 s senza stimolo nuovo
  - vuoto massimo 15.0 s (103-118 s)
- **PASS** ritmo: anni/s per minuto
  - 0:00 35.82 | 1:00 14.37 | 2:00 11.40 | 3:00  4.96 | 4:00  2.40 | 5:00  0.58 | 6:00  0.51 | 7:00  0.32 | 8:00  0.49 | 9:00  0.55 | 10:00  0.23 | 11:00  0.08
- **PASS** 16 soste ben formate
- **PASS** soste ordinate e non sovrapposte
- **PASS** didascalie "Titolo (data)"
- **PASS** soste e cartelli sugli anni della story (0,01)
- **PASS** evento forte entro 45 s
  - primo a 15.7 s
- **PASS** notte
  - night_t=663.0017047827022, schedule_marseille_night.json ok

## Immagini

![corridoi_-600.png](corridoi_-600.png)
![corridoi_-500.png](corridoi_-500.png)
![corridoi_1800.png](corridoi_1800.png)
![corridoi_1900.png](corridoi_1900.png)
![corridoi_1950.png](corridoi_1950.png)
