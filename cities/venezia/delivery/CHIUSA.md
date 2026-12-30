# Venezia — CHIUSA (30/12/2026, ordine del proprietario)

- Long: 660 s, 15.840 fotogrammi, renderizzati sul pod (commit 8681359). LIGHT con overlay guardata a un fotogramma ogni 2,5 s: OK (movimento e audio non controllati).
- Short (3): renderizzati (basilica, Palazzo Ducale, Salute). Audio e copertine: `montaggio/short_audio.py`. Versioni montate NON controllate. Fatti su basamento il 29/12, PRIMA della regola del 30/12 (Short dentro la scena vera): da non prendere come modello.
- Metadata: `delivery/METADATA_LONG.md`, `delivery/SHORT_METADATA.md`. Copertina: `delivery/copertine/`. Montaggio: `delivery/DOPO_POD.md`.
- NON confermati in chat alla chiusura: download del tar, Terminate del pod, montaggio sul PC, pubblicazione.

## Lezioni (valgono per la prossima citta')
1. Long sul pod con 3 processi da subito (`par_render.sh`, PAR=3): con 1 ci mette circa il doppio.
2. Un comando solo per Long + LIGHT + Short; l'avanzamento deve coprire anche gli Short, chiudersi da solo e finire con "scarica e fai TERMINATE".
3. Lo script non spegne il pod: dirlo nel GO.
4. Con il GO consegnare anche audio e copertine degli Short, non solo il montaggio del Long.
