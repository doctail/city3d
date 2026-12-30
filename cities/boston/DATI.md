# Boston: dati (29/12/2026). Fonti e ricerca: athens-properties `report/RICERCA_CITTA_USA_2026-12-29.md`
- `python fetch_boston.py RAW` poi `python fetch_boston_towns.py RAW` (una volta) poi `python prep_nyc.py RAW DATA`. Centro 42.3585,-71.0600.
- Comune di Boston: 128.613 sagome, 96,7% con anno; altezze 2010 (piedi -> metri, max 240 m); 4.228 anni stimati dai vicini.
- Prima del 1800: 50 edifici; prima del 1850: 861. Le origini (1630-1870) vanno ricostruite nella story (zone, costa storica/riempimenti).
- Cambridge, Somerville, Brookline: vuote nei dati del Comune; aggiunte con `fetch_boston_towns.py` (MassGIS): Cambridge 13.557, Somerville 14.606, Brookline 9.108 sagome (quasi tutte con anno; altezza da numero di piani). Totale 165.884, 97,3% con anno, 4.556 anni stimati.
- Da fare: controllo edifici su acqua (193 nel solo Comune, da verificare i moli), strade, rilievo, `cities/boston/story.json`, monumenti.

## Storia (29/12/2026)
- `story.json` si genera con `tools/make_story.py` (non modificarlo a mano): 49 cartelli, 10 monumenti, costa 1630-1995 a fasi, 660 s. Date: `tools/check_facts.py` (controlla solo che anno/numeri compaiano nella pagina Wikipedia).
- `qa/fix/fix_water.py`: edifici solo su terreno gia' riempito; diradati i villaggi antichi.
- Verdi: regia_check story_first, view_gate. Edifici sull'acqua (centroide): 0 nel 1650, 4 nel 1800, 172 nel 1850, 27 nel 2026.
- Da fare: trattini di terra in mare (pezzi <450 m2 della costa moderna), 1878 Emerald Necklace da verificare (Wikipedia 429), DEM, strade, monumenti visti in render, LIGHT. Nessun GO.

## Render di prova (29/12/2026)
8 fotogrammi 1280x720 8 campioni, CPU 4 core: 13 s a fotogramma; costruzione scena 65 min (64 min solo "suolo urbano dalle impronte", 619731 triangoli). Difetti: riempimenti Back Bay e spezzoni chiari sull acqua (1856), blocco di tetti grigi inclinati (1915), 1630 troppo edificata, strade bianche molto forti. Custom House e Bunker Hill passati da mattone a pietra (non ri-renderizzati).
Con urban_tile=1000: suolo urbano da 3824 s a 143 s, scena pronta in ~3,5 min; fotogramma 2026 identico a vista, torri in pietra.

## Correzioni (30/12/2026)
urban_ground_timed (suolo e isolati solo su terra gia riempita); South End ridisegnato; 1630 diradata; strade #a9a294; autostrade solo dal 1950 (HWY_MIN=1950, marchio hwy in roads.json). Strade: rigenerare con HWY_MIN=1950 python3 prep_nyc_roads.py data_boston, gzip in data_boston_src, togliere data_boston/roads_orig.json, poi kit build. Restano: edifici sull acqua 189 (1850), 27 (2026); DEM; camera ferma (10 intervalli); tempo morto 624-648 s.

## Seconda tornata (30/12/2026)
fix_water: finestre di terra unite (un edificio ricompare dopo il riempimento), banchine per 30 edifici sui moli, scalo ferroviario Back Bay in ghiaia 1872-1963. Camera orbit.deg_s=1.7 (0 intervalli fermi). glint_free (niente macchia di sole). 1878 confermato da ricerca web. Sull acqua: 0 (1 residuo nel 1880 e 1950 con il conteggio a centroide). Restano: tratto 624-648 s senza schede (e il recap), DEM non fatto, LIGHT dopo il render, costo pod da misurare.

## Durata (30/12/2026)
Da 660 s (default del kit) a 515 s (8:35, 12.360 fotogrammi): 49 schede intere, nessuna sovrapposta. A 495 s gli anni saltavano tra le schede.
