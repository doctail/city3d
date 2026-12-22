# QA pre-GO Short Lione (22/12/2026) — locale, CPU 4 core, 540x960, 6 campioni, nessun costo
Fotogrammi veri (t 1,3 / 12 / 25 / ultimo-1 s): partdieu 32,289,601,936; saintjean idem; lyon2000 32,289,601,745. Fogli in `cities/lyon/orbit/qa/short_<chiave>_prego_4fotogrammi.jpg` (+ `short_partdieu_v2_prego_4fotogrammi.jpg`).
Acqua: `kit gate lyon --water-only` PASS (516 campioni, 0 m2) + controllo mio su edifici/predecessori nel crop: centroide su acqua = 0 a 1975-76 (partdieu), 1328 (saintjean); lyon2000 0 a tutti i 16 anni campionati tranne 1 edificio dal 1977 in poi (da identificare: probabile molo/ponte).
| Short | crop | s/fotogramma | esito |
|---|---|---|---|
| partdieu | 520 -1621 2320 179 | 3,65 (3,0 a regime; 5,6 il primo) | v1 ok-ma: cielo ~40% del quadro. **v2 consigliata**: schedule_partdieu_v2.json (camera +9 gradi, bersaglio -28 m): cielo ~10-15%, torre ben inquadrata. Resta la cima a parallelepipedo (modello OSM) |
| saintjean | -1527 -1661 273 139 | 3,96 | ok: cattedrale e Saona leggibili, cielo <15% tranne l'ultimo (~25%); i cantieri crescono (1180->1476) |
| lyon2000 | -2600 -4300 2700 1500 | 4,28 | ok: Lugdunum->Presqu'ile->citta' moderna, cielo ~15%; il primo fotogramma (-43) e' quasi terreno vuoto (voluto: citta' non ancora nata) |
v2 = `schedule_partdieu_v2.json` generato da `schedule_partdieu.json` con +9 gradi di elevazione e bersaglio abbassato di 28 m (script nello scratchpad; da integrare in make_shorts.py se adottato). Stime pod: invariate (non misurato).
