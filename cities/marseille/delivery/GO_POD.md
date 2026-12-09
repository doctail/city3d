> **SOSPESO 9/12/2026: NON usare. Il proprietario ha respinto la regia di camera (volo, inquadrature su mare/campagna, viste fisse). Si rifà con regia "vista fissa che si allarga"; nuovo GO dopo il suo ok sul foglio.**

# Marsiglia: GO POD (4/12/2026). Un solo messaggio da incollare. Ok del proprietario sui fotogrammi ricevuto in chat il 4/12 ("va tutto molto bene"), navi richieste e attive.

Commit di render: `4baec64` (main). Lista pre-GO verificata dalla chat sui file: parity dati PASS, regia_check 0 tempi morti (4 tratti fermi = hover veri, 0 con --aware), gate/qa 0 FAIL, `city.look` + ground_tint + `ships` attivi in `story.json` e `city_marseille.json`, 0 edifici sull'acqua fino al 1900 (6/12/17 piccole strutture OSM su moli nel 1943/1990/2026), marchio Timelapse Cities, 28 fotogrammi guardati (agente e chat) e approvati dal proprietario.
Schedule committata: 678,0 s, lens 32, 16.272 fotogrammi (15.913 giorno + 359 notte), nomi %05d.

## Costo [Guessing sul pod: base storica Marsiglia 0,8 s/fotogramma, 16/11, non rimisurata con navi e look nuovi]
- 16.272 x 0,8 s = 3 h 37 min + 2 costruzioni scena (giorno + notte, ~30 min ciascuna, stima) = ~4 h 40 min, circa 2,3 EUR a 0,5 EUR/h (prezzo vero all'accensione). Navi: +0-4%.
- Se i primi fotogrammi superano ~3 s l'uno, fermare e scrivere in chat.
- Copertine: NOCOVER=1 (si estraggono dal video in locale: 600 BC > NOW, fotogramma -540).

## Incolla nel terminale del pod (A40, 30 GB)
```
cat > /workspace/go_mrs.sh <<'EOS'
cd /workspace
echo "== GPU"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
CU=$(python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"); echo "cuInit = $CU"
nvidia-smi --query-gpu=name --format=csv,noheader | grep -q A40 && [ "$CU" = "0" ] || { echo "STOP: serve A40 con cuInit = 0. Termina il pod e cambia regione/host."; exit 2; }
[ -d city3d ] || git clone -q https://github.com/doctail/city3d
cd city3d && git fetch -q origin && git checkout -q main && git pull -q --ff-only
git log -1 --oneline
git merge-base --is-ancestor 4baec64 HEAD || { echo "STOP: manca il commit 4baec64 (codice vecchio)."; exit 3; }
git diff --quiet 4baec64 HEAD -- run.sh build_render.py kit schedule_marseille.json city_marseille.json cities/marseille/story.json cities/marseille/traffic.json cities/marseille/ground_tint.png cities/marseille/ground_tint.json hist_marseille.py data_marseille_src || { echo "STOP: i file di render sono cambiati dopo il GO. Chiedere in chat."; exit 4; }
rm -rf out/full 2>/dev/null
nohup env CITY=marseille NOCOVER=1 bash run.sh full > /workspace/city3d/full.log 2>&1 &
sleep 2; echo "lanciato, pid $!"
EOS
bash /workspace/go_mrs.sh
```

## Banner (dopo 3-8 min)
```
cd /workspace/city3d && grep -E "VERSIONE|fotogrammi|uso:|MANCANO|STOP|rror" full.log | cut -c1-200
```
Deve mostrare: `VERSIONE: <hash> ... | schedule_marseille: 678 s, lens 32.0`; `fotogrammi 16272` con la notte; `uso: OPTIX`. Errore o riga mancante: fermare e mandare la riga in chat. Il banner non stampa look e navi (verificati sul file committato).

## Avanzamento (una riga ogni 60 s)
```
cd /workspace/city3d; while :; do D=$(ls out/full 2>/dev/null|grep -c jpg); R=$(find out/full -name '*.jpg' -mmin -5 2>/dev/null|wc -l); echo "$(date +%H:%M) $D/16272 ultimi5min $R ETA_min $(( R>0 ? (16272-D)*5/R : -1 ))"; sleep 60; done
```
`-1` = ancora in costruzione scena (primi ~30-55 min, normale).

## Si chiude il pod SOLO quando
1. `full.log` finisce con `=== FINITO` senza errori.
2. `cd /workspace/city3d/out && ls -l marseille_full.mp4 years.json && ffprobe -v error -show_entries format=duration -of csv=p=0 marseille_full.mp4` (attesi ~678 s, 16.272 fotogrammi).
3. Scaricati `marseille_full.mp4` e `years.json` (Jupyter, city3d/out) con dimensioni uguali a `ls -l`.
4. Solo allora Terminate (non Stop).

## Dopo il render (chat/agente, in locale)
Il proprietario carica in chat `years.json` e le due musiche (A "Waking to Reality", B "Monument"). Poi: `cp years.json montaggio/years_marseille.json; python -m kit montaggio marseille --A waking.mp3 --B monument.mp3 --overlay` (marchio Timelapse Cities); capitoli di METADATA/CONSEGNA da ricalcolare con gli orari veri; versione LIGHT spezzata e controllo dei fotogrammi prima dell'ok; poi consegna completa.
