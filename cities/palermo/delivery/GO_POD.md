# Palermo: PRE-GO (24/12/2026). Il GO NON e' dato: non accendere il pod senza il GO scritto della chat.

Commit di render `d7bd235`. Video 660 s = 15.840 fotogrammi, 1920x1080, 8 campioni. Pod A40, un processo.

## Misure (locale)
- Edifici con centro sull'acqua (mare, fiumi, moli a fasi): 0 in buildings.json e hist.json; il pod lo rifa' con `cities/palermo/qa/fix/restore_after_build.sh`.
- Navi (cities/palermo/traffic.json) e porticciolo sono nel file di citta' (chiavi ships, marina).
- Passi dati provati da clone pulito: hist + correzione acqua + un fotogramma ok.
- regia_check story_first OK (tempo morto solo 627-648, recap), view_gate OK, kit qa WARN (0 FAIL), monumenti in acqua PASS. 62 schede, nessuna senza fonte.
- CPU 4 core 1080p 8 campioni: 19,2 s/fotogramma (4 fotogrammi, resa con monti/navi/porto). Marsiglia 28,6.

## Costo (stima)
- Base A40: Marsiglia 0,8 s/fotogramma x rapporto CPU 0,67 = ~0,54 s -> 2,4 h di render; con setup, video e copertine ~3,1 h, ~1,6 EUR a 0,5 EUR/h. [Guessing sul rapporto GPU]
- Peggiore misurato su altre citta': 2,46 s -> ~11 h, ~5,5 EUR. Se la media dopo 200 fotogrammi supera 2 s: fermare e scrivere in chat.

## Blocco unico (terminale del pod; SOLO dopo il GO)
```
cd /workspace 2>/dev/null || { mkdir -p /workspace && cd /workspace; }
cat > /workspace/go_palermo.sh <<'GO'
set -e
cd /workspace
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
python3 -c "import ctypes,sys;r=ctypes.CDLL('libcuda.so.1').cuInit(0);print('cuInit =',r);sys.exit(r!=0)"
[ -d city3d ] || git clone -q https://github.com/doctail/city3d
cd city3d
pgrep -f "run.sh full" >/dev/null && { echo "ERRORE: un render e' gia' attivo"; exit 1; }
ls out/full/*.jpg >/dev/null 2>&1 && { echo "ERRORE: out/full ha gia' fotogrammi: non li cancello, scrivi in chat"; exit 1; }
git fetch -q origin && git checkout -q d7bd235 && git diff --quiet d7bd235 && git log -1 --oneline
rm -rf data_palermo
nohup env CITY=palermo BPYV=5.3.1 NOCOVER=1 LIGHT=1 bash run.sh full > full.log 2>&1 &
P=$!; sleep 5; pgrep -f "run.sh full" >/dev/null && echo lanciato || { echo "ERRORE: non partito"; tail -5 full.log; exit 1; }
wait $P || { echo "ERRORE: run.sh full fallito"; tail -8 full.log; exit 1; }
echo "COPERTINE"
cv(){ /workspace/bl/bin/python build_render.py -- data_palermo out/cv_$1 --frames 1 15840 --only 15640 --year $2 --cam $3 $4 $5 $6 $7 $8 --lens 35 --res 1920 1080 --samples 32 --device OPTIX --schedule schedule_palermo.json --city city_palermo.json > cv_$1.log 2>&1 && cp out/cv_$1/15640.jpg out/palermo_cover_$1.jpg; }
cv duomo 1300 -330 -560 230 -500 -130 40
cv massimo 2026 -250 230 150 -382 500 35
ls -l out/palermo_full.mp4 out/palermo_light.mp4 out/years.json out/palermo_cover_*.jpg
echo "TUTTO FATTO"
GO
nohup bash /workspace/go_palermo.sh > /workspace/go.log 2>&1 &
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
- `d7bd235` (inizio della riga di git log)
- `VERSIONE: d7bd235 ... | schedule schedule_palermo.json: 660 s, lens 35`
- `fotogrammi 15840, notte dal fotogramma 0, nomi %05d`
- `uso: OPTIX`
Altrimenti fermare (`pkill -f go_palermo.sh; pkill -f "run.sh full"; pkill -f build_render`) e mandare la riga in chat.
Ctrl+C ferma solo l'avanzamento, non il render. Ripresa dopo un errore di render (NON rilanciare il blocco): `cd /workspace/city3d && nohup env CITY=palermo BPYV=5.3.1 NOCOVER=1 LIGHT=1 bash run.sh full > full.log 2>&1 &`

## Si spegne quando
1. `go.log` finisce con `TUTTO FATTO`.
2. Scaricati da `city3d/out` (Jupyter) con le dimensioni di `ls -l`: `palermo_full.mp4`, `palermo_light.mp4`, `years.json` (salvarlo come `years_palermo.json`), `palermo_cover_duomo.jpg`, `palermo_cover_massimo.jpg`.
3. Solo allora Terminate.

Copertine provate in locale a 640x360: Cattedrale nel 1300, Teatro Massimo nel 2026. Non usare `run.sh cover`.
