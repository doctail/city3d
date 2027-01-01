# Toglie gli edifici con il centro fuori dalla terraferma (land.json). Uso: python dry.py DATA_DIR
import json, sys
from shapely.geometry import Polygon
from shapely.strtree import STRtree
D = sys.argv[1]
T = STRtree([Polygon(x['ext'], x['holes']).buffer(0) for x in json.load(open(D + '/land.json'))])
B = json.load(open(D + '/buildings.json'))
dry = [b for b in B if len(T.query(Polygon(b['r']).buffer(0).centroid, predicate='intersects'))]
print('edifici', len(B), '-> tolti sull acqua', len(B) - len(dry))
json.dump(dry, open(D + '/buildings.json', 'w'), separators=(',', ':'))
