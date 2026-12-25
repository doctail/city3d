# Toulouse LONG (Timelapse Cities): GO NON ANCORA DATO

Non lanciare finche' il proprietario non approva i fotogrammi 1080p e la chat non scrive GO.
Commit di render FISSO: `ca37d12` (branch claude/eager-wozniak-uz3fpg). 660 s, 15.840 fotogrammi, tutti sul pod.
Costo [stima da Valencia, non misurato su Tolosa]: 15.840 x 2,2-2,5 s su A40 = 9,7-11 h, circa 5-7 EUR. Sopra 3,5 s/fotogramma a regime: scrivere in chat.

## 1. Lancio (A40)
```
cd /workspace && { [ -d city3d ] || git clone -q https://github.com/doctail/city3d; } && cd city3d && git fetch -q origin claude/eager-wozniak-uz3fpg && git checkout -q claude/eager-wozniak-uz3fpg && git pull -q --ff-only && bash cities/toulouse/delivery/go_long.sh
```
## 2. Avanzamento
```
bash /workspace/city3d/cities/toulouse/delivery/avanza_long.sh
```
## 3. Errori
Non rilanciare, non spegnere: mandare in chat `grep -a -E "STOP|INCOMPLET|ERRORE|rror|Killed" /workspace/city3d/full.log | tail -8 | cut -c1-200`.
## 4. Fine
Scaricare out/toulouse_full.mp4, out/years.json, full.log, poi Terminate.
