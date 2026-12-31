# San Francisco: GO pod (A40, cuInit = 0, disco libero >= 40 GB)

**Prima:** il ramo `yb/sanfrancisco` deve essere caricato su GitHub.

## Comando unico (Long + 2 Short)
```
cd /workspace && { [ -d city3d ] || git clone -q https://github.com/doctail/city3d; } && cd city3d && git fetch -q origin yb/sanfrancisco && git show origin/yb/sanfrancisco:cities/sanfrancisco/delivery/go_sf.sh > /workspace/go_sf.sh && bash /workspace/go_sf.sh
```
- Commit dei file di render: `d5f24a6` (fissato dentro go_sf.sh). Banner atteso: `BANNER: d5f24a6 San Francisco: ...`.
- Deve comparire `lanciato (commit ...)`; altrimenti `ERRORE` o `STOP`.
- Rilanciare lo stesso comando mostra l'avanzamento o riprende dai fotogrammi mancanti.
- `FERMO` = non terminare il pod, mandare in chat le righe.

## Fine
`PRONTO` + elenco dei file: scaricare `/workspace/city3d/out/sanfrancisco_tutto.tar`, controllare la dimensione sul PC, poi **Terminate**.
Dentro: sanfrancisco_full.mp4, years.json, schedule, LIGHT in 5 parti, 2 Short (grezzi e `_finale`, muti). Copertine: in locale (tools/cover.py), mai sul pod.

## Costo (stima, NON misurata su San Francisco)
Long 11.760 fotogrammi + Short 1.152, PAR=3 su A40: circa 4,5-7,5 h, circa $1,8-3 (a $0,39/h). Base: NYC 7.116 fotogrammi = 5 h 30 a un processo; Parigi ~2,2 s/fotogramma.

## Controllo prima del GO (chat)
Fogli per epoca e LIGHT: `kit/qa_light.py` sulla LIGHT con overlay dopo il render.
