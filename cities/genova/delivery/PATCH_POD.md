# Genova: patch torri moderne datate antiche (24/12/2026). Il pod si accende solo col GO scritto.

19 edifici corretti (`qa/fix/tall_dates.py`, non committato: il blocco qui sotto se lo scrive da solo sul commit `4be512f`).
Fotogrammi da rifare: 4723 di 15.840, intervalli 9213-11122, 11214-11470, 11685-12044, 12159-14143, 14800-14914, 15417-15512 (inclusi 6 di margine).
Stima [Guessing]: base GO_POD.md 0,74-2,2 s/fotogramma A40 -> 1,0-2,9 h di render + ~20 min di setup; 0,6-1,6 EUR a 0,5 EUR/h. Col tempo/fotogramma del render originale la stima diventa misurata.

## Pod (un blocco, terminale)
```
cd /workspace 2>/dev/null || { mkdir -p /workspace && cd /workspace; }
cat > /workspace/fix_genova.sh <<'GO'
set -e
cd /workspace
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
python3 -c "import ctypes,sys;r=ctypes.CDLL('libcuda.so.1').cuInit(0);print('cuInit =',r);sys.exit(r!=0)"
[ -d city3d ] || git clone -q https://github.com/doctail/city3d
cd city3d
pgrep -f "run.sh" >/dev/null && { echo "ERRORE: un render e' gia' attivo"; exit 1; }
ls out/prova/*.jpg >/dev/null 2>&1 && { echo "ERRORE: out/prova ha gia' fotogrammi: scrivi in chat"; exit 1; }
git fetch -q origin && git checkout -q -f 4be512f && git log -1 --oneline
cat > cities/genova/qa/fix/tall_dates.py <<'PY'
"""Solo Genova: anno vero per gli edifici alti moderni datati a caso (ISTAT/centro storico). Uso: python tall_dates.py DATA_DIR (dopo no_water.py, idempotente).
"y" resta quello vecchio (alberi, suolo urbano, colori identici al render originale); "y_show" e' l'anno in cui la torre compare.
Serve anche la modifica a build_render.py (2 righe, fatta qui con "--patch build_render.py")."""
import json, sys
if sys.argv[1] == '--patch':
    p = sys.argv[2]; s = open(p).read()
    for a, b in (("h = max(3.0, b['h']); y = b['y']; dd", "h = max(3.0, b['h']); y = b.get('y_show', b['y']); dd"),
                 ("y1_ = b_.get('y1', 0); y_ = b_['y']\n", "y1_ = b_.get('y1', 0); y_ = b_['y'] if orig else b_.get('y_show', b_['y'])\n")):
        if b not in s: assert s.count(a) == 1, a; s = s.replace(a, b)
    open(p, 'w').write(s); print('build_render.py: y_show attivo'); sys.exit()
# (x, y in metri = media dei vertici; anno). Fonti: Wikipedia "List of tallest buildings in Genoa", OSM start_date; [stima] = senza fonte
FIX = [(183, -172, 1939),     # Torre Dante 2 (Wikipedia 1939)
       (-3384, 849, 1970),    # Torre Sampierdarena 1 (Wikipedia 1970; OSM start_date 1962)
       (-2896, 538, 1970),    # Torre Sampierdarena 2 (Wikipedia 1970)
       (1138, -318, 1990),    # Corte Lambruschini (Wikipedia 1990)
       (862, -71, 1967),      # Torre San Vincenzo (Wikipedia 1967, OSM 1968)
       (-2664, 149, 1992),    # World Trade Center (Wikipedia 1992)
       (-2539, 48, 2014),     # Torre MSC (Wikipedia/OSM 2014)
       (-2727, 145, 1993),    # I Gemelli (Wikipedia 1993)
       (-2580, 195, 1993),    # Torre Francia (Wikipedia/OSM 1993)
       (-2894, 66, 1993),     # Torre Testero (OSM 1993)
       (-5643, 2072, 2012),   # Siemens Erzelli (parco inaugurato 2012)
       (85, -229, 1937),      # Palazzo Gaslini, Piazza Dante (anni '30) [anno: stima]
       (222, 110, 1965),      # Torre San Camillo [stima]
       (106, 86, 1965),       # torre 63 m, Piccapietra [stima]
       (-9804, 2312, 1970),   # torre residenziale 14 piani [stima]
       (1062, 1132, 1965),    # residenziale 15 piani [stima]
       (-1957, 2023, 1965),   # residenziale 15 piani [stima]
       (6740, 4477, 1970),    # residenziale 23 piani [stima]
       (-1551, 1069, 1965)]   # residenziale 14 piani [stima]
p = f'{sys.argv[1]}/buildings.json'; B = json.load(open(p)); left = {(x, y): yr for x, y, yr in FIX}; n = 0
for b in B:
    if b['h'] < 44: continue
    cx = sum(q[0] for q in b['r']) / len(b['r']); cy = sum(q[1] for q in b['r']) / len(b['r'])
    k = next((k for k in left if abs(k[0] - cx) < 1.5 and abs(k[1] - cy) < 1.5), None)
    if k is None: continue
    yr = left.pop(k)
    b.setdefault('y_orig', b['y']); b['yb_water'] = 1; b['y_show'] = yr; n += 1
    assert b.get('d', 99999) > yr, k
assert not left, f'edifici non trovati: {list(left)}'
json.dump(B, open(p, 'w'), separators=(',', ':')); print('tall_dates:', n, 'torri con anno corretto')
PY
python3 cities/genova/qa/fix/tall_dates.py --patch build_render.py
echo '${PY:-python3} cities/genova/qa/fix/tall_dates.py data_genova' >> cities/genova/qa/fix/restore_after_build.sh
rm -rf data_genova
FRAMES=$( (seq 9213 11122; seq 11214 11470; seq 11685 12044; seq 12159 14143; seq 14800 14914; seq 15417 15512) | paste -sd, ) CITY=genova BPYV=5.3.1 bash run.sh prova > full.log 2>&1
for s in 9213:1910 11214:257 11685:360 12159:1985 14800:115 15417:96; do
  a=${s%:*}; n=${s#*:}
  ffmpeg -loglevel error -y -framerate 24 -start_number $a -i out/prova/%05d.jpg -frames:v $n -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p out/fix_$a.mp4
  g=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 out/fix_$a.mp4)
  [ "$g" = "$n" ] || { echo "ERRORE: fix_$a.mp4 ha $g fotogrammi, attesi $n"; exit 1; }
done
cd out && rm -f genova_patch.zip && python3 -m zipfile -c genova_patch.zip fix_9213.mp4 fix_11214.mp4 fix_11685.mp4 fix_12159.mp4 fix_14800.mp4 fix_15417.mp4 && ls -l genova_patch.zip
echo "TUTTO FATTO"
GO
nohup bash /workspace/fix_genova.sh > /workspace/fix.log 2>&1 &
G=$!; sleep 30; cat /workspace/fix.log
while :; do
  L=/workspace/city3d/full.log
  N=$(ls /workspace/city3d/out/prova 2>/dev/null | grep -c jpg)
  M=$(grep -E "fotogramma [0-9]+:" $L 2>/dev/null | tail -200 | awk '{split($4,t,"s");s+=t[1];k++} END{if(k) printf "%.2f", s/k}')
  echo "$(date +%H:%M) fotogrammi $N/4723 | media $M s | ore rimaste $(awk -v n=$N -v m=${M:-0} 'BEGIN{printf "%.1f",(4723-n)*m/3600}') | $(grep -E "tall_dates|uso:" $L 2>/dev/null | tr '\n' ' ')"
  kill -0 $G 2>/dev/null || { echo "--- fine:"; tail -10 /workspace/fix.log; grep -q "TUTTO FATTO" /workspace/fix.log || { echo "FERMO:"; tail -8 $L; }; break; }
  sleep 60
done
```
Ripresa dopo un errore di render (NON rilanciare il blocco): `cd /workspace/city3d && find out/prova -size 0 -delete; nohup /workspace/bl/bin/python build_render.py -- data_genova out/prova --frames 1 15512 --only $( (seq 9213 11122; seq 11214 11470; seq 11685 12044; seq 12159 14143; seq 14800 14914; seq 15417 15512) | paste -sd, ) --res 1920 1080 --samples 8 --device OPTIX --schedule schedule_genova.json --city city_genova.json > full.log 2>&1 &`
Poi le righe `for ... done` e lo zip di `/workspace/fix_genova.sh`.

Si spegne dopo aver scaricato `city3d/out/genova_patch.zip` (in Download).

## Windows (cmd, una riga; genova_full.mp4 e genova_patch.zip in Download) -> genova_full_fix.mp4
```
cd /d "%USERPROFILE%\Downloads" && tar -xf genova_patch.zip && ffmpeg -y -i genova_full.mp4 -i fix_9213.mp4 -i fix_11214.mp4 -i fix_11685.mp4 -i fix_12159.mp4 -i fix_14800.mp4 -i fix_15417.mp4 -filter_complex "[1:v]setpts=PTS-STARTPTS+9212/24/TB[s1];[2:v]setpts=PTS-STARTPTS+11213/24/TB[s2];[3:v]setpts=PTS-STARTPTS+11684/24/TB[s3];[4:v]setpts=PTS-STARTPTS+12158/24/TB[s4];[5:v]setpts=PTS-STARTPTS+14799/24/TB[s5];[6:v]setpts=PTS-STARTPTS+15416/24/TB[s6];[0:v][s1]overlay=eof_action=pass[v1];[v1][s2]overlay=eof_action=pass[v2];[v2][s3]overlay=eof_action=pass[v3];[v3][s4]overlay=eof_action=pass[v4];[v4][s5]overlay=eof_action=pass[v5];[v5][s6]overlay=eof_action=pass[v6]" -map "[v6]" -map 0:a? -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a copy genova_full_fix.mp4
```
