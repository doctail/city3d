# NYC Long "camera alta rotante": BOZZA di GO pod (11/12/2026). NON e' un GO: nessun pod acceso

Primo punto: **non si puo' dare il GO oggi**. Dalla LISTA OBBLIGATORIA mancano 3 punti su 5 (sotto). Questo file e' il testo pronto da completare.

## Cosa cambia rispetto al Long live (commit di prova, branch `claude/wonderful-goodall-kk1b22`)
- Camera: giro alto costante (0,9 gradi/s, quota 1.400 m), zoom esponenziale 3 s dentro / 3 s fuori solo sulle voci con monumento (20 su 67). Voli: 0 s (prima 81% del tempo in volo, causa del mal di mare) [Certain, misurato su schedule].
- Anno: fermo durante l'hover; il monumento cresce con le SUE fasi (`lm_year`). Fuori dagli hover 1,96 anni/s (mediana e max) [Certain].
- 25 monumenti con sagoma vera dal modello 3D NYC 2014 per ESB, Chrysler (guglia aggiunta a mano), One WTC, Grand Central, Flatiron, Woolworth; gli altri restano generici. Twin Towers, Penn Station, vecchio Yankee Stadium NON sono nel modello (restano generici).
- Durata 860 s (night_t 740), non 554 s: 516 s di soste con monumenti da 12 s non entrano nel Long attuale. Musica: ha 511 s, oltre rientra/dissolve: decide il proprietario.
- Schedule: `python3 cities/nyc/orbit/make_orbit.py` -> `cities/nyc/orbit/out/schedule_nyc.json` (+ night). `build_render.py` legge `lm_year`.

## Lista obbligatoria (stato)
1. Decisioni in Nodum attive nella config del pod: DA FARE (navi, alberi 1/3 gia' in `city_nyc.json`; `lm_year` e' nello schedule, non in config).
2. Foglio fotogrammi veri per epoca, 0 edifici in acqua: DA FARE sullo schedule orbita (finora solo frame locali 360x640 su ESB).
3. Il proprietario vede 5-6 fotogrammi (antico e moderno) e dice ok: DA FARE.
4. Costo con base misurata: **NON misurato sul pod**. Locale: 5,5 s/fotogramma a 400x720, 8-12 campioni; il pod 1920x1080 non e' misurato. Fotogrammi = 860 s x 25 = 21.500 (contro 13.305 del live) [Certain]. Non scrivo ore/euro finche' non c'e' una base.
5. Commit su main + diff-check aggiornato: DA FARE. `main` non contiene ancora nulla di questo lavoro (non unito: sono prove, non una consegna).

## Blocchi obbligatori (da compilare con l'hash finale)
- Il GO fissa `git checkout -q <HASH>` (mai `git pull` su main). Hash: da scrivere quando i punti 1-5 sono chiusi.
- Il lancio stampa `lanciato` solo se `pgrep -f run.sh` trova il processo, altrimenti `ERRORE: non partito` ed esce 1.
- Il ciclo di avanzamento stampa `FERMO: ...` ed esce se `run.sh` non esiste piu' o dopo 15 min `full.log` non ha righe `[build]`.
- Dopo il lancio: chiedere subito `pgrep -fa run.sh` e `tail -5 full.log`.
- Tutti i frame in UN processo (scena 30 min pagata una volta); Short dei monumenti dallo stesso render via crop/taglio, non nuovi render.

## Messaggio per il pod
Da copiare da `cities/nyc/delivery/GO_POD.md` (blocco GPU/banner/avanzamento) cambiando: hash, `schedule_nyc.json` con quello di `cities/nyc/orbit/out/`, numero fotogrammi 21.500 (notte dal 18.500), i controlli del banner.
