# Valencia LONG (Timelapse Cities): GO DATO il 23/12/2026

Commit di render FISSO: `9c37230` (su main). Schedule `cities/valencia/orbit/long/schedule_long.json` (660 s, 15.840 fotogrammi, niente notte), piano `long/piano.json` passo 4, pieni 0-20 s e 590-660 s: **7.345** fotogrammi veri, 1080p, 8 campioni.
Controlli: view_gate OK, story_first OK, acqua 0 FAIL, gate LIGHT verde, fotogrammi approvati dal proprietario; clone pulito: dati, view_gate e 2 fotogrammi 1080p OK (CPU locale 29,6 s/fotogramma, scena 167 s).
Costo [stima]: 7.345 x 2,2-2,5 s su A40 = 4,5-5,1 h, ~2,3-3,1 EUR a 0,5-0,6 EUR/h. Sopra 3,5 s/fotogramma a regime: scrivere in chat.

## 1. Lancio (A40)
```
cd /workspace && { [ -d city3d ] || git clone -q https://github.com/doctail/city3d; } && cd city3d && git fetch -q origin && git checkout -q main && git pull -q --ff-only && bash cities/valencia/delivery/go_long.sh
```
Atteso dopo 60 s: `lanciato (commit 9c37230)`. Banner (dopo 3-10 min): `grep -a -E "VERSIONE|fotogrammi|uso:|STOP|rror" /workspace/city3d/full.log | cut -c1-200` -> `fotogrammi 15840, notte dal fotogramma 0`, `uso: OPTIX`.

## 2. Avanzamento
```
bash /workspace/city3d/cities/valencia/delivery/avanza_long.sh
```

## 3. Errori
Non rilanciare, non spegnere: mandare in chat `grep -a -E "STOP|INCOMPLET|ERRORE|rror|Killed" /workspace/city3d/full.log | tail -8 | cut -c1-200`.

## 4. Fine
`full.log` finisce con `=== FINITO`; `tar -tf out/valencia_pod.tar | grep -c jpg` = 7345. Scaricare `valencia_pod.tar`, `years.json` (in out/), `full.log`, poi Terminate.
