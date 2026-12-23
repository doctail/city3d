#!/bin/sh
# Genova: nessun edificio sull'acqua prima dei riempimenti (dopo hist)
${PY:-python3} cities/genova/qa/fix/no_water.py data_genova
