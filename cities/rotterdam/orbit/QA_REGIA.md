# QA regia Rotterdam (Long, orbit_high, 600 s, night 540 s) — apertura rifatta 22/12/2026

## Apertura 22/12/2026 (ordine del proprietario: nessun momento vuoto o lento, primi 30-60 s veloci)
Problema misurato (schedule 18/12): 10-36 s = 28 anni in 26 s con 3 soste da 6 s ferme, camera in orbita lenta a 1400 m (fotogrammi a 10, 13, 16 s quasi identici); 1500 a 109 s. Script: `qa_apertura.py` (anni/s, edifici vivi IN QUADRO col frustum 35 mm 16:9 ogni 2 s, anno monotono, buchi, camera ferma, schede), `kit.regia_check`, `qa_corrispondenza.py`.
Cambi: schede 1340-1400 da 4,0 s, 1400-1500 da 3,5 s, 1500-1700 da 4,0 s (testi e date invariati); `regia.early` {until_year 1700, rate_mul 3, creep 1,5}: anni 10-12 a/s fra le schede e +1,5 a/s DURANTE le schede (la citta' non e' mai ferma); Laurenskerk 9,5 s (era 11); tolta la scheda [Guessing] 'Moats and gates' (nessuna fonte datata); 'Delfshaven harbor' 1425 -> 1560 (nel 1425 Delfshaven ha 19 edifici nei dati: 19 in quadro; nel 1560 507; testo invariato "dug in 1389"); bersagli delle schede 1351-1500 sul centro di dove nascono gli edifici (hist.json: il borgo cresce verso ovest lungo la Rotte, x 640 -> -180 m); camera: centro del giro (c_path) e quota (alt_path, nuovo opt-in) che seguono il borgo: 460 m a 1340 -> 1000 m a 1500 -> 1400 m dal 1650 (tutto il borgo in quadro e grande invece di puntini), giro piu' veloce nei primi 64 s (orbit.spin, nuovo opt-in in `kit/regia_kit.py`: 3,2 gradi/s, poi rallenta; era 0,9) e avvicinamento del pan anche con alt_path (orbit.alt_pull). Anno 1940: la sosta del 14 maggio finiva a 1940.5 e la scheda seguente e' a 1940.45 (anno indietro di 0,05): sosta a 1940.4. Durata 700 -> 600 s (night_t 540): la musica va in loop, la durata si adegua; ritmo oltre il 1700 invariato (1700->1800: 45 s prima, 42 ora; 1900->2000: 218 s, 217 s).
| misura | prima (18/12) | dopo (22/12) |
|---|---|---|
| 1500 raggiunto a | 109 s | **53 s** (1600: 162 -> 88 s; 1700: 214 -> 118 s) |
| anni/s medi 10 s -> 1500 | 1,6 | 3,7; nelle corse 10-12 |
| secondi con >= 5 anni/s (10 s -> 1500) | 0% | 28% (il resto sono schede da 3,5-4 s con la citta' che cresce) |
| secondi con anno fermo (<0,5 a/s) 10 s -> 1500 | 49% | 19% (Laurenskerk, hover) |
| schede 10-60 s | 5 (6 s) | 8 (3,5-4 s) + Laurenskerk |
| edifici in quadro 12-60 s (ogni 2 s) | 19 (Delfshaven 1425) - 497 | **72 (hover Laurenskerk) - 720**, tutti >= 60 |
| intervallo senza scheda/evento > 8 s, primi 120 s | 49-57 s | **0** |
| camera ferma (pos<300 m e sguardo<150 m in 8 s, anno +10), tutto il video | 7 tratti (`regia_check` senza --aware) | **3** (83-93 s hover Waterstad, 110-119 s, 153-169 s); con --aware (hover dichiarati) 0 |
| anno indietro dopo il rewind | 1 (1940.5 -> 1940.45) | 0 |
| schede con bersaglio fuori campo / istanti con <20 edifici vivi | 0 / 0 | 0 / 0 (56 schede) |
| tempo morto > 10 s (tutto il video) | solo 640-688 | solo 540-588 (notte + CTA + fonti) |
| gate acqua monumenti (`kit gate --water-only`) | PASS | PASS (0 FAIL su 511 campioni) |
| `kit qa rotterdam` | 0 FAIL | 0 FAIL (WARN solo di dati hist e dello schedule legacy in radice, come prima) |
Piano rado `long/piano.json`: 6.662 fotogrammi su 14.400 (46%, passo 4, pieni 0-20 s e 530-600 s). Dati: fra 1480 e 1580 hist.json non ha edifici nuovi nel nucleo (720 fissi): la crescita visibile e' solo del contorno (limite dei dati, non della regia).
Non verificabile qui: aspetto reale dei fotogrammi (niente bpy/GPU); l'inquadratura e' misurata con i centroidi in un frustum, i primi fotogrammi veri si vedono nella prova del pod (GO_POD.md: 6 fotogrammi dell'apertura).

# Misure del 18/12/2026 (superate nei punti sopra dove diverso: durata 700 s, piano 7.263, primi 90 s a ritmo lento)
Misurato in locale su `long/schedule_long.json` (generato da `make_orbit.py` dopo `wire_monuments.py`). Script: `kit.regia_check`, `qa_corrispondenza.py` (questa cartella). Edifici vivi = `data_rotterdam/hist.json` + `buildings.json` (anno schedule, entro 1000 m dal bersaglio camera).

## Cambi di oggi
- APERTURA: il video parte dal **1340** (era 1300: 6 edifici vivi nel 1300, 118 in quadro nel 1340, 295 vivi). Tolti la sosta diga 1300-1340 e le schede 1300.4/1307; `open.rewind_to` 1340, `city.start_year` 1340, `story_lead` 0.8 s. Titolo: **EVOLUTION OF ROTTERDAM | 3D City Timelapse (1340-NOW) | No AI**; capitolo I e cartello "1340 TO NOW / 686 YEARS". Come il vecchio video (1340).
- Bersagli area antichi (1300-1550, 1852, 1869) riportati dove i dati hanno edifici: i primi edifici stanno a 51.9215,4.4878, non a 51.9215,4.4770 (650 m a ovest, dove cadeva la diga: 0 edifici entro 350 m). c_path parte da li'.
- Anno sempre crescente: le soste (porto 1962-2004, Waterstad, Laurenskerk 1449-1525, Hef, Van Nelle, Erasmus...) coprivano schede successive e l'anno tornava indietro dopo la sosta (es. 2004 -> 1962). Ora `y1` di ogni sosta si ferma prima della scheda seguente (la crescita del monumento resta in lm_y0/lm_y1).
- Schede generiche [Guessing] spostate per chiudere buchi (Moats 1395, Wine 1700, Silting 1730, Shipyards 1762); Delfshaven harbor 1389 -> scheda a 1425 (testo "dug in 1389"): nel 1389 Delfshaven ha 0 edifici nei dati. `lm_y0/lm_y1` di Witte Huis, Hotel New York, De Rotterdam, Centraal e delle soste allineati alle fasi dei modelli.

## Misure (schedule nuovo)
- Schede 60, soste 16, zoom monumento (lm_year) 13, durata 700 s, nessun cold open. Anno mai all'indietro dopo il rewind (prima: 9 salti).
- Tempo morto >10 s: solo 640-688 (notte + CTA + fonti, come NYC/Lione). Zero altrove. Primi 90 s: intervalli senza scheda/sosta >8 s = 0-10 (titolo + rewind 1722->1340 sulla citta') e 49-57 (8 s, anno 1395->1425 in movimento, camera in movimento).
- Primi 90 s (t:anno/anni-s/edifici in 1000 m): 12:1340/0/118, 18:1346/4/151, 24:1351/0/189, 30:1368/0/252, 42:1391/4/319, 54:1413/4/456, 66:1434/0/556, 78:1449/0/650, 90:1463/3/685. Prima: 12-21 s a 1300 con 2-34 edifici. Prima scheda a 10.4 s, poi 19.3, 29.8, 43.1, 57.2, 65.5, 75.8 (sosta Laurenskerk). Nessuna sosta ferma >8 s nei primi 60 s.
- Camera ferma >8 s con anno +10 (`--aware`, hover dichiarati): **0 tratti** (prima 2). Senza --aware 7 tratti, tutti nell'orbita lenta fra le schede (NYC ne ha 14, Parigi 13).
- Corrispondenza scheda/camera: 57 schede con bersaglio, centro camera a meta' scheda entro max(1.3 R, 450 m): 0 errori. Istanti (ogni 5 s, anno >1330) con <20 edifici vivi entro 1000 m dal bersaglio camera: 0. Minimo: Delfshaven 1425 con 20-23 edifici (borgo piccolo, dati).
- Zuid: c_path attraversa la Maas dal 1872; bersagli area su Feijenoord (ora 51.9100,4.4950), Katendrecht, Charlois, IJsselmonde, Waalhaven, Maashaven, Kop van Zuid, KPN, sosta finale Zuid; 47 campioni da 5 s (oltre al rewind) con camera a sud della Maas.
- Euromast: sosta dedicata 11 s (490-501 s), crescita 1958.5-1960.4 (+25%); Erasmus Bridge: sosta 11 s (554-565 s), crescita 1990-1996.5 (+25%); Maastoren e Markthal 11 s; Cube Houses e Stadhuis sono schede da 11 s con zoom.
- Velocita' anno fuori dalle soste: ~4 anni/s (rmax 30). Piano rado `long/piano.json` rifatto: 7.263 fotogrammi su 16.800 (43%, passo 4, pieni 0-20 s e 630-700 s).
- Monumenti: tutti i 14 modelli veri collegati (profile_stack). `kit gate --water-only`: PASS (GATE_WATER.md). Terreno: Rotterdam piatta, nessun DEM (`dem.npz` assente per scelta), z minimo di ogni parte = 0 per tutti i 14 monumenti: nessuno sotto/sopra terreno.

## Difetti aperti (dettagli e azioni in TODO_POD.md)
1. `roads.json` presente in locale (185.018 nastri, `kit qa` b PASS) ma non tracciato; vedi TODO_POD.md 1.
2. fires.json/bridges.json non prodotti dal hist legacy: bombardamento e ponti storici solo descrittivi.
3. `kit qa` dati: FAIL Rotte dam core 1340 (0 edifici nella zona della story, ring a 4.4785; i dati stanno a 4.4878), Schiedam 1340, Delfshaven 1500 (0.21), Charlois 1800 (0.04); curve di hist_rotterdam.py e zone della story non coerenti, non toccato.
4. Il QA di kit legge ancora lo schedule legacy in radice (326 s), non l'orbita.
5. Anni dei bacini in story.history.water = harbours_rotterdam.py [Guessing].
6. Durata 700 s oltre la musica waking_monument (511 s): la musica va in loop (ordine del proprietario: la musica segue il video); la durata si adegua se serve.
7. Schede senza fonte datata ([Guessing]): Moats, Wine and grain, Silting, Shipyards, Herring, River port, Markets: date indicative, testi senza anno.
