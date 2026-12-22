"""Valencia (22 dic): correzioni ai dati dopo il NO GO dei fogli. Idempotente. Uso (radice repo): PYTHONPATH=. python3 tools/valencia_fix.py
1) anni del catasto non plausibili: condomini di oggi datati al Medioevo / Settecento -> 1960 (year_method 'implausible_catastro');
   prima di allora il lotto e' riempito dai predecessori di hist_valencia.
2) Citta' delle Arti: vasche frastagliate (buchi OSM in land.json) chiuse nel recinto; la pavimentazione sta in story.history.water e le
   vasche pulite nel landmark 'Arts pools'.
3) story.json: Cittadella e convento di San Francisco da lastre piatte (history.lost) a modelli (mura, baluardi, cortile)."""
import gzip, json, math
from shapely.geometry import Polygon
from shapely.ops import unary_union
from kit import geo

SRC = 'data_valencia_src'; STORY = 'cities/valencia/story.json'
rd = lambda n: json.load(gzip.open(f'{SRC}/{n}.json.gz', 'rt'))


def wr(n, d):
    with gzip.GzipFile(f'{SRC}/{n}.json.gz', 'wb', mtime=0) as g: g.write(json.dumps(d).encode())


B = rd('buildings'); n = 0
for b in B:
    if (b['y'] <= 1700 and b['h'] >= 13) or (b['y'] < 1850 and b['h'] >= 19):
        a = Polygon(b['r']).area
        if a > 5000: continue
        b['y'] = 1960; b['year_method'] = 'implausible_catastro'; n += 1
wr('buildings', B); print('anni non plausibili corretti:', n)

st = json.load(open(STORY)); P = geo.Proj.of(st)
F = lambda u, v: (1883 + u * math.cos(math.radians(-41)) - v * math.sin(math.radians(-41)), -2058 + u * math.sin(math.radians(-41)) + v * math.cos(math.radians(-41)))
precinct = Polygon([F(-370, -90), F(-330, -120), F(760, -120), F(790, -60), F(760, 100), F(-300, 100), F(-370, 60)])
# niente schegge scure lungo il bordo: la terra copre il recinto (anche verso il Jardi) con 40 m di margine
land = unary_union([Polygon(r['ext'], r.get('holes', [])).buffer(0) for r in rd('land')]).union(precinct.buffer(40, join_style=2))
wr('land', [{'ext': [[round(x, 1), round(y, 1)] for x, y in list(p.exterior.coords)[:-1]],
             'holes': [[[round(x, 1), round(y, 1)] for x, y in list(h.coords)[:-1]] for h in p.interiors]} for p in getattr(land, 'geoms', [land])])

st['history']['water'] = [w for w in st['history']['water'] if not w['name'].startswith('Paving: ')]   # la pavimentazione sta nel modello arts_pools
M = 'cities/valencia/models/'
new = {'Ciudadela': dict(file=M + 'citadel.json', at=[39.47253, -0.36868], y=1715, y1=1720, demolished=[1868, 1901], src=['S31']),
       'Convent of San Francisco': dict(file=M + 'convent.json', at=None, y=1239, y1=1240, demolished=[1890.4, 1891], src=['S22']),
       'Arts pools': dict(file=M + 'arts_pools.json', at=[39.4555, -0.3525], y=1997, y1=1998, demolished=None, src=['S17'])}
lost = {l['name']: l for l in st['history'].get('lost', [])}
if 'Convent of San Francisco' in lost:
    r = lost['Convent of San Francisco']['ring']
    new['Convent of San Francisco']['at'] = [round(sum(p[0] for p in r) / len(r), 5), round(sum(p[1] for p in r) / len(r), 5)]
old = {l['name']: l for l in st['landmarks']}
st['landmarks'] = [l for l in st['landmarks'] if l['name'] not in new]
for name, d in new.items():
    l = {'name': name, 'kind': 'profile_stack', 'at': d['at'] or old[name]['at'], 'footprint': 'none', 'clear': False,
         'params': {'file': d['file'], 'windows': True}, 'phases': [{'y': d['y'], 'y1': d['y1']}], 'label': False, 'src': d['src'], 'conf': 'low'}
    if d['demolished']: l['demolished'] = d['demolished']
    if name == 'Arts pools': l['water_ok'] = True   # vasche e pavimentazione: sono esse stesse l'acqua
    st['landmarks'].append(l)
st['history']['lost'] = []
json.dump(st, open(STORY, 'w'), ensure_ascii=False, indent=1)
print('ok')
