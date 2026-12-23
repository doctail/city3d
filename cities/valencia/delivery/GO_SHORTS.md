# Valencia: 2 Short (Timelapse Cities) — GO NON ANCORA DATO

Commit di render: `d34f0e3` (deve essere su main). 624 + 624 fotogrammi 1080x1920 (26 s), 8 campioni. Fogli di prova: `../orbit/qa/short1_sheet.jpg`, `short2_sheet.jpg`.
Costo [stima, non misurata su A40 per questi Short]: 1.248 x 2,1-2,5 s = 44-52 min + 2 scene e installazione = 0,9-1,3 h, circa 0,5-0,8 EUR a 0,5-0,6 EUR/h.

## 1. Lancio (pod A40)
```
cd /workspace && { [ -d city3d ] || git clone -q https://github.com/doctail/city3d; } && cd city3d && git fetch -q origin && git checkout -q main && git pull -q --ff-only && bash cities/valencia/delivery/go_shorts.sh
```
Atteso dopo 60 s: `lanciato (commit d34f0e3)`.

## 2. Avanzamento (ogni Short arriva a 624; alla fine stampa PRONTO)
```
cd /workspace/city3d; ls out/short1 2>/dev/null | wc -l; ls out/short2 2>/dev/null | wc -l; grep -a -E "uso:|PRONTO|STOP|ERRORE|rror" shorts.log | tail -5 | cut -c1-200
```
Con `PRONTO valencia_shorts.tar`: scaricare `/workspace/city3d/out/valencia_shorts.tar`, poi spegnere il pod. Con errori: non rilanciare, mandare la riga in chat.

## 3. Sul PC (`cmd`): testi + musica (serve il repo aggiornato e `python -m pip install pillow numpy`)
```
mkdir C:\Users\farig\Downloads\valencia_shorts & tar -xf C:\Users\farig\Downloads\valencia_shorts.tar -C C:\Users\farig\Downloads\valencia_shorts && cd /d C:\Users\farig\Downloads\city3d && python -X utf8 cities\valencia\orbit\shorts\overlay_short.py C:\Users\farig\Downloads\valencia_shorts "C:\Users\farig\Downloads\Waking to Reality - Unicorn Heads.mp3"
```
Escono `valencia_short1_finale.mp4` e `valencia_short2_finale.mp4` in `C:\Users\farig\Downloads\valencia_shorts`. Titoli e descrizioni: `../orbit/METADATA_SHORT.md`.
Provato su Linux con video sintetici dai fotogrammi di prova; non provato su Windows.
