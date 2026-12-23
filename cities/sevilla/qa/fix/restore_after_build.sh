#!/bin/sh
# Siviglia: da lanciare DOPO ogni `python -m kit build sevilla` (run.sh lo fa da solo sul pod dopo kit.hist_kit build).
# hist_kit rigenera landphases.json a finestre singole: si ripristinano le strisce graduali del pacchetto, poi 0 edifici sull'acqua.
# uso: PY=/percorso/python sh cities/sevilla/qa/fix/restore_after_build.sh
set -e
R=$(cd "$(dirname "$0")/../../../.." && pwd); PY=${PY:-python3}; D=$R/data_sevilla
# il pod chiama solo kit.hist_kit build: qui monumenti e mura (landmarks.json non e' in _src), poi di nuovo hist con i monumenti presenti
(cd "$R" && $PY -m kit.landmarks_kit build sevilla "$D" && $PY -m kit.hist_kit build sevilla "$D" && $PY -m kit.landmarks_kit build sevilla "$D")
gzip -dc "$R/data_sevilla_src/landphases.json.gz" > "$D/landphases.json"
$PY "$R/cities/sevilla/qa/fix/water_fix.py" "$D" "$R/city_sevilla.json"
