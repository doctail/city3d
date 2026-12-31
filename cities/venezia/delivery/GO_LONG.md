# Venezia: GO unico (Long + LIGHT + 3 Short)

Script nel commit `b28ea61`, render fisso `8681359`. A40, disco almeno 40 GB. Stima (non misurata su pod): 7-12 h, 3,5-7 EUR.
```
cd /workspace && { [ -d city3d ] || git clone -q https://github.com/doctail/city3d; } && cd city3d && git fetch -q origin && git show b28ea61:cities/venezia/delivery/go_tutto.sh > /workspace/go_venezia.sh && bash /workspace/go_venezia.sh
```
Fine: scaricare `out/venezia_tutto.tar`, poi Terminate. Dopo: DOPO_POD.md.
