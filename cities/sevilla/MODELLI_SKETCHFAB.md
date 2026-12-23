# Siviglia: modelli Sketchfab (ricerca 22/12/2026, API v3, solo downloadable + CC BY)

## Usati: 2 (file in `models/sketchfab/`, configurazione in `models/real_models.json`)
| uid | autore | modello | licenza |
|---|---|---|---|
| `45073f5b6b5a426790c80a5d418eab9c` | tesshs11 | [Giralda model](https://sketchfab.com/3d-models/none-45073f5b6b5a426790c80a5d418eab9c) | CC BY 4.0 |
| `c1b24b71036f414881d033f8b5cd4a9d` | davsersan | [The Gold Tower of Seville - Torre del Oro](https://sketchfab.com/3d-models/none-c1b24b71036f414881d033f8b5cd4a9d) | CC BY 4.0 |

Righe da mettere in descrizione video:
- "Giralda model" by tesshs11 (https://sketchfab.com/3d-models/none-45073f5b6b5a426790c80a5d418eab9c), CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ — modified (cut above 50.5 m, rescaled, recolored).
- "The Gold Tower of Seville - Torre del Oro" by davsersan (https://sketchfab.com/3d-models/none-c1b24b71036f414881d033f8b5cd4a9d), CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ — modified (rescaled, recolored).

| file pronto | triangoli (circa) | MB | sostituisce | dall'anno |
|---|---|---|---|---|
| giralda_belfry_prep.glb | 7K facce | 0,2 | `Belfry of the Giralda` (minareto e fasi precedenti restano procedurali) | 1558 |
| torre_del_oro_prep.glb | 104K | 3,1 | `Golden Tower of 1760` (prima del 1760 resta procedurale) | 1760 |

**Da attivare:** copiare la lista di `models/real_models.json` nella chiave `real_models` di ogni schedule (giorno, notte, orbit). Senza, il render mostra le versioni procedurali.
Rigenerare: `/home/user/bl/bin/python tools/sevilla_profiles.py --sketchfab --wire`.
Le miniature non sono state viste (media.sketchfab.com bloccato dal proxy): giudizio sui render di prova dei file scaricati (`models/qa/*_sketchfab.png`).

## Scartati
| modello (autore) | motivo |
|---|---|
| Torre del Oro 500k (LauraGBGonz) | fotogrammetria sporca (buchi, macchie di cielo), 300K, 12 MB |
| Giralda 2024b / 2024c (harrison.gonzalez) | non e' la Giralda (serbatoio d'acqua in Colombia) |
| [METROPOL PARASOL - LAS SETAS](https://sketchfab.com/3d-models/none-6a7b591409b44c7f9f557a4cd7b77b46) (ferrasary) | pulito (73K) ma reticolo sottile e senza colore: il procedurale si legge meglio |
| Calatrava Bridge (spsvision) | esercizio ispirato al Samuel Beckett Bridge di Dublino, non l'Alamillo |
| Seville City (aaelick) | campione di un prodotto a pagamento, 27-60 MB |
| Muralla de Sevilla (rppn310700) | 3M facce |
| Hall of Ambassadors, cenefe, archi, busti, fontane | interni o dettagli, invisibili da drone |

Nessun risultato utile per cattedrale, Plaza de Espana, Maestranza, Torre Sevilla, ponti di Triana/Barqueta, Expo 92.
