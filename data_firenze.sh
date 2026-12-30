#!/usr/bin/env bash
# Firenze, dati grezzi (CPU). Scarica e prepara in $WORK (default /workspace):
#   - Regione Toscana: sedime edificato periodizzato (CC BY, 122 MB): impronte, altezze, soglie storiche
#   - OSM Toscana (download.openstreetmap.fr): acqua, strade, parchi, edifici nuovi. OSM=overpass usa un server Overpass
#   - rilievo Copernicus GLO-30 + sfondo lontano (tools/fetch_far.py)
# Uso:  bash city3d/data_firenze.sh     (PREP=1 esegue anche prep_firenze.py in $WORK/data_firenze; FAR=0 salta lo sfondo)
set -eo pipefail
CITY=firenze
REPO=$(cd "$(dirname "$0")" && pwd); WORK=${WORK:-/workspace}; PY=${PY:-python3}
PKG="requests shapely pyproj numpy osmium rasterio pyshp scipy"
$PY -c "import requests,shapely,pyproj,numpy,osmium,rasterio,shapefile,scipy" 2>/dev/null || $PY -m pip install -q $PKG 2>/dev/null || $PY -m pip install -q --break-system-packages $PKG
cfg() { $PY -c "import json;print(json.load(open('$REPO/city_$CITY.json'))['$1'])"; }
OUT=$WORK/raw_$CITY; mkdir -p $OUT/dem $OUT/sedimi
get() { [ -s "$2" ] || { curl -fL -sS --retry 3 -o "$2.part" "$1" && mv "$2.part" "$2"; }; }
get https://www502.regione.toscana.it/geoscopio/download/tematici/periodizzazione_sedimi_edilizi/periodizzazione_sedimi_edilizi.zip $OUT/sedimi.zip
unzip -oq $OUT/sedimi.zip -d $OUT/sedimi
n=Copernicus_DSM_COG_10_N43_00_E011_00_DEM; get https://copernicus-dem-30m.s3.amazonaws.com/$n/$n.tif $OUT/dem/$n.tif
if [ "${OSM:-}" = overpass ]; then
  $PY $REPO/tools/overpass_osm.py $REPO/city_$CITY.json $OUT/osm
else
  get "$(cfg osm_pbf)" $OUT/toscana.osm.pbf
  $PY $REPO/osm_dk_raw.py $OUT/toscana.osm.pbf $REPO/city_$CITY.json $OUT/osm
fi
[ "${FAR:-1}" = 0 ] || $PY $REPO/tools/fetch_far.py $REPO/city_$CITY.json $OUT 40 || echo "AVVISO: sfondo lontano non completo"
[ -z "${PREP:-}" ] || $PY $REPO/prep_firenze.py $OUT $WORK/data_$CITY $REPO/city_$CITY.json
echo "FATTO: $OUT"
