# Firenze - dati edifici (misurati il 24/12/2026)
- Fonte: Regione Toscana, "Sedime edificato periodizzato" (CC BY, citare in Sources).
  https://www502.regione.toscana.it/geoscopio/download/tematici/periodizzazione_sedimi_edilizi/periodizzazione_sedimi_edilizi.zip (122 MB, tutta la regione, EPSG:3003)
- Metadati: geonetwork r_toscan:273153d2-1820-4135-806a-1d97e692bee8. Campi: cgt, ofc1954, ofc1978, ofc1988, ofc1996 (1/2/3 = presente), q_terra, q_gronda (altezza = gronda - terra), provincia.
- Entro 6 km dal Duomo: 84.021 sedimi. Prima soglia in cui compaiono:
  catasto ~1830 25,3% | 1954 48,2% | 1978 21,9% | 1988 2,7% | 1996 0,9% | dopo/ignoto 1,0%
- Limiti: prima del 1830 non c'e' dato per edificio (mura e zone storiche da story.json); dopo il 2002 (CTR) serve OSM; dentro le soglie l'anno va distribuito con le zone storiche.
- Serve l'host www502.regione.toscana.it nella rete (aggiunto all'ambiente athens-properties).

## Modelli Sketchfab (controllati il 24/12/2026, anteprime guardate)
| Monumento | uid | autore | licenza | uso |
|---|---|---|---|---|
| Ponte Vecchio (47k) | b2dc1a7c90b94ac3bb3e3a0f7c612924 | Res1n | CC BY | si, modellato a mano, leggero |
| Battistero (999k) | ef2c33ba66f84fcf8ed4839f812f40b8 | blaynejackson | CC BY | si, scan iPhone; da decimare e ripulire |
| Sinagoga (573k) | 0f957129651149dfa3b7e7612a830865 | sressler | CC BY | si (scan di un modellino); da decimare |
- NON usare: 28cab827851a4cdd9cc20af998429bd9 (tag "googleearth": estratto da Google Earth). c4d456dd... e 382fa42b... (Duomo intero) di provenienza dubbia: non usare.
- Duomo, campanile, cupola, Palazzo Vecchio: nessun modello pulito trovato; si costruiscono nel kit (profili). Accreditare gli autori CC BY in descrizione.
