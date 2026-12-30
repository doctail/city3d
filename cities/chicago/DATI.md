# Chicago: anni di costruzione (misurato il 29/12/2026)

Fonte: `data.cityofchicago.org` `syp8-uezg`, 820.606 sagome. Script: `check_anni.py` (CSV in `d/`: b.csv = attributi, s.csv = `shape_area`, `bldg_name1`).

## Cosa manca [Certain]
- Con anno 54,4% (centro 5 km 53,5%).
- Senza anno 373.921; 366.765 di questi non hanno neppure superficie e piani.
- Area della sagoma: mediana 490 (piedi quadrati) senza anno, 1.302 con anno.
- Sagome >= 800 piedi quadrati: 417.536 con anno, 56.304 senza (88% con anno).
- Torri >= 10 piani nel centro: 96,5% con anno.
- Anni fermi al ~2008: 239 edifici nel 2010, meno di 70 l'anno dopo. Picco 2006 (14.778) sospetto.
- Senza anno anche Wrigley Building (27 piani).

## Lettura [Likely]
- I piccoli senza anno sono in gran parte garage e capanni dietro le case.

## Cook County: unione VERIFICATA (29/12) [Certain]
Script: `check_cook.py`. File in `d/`, da `datacatalog.cookcountyil.gov/resource/<id>.csv`, township_code 70-77:
`x54s-btds` year=2025 (res.csv: pin, char_yrblt), `3r7i-mrz4` year=2025 (con.csv), `csik-bsws` (com.csv: keypin, pins, yearbuilt), `pabr-t5kh` (par.csv: pin, pin10, x_3435, y_3435).
- Unione: sagoma -> particella con il centro piu' vicino (80 piedi), anno per pin10.
- Sagome >= 800 senza anno: recuperate 43.801 su 56.303 (78%); il totale >= 800 passa da 88% a 97%.
- Controllo su sagome con anno: differenza mediana 1 anno, 90% entro 3 [le due fonti sono probabilmente lo stesso catasto, Likely].
- Wrigley Building 1923; Water Tower e Shedd Aquarium: assenti (a mano).

## Regola di riempimento
1. Anno della sagoma; se manca, Cook County.
2. Piccoli (< 800) senza anno: edificio datato piu' vicino (96% ne ha uno entro 100 piedi).
3. Resto: mediana degli 8 vicini (errore: mediana 3 anni, 90% entro 39).
4. Monumenti e torri dopo il 2008: a mano.

## Aperto
- Verificare se nelle sagome mancano del tutto le torri costruite dopo il 2008.
- Prima del 1871 (incendio) la citta' va ricostruita: l'archivio contiene solo gli edifici di oggi.

## Torri e altezze (29/12)
Script `check_torri.py`, risultato `torri_osm.json` (340 torri). File in `d/`:
- osm.json: overpass.openstreetmap.fr, Chicago (Q1297): building con height>=100 o levels>=28, building:part con height>=150, `out tags center`.
- g.geojson: `syp8-uezg` con shape_area>3000 o stories>=10 (bldg_id, the_geom, year_built, stories, bldg_name1).

Risultato [Likely: confronto per distanza, anno da OSM, sagoma o particella Cook]:
- Torri: 275 corrette, 41 con sagoma troppo bassa o senza piani, 24 senza sagoma.
- Dal 2009: 50 torri; 20 assenti, 17 con la sagoma vecchia, 13 corrette.
- Cinque torri senza alcun anno; alcune senza nome in OSM (anche la piu' alta, 349 m).

Altezze [Certain]: 12,9% delle sagome >= 800 non ha il numero di piani (61.241).

Proposta (non applicata):
1. Le 340 torri prendono sagoma e altezza da OSM, al posto delle sagome comunali (credito OSM/ODbL in descrizione).
2. Anni delle torri dal 2009 controllati a mano (start_date in OSM quasi sempre vuoto).
3. Senza piani: altezza tipica degli edifici vicini.

## DATI PRONTI (29/12): `data_chicago_src/`
`python prep_chicago.py RAW_DIR DATA_DIR` (sostituisce la "Proposta" sopra). Origine (0,0) = State & Madison 41.8819,-87.6278.
RAW: g10.geojson (`syp8-uezg`, within_circle 10 km: bldg_id, the_geom, year_built, stories, bldg_sq_fo, shape_area), b.csv, s.csv, res/con/com/par.csv (sopra),
osmg.json (stessa query Overpass delle torri, con `out geom`: `out tags geom` perde le relazioni). Torri: `torri_ctbuh.csv` da `get_ctbuh.py` (CTBUH, solo completate).
- 141.566 edifici, raggio 10 km; tolti 77.327 garage/capanni.
- Anno: 114.854 sagoma, 21.278 Cook, 373 CTBUH, 5.061 stimati dai vicini.
- Torri: anno e altezza CTBUH su contorno OSM (308) o sulla sagoma comunale (65); 7 senza sagoma.
- Altezza stimata dai vicini: 31.043 (22%).

Da correggere a mano (monumenti):
- Water Tower (1869): risulta 13 m, 1966.

Non fatto: storia (`story.json`), monumenti, regia, render.

## Acqua, parchi, strade, ponti (29/12)
`python prep_geo.py RAW_DIR DATA_DIR`, dopo `prep_chicago.py` (riscrive buildings.json).
RAW: zip TIGER (`www2.census.gov`: GENZ2023 cb_2023_us_county_500k; TIGER2023 AREAWATER 17031 17043 17097 17197 18089),
Overpass (overpass.openstreetmap.fr, riquadro 41.785,-87.760,41.978,-87.500, `out geom`/`out tags geom`): o_roads.json (highway fino a residential + rail/subway/light_rail senza tunnel),
o_parks.json (leisure=park, way e relation, `out geom`), o_navy.json (name="Navy Pier").
- 141.555 edifici, 0 sull'acqua (12 tolti); Navy Pier aggiunto come terra, anno 1916.
- 128 ponti; strade e ferrovie con anno dagli edifici vicini [Guessing per la singola via].
- Credito in descrizione: OpenStreetMap (ODbL), City of Chicago, Cook County, US Census, CTBUH.

Da fare nella storia: costa e terre di riporto (lungolago, fiume spostato negli anni 1920) sono quelle di oggi; anni dei parchi storici.

## Storia (story.json, 29/12/2026)
- 69 cartelli (24 "umani"), 8 capitoli, 5 soste, preset story_first, 660 s. Titolo: "Chicago: The City That Burned and Built Higher | 193 Years in a 3D Timelapse".
- Gate: regia_check OK, view_gate OK. `kit qa` ROSSO solo in d) (corridoi vuoti 1900/1933/1950 e 3 ritagli di nastro autostradale < 100 m2).
- Autostrade: corridoi.py -> history.gutting (case fino al 1960); nastri autostradali datati 1960 (prep_geo.py).
- Da controllare: perimetro dell'incendio 1871 (a mano), altezza Water Tower (47 m), cartelli con conf "low". Cartella cities/chicago/ non ha ancora METADATA/descrizione.

## Prima prova fotogrammi (29/12/2026, locale, 960x540, ~12 s/fotogramma su 4 CPU)
- kit qa: nessun FAIL (WARN). Corridoi ferroviari dichiarati in story.qa.accept.
- Corretto: autostrade sul fiume, Lake Point Tower datata 1916, città del 1833 troppo piena (history.growth), suolo urbano a riquadri (urban_tile=1000: prima oltre 27 min, ora pochi minuti).
- DIFETTI APERTI: fronte lago sud 1871-73 coperto all'80% senza strade (predecessori di zona + lotti dei corridoi); case del 1833 uniformi e a blocco; 12 predecessori sul bordo dell'acqua; l'incendio non è stato ancora visto in un fotogramma.
- `kit build` ora dura ~5 min (con growth).

## Seconda prova (30/12/2026): difetti e colori
- Colori naturali (city.look + palette us_industrial smorzata), acqua blu-grigia, vetro grigio.
- 1833: 140 capanne sparse (history.lost) al posto dei blocchi fitti; history.zone_max_area=700.
- Corridoi autostradali: history.gutting con fill=0.3 e keep_roads=True (opt-in nuovi in kit/hist_kit.py e kit/qa.py: niente controllo nastri/vuoto su questi).
- Incendio: style 'blaze', regia.lock_keep_disaster=True (opt-in in kit/regia_kit.py e kit/view_gate.py).
- kit qa WARN, regia_check OK. view_gate ROSSO 2:03-2:12 ("citta assente"): e' il quartiere che brucia.
- Da fare: fiamme ancora a cono; perimetro dell'incendio disegnato a mano; LIGHT e QA di regia sul video intero.

## Anteprima regia (30/12/2026): 264 fotogrammi, uno ogni 2,5 s - ROSSO
- 1875-1960: centro quasi vuoto (probabile causa: history.zone_max_area=700 toglie i predecessori sotto i grandi edifici).
- 2:12: finito l'incendio la camera salta in un altro quartiere; i cartelli sull'incendio stanno sul posto sbagliato.
- 0:40-7:00: inquadratura quasi sempre uguale sul lungolago, molto prato vuoto.
- Fiamme a cono. Anteprima senza overlay vero: non vale come GATE LIGHT.

## Correzioni del 30/12/2026 (dopo anteprima rossa)
- Centro 1875-1960: history.zone_big (isolati medi al posto dei grandi fabbricati). Opt-in in kit/hist_kit.py.
- Camera: regia.orbit (mancava) + tappe su aree con orbit_d; scartate le tappe su canale, macelli e fiera (nessun volume modellato li').
- Incendio: fires[].soft_flames (build_render.py), transparent_max_bounces 16 solo con quella chiave. Ponti: style.bridge_fix.
- genera_story.py e' superato: la fonte valida e' story.json.
- Secondo giro: fiamme piu' rade e scure, Water Tower in pietra chiara, tolta la tappa Navy Pier (solo molo e acqua). Edifici >25 m fuori dalla terra: 1 su 1597 (a 5,8 km dal centro).
- Terzo giro: 9 altezze false da torri.csv (cloni di Lake Point Tower, Aon, Prudential) riportate a 12-40 m in data_chicago/buildings.json; binari a quota 0,14 (style.rail_fix, erano complanari alle strade = linee nere); tolti i cartelli Stockyards, chiusura macelli e fiera 1933 (li' non ci sono edifici nel modello), Bronzeville legato alla sua area; crescita 1850/1860 ridotta (history.growth); fiamme semitrasparenti con nucleo.

## Durata e strade (30/12/2026)
- Durata 512 s (la musica), 40 schede. 660 s era il default del kit.
- Superstrade: la build (roads_pass) anticipava i pezzi stretti alla data del quartiere (comparivano dal 1850). Ora hanno `hwy`=1 e anno 1960 sul tracciato OSM motorway, in `data_chicago_src/roads.json.gz`.
- Tolte Bronzeville (quartiere quasi vuoto nel modello) e le schede di torri che non si distinguono; fiamme piu' spente.

## Overlay e popolazione (30/12/2026)
- Popolazione: tutti i censimenti 1840-2020 (prima il contatore interpolava 1890-1950 e nel 1930 segnava 2,4 M invece di 3,4 M).
- Scritta del riepilogo abbassata (copriva il contatore). Water Tower in pietra smorzata (era giallo acceso).
- Anteprima con overlay vista ogni 2,5 s (205 fotogrammi, 18 fogli). Non e' il gate ufficiale `kit/qa_light.py` su mp4.

## Citta' moderna schiarita (30/12/2026, richiesta del proprietario)
- `city.city_overrides.exposure_years`: -2.05 fino al 1960, -1.65 dal 1995; vetri e finestre piu' chiari (story.json).
- Edifici col centro sull'acqua: 0 su 141.554 (tolto un capanno del 1913). Misura sul centro dell'impronta, contro `land.json`.
