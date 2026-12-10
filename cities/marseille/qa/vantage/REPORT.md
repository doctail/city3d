# Marseille - regia "vantage" (branch yb/marseille-vantage)

Punto di vista: un solo punto sul lato mare/Vieux-Port (azimut 205), perche' li' l'inizio e' su terreno senza edifici (350 m, anno -600) e da li' una retta verso la citta' 2026 la tiene tutta in quadro.

Verdetto: PARZIALE. Percorso unico, senza giri ne' inversioni (37 m), citta' in quadro (media 54%), nessun vuoto > 10 s, qa WARN e gate WARN (0 FAIL), ma visivamente restano difetti.

## Misure (schedule_marseille.json, 678 s, 16272 fotogrammi, invariati)
- Quota citta' nel quadro: media 0.55, p5 0.44; sotto 35%: 0 s dopo i primi anni (picco 0.2 s). Inclinazione p95 36 gradi, lente 32.
- 16 hover, evento in quadro 100% in tutti. Vuoti senza scheda > 10 s: nessuno.
- Soglie relative della camera (qa.py VANT_LIM v 0.6, a 1.0, j 2.5 distanze/s): EMPIRICHE, ricavate dal minimo ottenuto, non da una norma; piu' severe (0.15/0.3/0.8) non si rispettano con gli avvicinamenti di hover da km di distanza.
- Ombra/acqua/navi: solo camera cambiata (schedule.drone.stays e build_render invariati); costo/fotogrammi invariati.

## Difetti reali visti nei 339 fotogrammi (fogli frames/foglio_01..10.jpg, ogni 2 s)
- 26-210 s e 1860-2026: camera quasi ferma (44 finestre da 8 s con spostamento < 2% mentre l'anno avanza > 10 anni); effetto "vista fissa" con la citta' che cresce.
- Primi secondi (anno -600): nucleo minuscolo.
- 1900-2026: il centro denso e' tagliato in basso a sinistra e circa 40-50% del quadro e' campagna (borghi reali ma monotoni).
- t=0-2 s: inquadratura a livello strada della citta' 2026 (rewind iniziale), non rivista.
- Hover King Rene (184-188 s): mare 39%; hover Saint-Victor (136-142 s) e forti di Luigi XIV: zoom rapido (0.7 distanze/s al massimo).
- 9 schede su 36 di zone/monumenti non in quadro quando appaiono (non-hover).

File: metriche.txt, percorso.png, check.py, sheet.py. I singoli fotogrammi jpg non sono nel repo (rigenerabili con sheet.py, ~35 min).
