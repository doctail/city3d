# Monumenti v2 (secondo passaggio di modellazione) - Lione

Generatore: `tools/lyon_profiles2.py` (-> `cities/lyon/models/*_v2.json`), primitive nuove in `kit/landmarks_kit.py` (`profile_stack`: slice con g/c/a/f/top, replay `prims`). QA: `cities/lyon/orbit/qa_v2.py` (schedule di prova, non regia) e fotogrammi `cities/lyon/orbit/qa/v2_<monumento>_{alto,c1,c2,mid,ini}.jpg` (alto = orbita alta come il Long; c1/c2 = close da due lati; mid = fase intermedia; ini = prima fase).
Fonti raggiunte: it/fr/en Wikipedia, OSM (building:part), siti Fondation Fourvière / Lyon Capitale / geneawiki. NON raggiungibili dalla sessione: pss-archi.eu, structurae.net, fr.vikidia.org (valori da quelle pagine solo via snippet di ricerca).
Nota crescita: nel Long l'anno cittadino e' fermo durante il close e ogni parte cresce in ~0.4-0.9 anni dal suo anno; le fasi in story.json finiscono quindi 0.5-1 anno prima di y1 del lm_year (Fourvière 1883.2, Saint-Jean facade 1474.5, Nizier torre nord 1479, Tour 1893.8) cosi' a fine sosta il monumento e' completo.

## Basilica di Fourvière (1872-84) - conf medium - presentabile: SI
- 86 m x 35 m [Likely]; 4 torri ottagonali 48 m, leggermente svasate in alto [Certain, fr.wikipedia]; prima pietra 1872, santuario/abside prima, ferro del tetto 1874, fine 1884, consacrazione 1896 [Certain].
- OSM building:part: pareti 25 m, navata 30 m + tetto a doppia falda 5 m, torri 38-40 m con cuspide piramidale; la way 125690785 (2.5 m) e' un errore OSM, ignorata. Statua Vergine 5.6 m (Fabisch 1852) [Certain].
- Resa: 4 torri con cuspidi blu scuro, navata con tetto, abside a cono, cappella con cupola. Debole: torri un po' tozze (da OSM), altezza volta navata non trovata [Guessing 30 m], dettagli di facciata solo accennati.
## Cattedrale Saint-Jean (1180-1476) - conf medium - presentabile: SI
- Lunghezza interna 80 m coro incluso; larghezza navata 13.3 m (tre navate 26 m); volte 32.5 m (navata) / 24.3 m (coro); torri 44 m senza guglie [Certain, fr.wikipedia/structurae]. Colmo del tetto ~40 m [Guessing].
- Fasi [Likely]: coro 1180-1200, navata 1250-1415, torre nord 1308-22, torre sud ~1400, facciata 1420-1476 (scultura 1481).
- Resa: coro, transetto, navata con tetti a falde, contrafforti con pinnacoli, facciata con portali e rosone, due torri. Debole: guglie/pinnacoli stilizzati, profili del tetto stimati.
## Saint-Nizier - conf LOW - presentabile: SI, ma approssimato
- Facciata ovest, abside est; 74 x 28 m, 29 m al colmo delle volte (~30 m) [Likely]; torre nord (fine XV sec., guglia in mattoni rosa) e torre sud neogotica 1843-57 (guglia in pietra) [Certain].
- Altezze delle guglie NON trovate (pss-archi dice ~45 m totale, non riconciliato): 56 m (nord) e 60 m (sud) sono [Guessing]. Fasi: coro 1303-60, navata 1360-1450, torre nord 1450-79, torre sud 1843-55.5 (compare solo quando l'anno cittadino supera il 1843: nel Long dopo il close).
- Resa: due torri asimmetriche leggibili, navata, archi rampanti, abside poligonale. Debole: quote guglie, contrafforti/transetto semplificati.
## Tour metallica di Fourvière (1892-94) - conf medium - presentabile: SI
- 85.9 m (101 m con antenna TV successiva, non modellata), 210 t, 2100 tralicci, simile al 3o piano della Torre Eiffel, aperta 2-3 maggio 1894 [Likely]; belvedere con ascensore idraulico, osservatorio ~80 m.
- Quote delle piattaforme (26/54 m) NON documentate [Guessing]; pianta da OSM (~19 m, angolo 9.7 gradi).
- Resa: 4 gambe curve, 14 pannelli con X, 3 piattaforme, cabina+mast; molto leggibile da tutti gli angoli. Debole: quote piattaforme, dettagli di traliccio.
## Ainay: non rifatta (tempo).
