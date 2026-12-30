# Regia "story_first" (22/12/2026) — per TUTTE le chat di Timelapse Cities

## Perché (misurato sui due video, non opinioni)
- Copenaghen (camera drone): **105 s su 11 min con la città assente** (0:33-0:41, 1:01-1:08, 1:15-1:23, 1:30-1:43...). Retention media 11%, metà pubblico persa entro 33 s.
- Mattia Maps, Torino (335K): parte dal passato, resta quasi sempre sulla città; schede su persone, cibo, calcio, leggende (Annibale, Sindone, Pietro Micca, bicerin, re senza ombrelli, Juventus, Superga).
- Non provato: quanto pesino le schede e la città scelta. Si verifica col prossimo video.

## Obbligo per chi sta già lavorando (qualunque camera)
Prima del GO: `python -m kit.view_gate <schedule.json> <data_dir>` deve dire **OK** (città mai assente per più di 2 s).
`--fix` riporta la camera sulla città nello schedule; poi si guarda la LIGHT. Provato solo su `orbit_high`: sul drone il correttivo fa movimenti troppo veloci, non usarlo.
Il gate è geometrico (proietta gli edifici): non sostituisce `qa_light`.

## Città nuove: `"regia": {"preset": "story_first"}` (lo scrive `python -m kit init`)
Il preset impone: si parte da `start_year` (niente "oggi" + riavvolgimento), camera `orbit_high` con città sempre in campo, niente notte, cartello compatto, recap 20 s.
Gate: `python -m kit.regia_check <slug>` (ROSSO = niente GO):
1. titolo che racconta, mai "EVOLUTION OF ...";
2. primo cartello entro 5 s: il primo di `montaggio.cards` ha `y` = `start_year` (geografia del posto);
3. nessun vuoto > 10 s fra cartelli/soste;
4. almeno 4 capitoli (il primo non sul primo cartello);
5. almeno **un terzo** dei cartelli con `"kind"` = `people | food | legend | sport | saying | tradition`;
6. recap finale (20 s, anni da `start_year` a oggi, camera ferma sul nucleo di partenza; il gate lo controlla).

## Durata e Short (ordine del proprietario, 30/12/2026, dopo Firenze) — prevale su ogni testo precedente
- **Durata del Long: nessuna durata fissa.** La decide il contenuto: circa 10-11 s per cartello (Firenze: 60 cartelli, 660 s) + recap 20 s; il video e' piu' corto o piu' lungo secondo quello che c'e' da dire. Niente cartelli riempitivi per allungare, niente tagli per stare in una cifra. `regia.duration` = `"auto"` (o assente) => `round(n_cartelli*10.7+20)`; un numero solo se il proprietario lo chiede. Fotogrammi (durata x 24), costo pod, soglie dello script GO, musica e capitoli si calcolano sulla durata reale.
- **Short: SEMPRE dentro la scena vera della citta' del Long** (metodo `tools/monument_short/firenze_scene.py` + `firenze_pod.sh`), MAI su sfondo nero o su plastico (`--context basamento` vietato), MAI con case inventate al posto della citta'. Notte -> costruzione di giorno con impalcature -> tramonto -> notte, in loop, 8 s, 1080x1920, tutti i fotogrammi, **sul pod insieme al Long**; nessun link al Long; poi montaggio audio (`montaggio/short_audio.py`) e copertine. L'eccezione "Short in locale" e' abolita.

## Titolo (vale per tutte le chat)
- Mai "EVOLUTION OF ..." (il gate lo blocca, con `story_first`).
- Schema: `<City>: <what makes it unique> | <N> Years in a 3D Timelapse` (inglese americano).
- Nome della città subito, poi un'immagine che ha solo lei, poi gli anni. Es. di Mattia Maps: "How Granada Grew Under the Alhambra | 2,700 Years in a 3D Timelapse".
- Prova: se il titolo funziona anche cambiando il nome della città, va rifatto.
- Titolo e descrizione anche nella lingua locale.
- Non è provato che il titolo da solo faccia views (il nostro Copenaghen a 33.100 aveva "EVOLUTION OF").

## Dati
Se il gate dice "esistono solo N edifici", mancano i predecessori in `story.history.zones`: all'anno di partenza deve esserci un abitato (almeno ~100 edifici).
La durata NON è fissa (vedi sotto). La camera alta resta da mettere a punto per città (`orbit.c_path`, `alt_path`, `d_keys`).

## Fuori dal codice
Città con grande pubblico locale e storie proprie; mai una città già pubblicata da noi; lancio nel subreddit della città; titolo e descrizione anche in lingua locale.
