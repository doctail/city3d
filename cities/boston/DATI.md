# Boston: dati (29/12/2026). Fonti e ricerca: athens-properties `report/RICERCA_CITTA_USA_2026-12-29.md`
- `python fetch_boston.py RAW` poi `python fetch_boston_towns.py RAW` (una volta) poi `python prep_nyc.py RAW DATA`. Centro 42.3585,-71.0600.
- Comune di Boston: 128.613 sagome, 96,7% con anno; altezze 2010 (piedi -> metri, max 240 m); 4.228 anni stimati dai vicini.
- Prima del 1800: 50 edifici; prima del 1850: 861. Le origini (1630-1870) vanno ricostruite nella story (zone, costa storica/riempimenti).
- Cambridge, Somerville, Brookline: vuote nei dati del Comune; aggiunte con `fetch_boston_towns.py` (MassGIS): Cambridge 13.557, Somerville 14.606, Brookline 9.108 sagome (quasi tutte con anno; altezza da numero di piani). Totale 165.884, 97,3% con anno, 4.556 anni stimati.
- Da fare: controllo edifici su acqua (193 nel solo Comune, da verificare i moli), strade, rilievo, `cities/boston/story.json`, monumenti.
