# Istruzioni permanenti

## Ultima citta' chiusa: Toulouse (pubblicata 01/01/2027)
- Lezioni: `doctail/city3d` `cities/toulouse/delivery/CHIUSA.md`.
- **Metadata da consegnare in un file `.md` con un blocco di codice per ogni campo da incollare** (titolo, descrizione con capitoli, tag, commento). Mai `.txt`, mai solo in chat.

## Durata e Short (ordine del proprietario, 30/12/2026, dopo Firenze) — prevale su ogni testo precedente
- **Durata del Long: nessuna durata fissa.** La decide il contenuto: circa 10-11 s per cartello (Firenze: 60 cartelli, 660 s) + recap 20 s; il video e' piu' corto o piu' lungo secondo quello che c'e' da dire. Niente cartelli riempitivi per allungare, niente tagli per stare in una cifra. `regia.duration` = `"auto"` (o assente) => `round(n_cartelli*10.7+20)`; un numero solo se il proprietario lo chiede. Fotogrammi (durata x 24), costo pod, soglie dello script GO, musica e capitoli si calcolano sulla durata reale.
- **Short: SEMPRE dentro la scena vera della citta' del Long** (metodo `tools/monument_short/firenze_scene.py` + `firenze_pod.sh`), MAI su sfondo nero o su plastico (`--context basamento` vietato), MAI con case inventate al posto della citta'. Notte -> costruzione di giorno con impalcature -> tramonto -> notte, in loop, 8 s, 1080x1920, tutti i fotogrammi, **sul pod insieme al Long**; nessun link al Long; poi montaggio audio (`montaggio/short_audio.py`) e copertine. L'eccezione "Short in locale" e' abolita.

## Colori e copertine (ordine del proprietario, 24/12/2026)
- **Prima di render, copertine o montaggio di una citta'** leggere `00 HQ/RULES` e le LESSONS dell'ultima citta' chiusa (Nodum `CH Ledger of Cities`) e `cities/<ultima>/delivery/CHIUSA.md`. Ultima chiusa: Boston (01/01/2027, `cities/boston/delivery/CHIUSA.md`); leggere anche San Francisco, Venezia e Firenze. Bordeaux e' CHIUSA (31/12/2026). "Citta' chiusa" = online su YouTube.
- **Niente colori "da cartone"** (arancio/giallo saturi): colore naturale nello stile PRIMA del render; se il render e' gia' fatto, nel montaggio di Long e Short: `eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07`. Mai `saturation` sopra 1.
- **Copertine: UN solo fotogramma a tutto schermo**, mai divise in due meta'. Modello `athens-properties/thumb_sevilla/copertina.jpg`: monumento grande, "anno -> 2026" in alto, bandiera e nome citta' in basso.

## Consegne e Short (ordine del proprietario, 24/12/2026, ripetuto piu' volte)
- **I file per il proprietario devono aprirsi in chat:** prima di `SendUserFile` copiarli in `/home/user/athens-properties/consegne/<citta>/` (cartella principale della sessione) e inviarli da li'. Mai inviare file da `/home/user/city3d` o da altre cartelle: l'app non li apre.
- **Negli Short NIENTE link al Long** (non e' linkabile): niente URL, `{{LONG_URL}}` o "Related video" in titoli, descrizioni, commenti. Si scrive solo che il video completo e' sul canale.

## RENDER: TUTTI i fotogrammi sul pod (ordine del proprietario, 24/12/2026, dopo Valencia)
- **Vietato il render rado** (piano SPARSE/passo 4, ricostruzione con `tools/render_sparse.py fill` o minterpolate): il video glitcha. Il pod renderizza TUTTI i fotogrammi (Long e Short); sul PC del proprietario si fa solo il montaggio con righe `cmd`.
- Vale per ogni GO nuovo, anche se uno script vecchio usa ancora `SPARSE`: toglierlo prima del GO. Stimare il costo su tutti i fotogrammi.

## Canale attivo: Timelapse Cities (ordine del proprietario, 11/12/2026)
- **Timelapse Cities ha sostituito Year Built e Ledger of Cities.** Parti da `HANDOFF_TIMELAPSE_CITIES_2026-12-15.md` (formula camera alta, costi misurati, lezioni, file). Le sezioni qui sotto che nominano Ledger/Dave/Year Built sono storiche.
- **Regia nuova (22/12/2026): leggi `kit/REGIA_STORY_FIRST.md`.** Nessun GO se `python -m kit.view_gate <schedule> <data>` non e' OK. Il canale e' solo Timelapse Cities: "Year Built" non esiste piu', mai in video o testi.
- Il GO per il pod si controlla da un CLONE PULITO del commit (i file in `out/` non sono su git).

## Regola universale di brevità (ordine del proprietario, 24/11/2026)
- Rispondi con il MINIMO di parole, in chat e in ogni agente (anche quelli dei plugin ECC): massimo 15 righe di rapporto, dettagli in file. Prima riga = esito o problema.
- Plugin ECC e raea sono abilitati da `.claude/settings.json` (hook ECC in profilo minimal, GateGuard spento). Usa solo agenti/skill ECC utili (review, build-fix, sicurezza), mai in automatico dopo ogni modifica.

## Regole anti-spreco token e agenti (ordine del proprietario, 27/11/2026, dopo Roma)
- **Prima di lanciare un agente su una città, controlla TUTTI i branch** (`git branch -r | grep -i <città>`, `git log --all --grep`) e Nodum. Il lavoro può essere su `yb/<città>` o `yb/integ`, non su main. Mai ricreare `story.json`, QA o regia già esistenti.
- **Il proprietario dice "finiamo X" = si finisce X.** Non cercare cronologie né chiedere conferme sulla scelta.
- **Un agente alla volta** (massimo 2 solo se indipendenti), modello esplicito, lavoro intero, UN solo rapporto finale (max 12 righe).
- **Agenti: nessun processo in background lasciato attivo** alla chiusura (rendering, pip, script). Se serve un lavoro lungo, aspettare che finisca e poi riportare. Altrimenti riportano più volte lo stesso rapporto.
- **Rapporto duplicato di un agente: non rispondere**, nessun commento al proprietario.
- Non tentare merge di branch grandi (es. `yb/integ`) sul branch di lavoro: usa un `git worktree` separato.

## Blocchi obbligatori nei GO per il pod (errore Roma, 04/12/2026: 1h10 di pod a vuoto)
- **Il GO fissa il commit di render** (`git checkout -q <hash>`), mai `git pull` su `main`: `main` e' condiviso con le altre chat e si muove.
- **Il lancio deve fallire in modo visibile**: lo script stampa `lanciato` solo se `pgrep` trova il processo, altrimenti `ERRORE: non partito` ed esce.
- **Il ciclo di avanzamento si ferma da solo** se il processo `run.sh` non esiste piu' o se dopo 15 min `full.log` non ha righe `[build]`; stampa `FERMO: ...` invece di contare zero.
- Dopo il lancio la chat chiede subito l'output di `pgrep` e `tail full.log`, non aspetta.

## Short "monumento che si costruisce" (ordine del proprietario, 25/12/2026)
- Quando il proprietario chiede lo Short "monumento che si costruisce" di un monumento, **segui senza chiedere altro** `tools/monument_short/README.md` del repo `doctail/city3d`, ramo `main` (se il repo non e' nella sessione, aggiungilo).
- Stile approvato: 8 s, verticale, in loop, dentro la scena del Long. Prima `--test` (foglio, in locale) e guardalo; il video completo si rende sul pod.
- Nessuna eccezione: anche gli Short si rendono sul pod, tutti i fotogrammi, insieme al Long; consegna da `athens-properties/consegne/<citta>/`.
