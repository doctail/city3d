# Alternativa a osm_dk_raw.py quando l'estratto .pbf non e' scaricabile: stessi tre geojson (<prefisso>_buildings/env/roads)
# presi da un server Overpass. Uso: python tools/overpass_osm.py city_<citta>.json PREFISSO   (OVERPASS=url per cambiare server)
import hashlib, json, math, os, sys, time, requests
from shapely.geometry import LineString, Polygon, mapping
from shapely.ops import linemerge, polygonize, unary_union

CFG, PRE = json.load(open(sys.argv[1])), sys.argv[2]
URLS = [os.environ['OVERPASS']] if os.environ.get('OVERPASS') else ['https://overpass.kumi.systems/api/interpreter', 'https://overpass.private.coffee/api/interpreter', 'https://overpass-api.de/api/interpreter']
LAT0, LON0, R = CFG['lat0'], CFG['lon0'], CFG.get('radius_m', 9000)
def tiles(r, n):
    """n x n riquadri che coprono il quadrato +-r m (richieste piccole: i server Overpass rifiutano quelle grandi)."""
    a = r / 110540; o = r / (math.cos(math.radians(LAT0)) * 111320)
    return [f'{LAT0 - a + 2 * a * i / n:.5f},{LON0 - o + 2 * o * j / n:.5f},{LAT0 - a + 2 * a * (i + 1) / n:.5f},{LON0 - o + 2 * o * (j + 1) / n:.5f}' for i in range(n) for j in range(n)]

def tiled(q, r, n):
    """q(bbox) su ogni riquadro, elementi senza doppioni."""
    seen = {}
    for k, b in enumerate(tiles(r, n)):
        for e in ask(q(b)): seen[(e['type'], e['id'])] = e
        print('[overpass] riquadro', k + 1, '/', n * n, len(seen), flush=True); time.sleep(3)
    return list(seen.values())

def ask(q, tries=8):
    """Risposta in <PREFISSO>_cache (rilanciando si riprende). None se tutti i tentativi falliscono."""
    f = f'{PRE}_cache/{hashlib.md5(q.encode()).hexdigest()}.json'
    if os.path.exists(f): return json.load(open(f))
    for i in range(tries):
        url = URLS[i % len(URLS)]
        try:
            r = requests.post(url, data={'data': f'[out:json][timeout:90][maxsize:134217728];({q});out geom qt;'},
                              headers={'User-Agent': 'city3d'}, timeout=120)
            if r.status_code == 200:
                j = r.json()
                if 'runtime error' not in j.get('remark', ''):
                    os.makedirs(os.path.dirname(f), exist_ok=True); json.dump(j['elements'], open(f, 'w')); return j['elements']
            print('[overpass] risposta', r.status_code, flush=True)
        except (requests.RequestException, ValueError) as e: print('[overpass]', type(e).__name__, flush=True)
        time.sleep(5)
    return None

def square(r):
    a = r / 110540; o = r / (math.cos(math.radians(LAT0)) * 111320)
    return (LAT0 - a, LON0 - o, LAT0 + a, LON0 + o)

def tiled(q, box_, depth=0):
    """q(bbox) con riquadri che si dividono in 4 solo quando il server non ce la fa; elementi senza doppioni."""
    s_, w, n, e = box_
    got = ask(q(f'{s_:.5f},{w:.5f},{n:.5f},{e:.5f}'), tries=3 if depth < 3 else 40)
    if got is None:
        if depth >= 3: sys.exit('[overpass] ERRORE: server non risponde')
        my, mx = (s_ + n) / 2, (w + e) / 2; got = []
        for sub in ((s_, w, my, mx), (s_, mx, my, e), (my, w, n, mx), (my, mx, n, e)): got += tiled(q, sub, depth + 1)
    return list({(x['type'], x['id']): x for x in got}.values())

def line(g): return [(p['lon'], p['lat']) for p in g if p]

def areas(e):
    """Poligoni di un elemento (way chiusa o relazione multipoligono)."""
    if e['type'] == 'way':
        c = line(e.get('geometry', []))
        return [Polygon(c)] if len(c) > 3 and c[0] == c[-1] else []
    part = lambda role: [LineString(line(m['geometry'])) for m in e.get('members', []) if m.get('role') in role and len(m.get('geometry') or []) > 1]
    outer = list(polygonize(unary_union(part(('outer', ''))))) if part(('outer', '')) else []
    inner = part(('inner',))
    if inner and outer:
        hole = unary_union(list(polygonize(unary_union(inner))))
        outer = [o.difference(hole) for o in outer]
    return outer

def feats(els, keys):
    out = []
    for e in els:
        t = e.get('tags', {})
        for g in areas(e):
            if g.is_empty: continue
            p = {k: t[k] for k in keys if k in t}; p['osm'] = e['type'][0] + str(e['id'])
            out.append({'type': 'Feature', 'properties': p, 'geometry': mapping(g)})
    return out

def save(name, f):
    json.dump({'type': 'FeatureCollection', 'features': f}, open(f'{PRE}_{name}.geojson', 'w')); print('[overpass]', name, len(f), flush=True)

BIG, IN = square(R + 3000), square(R)
env = []
for name, q in (('acqua', lambda B: f'way["natural"="water"]({B});way["waterway"="riverbank"]({B});'),
                ('acqua-relazioni', lambda B: f'relation["natural"="water"]({B});relation["waterway"="riverbank"]({B});'),
                ('bacini', lambda B: f'way["landuse"~"^(basin|reservoir)$"]({B});'),
                ('parchi', lambda B: f'way["leisure"~"^(park|garden)$"]({B});')):
    got = tiled(q, BIG if name != 'parchi' else IN); env += got; print('[overpass]', name, len(got), flush=True)
save('env', feats(env, ('natural', 'waterway', 'leisure', 'landuse', 'name')))
roads = []
got = []
for name, hw in (('strade principali', 'motorway|trunk|primary|secondary|tertiary|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link'),
                 ('strade residenziali', 'residential|unclassified|living_street|pedestrian'), ('servizio', 'service'), ('ferrovia', None)):
    q = (lambda B: f'way["highway"~"^({hw})$"]["tunnel"!="yes"]({B});') if hw else (lambda B: f'way["railway"="rail"]["tunnel"!="yes"]({B});')
    g_ = tiled(q, IN); got += g_; print('[overpass]', name, len(g_), flush=True)
for e in got:
    c = line(e.get('geometry', []))
    if len(c) > 1:
        t = e.get('tags', {})
        roads.append({'type': 'Feature', 'properties': {k: t[k] for k in ('highway', 'railway', 'bridge', 'name') if k in t}, 'geometry': mapping(LineString(c))})
save('roads', roads)
save('buildings', feats(tiled(lambda B: f'way["building"]({B});relation["building"]({B});', IN, 1), ('building', 'height', 'building:levels', 'start_date', 'name')))
