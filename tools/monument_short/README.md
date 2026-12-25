# Short "il monumento si costruisce" (8 s, verticale, in loop)

Stile approvato dal proprietario il 25/12/2026 (Torres de Serrans, Valencia).

## Comando da incollare in una chat di produzione
> Fai lo Short "monumento che si costruisce" di **<MONUMENTO>** (<citta>): segui `tools/monument_short/README.md` del repo city3d.

## Passi per la chat (dalla radice di city3d)
1. `pip install bpy==5.1.2 shapely pillow` (servono anche ffmpeg e il font DejaVu).
2. `python tools/monument_short/short.py --list <citta>`: nome esatto. "modello" = forma nostra; "generico" = sagoma approssimata, da usare solo se i fotogrammi convincono.
3. Prova: `python tools/monument_short/short.py <citta> "<Monumento>" --test` e **guarda** `out/short/.../foglio.png`.
4. Video: stesso comando senza `--test`, in background, aggiungendo `--out /home/user/athens-properties/consegne/<citta>`. Riprende da dove si era fermato.
5. Consegna con SendUserFile.

## Opzioni
- `"Giralda+Belfry of the Giralda"`: unisce piu' voci della story (molti monumenti sono divisi: controllare la lista).
- `--context basamento`: solo il monumento su un plastico (nessuna casa inventata). Default `citta`.
- `--flip` / `--azimut <gradi>`: lato di ripresa sbagliato.

## Controlli sul foglio
Monumento intero e completo alla fine (cima compresa); lato giusto; anni giusti; primo = ultimo fotogramma.
Se il codice e' stato modificato o si cambia opzione, cancellare la cartella `out/short/<soggetto>` (altrimenti riusa i fotogrammi vecchi).

## Limiti
- Con `citta` case, alberi e persone sono inventati, e mura/fossato/fiume non ci sono: non scrivere "every building in its real year".
- Niente musica: si aggiunge al montaggio o in fase di pubblicazione.
- Costo misurato su 4 CPU senza GPU: circa 1,5 ore a video (720x1280, ingrandito a 1080x1920). Su GPU non misurato.

## Opzioni aggiunte per Firenze (25/12/2026)
- Se `city_<slug>.json` ha `grade` (Firenze): resa colore e colori di case/tetti del Long, luce di giorno fino alla fine (niente notte). Le altre citta' non cambiano.
- `--context fiume` (ponti), `--gia "<monumento>"` (gia' in piedi dal primo fotogramma), `--reale "David=0.4"` (riporta a misura piu' vera), `--zoom`, `--piazza`. `SHORT_TEST=40,95,145,180` sceglie i fotogrammi di `--test`.
- Comandi approvati di Firenze: `cities/firenze/delivery/go_firenze.sh`.
