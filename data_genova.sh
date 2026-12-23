#!/usr/bin/env bash
# Genova, dati grezzi (CPU). Scarica e prepara in $WORK (default /workspace):
#   - OSM Liguria (download.openstreetmap.fr): edifici, strade, acqua, parchi, linea di costa
#   - Comune di Genova: epoca prevalente edifici del centro storico (CC BY 4.0)
#   - ISTAT 2011 Liguria: sezioni di censimento + epoca di costruzione
#   - rilievo Copernicus GLO-30 + sfondo lontano (tools/fetch_far.py)
# Uso:  bash city3d/data_genova.sh            (PREP=1 esegue anche prep_genova.py in $WORK/data_genova; FAR=0 salta lo sfondo)
set -eo pipefail
CITY=genova
REPO=$(cd "$(dirname "$0")" && pwd); WORK=${WORK:-/workspace}; PY=${PY:-python3}
PKG="requests shapely pyproj numpy osmium rasterio pyshp scipy"
$PY -c "import requests,shapely,pyproj,numpy,osmium,rasterio,shapefile,scipy" 2>/dev/null || $PY -m pip install -q $PKG 2>/dev/null || $PY -m pip install -q --break-system-packages $PKG
cfg() { $PY -c "import json;print(json.load(open('$REPO/city_$CITY.json'))['$1'])"; }
OUT=$WORK/raw_$CITY; mkdir -p $OUT/dem $OUT/epoca_cs $OUT/istat_basi $OUT/istat_dati
get() { [ -s "$2" ] || { curl -fL -sS --retry 3 -o "$2.part" "$1" && mv "$2.part" "$2"; }; }
PBF=$OUT/liguria.osm.pbf
get "$(cfg osm_pbf)" $PBF
get https://opendatacomunegenova.s3.eu-south-1.amazonaws.com/risorse/V_EPOCA_PREVAL_CS.zip $OUT/epoca_cs.zip
get "$(cfg istat_basi)" $OUT/istat_basi.zip
get "$(cfg istat_dati)" $OUT/istat_dati.zip
for t in E008 E009; do n=Copernicus_DSM_COG_10_N44_00_${t}_00_DEM; get https://copernicus-dem-30m.s3.amazonaws.com/$n/$n.tif $OUT/dem/$n.tif; done
unzip -oq $OUT/epoca_cs.zip -d $OUT/epoca_cs
unzip -oq $OUT/istat_basi.zip -d $OUT/istat_basi
unzip -oq $OUT/istat_dati.zip 'Sezioni di Censimento/R07_*' -d $OUT/istat_dati
$PY $REPO/osm_dk_raw.py $PBF $REPO/city_$CITY.json $OUT/osm
$PY $REPO/prep_genova.py --coast $PBF $OUT/coast.json
[ "${FAR:-1}" = 0 ] || $PY $REPO/tools/fetch_far.py $REPO/city_$CITY.json $OUT 40 || echo "AVVISO: sfondo lontano non completo"
[ -z "${PREP:-}" ] || $PY $REPO/prep_genova.py $OUT $WORK/data_$CITY $REPO/city_$CITY.json
echo "FATTO: $OUT"
