# Genova: PRE-GO (24/12/2026). Il GO NON e' dato: non accendere il pod senza il GO scritto della chat.

Commit di render DA FISSARE: sostituire `NUOVO_COMMIT` col commit in main che contiene la correzione acqua del 24/12. Video 660 s = 15.840 fotogrammi, 1920x1080, 8 campioni, bpy 5.3.1. Pod A40, un processo.

## Misure (24/12, in locale, da clone pulito = passi del pod)
- Config nei file: `dem_exag` 2.2 (rilievo gia' in `data_genova_src/dem.npz.gz`, massimo 2.224 m), navi `cities/genova/traffic.json`, foschia `haze_k` 70000 / `haze_start` 2500, tetti ardesia/grigi con 2 rossi su 8. Sfondo lontano non usato (`city_genova.json` senza `far`): il pod non ha bisogno di JRC ne' degli scratchpad.
- Dati ricostruiti = locali, tranne `urban_kit.json` (colore del suolo urbano): 134 celle su 7.048 compaiono piu' tardi sul pod.
- `kit qa` WARN: date 9999/99999 di comodo; centro storico >10 km (raster limitato); corridoi accettati, aree vuote e viali gia' visibili nel -500, -400, 1800, 1900, 1950. regia_check: story_first OK, tempo morto solo 627-648 (recap). view_gate OK. gate acqua monumenti PASS. `kit pack`: dati identici a quelli nel repo. costo_cambi 0,25 h (budget 1,0).
- Edifici con centro sull'acqua: 0 in tutti gli anni (2 di riva tolti da `qa/fix/no_water.py`; nessuna eccezione per moli storici).
- Tempo CPU 4 core 1080p 8 campioni: Genova 26,4 s/fotogramma (anno 476: 22,8; 1646: 25,8; 1993: 30,3; 18 fotogrammi), costruzione 134 s. Marsiglia stesso comando: 28,6 s (12 fotogrammi), costruzione 612 s.

## Costo
- Base A40: Marsiglia 0,8 s/fotogramma (16/11, codice di allora) x rapporto CPU 0,92 = ~0,74 s -> 3,3 h di render; con setup, video e copertine (non misurati, ~45 min) ~4 h, ~2 EUR a 0,5 EUR/h. [Guessing: il rapporto CPU non garantisce il rapporto GPU]
- Peggiore misurato su altre citta': 2,2-2,46 s (Parigi, Rotterdam) -> fino a ~11 h, ~5,5 EUR. Se la media dopo 200 fotogrammi supera 2 s: fermare e scrivere in chat.

## Blocco unico (terminale del pod; SOLO dopo il GO)
```
cd /workspace 2>/dev/null || { mkdir -p /workspace && cd /workspace; }
cat > /workspace/go_genova.sh <<'GO'
set -e
cd /workspace
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
python3 -c "import ctypes,sys;r=ctypes.CDLL('libcuda.so.1').cuInit(0);print('cuInit =',r);sys.exit(r!=0)"
[ -d city3d ] || git clone -q https://github.com/doctail/city3d
cd city3d
pgrep -f "run.sh full" >/dev/null && { echo "ERRORE: un render e' gia' attivo"; exit 1; }
ls out/full/*.jpg >/dev/null 2>&1 && { echo "ERRORE: out/full ha gia' fotogrammi: non li cancello, scrivi in chat"; exit 1; }
git fetch -q origin && git checkout -q NUOVO_COMMIT && git diff --quiet NUOVO_COMMIT && git log -1 --oneline
rm -rf data_genova
nohup env CITY=genova BPYV=5.3.1 NOCOVER=1 LIGHT=1 bash run.sh full > full.log 2>&1 &
P=$!; sleep 5; pgrep -f "run.sh full" >/dev/null && echo lanciato || { echo "ERRORE: non partito"; tail -5 full.log; exit 1; }
wait $P || { echo "ERRORE: run.sh full fallito"; tail -8 full.log; exit 1; }
echo "COPERTINE"
cv(){ /workspace/bl/bin/python build_render.py -- data_genova out/cv_$1 --frames 1 15840 --only 15640 --year $2 --cam $3 $4 $5 $6 $7 $8 --lens 35 --res 1920 1080 --samples 32 --device OPTIX --schedule schedule_genova.json --city city_genova.json > cv_$1.log 2>&1 && cp out/cv_$1/15640.jpg out/genova_cover_$1.jpg; }
cv antica -500 -500 -1900 900 100 200 30
cv oggi_porto 2026 -900 -3600 1500 0 300 60
cv oggi_centro 2026 -500 -1900 900 100 200 30
ls -l out/genova_full.mp4 out/genova_light.mp4 out/years.json out/genova_cover_*.jpg
echo "TUTTO FATTO"
GO
nohup bash /workspace/go_genova.sh > /workspace/go.log 2>&1 &
G=$!; S=$(date +%s); sleep 30; cat /workspace/go.log
while :; do
  L=/workspace/city3d/full.log
  grep -hE "VERSIONE|fotogrammi [0-9]|uso:" $L 2>/dev/null | cut -c1-200
  N=$(ls /workspace/city3d/out/full 2>/dev/null | grep -c jpg)
  M=$(grep -E "fotogramma [0-9]+:" $L 2>/dev/null | tail -200 | awk '{split($4,t,"s");s+=t[1];k++} END{if(k) printf "%.2f", s/k}')
  echo "$(date +%H:%M) fotogrammi $N/15840 | media $M s | ore rimaste $(awk -v n=$N -v m=${M:-0} 'BEGIN{printf "%.1f",(15840-n)*m/3600}')"
  kill -0 $G 2>/dev/null || { echo "--- fine script:"; tail -10 /workspace/go.log; grep -q "TUTTO FATTO" /workspace/go.log || echo "FERMO: vedi full.log e go.log"; break; }
  [ $(( $(date +%s) - S )) -gt 900 ] && ! grep -q "\[build\]" $L && { echo "FERMO: 15 min senza righe [build]"; tail -5 $L; break; }
  sleep 60
done
```

## Banner da verificare (primi minuti)
- `NUOVO_COMMIT Genova: fix forts, pale modern views and static shots`
- `VERSIONE: NUOVO_COMMIT ... | schedule schedule_genova.json: 660 s, lens 35`
- `fotogrammi 15840, notte dal fotogramma 0, nomi %05d`
- `uso: OPTIX`
Altrimenti fermare (`pkill -f go_genova.sh; pkill -f "run.sh full"; pkill -f build_render`) e mandare la riga in chat.
Ctrl+C ferma solo l'avanzamento, non il render. Ripresa dopo un errore di render (NON rilanciare il blocco): `cd /workspace/city3d && nohup env CITY=genova BPYV=5.3.1 NOCOVER=1 LIGHT=1 bash run.sh full > full.log 2>&1 &`

## Si spegne quando
1. `go.log` finisce con `TUTTO FATTO`.
2. Scaricati da `city3d/out` (Jupyter) con le dimensioni di `ls -l`: `genova_full.mp4`, `genova_light.mp4`, `years.json` (salvarlo come `years_genova.json`), `genova_cover_antica.jpg`, `genova_cover_oggi_porto.jpg`, `genova_cover_oggi_centro.jpg`.
3. Solo allora Terminate.

Le camere copertina qui sopra (provate in locale) sostituiscono quelle di `city_genova.json` -> `cover` (due terzi mare, bordo del terreno a righe): non usare `run.sh cover`.
