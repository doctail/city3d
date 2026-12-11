# Short 1 NYC (Empire State Building): GO pod, un solo messaggio (11/12/2026)

Stato: scritto dalla chat, **nessun pod acceso**. Vale solo se la chat lo conferma nel messaggio che lo contiene.

**Prima riga onesta:** il costo sul pod NON e' misurato (base locale: 75 s a fotogramma su 4 CPU a 1080x1920, 24 campioni); il commit e' sul branch di lavoro, non su `main` (serve il tuo ok per unirlo, vedi sotto).

## Cosa si renderizza
44 s, 1056 fotogrammi, 1080x1920, 24 fps, giorno. Citta' ferma al 1930 (look di `city_nyc.json`, lo stesso del Long live); l'Empire State cresce con le sue fasi (1930,2 -> 1931,4); zoom d'apertura, giro lento, spinta finale sulla corona. Un solo processo, crop 4,7 x 4,3 km. Niente notte, niente copertine.
Verificato in locale con `city_nyc.json` (stessa config del pod): fotogrammi 385 e 1001 [Certain]; edificio con sagoma e facciata vere, nessun edificio in acqua visibile nei 6 fotogrammi controllati [Likely: non misurato edificio per edificio].

## Costo
- Base misurata (CPU locale): 75 s/fotogramma, scena 3 min. Su GPU NON misurato. Il Long NYC sul pod ha dato 4-5 s/fotogramma a 8 campioni con la citta' intera [da GO_POD.md]. Qui: crop piu' piccolo ma 24 campioni.
- Stima [Guessing]: 3-6 s/fotogramma -> 1-1,8 h + ~20 min di preparazione dati, a ~0,6 $/h = **circa 1-1,5 $**. Il prezzo vero e' quello di RunPod all'accensione. Se dopo 20 fotogrammi il ciclo mostra piu' di 8 s/fotogramma, si ferma e si rilancia con `SAMPLES=12`.

## Messaggio da incollare nel terminale del pod (A40 o simile, 30 GB)
Si ferma da solo se non c'e' una GPU utilizzabile, se i dati falliscono o se il processo non parte.
```
cat > /workspace/go_short_esb.sh <<'EOF'
mkdir -p /workspace && cd /workspace
[ -d city3d ] || git clone -q https://github.com/doctail/city3d
cd city3d && git fetch -q origin claude/wonderful-goodall-kk1b22 && git checkout -q e152122 || { echo "STOP: commit e152122 non trovato"; exit 1; }
git log -1 --oneline
bash cities/nyc/shorts/esb/go_short_esb.sh
EOF
bash /workspace/go_short_esb.sh
```
Dopo il lancio, **la chat chiede subito** l'output di: `pgrep -fa build_render | cut -c1-120; tail -5 /workspace/city3d/full.log`.

### Avanzamento (una riga al minuto; si ferma da solo)
```
cd /workspace/city3d; T=$(date +%s); while :; do N=$(ls out/short_esb/*.jpg 2>/dev/null|wc -l); if ! pgrep -f "build_render.py -- data_nyc out/short_esb" >/dev/null; then echo "FINITO o FERMO: $N/1056"; tail -3 full.log|cut -c1-160; break; fi; if [ "$N" -eq 0 ] && [ $(( $(date +%s)-T )) -gt 900 ] && ! grep -q "\[build\]" full.log; then echo "FERMO: 15 min senza righe [build]"; break; fi; echo "$(date +%H:%M) $N/1056 | $(grep fotogramma full.log|tail -1|cut -c1-70)"; sleep 60; done
```

### Fine, e si puo' chiudere il pod SOLO quando
1. `ls out/short_esb/*.jpg | wc -l` = 1056 e il processo non c'e' piu';
2. montato e scaricato: `ffmpeg -loglevel error -y -framerate 24 -i out/short_esb/%04d.jpg -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p out/nyc_short_esb.mp4` poi la versione leggera `ffmpeg -loglevel error -y -i out/nyc_short_esb.mp4 -vf scale=540:-2 -b:v 2000k -pix_fmt yuv420p out/nyc_short_esb_light.mp4`;
3. i due file sono scaricati sul tuo computer (se non e' possibile, la chat dice come).

## Lista obbligatoria: stato
1. Decisioni attive nella config: `--city city_nyc.json` (alberi, navi del Long). OK [Certain, letto il file e usato nel test].
2. Fotogrammi veri: 6 fotogrammi su 6 istanti del Short + 2 con `city_nyc.json`. OK per un Short a un solo anno (1930).
3. Il proprietario vede i fotogrammi: inviati insieme a questo GO.
4. Costo con base misurata: **parziale** (CPU locale misurata, GPU no): dichiarato sopra.
5. Commit su `main`: **NO.** Il pod scarica il commit `e152122` dal branch `claude/wonderful-goodall-kk1b22` (fissato, mai `git pull`). Se vuoi `main`, dimmi "unisci a main": e' un fast-forward (il branch contiene gia' `main`).
