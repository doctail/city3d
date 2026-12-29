# Cambridge, Somerville, Brookline (attorno a Boston): sagome MassGIS Building_Structures + YEAR_BUILT/STORIES del catasto dello Stato.
# Uso: python fetch_boston_towns.py RAW_DIR   -> aggiunge gli edifici a RAW_DIR/buildings.json (dopo fetch_boston.py; NON ripetere).
import json, os, sys, time, requests
from shapely.geometry import Polygon
from shapely import STRtree
from shapely.ops import unary_union
import math
OUT = sys.argv[1]; LAT0, LON0 = 42.3585, -71.0600
KX = math.cos(math.radians(LAT0)) * 111320; KY = 110540
B_URL = 'https://services1.arcgis.com/hGdibHYSPO59RG1h/arcgis/rest/services/'
def log(*a): print('[towns]', *a, flush=True)
def fetch(layer, town, fields):   # per OBJECTID crescente (l'offset profondo risponde 400), salvando ogni pagina
    path = f'{OUT}/_{layer}_{town}.json'
    out = json.load(open(path)) if os.path.exists(path) else {'f': [], 'done': False}
    last = max((f['attributes']['OBJECTID'] for f in out['f']), default=0)
    while not out['done']:
        p = {'where': f'TOWN_ID={town} AND OBJECTID>{last}', 'outFields': 'OBJECTID,' + fields, 'returnGeometry': 'true', 'outSR': 4326, 'geometryPrecision': 6, 'resultRecordCount': 2000, 'orderByFields': 'OBJECTID', 'f': 'json'}
        for t in range(10):
            try:
                j = requests.get(B_URL + layer + '/FeatureServer/0/query', params=p, timeout=240).json()
                if 'features' in j: break
            except Exception as e: j = str(e)
            log('retry', t, str(j)[:120]); time.sleep(10 * (t + 1))
        else: raise RuntimeError(f'{layer} {town} dopo {last}: {j}')
        fs = j['features']; out['f'] += fs
        out['done'] = not fs or not j.get('exceededTransferLimit')
        if fs: last = fs[-1]['attributes']['OBJECTID']
        json.dump(out, open(path, 'w')); log(layer, town, len(out['f']))
    return out['f']
def polys(f):   # anelli ESRI: orari = esterni (i fori si ignorano)
    for r in (f.get('geometry') or {}).get('rings', []):
        if len(r) >= 4 and sum((r[i + 1][0] - r[i][0]) * (r[i + 1][1] + r[i][1]) for i in range(len(r) - 1)) > 0:
            yield Polygon([((x - LON0) * KX, (y - LAT0) * KY) for x, y in r]).buffer(0)
B = json.load(open(f'{OUT}/buildings.json')); n0 = len(B)
own = STRtree([Polygon(b['r']).buffer(0) for b in B])
for name, town in (('Cambridge', 49), ('Somerville', 274), ('Brookline', 46)):
    par = fetch('Massachusetts_Property_Tax_Parcels', town, 'YEAR_BUILT,STORIES')
    G, A = [], []
    for f in par:
        for g in polys(f): G.append(g); A.append(f['attributes'])
    T = STRtree(G)
    st = fetch('Building_Structures', town, 'STRUCT_ID')
    S = [g for f in st for g in polys(f) if not g.is_empty and g.area >= 12]
    pts = [g.representative_point() for g in S]
    yr, hs = {}, {}
    for a, b in zip(*T.query(pts, predicate='within')):
        y = A[b].get('YEAR_BUILT') or 0
        if 1600 <= y <= 2026: yr[int(a)] = min(y, yr.get(int(a), 9999))
        try: hs[int(a)] = max(float(A[b].get('STORIES') or 0), hs.get(int(a), 0))
        except ValueError: pass
    dup = {int(i) for i, _ in zip(*own.query(pts, predicate='within'))}
    add = 0
    for i, g in enumerate(S):
        if i in dup: continue
        for q in (g.geoms if hasattr(g, 'geoms') else [g]):
            ext = [[round(x, 2), round(y, 2)] for x, y in list(q.exterior.coords)[:-1]]
            h = min(hs.get(i, 0), 40) * 3.2
            if len(ext) >= 3: B.append({'r': ext, 'h': round(h, 1), 'y': yr.get(i, 0)}); add += 1
    log(name, 'particelle', len(par), 'sagome', len(S), 'aggiunte', add, 'con anno', len(yr))
json.dump(B, open(f'{OUT}/buildings.json', 'w'), separators=(',', ':'))
log('totale', n0, '->', len(B))
