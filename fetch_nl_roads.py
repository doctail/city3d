# Rotterdam: strade, ferrovie e ponti da OSM (Overpass, data_rotterdam_osm/*.json.gz) -> DATA/roads.json e DATA/bridges.json
# Stesso schema di fetch_dk_roads.py: strade = nastri chiari sul suolo (triangoli), anno = urbanizzazione della zona (hist_rotterdam.urban_year);
# ponti = solo i tratti che attraversano l'acqua (land.json), anno dalla tabella BRIDGE_YEAR o dagli edifici vicini.
# Uso: python fetch_nl_roads.py [OSM_DIR] [DATA_DIR] [city_rotterdam.json]   (default data_rotterdam_osm data_rotterdam city_rotterdam.json)
import gzip, json, math, os, sys
from collections import defaultdict
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely.prepared import prep
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OSM = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'data_rotterdam_osm')
DATA = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'data_rotterdam')
CFG = json.load(open(sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, 'city_rotterdam.json')))
LAT0, LON0 = CFG['lat0'], CFG['lon0']; KX = math.cos(math.radians(LAT0)) * 111320; KY = 110540
R = CFG.get('radius_m', 9000)
sys.argv = sys.argv[:1] + [DATA]     # hist_rotterdam legge land.json da argv[1]
import hist_rotterdam as hist; urban_year = hist.urban_year
def log(*a): print('[roads-nl]', *a, flush=True)
def load(f): return [e for e in json.load(gzip.open(f'{OSM}/{f}.json.gz'))['elements'] if e.get('geometry')]
def xy(e): return [((p['lon'] - LON0) * KX, (p['lat'] - LAT0) * KY) for p in e['geometry']]

land = json.load(open(f'{DATA}/land.json'))
LG = unary_union([Polygon(q['ext'], q.get('holes', [])).buffer(0) for q in land]); LP = prep(LG)
water = box(-R - 3000, -R - 3000, R + 3000, R + 3000).difference(LG)   # acqua (fiume, bacini portuali, canali, laghi)
harb = [(Polygon(h['r']).buffer(0), h['y']) for h in json.load(open(f'{DATA}/harbours.json'))]

# anno degli edifici vicini (BAG + predecessori storici): un ponte non appare prima che i due lati siano costruiti
_xy, _y = [], []
for f in ('buildings.json', 'hist.json'):
    if os.path.exists(f'{DATA}/{f}'):
        for o in json.load(open(f'{DATA}/{f}')):
            r_ = o['r']; _xy.append((sum(p[0] for p in r_) / len(r_), sum(p[1] for p in r_) / len(r_))); _y.append(o['y'])
_bt = cKDTree(np.array(_xy)); _by = np.array(_y, float)
def near_year(x, y):
    ii = _bt.query_ball_point([x, y], 200)
    return float(np.percentile(_by[ii], 25)) if len(ii) >= 5 else 0

# anni dei ponti per nome (minuscolo, sottostringa dei tag name*). [Certain] = fonte nota, [Likely] = da verificare, [Guessing] = stima
BRIDGE_YEAR = [('van brienenoord', 1965),        # [Certain] Van Brienenoordbrug 1965 (secondo ponte 1990)
               ('kleine brienenoord', 1990),     # [Likely]
               ('koninginnebrug', 1876),         # [Likely] primo ponte Noordereiland-Feijenoord (l'attuale e' del 1929)
               ('rijnhavenbrug', 1996),          # [Likely] De Hoerenloper
               ('nieuwe leuvebrug', 1960),       # [Guessing]
               ('spoorbrug delfshavense schie', 1895)]   # [Guessing] linea Rotterdam-Delft / Schie
EXCLUDE = ('willemsbrug', 'erasmusbrug', 'erasmus bridge', 'koningshavenbrug', 'de hef')   # gia' nello story (history.bridges: Willemsbrug 1879/1981) o come landmark 3D (Erasmus 1996, De Hef 1927)
def names(t): return ' '.join(str(v) for k, v in t.items() if 'name' in k).replace('\n', ' ').casefold()

W = {'motorway': 24, 'trunk': 20, 'primary': 16, 'secondary': 13, 'tertiary': 10, 'residential': 7, 'living_street': 6, 'unclassified': 7,
     'pedestrian': 6, 'motorway_link': 10, 'primary_link': 9, 'secondary_link': 8, 'tertiary_link': 7, 'trunk_link': 9,
     'cycleway': 4, 'footway': 3}
CENTRE = box(-1700, -2300, 3200, 1800)   # viali pedonali solo nel centro (Lijnbaan, Binnenrotte, Kop van Zuid)
def road_floor(hw, rw):
    if rw in ('light_rail', 'subway'): return 1968    # [Certain] metropolitana di Rotterdam, 1968
    if rw == 'rail': return 1847                      # [Certain] prima ferrovia Rotterdam 1847
    if hw in ('motorway', 'motorway_link'): return 1960   # [Likely] autostrade A20/A16/A15: anni '60
    if hw in ('trunk', 'trunk_link'): return 1950     # [Guessing]
    return 0
def chunks(g, L=300):
    """spezza una linea in tratti di ~L m (anno di urbanizzazione calcolato per tratto: le strade lunghe attraversano zone di eta' diversa)"""
    n = max(1, int(g.length // L + 1))
    for i in range(n):
        s = shapely.ops.substring(g, g.length * i / n, g.length * (i + 1) / n)
        if s.length > 0.5: yield s
def ribbon(g, w):
    return g.buffer(w / 2, cap_style=2, join_style=2, mitre_limit=2.0)

roads, bridges = [], []
nroad = nbr = 0
def wet_year(wet, y):   # un ponte su un bacino portuale non esiste prima dello scavo
    b = wet.buffer(15)
    for p, yy in harb:
        if yy and p.intersects(b) and p.intersection(b).area > 200: y = max(y, yy + 2)
    return y
for fn in ('strade_principali', 'strade_locali', 'ferrovie', 'ponti'):
    for e in load(fn):
        t = e.get('tags', {}); hw = t.get('highway'); rw = t.get('railway'); br = t.get('bridge'); mm = t.get('man_made')
        israil = rw in ('rail', 'light_rail', 'subway')
        if rw in ('abandoned', 'tram', 'disused', 'construction', 'preserved', 'narrow_gauge', 'funicular'): continue
        if t.get('tunnel') not in (None, 'no') or t.get('covered') == 'yes' or t.get('location') == 'underground' or t.get('layer', '0').lstrip('-').isdigit() and int(t.get('layer', 0)) < 0 and not br: continue
        isbr = (br not in (None, 'no')) or mm == 'bridge'
        if (fn == 'ponti') != isbr: continue     # i ponti vengono SOLO da ponti.json (niente doppioni con strade/ferrovie)
        w = 8 if israil else W.get(hw, 0)
        if not w: continue
        if hw == 'pedestrian' and not isbr and not CENTRE.contains(Point(*xy(e)[0])): continue
        if hw in ('cycleway', 'footway') and not isbr: continue
        pts = xy(e)
        if len(pts) < 2: continue
        closed = pts[0] == pts[-1] and len(pts) >= 4
        if isbr:
            if closed and mm == 'bridge' and not hw and not israil: g = Polygon(pts).buffer(0); w = 0
            else: g = LineString(pts)
            if g.is_empty: continue
            c = g.centroid
            if c.x ** 2 + c.y ** 2 > R ** 2: continue
            nm = names(t)
            if any(k in nm for k in EXCLUDE): continue
            wet = g.intersection(water)
            if wet.is_empty or (wet.length if w else wet.area) < (8 if w else 30): continue   # cavalcavia: niente
            y = next((yy for k, yy in BRIDGE_YEAR if k in nm), None)
            if y is None:
                ends = [pts[0], pts[-1]] if len(pts) > 2 or w else [list(g.exterior.coords)[0]]
                y = max(max(urban_year(*p) for p in ends) + 3, min(near_year(*p) for p in ends), road_floor(hw, rw))
                if israil: y = max(y, 1847)
                y = wet_year(wet, y)
            y = int(min(max(y, 1300), 2026))
            if w:
                span = g.intersection(wet.buffer(12))
                for seg in (span.geoms if hasattr(span, 'geoms') else [span]):
                    if seg.length < 6 or seg.geom_type != 'LineString': continue
                    for q in (lambda p: p.geoms if hasattr(p, 'geoms') else [p])(ribbon(seg, w if hw not in ('cycleway', 'footway') else 4)):
                        bridges.append({'r': [[round(a, 1), round(b, 1)] for a, b in list(q.exterior.coords)[:-1]], 'y': y, 'name': nm[:40], 'w': w})
            else:
                q = g.intersection(water.buffer(12))
                for qq in (q.geoms if hasattr(q, 'geoms') else [q]):
                    if isinstance(qq, Polygon) and qq.area > 30:
                        bridges.append({'r': [[round(a, 1), round(b, 1)] for a, b in list(qq.simplify(0.4).exterior.coords)[:-1]], 'y': y, 'name': nm[:40], 'w': 0})
            nbr += 1; continue
        g = LineString(pts).simplify(1.0)
        if g.length < 3: continue
        c = g.centroid
        if c.x ** 2 + c.y ** 2 > R ** 2: continue
        fl = road_floor(hw, rw)
        for s in chunks(g):
            m = s.interpolate(0.5, normalized=True)
            if not LP.contains(m): continue
            y = max(min(urban_year(m.x, m.y) + 2, 1995), fl, 1300)
            roads.append((ribbon(s, w), int(y), int(israil)))
        nroad += 1
log('ways strade', nroad, '| ways ponti', nbr, '| nastri', len(roads))

# per anno: unione, tolgo cio' che e' gia' coperto dagli anni precedenti (niente facce coplanari sovrapposte), taglio sull'acqua, triangoli
grp = defaultdict(list)
for q, y, rl in roads: grp[(y, rl)].append(q)
out = []; done_ = {0: Polygon(), 1: Polygon()}
for (y_, rl), ps in sorted(grp.items()):
    u = unary_union(ps).simplify(0.3)
    if not LP.contains(u): u = u.intersection(LG)
    u = u.difference(done_[rl]); done_[rl] = done_[rl].union(u)
    for q in (u.geoms if hasattr(u, 'geoms') else [u]):
        if not isinstance(q, Polygon) or q.area < 5: continue
        for tr in shapely.constrained_delaunay_triangles(q).geoms:
            if tr.area > 0.05:
                d = {'r': [[round(a, 1), round(b, 1)] for a, b in list(tr.exterior.coords)[:-1]], 'y': y_}
                if rl: d['rail'] = 1
                out.append(d)
roads = out
bg = defaultdict(list)
for b_ in bridges: bg[(b_['y'], b_['name'])].append(Polygon(b_['r']).buffer(0))
bout = []; done_ = Polygon()
for (y_, nm_), ps in sorted(bg.items(), key=lambda kv: kv[0][0]):
    u = unary_union(ps).difference(done_); done_ = done_.union(u)
    for q in (u.geoms if hasattr(u, 'geoms') else [u]):
        if isinstance(q, Polygon) and q.area > 8:
            q = q.simplify(0.3)
            bout.append({'r': [[round(a, 1), round(b, 1)] for a, b in list(q.exterior.coords)[:-1]], 'y': int(y_), 'name': nm_})
bridges = bout
json.dump(roads, open(f'{DATA}/roads.json', 'w'), separators=(',', ':')); json.dump(bridges, open(f'{DATA}/bridges.json', 'w'), separators=(',', ':'))
log('roads.json', len(roads), 'triangoli', round(os.path.getsize(f'{DATA}/roads.json') / 1e6, 1), 'MB | bridges.json', len(bridges), 'pezzi', round(os.path.getsize(f'{DATA}/bridges.json') / 1e6, 2), 'MB')
nm = {}
for b in bridges:
    if b['name']: nm.setdefault(b['name'], b['y'])
log('ponti con nome (primi 40):', dict(sorted(nm.items(), key=lambda kv: kv[1])[:40]))
