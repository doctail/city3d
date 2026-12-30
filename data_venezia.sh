#!/usr/bin/env bash
# Venezia: scarica Overture e prepara DATA. Uso: bash data_venezia.sh [WORK]   (poi: python -m kit build venezia && python -m kit pack venezia)
set -euo pipefail
REPO=$(cd "$(dirname "$0")" && pwd); WORK=${1:-/workspace}; PY=${PY:-python3}
$PY -c "import pyarrow,shapely,numpy" 2>/dev/null || $PY -m pip install -q pyarrow shapely numpy
$PY "$REPO/fetch_venezia.py" "$WORK/raw_venezia"
$PY "$REPO/prep_venezia.py" "$WORK/raw_venezia" "$REPO/data_venezia" "$REPO/cities/venezia/story.json"
