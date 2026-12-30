# Venezia, dati (24/12/2026)

Stato: story scritta; `data_venezia/` NON generata; non esiste `prep_venezia.py`. `kit build`, `view_gate`, `regia_check`, `gate --water-only`, render: NON eseguiti.

## Scaricato davvero (prova in scratchpad, non persistente)
- Overture Maps 2026-12-16.0, bucket ufficiale `overturemaps-us-west-2` (pyarrow, S3 anonimo), bbox lon 12.28-12.40, lat 45.40-45.47:
  - edifici 10.574 (10.273 OSM, 301 Microsoft ML); con altezza 3.696, con piani 2.394;
  - acqua 778 elementi (537 canali, 66 drain, 89 water, 2 lagoon);
  - strade 8.095 segmenti, 1.452 di ponte.
  - Il bbox NON copre Burano, Torcello, Lido sud, Mestre/Marghera: allargare prima del render.
- Copernicus GLO-30 `N45_00_E012_00`: solo intestazione verificata (200, 32 MB), non scaricato.

## Host bloccati o non raggiungibili
- 403 dalle regole di rete: `geoportale.comune.venezia.it`, `dati.venezia.it`, `www.treccani.it`, `stac.overturemaps.org`.
- Connessione resettata o senza risposta: `www.istat.it` (R05_11 sezioni e `dati-cpa_2011.zip`), `download.openstreetmap.fr`, `overpass-api.de`, `download.geofabrik.de`; `overpass.kumi.systems` 504.
- Quindi le epoche ISTAT 2011 NON sono state scaricate ne' verificate.

## Documentato / stima
- Documentato (fonti in `story.json`): date di cartelli, soste, monumenti, riempimenti, regimi.
- Stima: anni di OGNI edificio (nessun dato per edificio), anelli delle 13 zone e le loro finestre `born`, altezze d'epoca, popolazione prima del 1951 (e 2022 = "sotto 50.000"), forma e misure dei monumenti, anelli dei terreni bonificati, profondita' delle acque alte, posizione dei ponti.
- Edifici OSM attuali nelle zone (predecessori possibili): totale 6.356; nelle zone con `born` <= 900 sono 1.379 (soglia 100). Rialto 293, San Marco 856, Olivolo 230; Castello 926, Dorsoduro 567, Santa Croce 655, San Polo 391, Cannaregio 626+478, Arsenale 74, Giudecca 390, S. Giorgio 22, Murano 848.
- Edifici dentro gli anelli bonificati: Marittima 109, Sant'Elena 111, Tronchetto 30, Sacca Fisola 63 (devono nascere dopo l'anno di bonifica).

## Come generare i dati (proposta)
1. Edifici: Overture/OSM (come sopra); altezza = height, poi piani x 3,3, poi per epoca.
2. Anno: ISTAT 2011 per sezione (R05) se si ottiene l'accesso, come in `prep_genova.py`; se no, dalla zona (finestra `born`) e dagli anni di `history.water`. Dichiarare "estimate by district" (gia' nelle fonti a schermo).
3. Ogni edificio dentro un anello di `history.water` nasce non prima del `from`.

## Acqua, canali, rive, laguna
- Terra = poligoni delle isole (costa OSM) MENO i canali; la laguna e' acqua ovunque fuori. Non usare `land_from_buildings` ne' `land_close` alto: chiuderebbe i canali (stretti 3-10 m). Partire da `land_close` 0-2 e misurare.
- 0 edifici sull'acqua: scartare quelli col centro fuori dalla terra; eccezioni solo per costruzioni storiche su pali (casoni, squeri), da elencare a mano.
- Rii terra': le date in Wikipedia IT "Rio tera'" (1710-1968) non sono geometrie; nella story c'e' solo via Garibaldi (gutting). Oggi appaiono come calli dal primo anno: limite dichiarato.
- Ponti: i 1.452 segmenti attuali non hanno data; farli comparire con il quartiere. Rialto e' un monumento (1591); prima c'e' solo il cartello.
- Rilievo: laguna piatta. Il DSM contiene gli edifici: mettere la terra a quota fissa (circa 1-1,5 m) invece del DEM.
- Lungo i canali l'edificato e' fitto: controllare a occhio i canali nella LIGHT (rischio: spariscono dalla camera alta).
