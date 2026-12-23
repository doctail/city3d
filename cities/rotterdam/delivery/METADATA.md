# Rotterdam Long: consegna completa YouTube (22/12/2026) — Timelapse Cities
Orari dei capitoli = video FINALE da 600 s, **senza cold open** (R14), dalle soste dello schedule (`eventi_rotterdam.json`), minuti:secondi troncati. Da confermare sul video vero con le parti LIGHT (se una scheda/sosta slitta, si correggono i testi in questa cartella).
File pronti da incollare (stessa cartella): `title.txt` (+ `title_nl/it/fr.txt`), `description.txt` (+ `description_nl/it/fr.txt`), `chapters_en/nl/it/fr.txt`, `tags.txt`, `pinned_en.txt`, `pinned_nl.txt`.
Impostazioni: categoria Education; lingua inglese; contenuto alterato/sintetico: NO (nessuna immagine AI; i dati sono aperti); schermata finale = ultimi 20 s; attribuzione OSM (ODbL) e 3DBAG (CC BY 4.0) obbligatoria: gia' nella descrizione, non toglierla.

## Titolo (62 caratteri)
Rotterdam: Wiped Out in One Afternoon, Rebuilt | 686 Years in a 3D Timelapse | 3D City Timelapse (1340-NOW) | No AI
Traduzioni: nl `EVOLUTIE VAN ROTTERDAM | 3D-tijdlapse van de stad (1340-NU) | Geen AI` · it `EVOLUZIONE DI ROTTERDAM | Timelapse 3D della città (1340-OGGI) | Senza IA` · fr `ÉVOLUTION DE ROTTERDAM | Timelapse 3D de la ville (1340-AUJOURD'HUI) | Sans IA`.

## Descrizione EN (prima riga = promessa nei primi 150 caratteri)
Vedi `description.txt` (contiene capitoli, fonti e licenze). Traduzioni NL/IT/FR in `description_*.txt` (promessa + NO AI + domanda; capitoli tradotti + stesso blocco fonti in inglese).

## Capitoli (20, tutti >= 10 s, primo 0:00)
Vedi `chapters_en.txt` (e nl/it/fr). Sosta piu' corta tra capitoli consecutivi: 11 s (Maastoren 7:52 -> Markthal 8:03).

## Tag (408 caratteri su 500; EN + NL)
Vedi `tags.txt`. Non c'e' "year built" (nome vecchio del canale).

## Commento fissato
EN `pinned_en.txt`, NL `pinned_nl.txt` (stile del template del canale: domanda sul quartiere + "which city next" + limiti verificabili).

## Verita' dei dati da non gonfiare (per descrizione e commenti)
[Certain] edifici di oggi: 3DBAG (TU Delft, CC BY 4.0) sulla BAG (Kadaster), anno di costruzione dalla BAG. Acqua, parchi, strade: OSM (ODbL). [Certain] prima della BAG e per edifici scomparsi (centro 1940 incluso) e' ricostruzione approssimata: lo dice la scheda in video ("BAG open data, early layers reconstructed") e la scheda Sources. [Certain] i monumenti sono modellati a mano da foto e disegni pubblici (landmarks.json.gz non e' arrivato sul pod: vedi LESSONS). [Likely] Schede con data a bassa certezza (`conf: low` nella story): Markets 1368, Beyond the walls 1500, Herring 1530, Busy river port 1550, Wine 1700, Shipyards 1762, IJsselmonde 1941, Zuid grows 1966.5: se qualcuno le contesta nei commenti si corregge.
Il vecchio video (9.765 visualizzazioni): i commenti usati sono quelli gia' in repo (`metadata_rotterdam.md`): sosta dedicata a Euromast ed Erasmusbrug (fatta: 11 s ciascuna) e richiesta di Den Haag (rimandata, non in questo video). Altri commenti non sono in repo ne' in Nodum.

## Miniatura (brief) — formula R14 `1340 > NOW`, nessun evento-gancio
Formato dei concorrenti e di Lione: schermo diviso in diagonale, meta' sinistra = Rotterdam antica, meta' destra = oggi; in alto `1340` e `NOW` con freccia `>` in mezzo, grandi, bianchi con contorno nero; in basso `ROTTERDAM` enorme bianco con contorno nero; nessuna bandiera, nessun testo extra. Modello visivo: `cities/lyon/copertina/lyon_thumb_43bc_now_v2_1280x720.jpg`.
Fotogrammi dal tar (tutti VERI, non ricostruiti; si copiano dal `mix` al passo 6 di `MONTAGGIO.md`):
- **Destra (oggi): `11101`** (t = 462,5 s): Erasmusbrug finito con la camera sul fiume, monumento riconoscibile. Alternative: `11160` (465 s), `11800` (491,7 s, Markthal). Notte (non per la miniatura principale): `13801`.
- **Sinistra (1340): `00253`** (t = 10,5 s): la dam sulla Rotte, anno 1340, camera bassa. Alternative `00265`, `00289`.
Composizione: `python3 -m kit.thumb_kit OUT.jpg --left cover_1340.jpg --right cover_erasmus.jpg --title ROTTERDAM --ly 1340 --ry NOW` (opzionali `--lbox x0,y0,w` / `--rbox x0,y0,w` per ritagliare), poi la chat guarda il 1280x720, controlla leggibilita' a 168x94 px e che l'Erasmusbrug si riconosca. Non e' stata spesa nessuna credit vidIQ; non servono.
Nota: se l'Erasmusbrug nel render e' troppo piccolo, usare `11800` (Markthal e' l'arco, riconoscibile) come lato destro.

## Reddit (r/rotterdam, NL; verificare le regole sull'auto-promozione PRIMA di postare)
Titolo: Rotterdam van 1340 tot nu in 3D: in welk jaar verschijnt jouw gebouw? (geen AI, open data)
Post (tekst):
Zoek je straat: in welk jaar verschijnt jouw gebouw?

Ik heb een 3D-tijdlapse gemaakt van de groei van Rotterdam, van de dam in de Rotte in 1340 tot nu. Hij duurt ongeveer 10 minuten.

Wat ik wilde vertellen: de havenstad. De Waterstad, de Pilgrim Fathers in Delfshaven, de Nieuwe Waterweg, het bombardement van 14 mei 1940, de wederopbouw met de Lijnbaan, de Euromast, de Erasmusbrug, de Markthal en de skyline van de Maas.

Hoe het is gemaakt: alles is berekend, geen AI-beelden. Gebouwen die nu nog staan verschijnen in het bouwjaar uit de BAG (via 3DBAG van de TU Delft). De vroege stad en gebouwen die niet meer bestaan, ook het verwoeste centrum, zijn een benaderde reconstructie en dat staat in de video.

Ik weet dat er fouten in zitten. Klopt een datum, een naam of een gebouw niet? Zeg het in de reacties, ik pas het liever aan. Mist er iets in jouw wijk, geef me de straat en het jaar waarin het volgens jou moet verschijnen.

De video staat op een klein kanaal (Timelapse Cities): {{URL_VIDEO}}
Eerste reactie (als auteur, direct erna): bronnen en grenzen zoals in `pinned_nl.txt` + de lijst "Data sources and licenses" uit de beschrijving.
Idem in het Engels op r/thenetherlands (de regels voor eigen content eerst controleren).

## Distributie (spettatori esterni: "trova il tuo edificio" e' il gancio che ha funzionato per Madrid e Lione)
Non verificato che i gruppi e le regole esistano oggi: sono categorie da cercare, chiedere l'ok agli admin PRIMA di postare.
1. Reddit r/rotterdam (NL), r/thenetherlands (EN/NL).
2. Gruppi Facebook di storia locale ("Rotterdam vroeger en nu", "Oud Rotterdam": nomi indicativi) e di quartiere (Delfshaven, Kralingen, Charlois, Feijenoord, Kop van Zuid, Katendrecht).
3. Istituzioni: Stadsarchief Rotterdam, Museum Rotterdam, Het Nieuwe Instituut: messaggio breve senza chiedere condivisione.
4. Media locali: AD Rotterdam, Rijnmond, Rotterdams Dagblad (da verificare nomi e contatti).
Messaggio agli admin: "Hallo, ik heb een 3D-video gemaakt over de groei van Rotterdam, van de dam in de Rotte (1340) tot nu, gemaakt met open data (BAG/3DBAG, OpenStreetMap), zonder AI. Ik denk dat de leden het mooi vinden en deel hem graag als de regels dat toelaten. Mag dat? Correcties zijn welkom."

## Nota stampa (NL, contatti da verificare)
Onderwerp: 3D-video toont Rotterdam van 1340 tot nu: 686 jaar in 10 minuten
Hallo, ik heb een 3D-video gemaakt van de groei van Rotterdam, van de dam in de Rotte (1340) tot de skyline van nu, met het bombardement van 14 mei 1940, de wederopbouw, de Erasmusbrug en de Markthal. Alles is berekend uit open data (3DBAG/BAG, OpenStreetMap), zonder AI; gebouwen verschijnen in hun geregistreerde bouwjaar en wat verdwenen is, is een benaderde reconstructie. Link: {{URL_VIDEO}}. Correcties zijn welkom. Groet
