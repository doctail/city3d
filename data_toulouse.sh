#!/usr/bin/env bash
# Tolosa, dati grezzi e DATA (CPU): BDNB dip. 31, OSM Haute-Garonne, rilievo Copernicus GLO-30.
set -eo pipefail
REPO=$(cd "$(dirname "$0")" && pwd); WORK=${WORK:-/workspace}; PY=${PY:-python3}
OUT=$WORK/raw_toulouse; DATA=$WORK/data_toulouse; mkdir -p $OUT/dem $DATA
get() { [ -s "$2" ] || { curl -fL -sS --retry 3 -o "$2.part" "$1" && mv "$2.part" "$2"; }; }
M=millesime_2026-02-b
get https://open-data.s3.fr-par.scw.cloud/bdnb_$M/${M}_dep31/open_data_${M}_dep31_csv.zip $OUT/dep31.zip
get https://download.openstreetmap.fr/extracts/europe/france/midi_pyrenees/haute_garonne-latest.osm.pbf $OUT/hg.osm.pbf
n=Copernicus_DSM_COG_10_N43_00_E001_00_DEM; get https://copernicus-dem-30m.s3.amazonaws.com/$n/$n.tif $OUT/dem/$n.tif
$PY $REPO/prep_toulouse.py $OUT/dep31.zip $DATA
$PY $REPO/osm_toulouse.py $OUT/hg.osm.pbf $OUT/osm
$PY $REPO/prep_toulouse_osm.py $OUT/osm $OUT/dem $DATA land
$PY $REPO/prep_toulouse_osm.py $OUT/osm $OUT/dem $DATA roads
$PY $REPO/cities/toulouse/tools/percees.py $OUT/osm $DATA
$PY $REPO/cities/toulouse/tools/dry.py $DATA
$PY $REPO/prep_toulouse_osm.py $OUT/osm $OUT/dem $DATA dem
