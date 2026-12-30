# Firenze CHIUSA (30/12/2026): pubblicata su YouTube (Timelapse Cities)

Long 660 s (60 cartelli) + 3 Short nella scena vera (Duomo, Palazzo Vecchio, Ponte Vecchio). GO: `GO_POD.md`, rifacimento `GO_FIX.md`, montaggio `MONTAGGIO.md`.

## Lezioni (controlli obbligatori per le prossime citta')
1. Angoli dei monumenti senza footprint: confrontarli con strade e tribune vere (lo stadio era storto di 38 gradi).
2. Nessun recinto-scatola attorno a case (il ghetto sembrava una scatola bianca).
3. `regia.lm_recap` acceso: nel recap i monumenti rifanno gli anni con la citta'.
4. Dopo aver ruotato un monumento, ricontrollare l'inquadratura (Ognissanti ruotava in quadro).
5. Prima del pod guardare i fotogrammi del recap e di ogni monumento.
6. Short solo nella scena vera (quelli con case e Arno inventati sono stati bocciati).
7. Durata: la decide il contenuto, non una cifra.

## Regole nate qui
- **Durata del Long: nessuna durata fissa.** La decide il contenuto: circa 10-11 s per cartello (Firenze: 60 cartelli, 660 s) + recap 20 s; il video e' piu' corto o piu' lungo secondo quello che c'e' da dire. Niente cartelli riempitivi per allungare, niente tagli per stare in una cifra. `regia.duration` = `"auto"` (o assente) => `round(n_cartelli*10.7+20)`; un numero solo se il proprietario lo chiede. Fotogrammi (durata x 24), costo pod, soglie dello script GO, musica e capitoli si calcolano sulla durata reale.
- **Short: SEMPRE dentro la scena vera della citta' del Long** (metodo `tools/monument_short/firenze_scene.py` + `firenze_pod.sh`), MAI su sfondo nero o su plastico (`--context basamento` vietato), MAI con case inventate al posto della citta'. Notte -> costruzione di giorno con impalcature -> tramonto -> notte, in loop, 8 s, 1080x1920, tutti i fotogrammi, **sul pod insieme al Long**; nessun link al Long; poi montaggio audio (`montaggio/short_audio.py`) e copertine. L'eccezione "Short in locale" e' abolita.

Codice di render di Firenze (`build_render.py`: `--light`, `lm_ground`, `scaffold`, `night_glow`; `firenze_scene.py`, `firenze_pod.sh`): unito in main il 30/12/2026, da riusare per la prossima citta'. Dopo l'unione `firenze_pod.sh --test` NON e' stato completato: provarlo (locale) prima del primo GO che lo usa.
