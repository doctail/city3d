# Nessun edificio del catasto prima che la terra esista (history.water): anno alzato alla colmata. Uso: python clamp_fill.py  (idempotente)
import gzip, json, math, random
from shapely.geometry import Polygon, Point
s = json.load(open('cities/sanfrancisco/story.json')); KX = math.cos(math.radians(37.7749)) * 111320; rnd = random.Random(5)
F = [(Polygon([((o + 122.4194) * KX, (a - 37.7749) * 110540) for a, o in w['ring']]), int(w['from']) + 2) for w in s['history']['water']]
p = 'data_sanfrancisco_src/buildings.json.gz'; B = json.load(gzip.open(p, 'rt')); n = 0
for b in B:
    pt = Point(*b['r'][0])
    for R, y in F:
        if b['y'] < y and R.contains(pt): b['y'] = y + rnd.randint(0, 3); n += 1
with gzip.GzipFile(p, 'wb', mtime=0) as f: f.write(json.dumps(B, separators=(',', ':')).encode())
import os
if os.path.isdir('data_sanfrancisco'): json.dump(B, open('data_sanfrancisco/buildings.json', 'w'), separators=(',', ':'))
print('alzati', n)
