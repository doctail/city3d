# Madrid: 3 Short (Timelapse Cities). GO NON ANCORA DATO

Commit di render: `d0f9192`. 2016 fotogrammi 1080x1920 (3 x 28 s), tutti renderizzati, 8 campioni, una sola scena. Fogli di prova: `../orbit/qa/short1_sheet.jpg`, `short2_sheet.jpg`, `short3_sheet.jpg`.
Costo [stima, non misurata su A40 per Madrid verticale]: 2016 x 2,2-2,5 s = 1,2-1,4 h + installazione e scena 0,3-0,5 h = 1,5-1,9 h, circa 0,8-1,1 EUR a 0,5-0,6 EUR/h.

## 1. Lancio (pod A40)
```
cd /workspace && { [ -d city3d ] || git clone -q https://github.com/doctail/city3d; } && cd city3d && git fetch -q origin && git checkout -q origin/claude/amazing-bell-isithb && bash cities/madrid/delivery/go_shorts.sh
```
Atteso dopo 60 s: `lanciato (commit d0f9192)`.

## 2. Avanzamento (arriva a 2016, poi PRONTO)
```
cd /workspace/city3d; ls out/shortall 2>/dev/null | wc -l; grep -a -E "uso:|PRONTO|STOP|ERRORE|rror" shorts.log | tail -5 | cut -c1-200
```
Con `PRONTO madrid_shorts.tar`: scaricare `/workspace/city3d/out/madrid_shorts.tar`, poi spegnere il pod. Con errori: non rilanciare, mandare la riga in chat.

## 3. Sul PC (`cmd`, una riga; repo aggiornato sul branch e `python -m pip install pillow`)
```
mkdir C:\Users\farig\Downloads\madrid_shorts & tar -xf C:\Users\farig\Downloads\madrid_shorts.tar -C C:\Users\farig\Downloads\madrid_shorts && cd /d C:\Users\farig\Downloads\city3d && git fetch origin && git checkout origin/claude/amazing-bell-isithb && python -X utf8 cities\madrid\orbit\shorts\overlay_short.py C:\Users\farig\Downloads\madrid_shorts "C:\Users\farig\Downloads\Waking to Reality - Unicorn Heads.mp3"
```
Escono `madrid_short1_finale.mp4`, `_2_`, `_3_` in `C:\Users\farig\Downloads\madrid_shorts`. Titoli e descrizioni: `SHORT_METADATA.md`.
