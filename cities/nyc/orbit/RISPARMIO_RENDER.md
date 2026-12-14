# Come ridurre tempo e costi del Long a camera alta (misure 14/12/2026, CPU locale 540x960, 10 campioni)

Idea: la camera alta gira a 0,9 gradi/s, quindi fotogrammi vicini sono quasi uguali. Si renderizza 1 fotogramma su 4 (6 fps) e gli altri si ricostruiscono con `ffmpeg minterpolate` (movimento compensato). Gli zoom si renderizzano tutti.

| Tratto | 1 su 2 (12 fps) | 1 su 3 (8 fps) | 1 su 4 (6 fps) | Esito |
|---|---|---|---|---|
| Hover/orbita, anni fermi | 32,6 dB | 31,6 dB | 31,4 dB | indistinguibile a vista [Certain] |
| Orbita, anni che scorrono (2 anni/s) | 36,6 dB | - | 35,2 dB | indistinguibile a vista [Certain] |
| Zoom in/out sul monumento | 19,8 dB | 18,1 dB | 17,3 dB | NO: renderizzare tutti i fotogrammi |
| Short (rotazione 4 gradi/s) | 28,8 dB | - | - | NO: bordi molli |

Costo per fotogramma (CPU locale, non pod): 3 campioni 4,9 s, 6 campioni 6,1 s, 10 campioni 7,2 s, 20 campioni 13,5 s -> ~3,3 s fissi + ~0,5 s per campione. Pochi campioni NON dimezzano il tempo: il fisso (denoiser, sincronizzazione) pesa; sul pod GPU il rapporto e' diverso e non misurato.
Ricostruzione: ~43 s per 5 s di video a 1080x1920 su 1 CPU occupata; parallelizzabile a pezzi.

Piano NYC (hover 8 s, 700 s, notte 590): 16.800 fotogrammi, da renderizzare 8.735 (52%: zoom + primi 20 s + coda dal 590 + 1 ogni 4). A 1,35 s/fotogramma: ~3,3 h + 0,5 h preparazione = ~3,8 h contro ~6,8 h senza. Stesso risparmio sui soldi (~45%). Coda e rewind restano completi perche' crescita rapida non misurata: se regge a 1 su 4, scende a ~35-40%.

## Misura sul pod (14/12/2026, Short ESB, 1080x1920, 12 campioni, crop 4,7x4,3 km)
Primi 132 fotogrammi: 1,9-2,4 s a fotogramma (media ~2,1), ~27 fotogrammi/min. Short finito in ~37 min di render. Base per il Long: 2,1 s a 12 campioni su questa scena; il Long live (citta' intera, 8 campioni) e' dato a ~1,35 s dal proprietario.

## Misura reale Long orbita (14/12/2026, dato del proprietario)
- Pod: 7.116 fotogrammi veri su 16.800 (render rado step 4), 8 campioni, 1920x1080: **5 h 30 totali** (stima fatta: 3,5-5 h, sbagliata per difetto). Include 2 scene (giorno e notte) e la ricostruzione sul pod.
- Divisione per fase non misurata (pod spento prima di leggere `full.log`). Leve per il prossimo: step 6 al posto di 4, ricostruzione fuori dal pod, meno campioni.
- Primo lancio fallito (piano/schedule in cartella ignorata da git): corretto in 777a426, nessun render perso.
