# Marseille - regia "vantage" v4 (branch yb/marseille-vantage)

Punto di vista: un solo lato (azimut 235, da SW). Verdetto: MIGLIORATO, NON PERFETTO.

## v4 (feedback sui fogli 03 e 08; fogli rifatti e guardati tutti, 339)
- Rotta: traslazione rigida che toglie ogni arretramento lungo l'asse (>20 m); il rewind 0-9.5 s (discesa d'apertura) e' escluso dal controllo di monotonia. Hover: scelta zoom/spostamento che massimizza la quota-citta' con evento entro il bordo 0.89; soglia quota-citta' negli hover 28% (35% fuori): gli eventi di Tour du Roi Rene/Fort Saint-Jean stanno all'imbocco del porto. gate WARN, 0 FAIL.
- Dal 1700 la maschera citta' sale gradualmente a soglia 110 (nucleo denso): bersaglio e distanza seguono il nucleo, non la periferia. Dal 1900 dolly-out continuo +35% (ln D) fino alla fine: nel 1900-2026 il quadro e' ~90-95% costruito e si allarga in modo visibile.
- refine_pose: per ogni anno cerca spostamento del bersaglio e scala di D (0.55-1) con mare <= 15% e citta' tagliata <= 12%, massimizzando la quota-citta'.
- Hover: penalita' mare >22% nella scelta dello zoom.
- Apertura: parte dal 2026 a 450 m / 38 gradi e scende sul nucleo durante il rewind (0-9.5 s): niente livello strada. E' l'unico tratto non monotono (solo nel rewind).
- Schede: 9 in piu' rese generali (target tolto, testi e anni invariati): ora 45 generali, 19 con bersaglio, 0 fuori quadro.
- Misure (check.py): quota-citta' media 0.75, min 0.30; mare max 0.37 solo negli hover 183-189 e 220-225 s (Fort Saint-Jean/Tour du Roi Rene stanno all'imbocco del porto); inclinazione max 42; nessun vuoto >10 s; 7 finestre quasi ferme (111-159 s, per la metrica di direzione: la camera trasla).
- Difetti residui (339 fotogrammi guardati): 100-236 s il mare/baia a destra occupa ~30-40% (non riducibile sotto 20% senza tagliare la citta' a sinistra) (la baia e' attaccata alla citta'); 136-148 s (Saint-Victor) ~50%; 10-14 s nucleo piccolo (~15%, pochissimi edifici); inversione lungo l'asse 262 m (la discesa d'apertura).
- kit qa: vedi gate; soglie camera VANT_LIM (v 0.6, a 1.0, j 2.5 distanze/s) empiriche.

## v2 (storico)
- Bersaglio = baricentro degli edifici vivi dell'anno (non una retta fissa), distanza per quota-citta' 0.66 (maschera densa, soglia 22), inclinazione da 24 a 42 gradi, orbita lenta totale 10 gradi, dolly-out minimo continuo (vmin 0.0027 ln D/s).
- Hover: rampa 3.6 s in ingresso e uscita, zoom piu' lieve (k 0.70-0.88), l'hover copre tutta la sosta.
- Avvio: d_min 140 m, el 24 gradi (v1: 350 m).
- 6+2 schede con bersaglio fuori dalla citta' viste (Saint-Victor x2, breccia, canale, stadio Velodrome, Cite Radieuse, Euro 2016, Rugby WC) rese generali (target tolto in story.json, testi e anni invariati): la camera tiene la citta' intera. Restano 4 fuori quadro (vedi sopra): solo schede di eventi del porto, testi invariati.

