# Short "il monumento si costruisce" (8 s, verticale, in loop)

Stile approvato dal proprietario il 25/12/2026; regola fissata il 30/12/2026 dopo Firenze.

## Regola (prevale su tutto)
- **Short: SEMPRE dentro la scena vera della citta' del Long** (metodo `tools/monument_short/firenze_scene.py` + `firenze_pod.sh`), MAI su sfondo nero o su plastico (`--context basamento` vietato), MAI con case inventate al posto della citta'. Notte -> costruzione di giorno con impalcature -> tramonto -> notte, in loop, 8 s, 1080x1920, tutti i fotogrammi, **sul pod insieme al Long**; nessun link al Long; poi montaggio audio (`montaggio/short_audio.py`) e copertine. L'eccezione "Short in locale" e' abolita.

Codice di render di Firenze (`build_render.py`: `--light`, `lm_ground`, `scaffold`, `night_glow`; `firenze_scene.py`, `firenze_pod.sh`): unito in main il 30/12/2026, da riusare per la prossima citta'. Dopo l'unione `firenze_pod.sh --test` NON e' stato completato: provarlo (locale) prima del primo GO che lo usa.

## Comando da incollare in una chat di produzione
> Fai lo Short "monumento che si costruisce" di **<MONUMENTO>** (<citta>): segui `tools/monument_short/README.md` del repo city3d.

## Passi (dalla radice di city3d)
1. Copia `firenze_scene.py` -> `<citta>_scene.py` e `firenze_pod.sh` -> `<citta>_pod.sh` e adattali (tabella sotto). La scena del Long (`build_render.py`, stessi dati, modelli e colore) non si tocca.
2. Prova locale, foglio di 4 momenti per Short: `PY=<python con bpy> DEV=CPU RES="540 960" bash tools/monument_short/<citta>_pod.sh --test`. **Guarda** il foglio.
3. Video completo sul pod, nello stesso GO del Long (modello `cities/firenze/delivery/go_firenze.sh`): 192 fotogrammi per Short, 3 passate di luce, scritte, mp4 e tar.
4. Sul PC: `python montaggio/short_audio.py "musicaA.mp3" "musicaB.mp3"` (effetti, musica, copertina = primo fotogramma).
5. Consegna da `athens-properties/consegne/<citta>/`; testi senza link al Long.

## Cosa e' specifico di Firenze (da cambiare per una citta' nuova)
| Dove | Cosa |
|---|---|
| `_scene.py` `SHORTS` | per ogni Short: `slug`, `name`, `sub`, `c` (centro in metri della scena, z col rilievo), `az`, `el`, `d`, `sway`, `day_u`, `years` = (secondo, anno) con le date vere delle fasi; primo e ultimo tratto = monumento finito |
| `_scene.py` `GROUND` | nomi dei landmark della story che crescono dal suolo (un gruppo per soggetto; cupole e torri a parte) |
| `_scene.py` `GLOW` | nomi illuminati di notte (i `GROUND` + quelli vicini) e forza; `LIGHT_EXP` = schiarita tramonto/notte, da controllare sul foglio |
| `_scene.py` `label()` | testo `'FLORENCE'` |
| `_pod.sh` | `data_firenze`, `data_firenze_src`, `hist_firenze.py`, `city_firenze.json`, `out/short_fi`, `firenze_short_mon.tar`, nome di `_scene.py`, versione di bpy (quella del Long) |

Controlla anche `city_<citta>.json` (colore approvato del Long) e che i landmark citati esistano in `DATA/landmarks.json`. Impalcature, `lm_ground`, `night_glow` e `light_exp` sono gia' generici in `build_render.py` (attivi solo con la regia degli Short).

## Controlli sul foglio
Monumento intero e completo alla fine (cima compresa), dentro la citta' vera; lato giusto; anni giusti; primo = ultimo fotogramma; nessuna parte sospesa.

## Storico: `short.py` / `short_geo.py` (solo citta' gia' chiuse)
Disegnano case inventate o un plastico: **vietati per le citta' nuove** (escono con errore). Restano solo per rifare gli Short delle citta' chiuse.
- Modelli dedicati: `tools/monument_short/modelli/<monumento>.py` (`parts(y0, y1)`) sostituisce le forme del kit (Colosseum, Cathedral of Learning).
- Giro unico sul pod per piu' Short: `go_shorts17.sh <commit>`.
- Un modello puo' avere il nome `<citta>_<monumento>.py` e un dizionario `VIEW` (riempimento, altezza camera, luci serali, finestre accese); senza `VIEW` non cambia nulla. Palazzo Reale di Madrid: `--context basamento --azimut 90`; Bernabeu 1947: `--context basamento --azimut 195`.

## Stato (30/12/2026)
17 Short renderizzati sul pod e scaricati dal proprietario (`shorts17.tar`). Montaggio audio sul PC (`montaggio.py` + `fx.m4a`, senza git): esito non confermato. Titoli: `METADATA_SHORT_2026-12.md`. Pubblicazione non fatta dalla chat.
