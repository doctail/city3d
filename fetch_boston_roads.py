# Boston: strade da Census TIGER 2023 (pubblico dominio) -> DATA/roads_centerline.json.gz (formato di prep_nyc_roads.py).
# Uso: python fetch_boston_roads.py DATA_DIR CACHE_DIR ; poi python prep_nyc_roads.py DATA_DIR
import gzip, io, json, math, os, sys, zipfile
import requests, shapefile
D, C = sys.argv[1], sys.argv[2]; os.makedirs(C, exist_ok=True)
LAT0, LON0 = 42.3585, -71.0600; KX = math.cos(math.radians(LAT0)) * 111320; KY = 110540
B = json.load(open(f'{D}/buildings.json'))
xs = [b['r'][0][0] for b in B]; ys = [b['r'][0][1] for b in B]
x0, x1, y0, y1 = min(xs) - 300, max(xs) + 300, min(ys) - 300, max(ys) + 300
TYPE = {'S1100': '2', 'S1200': '1', 'S1400': '1', 'S1630': '9'}
out = []
for fips in ('25025', '25017', '25021'):
    f = f'{C}/tl_2023_{fips}_roads.zip'
    if not os.path.exists(f):
        r = requests.get(f'https://www2.census.gov/geo/tiger/TIGER2023/ROADS/tl_2023_{fips}_roads.zip', timeout=300); r.raise_for_status(); open(f, 'wb').write(r.content)
    z = zipfile.ZipFile(f); n = f'tl_2023_{fips}_roads'
    sr = shapefile.Reader(shp=io.BytesIO(z.read(n + '.shp')), dbf=io.BytesIO(z.read(n + '.dbf')), shx=io.BytesIO(z.read(n + '.shx')))
    for s in sr.iterShapeRecords():
        t = TYPE.get(s.record['MTFCC'])
        if not t: continue
        p = [[round((lo - LON0) * KX, 2), round((la - LAT0) * KY, 2)] for lo, la in s.shape.points]
        if any(x0 < x < x1 and y0 < y < y1 for x, y in p): out.append({'t': t, 'w': 0, 'p': p})
gzip.open(f'{D}/roads_centerline.json.gz', 'wt').write(json.dumps(out, separators=(',', ':')))
print('segmenti', len(out))
