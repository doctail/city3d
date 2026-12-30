# Boston: dati grezzi per prep_nyc.py (stesso formato). Uso: python fetch_boston.py RAW_DIR [--cache DIR]
# Fonti: Analyze Boston (Property Assessment FY2026 YR_BUILT, Parcels 2025, Building Roofprints con altezza 2010, Open Space),
# costa: US Census (contee MA meno AREAWATER). Unione anno: punto della sagoma dentro la particella (MAP_PAR_ID = GIS_ID).
import csv, io, json, math, os, sys, zipfile
import requests, shapefile
from shapely.geometry import shape, Polygon, box
from shapely.ops import unary_union
from shapely import STRtree
OUT = sys.argv[1]; CACHE = sys.argv[sys.argv.index('--cache') + 1] if '--cache' in sys.argv else OUT
os.makedirs(OUT, exist_ok=True); os.makedirs(CACHE, exist_ok=True)
LAT0, LON0 = 42.3585, -71.0600
KX = math.cos(math.radians(LAT0)) * 111320; KY = 110540
FT = 0.3048
def P(lon, lat): return [round((lon - LON0) * KX, 2), round((lat - LAT0) * KY, 2)]
def log(*a): print('[fetch_boston]', *a, flush=True)
BD = 'https://data.boston.gov/dataset/'
URL = {
    'bos.csv': BD + 'e02c44d2-3c64-459c-8fe2-e1ce5f38a035/resource/ee73430d-96c0-423e-ad21-c4cfb54c8961/download/fy2026-property-assessment-data_12_23_2025.csv',
    'par.zip': BD + 'd0fe512c-80bd-4ed7-8582-c6ec38aedfa0/resource/905e3f0a-1b17-4105-a4dd-c6c3f04690cd/download/parcels_2025_geojson.zip',
    'roof.zip': BD + '08fd5249-2d75-42ef-ac23-951f3e0ec259/resource/57026638-b4e8-4dfa-8644-0e2cfe925a46/download/boston_buildings_with_roof_breaks_geojson.zip',
}
def get(name, url):
    p = os.path.join(CACHE, name)
    if not os.path.exists(p) or os.path.getsize(p) < 100000:
        if name == 'bos.csv':   # l'URL del CSV cambia a ogni aggiornamento: chiederlo al catalogo
            url = requests.get('https://data.boston.gov/api/3/action/resource_show', params={'id': 'ee73430d-96c0-423e-ad21-c4cfb54c8961'}, timeout=60).json()['result']['url']
        r = requests.get(url, timeout=900); r.raise_for_status(); open(p, 'wb').write(r.content)
    log(name, os.path.getsize(p)); return p
def geojson(p):
    z = zipfile.ZipFile(p); n = [x for x in z.namelist() if x.lower().endswith('json')][0]
    return [f for f in json.load(z.open(n))['features'] if f.get('geometry')]
def polys(g): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if isinstance(q, Polygon) and not q.is_empty]

years = {}
for r in csv.DictReader(open(get('bos.csv', URL['bos.csv']), encoding='utf-8-sig')):
    s = r['YR_BUILT'][:4]
    if s.isdigit() and 1600 <= int(s) <= 2026:
        k = r['GIS_ID'].strip('_ '); years[k] = min(int(s), years.get(k, 9999))
par = geojson(get('par.zip', URL['par.zip'])); roof = geojson(get('roof.zip', URL['roof.zip']))
G = [shape(f['geometry']).buffer(0) for f in par]; T = STRtree(G)
R = [shape(f['geometry']).buffer(0) for f in roof]
i, j = T.query([g.representative_point() for g in R], predicate='within')
yr = {}
for a, b in zip(i, j):
    k = str(par[b]['properties']['MAP_PAR_ID']).strip('_ ').zfill(10)
    if k in years: yr[int(a)] = min(years[k], yr.get(int(a), 9999))
B = []
for n, (f, g) in enumerate(zip(roof, R)):
    h = float(f['properties'].get('BLDG_HGT_2010') or 0) * FT
    for q in polys(g):
        ext = [P(*c[:2]) for c in list(q.exterior.coords)[:-1]]
        if len(ext) >= 3: B.append({'r': ext, 'h': round(max(h, 0), 1), 'y': yr.get(n, 0)})
json.dump(B, open(f'{OUT}/buildings.json', 'w'), separators=(',', ':'))
log('edifici', len(B), 'con anno', sum(b['y'] > 0 for b in B), 'h max', max(b['h'] for b in B))

# parchi: Open Space del Comune
cat = requests.get('https://data.boston.gov/api/3/action/package_search', params={'q': 'open space', 'rows': 5}, timeout=60).json()['result']['results']
res = [x for p in cat if p['name'] == 'open-space' for x in p['resources'] if x['format'] == 'GeoJSON']
parks = []
if res:
    r = requests.get(res[0]['url'], timeout=600); r.raise_for_status()
    for f in r.json()['features']:
        if f.get('geometry'):
            for q in polys(shape(f['geometry'])):
                if q.area > 2e-8: parks.append([P(*c[:2]) for c in list(q.simplify(0.00002).exterior.coords)[:-1]])
json.dump(parks, open(f'{OUT}/parks.json', 'w')); log('parchi', len(parks))

# terra: contee intorno al porto meno le acque (stesso metodo del New Jersey in fetch_nyc.py)
def shp(name, url, base):
    zf = zipfile.ZipFile(get(name, url))
    return shapefile.Reader(shp=io.BytesIO(zf.read(base + '.shp')), dbf=io.BytesIO(zf.read(base + '.dbf')))
area = box(LON0 - 0.30, LAT0 - 0.20, LON0 + 0.30, LAT0 + 0.20); land = []; ids = []
for sr in shp('county.zip', 'https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_us_county_500k.zip', 'cb_2023_us_county_500k').iterShapeRecords():
    rec = sr.record.as_dict()
    if rec.get('STATEFP') == '25':
        g = shape(sr.shape.__geo_interface__)
        if g.intersects(area): land.append(g.buffer(0).intersection(area)); ids.append(rec['GEOID'])
water = []
for gid in ids:
    base = f'tl_2023_{gid}_areawater'
    for s in shp(base + '.zip', f'https://www2.census.gov/geo/tiger/TIGER2023/AREAWATER/{base}.zip', base).iterShapes():
        g = shape(s.__geo_interface__)
        if g.intersects(area) and g.area > 1e-7: water.append(g.buffer(0))
land = unary_union(land).difference(unary_union(water))
rings = [[P(*c) for c in list(q.simplify(0.00003).exterior.coords)[:-1]] for q in polys(land) if q.area > 2e-8]
json.dump(rings, open(f'{OUT}/land.json', 'w')); log('terra', len(rings), 'contee', ids)
