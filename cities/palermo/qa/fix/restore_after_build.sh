#!/bin/sh
# dopo hist: edifici fuori dall acqua (fiumi e moli a fasi)
${PY:-python3} cities/palermo/tools/no_water.py data_palermo --fix
