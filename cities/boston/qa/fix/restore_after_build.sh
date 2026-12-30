#!/bin/sh
# dopo hist: edifici solo su terreno gia' riempito
"${PY:-python3}" cities/boston/qa/fix/fix_water.py "$(pwd)/data_boston"
