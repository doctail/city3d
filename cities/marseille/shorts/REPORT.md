# Marseille Shorts: report (nulla lanciato sul pod)

Esito (aggiornato): SOLO 2 Short, cmacgm e mucem (stade e ndg scartati dal proprietario; i paragrafi su Stade e NDG sotto sono storici). Pod 0,6-1,2 h [stima], 700 fotogrammi veri. Contatore anni: nel MuCEM NON compare (anno fisso 2013), 26 s l'uno; blocco GO in `GO_POD_SHORTS.md`, commit di render 43bd138 su main.

## Scelta dei monumenti (decisione del proprietario: 4)
Provati in locale 8 candidati (3 fotogrammi l'uno): CMA CGM e Major/Saint-Victor i migliori; Cite Radieuse debole (lastra tra gli alberi); Fort Saint-Jean sagoma ruvida (recinto) con molto mare. Per i 4 scelti:
- **CMA CGM**: ottimo (torre a prismi azzurri, citta' densa dietro). Nei primi secondi si vede il bacino/docks (torre non ancora iniziata).
- **Stade Velodrome**: la citta' del 1935 e' quasi campagna; camera spostata sul lato opposto al centro (arco verso Marsiglia) cosi' sullo sfondo c'e' la citta'; in primo piano restano campi (storicamente corretto). Modello 1937.
- **MuCEM**: modello a UN solo blocco (2013,4): la finestra `lm_year` e' stretta (2013,3-2014,0) e la citta' e' ferma al 2013, cosi' il cubo sale durante lo Short; il contatore anni non si mostra (overlay: "2013 / OPENED TO THE PUBLIC").
- **Notre-Dame de la Garde**: solo la torre campanaria (la story la modella cosi'): scatola color crema con feritoie e tetto rosso su collina spoglia; resa piu' debole degli altri. Lato sud (citta' sullo sfondo) scelto dopo il confronto con il lato nord (peggio: campagna e mare).

## Misure locali
- Acqua: 0 m2 per i 4 monumenti (`kit gate marseille --water-only --pod-data`: WARN, 0 FAIL; WARN solo King Rene's).
- 2 fotogrammi veri a 1080x1920 per Short in `qa/frames_8_1080x1920.jpg`; dati ricostruiti come sul pod danno fotogrammi identici.
- Render locale CPU: 21-27 s/fotogramma (6 campioni, 1080x1920, 2 processi paralleli), scena con crop ~75 s.
- Rado passo 2: PSNR 33,0 dB (CMA), 37,3 dB (MuCEM) su un fotogramma ricostruito.

## Pod (stima NON misurata)
1.400 fotogrammi veri (350 x 4); base NYC Short 2,1 s a 12 campioni: 1,0-2,0 h totali con setup, scene, ricostruzione.

## NON verificato
- Velocita' e GPU del pod; bpy 5.3.1 (locale 5.2.2); aspetto dopo la ricostruzione di Stade e NDG (PSNR misurato solo su CMA e MuCEM); overlay su video reale (provato solo su un fotogramma fisso); fatti storici dei metadata [Likely]; musica non nel repo.
- Nessun controllo delle navi fotogramma per fotogramma; solo i 8 fotogrammi.
