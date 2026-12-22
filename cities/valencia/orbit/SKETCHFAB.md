# Sketchfab per Valencia (ricerca 22/12/2026)

Scaricati e renderizzati in locale (2 viste) 20 candidati. Ammessi: CC0, CC-BY, CC-BY-SA. Nessun emblema protetto visto nei modelli scelti.
Nessun GLB nel repo (i 4 scelti superano 20 MB): `python3 cities/valencia/orbit/sketchfab_dl.py <cartella>`.

## Scelti (tutti CC BY 4.0)

| Monumento | Modello / autore | URL | Poligoni | Usabile dal | Giudizio |
|---|---|---|---|---|---|
| Cattedrale + Micalet | "Valencia Church Model", vmiguel (30 MB) | https://sketchfab.com/3d-models/valencia-church-model-3b1e73347fd04215860fd7aafe87fa2b | 927k | 1741 | **Il migliore.** Fotogrammetria di un plastico in bronzo: navata, cimborrio, abside, porte, Micalet con espadaña. Da fare: tagliare piedistallo, togliere il bronzo e dare colore pietra, scalare sull'impronta OSM (Micalet ottagonale ~50 m + espadaña), decimare a ~80k. Prima del 1741 restare sul procedurale. Senza Basilica. |
| Palau de les Arts | "Palau de les Arts Valencia", wipek (34 MB) | https://sketchfab.com/3d-models/palau-de-les-arts-valencia-9cbcaf206bb2428fbdd0fc3b0d9d69de | 967k | 2005,8 | Ottimo dall'alto. Fotogrammetria aerea; tagliare acqua, viale e base. |
| Ágora (+ antenna del Pont de l'Assut de l'Or) | "CaixaForum València - Àgora", wipek (33 MB) | https://sketchfab.com/3d-models/caixaforum-valencia-agora-11f7274e85a245d3b1091a4e7c89de0e | 926k | Ágora 2009,5; antenna 2008 | Buono l'Ágora (blu, stato attuale). Antenna e cavi bucati: meglio rifarli procedurali. Tagliare il terreno. |
| Umbracle | "L' Umbracle Model", Abdelrahman Yasser (74 MB) | https://sketchfab.com/3d-models/l-umbracle-model-09b506ffcd7548bc8ab9a656068b99c4 | 2,49M | 2001,5 | Modellato, pulito, senza intorno. È un tratto di ~80 m: tenere un arco, decimare molto e istanziarlo lungo l'impronta (~320 m). |

Riserva Palau: stessa opera di wipek, uid `eabfdda8353a43668ef4349327661ebe` (1,72M, più intorno sporco).

## Attribuzione per la descrizione YouTube
```
3D models (CC BY 4.0, modified: cropped, rescaled, simplified, recolored):
"Valencia Church Model" by vmiguel - https://sketchfab.com/3d-models/valencia-church-model-3b1e73347fd04215860fd7aafe87fa2b
"Palau de les Arts Valencia" by wipek - https://sketchfab.com/3d-models/palau-de-les-arts-valencia-9cbcaf206bb2428fbdd0fc3b0d9d69de
"CaixaForum València - Àgora" by wipek - https://sketchfab.com/3d-models/caixaforum-valencia-agora-11f7274e85a245d3b1091a4e7c89de0e
"L' Umbracle Model" by Abdelrahman Yasser - https://sketchfab.com/3d-models/l-umbracle-model-09b506ffcd7548bc8ab9a656068b99c4
License: https://creativecommons.org/licenses/by/4.0/
```
Citare solo i modelli davvero montati.

## Riserve sui diritti
- wipek non dichiara la fonte delle riprese; il suo profilo è fotogrammetria di luoghi vari [Guessing: riprese proprie con drone].
- Il plastico della cattedrale è un'opera moderna esposta in strada; non ho verificato i diritti dello scultore.

## Scartati
- "Valencia City" (aaelick, 88b5a0b7, piazza Ayuntamiento): campione di prodotto commerciale, fonte delle riprese non dichiarata [Guessing: derivato da mappe 3D altrui].
- "Calatrava Bridge" (spsvision, 0a2f33a0): è il Samuel Beckett di Dublino.
- Porte e dettagli (cattedrale 0445fd9c/cdfa135e, rosone 628a1dba, Dos Aguas 1925cf82, Almoina 07fea815, Consulado del Mar, frammento Lonja 23e0e1fa, chiesa 04c7b5f3, cupola 3f13d641): invisibili alla quota della camera.
- "Cityscene Valencia" (diorama di fantasia), torre e7d3389a (non è Valencia città).
- Mestalla (molinset7, 8ffd209f): licenza Free Standard, fuori dalle licenze ammesse; non scaricato.

## Non trovato nulla di utilizzabile
Torres de Serranos, Torres de Quart, Lonja (edificio), Mercado Central, Mercado de Colón, Estación del Norte, Ayuntamiento, Correos, Plaza de Toros, Santa Catalina, Hemisfèric, Museu de les Ciències, Oceanogràfic, ponti sul Turia: restano procedurali.
