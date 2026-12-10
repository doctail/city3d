# Marseille - regia "vantage" v2 (branch yb/marseille-vantage)

Punto di vista: un solo lato (azimut 235, da SW: scelto con una scansione 150/180/205/235/260; 235 ha meno mare in quadro (quota-citta' min 0.37, mare >30% per ~4 s con la metrica di check.py, contro 103 s a 205) e inversione 59 m.

Verdetto: MIGLIORATO, NON PERFETTO. Citta' in quadro e camera sempre in moto fino al 1990; restano mare ampio 140-236 s, periferia leggera 1995-2026, nucleo piccolo ai primi secondi.

## Cosa cambia rispetto alla v1 (respinta)
- Bersaglio = baricentro degli edifici vivi dell'anno (non una retta fissa), distanza per quota-citta' 0.66 (maschera densa, soglia 22), inclinazione da 24 a 42 gradi, orbita lenta totale 10 gradi, dolly-out minimo continuo (vmin 0.0027 ln D/s).
- Hover: rampa 3.6 s in ingresso e uscita, zoom piu' lieve (k 0.70-0.88), l'hover copre tutta la sosta.
- Avvio: d_min 140 m, el 24 gradi (v1: 350 m).
- 6+2 schede con bersaglio fuori dalla citta' viste (Saint-Victor x2, breccia, canale, stadio Velodrome, Cite Radieuse, Euro 2016, Rugby WC) rese generali (target tolto in story.json, testi e anni invariati): la camera tiene la citta' intera. Restano 4 fuori quadro (vedi sopra): solo schede di eventi del porto, testi invariati.

## Misure (schedule_marseille.json, 678 s, 16272 fotogrammi invariati)
- Edifici vivi nel quadro media 0.63, quota-citta' sotto 35%: 0 s. Inclinazione max 42. Nessun vuoto > 10 s. Evento in quadro in tutti i 16 hover (peggiore: Hotel de Ville 0.18). Inversione max 59 m, scarto laterale 505 m. Schede: 36 generali, 24 con bersaglio in quadro, 4 fuori (A new port for steam, Docks of the Joliette, Suez opens a 0%; A street changes its name 75%).
- kit qa: WARN (0 FAIL). kit gate: WARN (0 FAIL). Camera e basta: acqua/navi (drone.stays, build_render) invariati, costo/fotogrammi uguali.
- Soglie relative della camera (qa.py VANT_LIM v 0.6, a 1.0, j 2.5 distanze/s): empiriche, non derivate da norma; misurato 0.2 distanze/s di picco.
- WARN residui: mare max 35% del quadro (metrica), tratti >30% solo 135-138 s e 142-144 s; 17 finestre da 8 s (112-125 s) con spostamento della sola direzione di vista < 2% (la camera pero' trasla: verificato nei fogli).

## Difetti reali nei 339 fotogrammi (fogli frames/foglio_01..10.jpg, ogni 2 s, tutti guardati)
- 136-236 s: la baia del porto occupa a occhio 35-45% del quadro (la metrica dice meno: sottostima); a 136-142 s (Saint-Victor) circa 50%.
- 1900-2026: nucleo rosso denso circa 35-45% del quadro; il resto e' periferia rada che sembra campagna (dato reale).
- 0-4 s: inquadratura 2026 a bassa quota sopra i tetti (rewind); 10-14 s: nucleo del -600 circa 25% del quadro (pochissimi edifici).
- 1700-1900: tra i fotogrammi a 12 s di distanza la differenza e' piccola ma c'e'.
File: metriche.txt, percorso.png, check.py, sheet.py; i jpg singoli non sono nel repo.
