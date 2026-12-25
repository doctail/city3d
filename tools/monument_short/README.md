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

## Firenze: Short dentro la citta' vera (25/12/2026)
Gli Short di Firenze fatti con `short.py` (case e Arno inventati) sono stati bocciati. Si usano `firenze_scene.py` (regia e scritte) e `firenze_pod.sh` (render): stessa scena, modelli e colore del Long (`build_render.py`), 576 fotogrammi 1080x1920 sul pod insieme al Long (`cities/firenze/delivery/go_firenze.sh`).
Prova locale (foglio di 4 momenti per Short): `PY=<python con bpy> DEV=CPU RES="540 960" bash tools/monument_short/firenze_pod.sh --test`.
