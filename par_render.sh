#!/usr/bin/env bash
# Render PARALLELO (opt-in, 04/12/2026, dopo Roma: la GPU era usata al ~20%, un solo thread CPU al 100%).
# PAR processi di build_render.py su tratti consecutivi dello stesso video, stessa GPU. Non tocca run.sh.
# Uso sul pod:  CITY=roma PAR=3 NOCOVER=1 bash par_render.sh   (nohup ... > full.log 2>&1 &)
# Fa: preparazione dati/GPU come run.sh (righe fino a cover()), render a tratti, unione, video, years.json.
# Riprende da dove si e' fermato (build_render salta i fotogrammi gia' scritti). Fotogrammi identici a run.sh full.
# Variabili: PAR (processi, default 3), SAMPLES (8), PRUNE=1 (opt-in, toglie oggetti mai visibili nel tratto),
#            PAR_FRAMES="A B" + PAR_RES="W H" (solo test: tratto e risoluzione ridotti, senza notte/video).
set -e
cd "$(dirname "$0")"
CITY=${CITY:?serve CITY=<slug>}; PAR=${PAR:-3}
T0=$(date +%s); step(){ echo; echo "=== $1  ($(( $(date +%s) - T0 ))s) ==="; }
if [ -z "${PAR_SKIP_PREP:-}" ]; then
  MODE=par; source <(sed '/^cover(){/,$d' run.sh)   # PY, D, SCHED, CARGS, NF, NT, SCHED_N, PAT, DEV (stessa preparazione di run.sh)
  cd /workspace/city3d
else
  PY=${PY:-python3}; D=data_$CITY; SCHED=schedule_$CITY.json; CARGS="--city city_$CITY.json"; DEV=${DEV:-CPU}
  NF=$($PY -c "import json;print(int(json.load(open('$SCHED'))['duration']*24))")
  NT=$($PY -c "import json;d=json.load(open('$SCHED'));print(int(d['night_t']*24)+1 if 'night_t' in d else 0)")
  SCHED_N=${SCHED%.json}_night.json; PAT=%04d; [ "$NF" -gt 9999 ] && PAT=%05d
fi
RES=${PAR_RES:-1920 1080}; SM=${SAMPLES:-8}
LASTD=$NF; [ "$NT" -gt 0 ] && LASTD=$(( NT + 240 ))
A0=1; A1=$LASTD; TEST=0
if [ -n "${PAR_FRAMES:-}" ]; then set -- $PAR_FRAMES; A0=$1; A1=$2; TEST=1; NT=0; fi
mkdir -p out; rm -f out/par_*.status
# tratti: PAR giorno consecutivi (+ 1 notte se c'e'); al massimo PAR processi vivi insieme
JOBS=(); N=$(( A1 - A0 + 1 )); SZ=$(( (N + PAR - 1) / PAR )); k=0; s=$A0
while [ $s -le $A1 ]; do e=$(( s + SZ - 1 )); [ $e -gt $A1 ] && e=$A1; JOBS+=("day $k $s $e"); k=$((k+1)); s=$((e+1)); done
[ "$NT" -gt 0 ] && JOBS+=("night 0 $(( NT + 120 )) $NF")
step "RENDER PARALLELO $CITY: ${#JOBS[@]} tratti, $PAR alla volta, dispositivo $DEV, risoluzione $RES, campioni $SM"
printf '  %s\n' "${JOBS[@]}"
run_job(){   # kind idx a b
  local kind=$1 idx=$2 a=$3 b=$4 od=out/par_$1_$2 extra="" sch=$SCHED
  [ "$kind" = night ] && { extra="--night"; sch=$SCHED_N; }
  mkdir -p $od
  local rc=0   # set -e: senza questo un processo ucciso (OOM, 137) non scriveva lo status e il tratto sembrava riuscito
  $PY build_render.py -- $D $od $extra --frames $a $b --res $RES --samples $SM --device $DEV --schedule $sch $CARGS > out/par_${kind}_${idx}.log 2>&1 || rc=$?
  echo $rc > out/par_${kind}_${idx}.status
}
PIDS=(); for j in "${JOBS[@]}"; do
  while [ "$(jobs -rp | wc -l)" -ge "$PAR" ]; do sleep 5; done
  run_job $j & PIDS+=($!); sleep 2
done
wait
BAD=0; [ "$(ls out/par_*.status 2>/dev/null | wc -l)" -lt "${#JOBS[@]}" ] && { echo "ERRORE: mancano gli status: un processo e' morto (memoria?). Riduci PAR."; BAD=1; }
for f in out/par_*.status; do [ -e "$f" ] || continue; [ "$(cat $f)" = "0" ] || { echo "ERRORE: $f = $(cat $f), vedi ${f%.status}.log"; BAD=1; }; done
[ "$BAD" = 1 ] && { echo "TRATTO FALLITO. Rilancia lo stesso comando (riprende da qui)."; exit 3; }
step "unione dei tratti"
OUTD=out/full; [ "$TEST" = 1 ] && OUTD=out/full_test
mkdir -p $OUTD out/night
for d in out/par_day_*; do find $d -maxdepth 1 \( -name '*.jpg' -o -name '*.png' \) -size +0 -exec mv -f {} $OUTD/ \; ; done
for d in out/par_night_*; do [ -d "$d" ] && find $d -maxdepth 1 \( -name '*.jpg' -o -name '*.png' \) -size +0 -exec mv -f {} out/night/ \; ; done
# nomi uguali per tutti: build_render usa 4 o 5 cifre secondo l'ULTIMO fotogramma del suo tratto (--frames), quindi
# oltre 9999 fotogrammi i primi tratti scrivono 0001.jpg e l'ultimo 10000.jpg: si portano tutti a $PAT (San Francisco, 31 dic)
for d_ in $OUTD out/night; do
  for f in $d_/*.jpg $d_/*.png; do
    [ -e "$f" ] || continue; b=${f##*/}; x=${b##*.}; n=${b%.*}
    w=$d_/$(printf "$PAT" $((10#$n))).$x; [ "$f" = "$w" ] || mv -f "$f" "$w"
  done
done
# years.json: ogni processo scrive solo il suo tratto -> unione (stesso formato {frame: anno})
$PY - "$OUTD" <<'PYEOF'
import json, glob, sys
out = sys.argv[1]; Y = {}
for p in glob.glob('out/par_day_*/years.json'): Y.update(json.load(open(p)))
json.dump({k: Y[k] for k in sorted(Y, key=int)}, open(f'{out}/years.json', 'w'))
print('years.json:', len(Y), 'fotogrammi')
PYEOF
ND=$(ls $OUTD/*.jpg 2>/dev/null | wc -l); WANT=$N
[ "$ND" -lt "$WANT" ] && { echo "GIORNO INCOMPLETO: $ND/$WANT fotogrammi. Rilancia lo stesso comando."; exit 3; }
if [ "$TEST" = 1 ]; then step "FINITO test: $ND/$WANT fotogrammi in $OUTD"; exit 0; fi
if [ "$NT" -gt 0 ]; then NN=$(ls out/night/*.jpg 2>/dev/null | wc -l); [ "$NN" -lt $(( NF - NT - 119 )) ] && { echo "NOTTE INCOMPLETA: $NN"; exit 3; }; fi
step "5/5 video"
bash pack.sh out/full
if [ "$NT" -gt 0 ]; then
  uv pip install -q -p $PY opencv-python-headless numpy; rm -rf out/mix; $PY dusk.py out/full out/night out/mix $NT $NF
  ffmpeg -loglevel error -y -framerate 24 -i out/mix/$PAT.jpg -c:v libx264 -preset ${PRESET:-medium} -crf 18 -pix_fmt yuv420p out/${CITY}_full.mp4
else
  ffmpeg -loglevel error -y -framerate 24 -i out/full/$PAT.jpg -c:v libx264 -preset ${PRESET:-medium} -crf 18 -pix_fmt yuv420p out/${CITY}_full.mp4
fi
cp out/full/years.json out/years.json
ls -lh out/${CITY}_full.mp4
step "FINITO"; echo "Scarica da city3d/out: ${CITY}_full.mp4 e years.json"
