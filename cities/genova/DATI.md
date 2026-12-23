# Genova, dati (22/12/2026)

File: `city_genova.json`, `data_genova.sh`, `prep_genova.py`. Uso: `WORK=<cartella fuori repo> PREP=1 bash data_genova.sh`.

## Verificato (eseguito in locale)
- Comune CS: `V_EPOCA_PREVAL_CS.zip` (200 KB, EPSG:3003, CC BY 4.0), dal bucket ufficiale `opendatacomunegenova.s3.eu-south-1.amazonaws.com`. 2.281 poligoni, ~47 ha, campo `EPOCA` = SECOLO (non anno):
  XII 9, XIII 16, XIV 12, XV 41, XVI 191, XVII 241, XVIII 476, XIX 793, XX 470, specialistico 29, sotto strada 3.
  2.095 poligoni su 2.281 hanno un edificio OSM sotto; OSM copre l'88% della loro area. OSM unisce molti corpi: 1.754 edifici OSM prendono l'anno dal dataset.
- ISTAT 2011 Liguria (R07): 3.276 sezioni nel riquadro. URL in `city_genova.json`.
- OSM Liguria da `download.openstreetmap.fr` (87 MB): 45.956 edifici nel riquadro 20x20 km; 43.845 ISTAT, 1.754 Comune, 357 senza dato (1950-2005 a caso); 9 scartati perche' sull'acqua.
- Per secolo: 1100 7, 1200 13, 1300 10, 1400 28, 1500 161, 1600 1.205, 1700 1.363, 1800 12.102, 1900 30.358, 2000 709.
- Strade 18.728, parchi 121, rilievo max 1.213 m (gia' x1,2). Costa/porto/moli controllati su una mappa piatta: allineati.

## Assunzioni (non sono dati)
- Anno dentro il secolo/classe: estratto a caso.
- ISTAT "prima del 1919" fuori dal centro: 85% 1840-1918, 15% 1600-1840.
- Altezze senza tag OSM: per epoca. Centro (0,0) = 44.4071 N 8.9340 E, raggio 10 km (Voltri escluso).

## Limiti / per la story
- Sono edifici di OGGI: prima del 1500 solo ~60. La citta' antica/medievale e i demoliti (es. Via Madre di Dio) vanno fatti con `history` in story.json (predecessori), e il porto storico con `history.water`/landphases (i moli moderni ci sono fin dall'anno 0 nella terra).
- Se si rigenera `city_genova.json` con `kit/city_json.py`, la story deve avere in `city`: slug genova, lat0 44.4071, lon0 8.934, radius_m 10000, osm_pbf, istat_basi, istat_dati, dem_base 2, dem_exag 1.2, land_half_m 40000, min_area_m2 12 (valori nel json attuale); `data_dir: data_genova`, `data_source: custom`.

## Host
- `jeodpp.jrc.ec.europa.eu` (GHSL): autorizzato, ma il server risponde 301 verso `joint-research-centre.ec.europa.eu/temporary-unavailability-services_en` (servizio JRC temporaneamente non disponibile, 22/12). `far_genova.npz` completo NON generato. Parziale (rilievo + WorldCover, senza epoche dell'urbanizzato: BY=9999) in scratchpad `far_partial/`. Rilanciare `data_genova.sh` o `tools/fetch_far.py` quando JRC torna su.
- `download.geofabrik.de`: connessione chiusa ("reset by peer"); sostituito da openstreetmap.fr.
- Non serviti/negati, non necessari: `mappe.comune.genova.it`, `smart.comune.genova.it`, `geoportal.regione.liguria.it`, `geoservizi.regione.liguria.it`.

## Non verificato
`hist_genova`, `kit build/qa`, render, `kit pack` (servono la story); esecuzione sul pod.
