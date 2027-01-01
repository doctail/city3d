# Toulouse (Timelapse Cities): GO DATO il 30/12 (Long 9:00 + 2 Short)

Fotogrammi e Short di prova approvati dal proprietario. Scaricare tutto PRIMA di Terminate.
Commit di render FISSO: `e82d757` (branch claude/eager-wozniak-uz3fpg). 540 s, 12.960 fotogrammi, tutti sul pod.
Costo [stima da Valencia, non misurato su Tolosa]: 12.960 x 2,2-2,5 s su A40 = 8-9 h, piu i 2 Short (circa 1 h), circa 5-6 EUR. Sopra 3,5 s/fotogramma a regime: scrivere in chat.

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
Dopo il Long partono da soli i 2 Short. Aspettare `PRONTO out/shorts_toulouse.tar`, poi scaricare out/toulouse_full.mp4, out/shorts_toulouse.tar, out/years.json, full.log, short.log e Terminate.
