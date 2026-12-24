#!/usr/bin/env bash
# Palermo, dati grezzi (CPU) in $WORK/raw_palermo; PREP=1 scrive anche $WORK/data_palermo.
#   OSM Sicilia (download.openstreetmap.fr), RNC 2010 del Comune (data_palermo_src/rnc2010_palermo.zip), rilievo Copernicus GLO-30.
set -eo pipefail
REPO=$(cd "$(dirname "$0")" && pwd); WORK=${WORK:-/workspace}; PY=${PY:-python3}
$PY -c "import requests,shapely,pyproj,numpy,osmium,rasterio,scipy" 2>/dev/null || $PY -m pip install -q requests shapely pyproj numpy osmium rasterio scipy
OUT=$WORK/raw_palermo; mkdir -p $OUT/dem $OUT/rnc
get() { [ -s "$2" ] || { curl -fL -sS --retry 3 -o "$2.part" "$1" && mv "$2.part" "$2"; }; }
get https://download.openstreetmap.fr/extracts/europe/italy/sicilia-latest.osm.pbf $OUT/sicilia.osm.pbf
n=Copernicus_DSM_COG_10_N38_00_E013_00_DEM; get https://copernicus-dem-30m.s3.amazonaws.com/$n/$n.tif $OUT/dem/$n.tif
unzip -oq $REPO/data_palermo_src/rnc2010_palermo.zip -d $OUT/rnc
$PY $REPO/osm_dk_raw.py $OUT/sicilia.osm.pbf $REPO/city_palermo.json $OUT/osm
$PY $REPO/prep_palermo.py --coast $OUT/sicilia.osm.pbf $OUT/coast.json
[ -z "${PREP:-}" ] || $PY $REPO/prep_palermo.py $OUT $WORK/data_palermo $REPO/city_palermo.json
echo "FATTO: $OUT"
