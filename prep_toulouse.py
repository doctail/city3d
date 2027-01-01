# Tolosa (da prep_marseille.py, ma legge il CSV BDNB del dip. 31), dati edifici (locale, gratis): da raw BDNB (fetch_fr_raw.py clip, anche raggio largo) a DATA/buildings.json + misure.
# Uso: python prep_marseille.py RAW/bdnb.geojson.gz DATA_DIR [raggio_pack_m=9000]
# Formato come Lione: {r (anello locale m, aperto), h, y, i (id gruppo BDNB, ripetuto per le parti), k (INSEE), hs}.
# Anni mancanti: mediana dei 6 piu vicini con anno entro 150 m, +-2 anni a caso (poi vicino piu prossimo entro 400 m, poi mediana generale); y_est elencati in buildings_y0_prov.json.
import io, csv, json, math, os, sys, collections, zipfile
import numpy as np
from scipy.spatial import cKDTree
from shapely import wkt as _wkt
from shapely.ops import transform as _tr
from pyproj import Transformer
SRC, DATA = sys.argv[1], sys.argv[2]; RP = float(sys.argv[3]) if len(sys.argv) > 3 else 9000.0
LAT0, LON0 = 43.6045, 1.4440; KX = math.cos(math.radians(LAT0)) * 111320; KY = 110540
csv.field_size_limit(10**9)
Z = zipfile.ZipFile(SRC)
def table(name): return csv.DictReader(io.TextIOWrapper(Z.open('csv/%s.csv' % name), encoding='utf-8'), delimiter=',' if False else SEP, quotechar='"')
SEP = ';' if ';' in Z.open('csv/batiment_groupe.csv').readline().decode() else ','
T = Transformer.from_crs('EPSG:2154', 'EPSG:4326', always_xy=True)
CX, CY = Transformer.from_crs('EPSG:4326', 'EPSG:2154', always_xy=True).transform(LON0, LAT0)
G = {}
for r in table('batiment_groupe'):
    w = r['geom_groupe']
    if not w: continue
    i = w.find('((') ; p = w[i:].lstrip('(').split(',')[0].split()
    if (float(p[0]) - CX) ** 2 + (float(p[1].rstrip(')')) - CY) ** 2 > (RP + 600) ** 2: continue
    g = _tr(T.transform, _wkt.loads(w))
    G[r['batiment_groupe_id']] = (r['code_commune_insee'], g)
print('[toulouse] gruppi', len(G), flush=True)
def num(v):
    try: return float(v)
    except (TypeError, ValueError): return None
FFO = {r['batiment_groupe_id']: (num(r.get('annee_construction')), num(r.get('nb_niveau'))) for r in table('batiment_groupe_ffo_bat') if r['batiment_groupe_id'] in G}
BDT = {r['batiment_groupe_id']: num(r.get('hauteur_mean')) for r in table('batiment_groupe_bdtopo_bat') if r['batiment_groupe_id'] in G}
rows = []
for gid, (insee, g) in G.items():
    c = g.centroid; cx, cy = (c.x - LON0) * KX, (c.y - LAT0) * KY
    y, lev = FFO.get(gid, (None, None))
    ys = int(y) if y and 1000 <= y <= 2026 else None
    rows.append((gid, insee, ys, BDT.get(gid), lev, list(g.geoms) if g.geom_type == 'MultiPolygon' else [g], cx, cy))
# ---- de-arrotondamento (stesso metodo di prep_parigi.py: gli anni tondi della BDNB sono segnaposto, nel video la citta' cresce a ondate) ----
# Parigi: multipli di 10 -> +-5 a caso; multipli di 50 prima del 1850 -> +-20. Marsiglia: il picco 1900 e' 14.192 gruppi su 30 km
# (9.627 entro 9 km) contro ~150 per anno vicino: con +-5 resterebbe un'onda di ~1.000 per anno. Quindi la finestra +-20 vale per i
# multipli di 50 prima del 1850 E per ogni multiplo di 50 il cui conteggio supera 20 volte la mediana degli anni vicini non tondi.
import random
rnd = random.Random(3)
_cnt = collections.Counter(r[2] for r in rows if r[2])
def _spike(v): 
    nb = [_cnt.get(v + d, 0) for d in (-4, -3, -2, -1, 1, 2, 3, 4)]
    return v % 50 == 0 and _cnt.get(v, 0) > 20 * max(1.0, float(np.median(nb)))
SPIKES = sorted(v for v in _cnt if _spike(v))
def spread(v):
    if v % 50 == 0 and (v < 1850 or v in SPIKES): return max(1000, min(2026, v + rnd.randint(-20, 20)))
    if v % 10 == 0: return min(2026, v + rnd.randint(-5, 4))
    return v
PRE9 = collections.Counter(r[2] for r in rows if r[2] and r[6] ** 2 + r[7] ** 2 <= RP ** 2)
PRE_ALL = collections.Counter(_cnt)
n_round = sum(1 for r in rows if r[2] and r[2] % 10 == 0)
rows = [(r[0], r[1], spread(r[2]) if r[2] else None) + r[3:] for r in rows]
print(f'[de-arrotondamento] multipli di 10: {n_round} gruppi ({n_round / max(1, sum(1 for r in rows if r[2])):.0%} dei noti); picchi +-20: {SPIKES}', flush=True)
def stats(sel, label):
    n = len(sel); a = sum(1 for r in sel if r[2]); 
    return {'zona': label, 'gruppi': n, 'con_anno': a, 'quota_anno': round(a / n, 4) if n else None, 'senza_anno': n - a, 'quota_senza': round(1 - a / n, 4) if n else None}
com = [r for r in rows if r[1] == '31555']
M = {'comune_31555': stats(com, 'Toulouse'), 'entro_1500m_Capitole': stats([r for r in rows if r[6] ** 2 + r[7] ** 2 <= 1500 ** 2], '1,5 km'), 'entro_9km': stats([r for r in rows if r[6] ** 2 + r[7] ** 2 <= RP ** 2], '9 km')}
# ---- pacchetto entro RP: stima anni ----
pk = [r for r in rows if r[6] ** 2 + r[7] ** 2 <= RP ** 2]
known = [r for r in rows if r[2]]            # i vicini si cercano su tutto il raster (anche oltre RP), solo con anno vero
kxy = np.array([(r[6], r[7]) for r in known]); ky = np.array([r[2] for r in known]); tree = cKDTree(kxy)
est = {}; how = collections.Counter(); genmed = int(np.median(ky) // 5 * 5)
for r in pk:
    if r[2]: continue
    d, ix = tree.query((r[6], r[7]), k=6, distance_upper_bound=150)
    ok = [i for dd, i in zip(np.atleast_1d(d), np.atleast_1d(ix)) if i < len(known)]
    if ok: y = min(2026, int(round(float(np.median(ky[ok]))) + rnd.randint(-2, 2))); how['k6_150m'] += 1   # niente arrotondamento al lustro: creava onde ogni 5 anni
    else:
        d1, i1 = tree.query((r[6], r[7]), distance_upper_bound=400)
        if i1 < len(known): y = min(2026, int(ky[i1]) + rnd.randint(-2, 2)); how['nn_400m'] += 1
        else: y = genmed + rnd.randint(0, 4); how['default'] += 1
    est[r[0]] = y
B = []; estidx = []
for r in pk:
    y = r[2] or est[r[0]]
    h, hs = (r[3], 'bdtopo') if r[3] else ((r[4] * 3.0, 'lev') if r[4] else (6.0, None))
    for g in r[5]:
        ring = [[round((x - LON0) * KX, 2), round((yv - LAT0) * KY, 2)] for x, yv in list(g.exterior.coords)[:-1]]
        if len(ring) < 3: continue
        if not r[2]: estidx.append(len(B))
        B.append({'r': ring, 'h': round(float(h), 1), 'y': int(y), 'i': r[0], 'k': r[1], 'hs': hs})
os.makedirs(DATA, exist_ok=True)
json.dump(B, open(os.path.join(DATA, 'buildings.json'), 'w'), separators=(',', ':'))
for b in B:   # prima del 1850 niente sagome da palazzo moderno (altezza massima 16 m)
    if b['y'] < 1850 and b['h'] >= 16: b['h'] = 11.0   # date BDNB sospette: niente torrette isolate
for b in B:   # tre blocchi isolati dietro il Capitole, data BDNB (1738-1745) non credibile: visti nel render
    if b['i'] in ('bdnb-bg-FJ9E-7WBP-45VN', 'bdnb-bg-YX32-17MW-N8RG', 'bdnb-bg-QGYW-9ZKG-XGQ6'): b['y'] = 1900
M['pack'] = {'parti_poligono': len(B), 'gruppi': len(pk), 'gruppi_stimati': len(est), 'come': dict(how), 'y0_dopo_stima': sum(1 for b in B if b['y'] <= 0), 'y_min': min(b['y'] for b in B), 'y_<1200': sum(1 for b in B if b['y'] < 1200)}
# dove sono stimati: per arrondissement e per cella 1 km
byk = collections.Counter(r[1] for r in pk if not r[2]); M['pack']['stimati_per_insee'] = dict(byk.most_common(20))
cells = collections.Counter((int(r[6] // 1000), int(r[7] // 1000)) for r in pk if not r[2]); M['pack']['celle_1km_top'] = [[list(k), v] for k, v in cells.most_common(8)]
M['de_arrotondamento'] = {'metodo': 'prep_parigi.spread: x10 +-5, x50<1850 +-20, picchi x50 (>20x vicini) +-20', 'picchi_x50': SPIKES, 'multipli_di_10_gruppi': n_round}
_post9 = collections.Counter(r[2] for r in pk if r[2])      # anni veri dopo de-arrotondamento (gruppi entro RP, senza stimati)
M['de_arrotondamento']['gruppi_per_anno_1895_1905_prima_9km'] = {y: PRE9.get(y, 0) for y in range(1895, 1906)}
M['de_arrotondamento']['gruppi_per_anno_1895_1905_dopo_9km'] = {y: _post9.get(y, 0) for y in range(1895, 1906)}
M['de_arrotondamento']['gruppi_per_anno_1895_1905_dopo_incl_stimati_9km'] = {y: sum(1 for r in pk if (r[2] or est[r[0]]) == y) for y in range(1895, 1906)}
json.dump({'note': 'anni stimati dai vicini (mediana dei 6 piu vicini entro 150 m, +-2 anni) per i gruppi BDNB senza annee_construction', 'estimated_indices': estidx, 'sources': dict(how)}, open(os.path.join(DATA, 'buildings_y0_prov.json'), 'w'))
json.dump(M, open(os.path.join(DATA, 'misure_bdnb.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: M[k] for k in ('comune_31555', 'entro_1500m_Capitole', 'entro_9km', 'pack')}, ensure_ascii=False)[:3500])
