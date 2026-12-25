# Venezia LONG (Timelapse Cities): GO (25/12/2026)

Commit di render FISSO `9196067`; script nel commit `317c9d1`. 660 s, 15.840 fotogrammi tutti veri, 1080p, 8 campioni, BPYV 5.3.1.
Controlli: view_gate OK, acqua 0 FAIL, gate LIGHT v4 verde (fotogrammi fissi); clone pulito: dati identici al locale, 6 fotogrammi 1080p, 19,5 s/fotogramma su CPU; con Blender 5.3.1 frame uguale (differenza media 0,4/255).
Costo [stima, non misurato su pod]: 1,5-2,5 s/fotogramma = 6,6-11 h, 3,3-6,6 EUR a 0,5-0,6 EUR/h. Sopra 3,5 s a regime: scrivere in chat.

## Lancio (A40)
```
cd /workspace && { [ -d city3d ] || git clone -q https://github.com/doctail/city3d; } && cd city3d && git fetch -q origin && git checkout -q 317c9d1 && bash cities/venezia/delivery/go_long.sh
```
Subito dopo: `pgrep -af "run.sh full"; tail -5 /workspace/city3d/full.log | cut -c1-200`
## Avanzamento
```
bash /workspace/city3d/cities/venezia/delivery/avanza_long.sh
```
## Fine
Scaricare `out/venezia_full.mp4`, `out/years.json`, `full.log`, poi Terminate.
