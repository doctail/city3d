"""Collega i modelli di tools/valencia_profiles.py ai landmark di cities/valencia/story.json e aggiunge le piattaforme dei
monumenti della Citta' delle Arti (stanno nelle vasche: senza piattaforma il gate R16 li misura sull'acqua). Idempotente.
Uso (radice repo): python cities/valencia/wire_monuments.py"""
import json
P = 'cities/valencia/story.json'; st = json.load(open(P))
W = {'Torres de Serrans': 'serrans', 'Torres de Quart': 'quart', 'Cathedral': 'cathedral', 'La Llotja de la Seda': 'llotja',
     'Mercat Central': 'mercat', 'Estació del Nord': 'nord', 'City Hall (Casa Consistorial)': 'cityhall',
     'Palacio de Comunicaciones (Correos)': 'correos', 'Hemisferic': 'hemisferic', 'Museu de les Ciencies': 'museu',
     'Oceanografic': 'oceanografic', 'Agora': 'agora'}
for l in st['landmarks']:
    f = W.get(l['name'])
    if not f: continue
    keep = {k: v for k, v in (l.get('params') or {}).items() if k in ('keep_after_wall',)}
    l['kind'] = 'profile_stack'; l['params'] = dict(keep, file=f'cities/valencia/models/{f}.json', windows=True)
    if l['name'] == 'Cathedral':   # date gia' nella story: cantiere 1262-1300, Puerta de los Hierros 1703-41 (S5)
        l['phases'] = [{'y': 1262, 'y1': 1300, 'groups': ['body', 'roof', 'crossing', 'facade']}, {'y': 1703, 'y1': 1741, 'groups': ['hierros']}]
# piattaforme: impronta dei modelli (parti non d'acqua) + 3 m, dall'anno di inizio cantiere
import sys
sys.path.insert(0, '.')
from shapely.ops import unary_union
from kit import geo, landmarks_kit as K, monument_water as MW
import gzip, os, tempfile
tmp = tempfile.mkdtemp(); open(os.path.join(tmp, 'buildings.json'), 'wb').write(gzip.open('data_valencia_src/buildings.json.gz').read())
Pj = geo.Proj.of(st); fps = K.Footprints(tmp)
st['history']['water'] = [w for w in st['history']['water'] if not w['name'].startswith('Platform: ')]
for n in ('Hemisferic', 'Museu de les Ciencies', 'Palau de les Arts', 'Agora', 'Oceanografic'):
    l = next(x for x in st['landmarks'] if x['name'] == n)
    parts = K.build_landmark(l, Pj, fps, st['city'].get('style_preset'), st['landmarks'])[0]
    g = unary_union([MW.part_footprint(p) for p in parts if p.get('c') not in MW.WATER_COLS and MW.part_footprint(p) is not None]).buffer(3.0, join_style=2)
    for i, q in enumerate(getattr(g, 'geoms', [g])):
        ring = [[round(a, 6) for a in Pj.inv(x, y)] for x, y in q.simplify(0.8).exterior.coords][:-1]
        st['history']['water'].append({'name': f'Platform: {n} {i + 1}', 'ring': ring, 'from': l['phases'][0]['y'], 'to': 99999, 'c': 'urban', 'src': l['src'], 'conf': 'medium'})
json.dump(st, open(P, 'w'), ensure_ascii=False, indent=1)
print('ok', [l['name'] for l in st['landmarks'] if l['kind'] == 'profile_stack'])
