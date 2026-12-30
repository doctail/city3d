# Boston: pacchetto pod pronto, IN ATTESA DEL GO del proprietario

Video 515 s = 12.360 fotogrammi, 1920x1080, 8 campioni, un processo, A40, poi i 3 Short (831 render 1080x1920) nello stesso comando. Fine: `boston_full.mp4`, `boston_light.mp4`, `years.json`, `boston_short_mon.tar`.

## Comando unico (terminale del pod)
```
mkdir -p /workspace && cd /workspace && { [ -d city3d ] || git clone -q https://github.com/doctail/city3d; } && cd city3d && git fetch -q origin main && git show origin/main:cities/boston/delivery/go_boston.sh > /workspace/go_boston.sh && bash /workspace/go_boston.sh
```
Banner atteso: `BANNER: <commit> Boston: ...`; il comando rilanciato mostra l'avanzamento o riprende. Spegnere solo dopo `PRONTO` e file controllati sul PC.

## Misure (clone pulito, CPU 4 core, 1080p 8 campioni)
- 33,5 s/fotogramma (5 fotogrammi); scena 20 min; monumenti presenti (237 parti).
- Edifici sull'acqua: 0 (1 residuo nel 1880 e 1950); camera ferma: 0; view_gate OK; story_first OK; costo dei cambi 0,31 h.
- DEM assente. LIGHT/QA LIGHT solo dopo il render.

## Costo (stima, [Guessing] sul rapporto CPU/GPU)
- Base Marsiglia 28,6 s locale = 0,8 s su A40 -> Boston ~0,95 s -> ~3,3 h di render, ~4 h totali, ~1,7 $ a 0,42 $/h.
- Peggiore misurato (2,46 s): ~8,5 h, ~4 $. Se la media dopo 200 fotogrammi supera 2,5 s: scrivere in chat.
- 3 Short (Old North, Custom House, Fenway): 831 render + 3 costruzioni di scena, circa +1 h e +0,5 $ ([Guessing]). Totale circa 5 h, 2,2 $.
- Testi Short: METADATA_SHORTS.md. Copertina Long: copertine/boston_copertina_long.jpg.
