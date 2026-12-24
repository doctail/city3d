# Firenze, dati per build_render.py (stessa logica di prep_genova.py).
# Edifici: Regione Toscana, "Sedime edificato periodizzato" (CC BY): impronte CTR con quota di terra e di gronda (altezza vera)
#   e, per soglia storica, se il sedime c'era gia': cgt (catasto ~1830), ofc1954, ofc1978, ofc1988, ofc1996.
#   Codici (metadato.pdf): 1 = presente; 0 = no; 2 = no, ma sorge su un edificio demolito; 3 = no, suolo allora libero; 9 = fonte mancante.
#   Quindi PRESENTE = solo 1. L'anno dentro la soglia e' una STIMA (estrazione a caso), guidata dalle zone storiche della story.
# Dopo la CTR (~2002-2010): edifici OSM che non toccano nessun sedime.
# Uscite in DATA: buildings.json, roads.json, land.json, parks.json, dem.npz, year_stats.json
# Uso: python prep_firenze.py RAW_DIR DATA_DIR city_firenze.json
import json, math, sys, os, random, glob, collections
import numpy as np
import shapefile, pyproj, rasterio
from shapely.geometry import shape, Polygon, Point, box
from shapely.ops import unary_union, substring, transform as stransform
from shapely.strtree import STRtree
from shapely.prepared import prep
from shapely import contains_xy
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit.geo import load_story
from kit.hist_kit import Ctx

SRC, DATA, CFG = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
os.makedirs(DATA, exist_ok=True)
LAT0, LON0 = CFG['lat0'], CFG['lon0']; KX = math.cos(math.radians(LAT0)) * 111320; KY = 110540
R = CFG.get('radius_m', 9000); HALF = CFG.get('land_half_m', 40000)
def loc_xy(lon, lat): return ((np.asarray(lon) - LON0) * KX, (np.asarray(lat) - LAT0) * KY)
def loc(g): return stransform(lambda x, y, z=None: loc_xy(x, y), g)
def rings(q, nd=1): return [[round(x, nd), round(y, nd)] for x, y in list(q.exterior.coords)[:-1]]
def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]
rnd = random.Random(7)
ZONES = Ctx(load_story(os.path.join(os.path.dirname(os.path.abspath(__file__)), CFG['story'])))

# ---------- terra, acqua, parchi (citta' interna: la terra e' tutto il riquadro meno l'acqua) ----------
BOX = box(-HALF, -HALF, HALF, HALF)
water, parks = [], []
for ft in json.load(open(f'{SRC}/osm_env.geojson'))['features']:
    p = ft['properties']
    if ft['geometry']['type'] not in ('Polygon', 'MultiPolygon'): continue
    g = loc(shape(ft['geometry'])).buffer(0)
    if g.is_empty: continue
    if p.get('natural') == 'water' or p.get('waterway') == 'riverbank' or p.get('landuse') in ('basin', 'reservoir'):
        if g.area > 400: water.append(g)
    elif p.get('leisure') in ('park', 'garden') and g.area > 3000: parks.append(g)
W = unary_union(water).intersection(BOX)
LANDG = BOX.difference(W)
land = []
for q in polys(LANDG):
    if q.area < 100: continue
    q = q.simplify(1.0)
    land.append({'ext': rings(q), 'holes': [rings(Polygon(h)) for h in q.interiors if Polygon(h).area > 100]})
json.dump(land, open(f'{DATA}/land.json', 'w'))
pk = [rings(q) for g in parks for q in polys(g.simplify(2)) if q.area > 3000]
json.dump(pk, open(f'{DATA}/parks.json', 'w'))
print('[prep] acqua %.2f km2 | parchi %d' % (W.area / 1e6, len(pk)), flush=True)
land_prep = prep(LANDG); water_prep = prep(W)

# ---------- anno ----------
def present(rec, k): return str(rec[k]).strip() == '1'

def year(rec, c):
    if present(rec, 'cgt'):                                   # gia' nel catasto ~1830
        z = ZONES.zone_at(c.x, c.y)
        if z:                                                 # dentro le zone storiche: casa di oggi nata dopo la zona, mai prima del 1200
            lo = min(max(z['b1'] + 30, 1200), 1700); return rnd.triangular(lo, 1830, max(lo, 1450)), 'catasto_zona'
        return rnd.triangular(1300, 1830, 1650), 'catasto_fuori'
    if present(rec, 'ofc1954'):
        if str(rec['cgt']).strip() == '9': return rnd.triangular(1700, 1954, 1880), '1954_senza_catasto'
        return rnd.triangular(1832, 1955, 1905), '1954'
    if present(rec, 'ofc1978'): return rnd.uniform(1955, 1979), '1978'
    if present(rec, 'ofc1988'): return rnd.uniform(1979, 1989), '1988'
    if present(rec, 'ofc1996'): return rnd.uniform(1989, 1997), '1996'
    return rnd.uniform(1997, min(max(int(rec['anno'] or 2002), 1999), 2010)), 'dopo_1996'

def era_h(y):
    if y < 1500: return rnd.uniform(10, 17)
    if y < 1870: return rnd.uniform(9, 16)
    if y < 1960: return rnd.uniform(9, 18)
    return rnd.uniform(7, 18)

def height(rec, y):
    """q_gronda - q_terra (stringhe con la virgola); fuori da 2..60 m o mancante = stima per epoca."""
    try: h = float(rec['q_gronda'].replace(',', '.')) - float(rec['q_terra'].replace(',', '.'))
    except (ValueError, AttributeError): return era_h(y), False
    return (h, True) if 2.0 <= h <= 60.0 else (era_h(y), False)

# ---------- edifici dai sedimi ----------
base = glob.glob(f'{SRC}/sedimi/**/sedimi*.shp', recursive=True)[0][:-4]
crs = pyproj.CRS.from_wkt(open(base + '.prj').read())
fwd = pyproj.Transformer.from_crs(crs, 4326, always_xy=True)
cx, cy = pyproj.Transformer.from_crs(4326, crs, always_xy=True).transform(LON0, LAT0)
rd = shapefile.Reader(base, encoding='latin-1')
out, sed_g = [], []; src_n = collections.Counter(); real = 0
for sr in rd.iterShapeRecords(bbox=[cx - R - 200, cy - R - 200, cx + R + 200, cy + R + 200]):
    x0, y0, x1, y1 = sr.shape.bbox
    if math.hypot((x0 + x1) / 2 - cx, (y0 + y1) / 2 - cy) > R: continue
    g = loc(stransform(lambda x, y, z=None: fwd.transform(x, y), shape(sr.shape.__geo_interface__))).buffer(0)
    for q in polys(g):
        if q.area < CFG.get('min_area_m2', 12): continue
        q = q.simplify(0.6); c = q.centroid
        ring = rings(q, 2)
        if len(ring) < 3: continue
        if not (land_prep.contains(c) and land_prep.contains(Point(*np.mean(ring, 0)))): src_n['scartati_acqua'] += 1; continue
        y, s = year(sr.record, c); h, ok = height(sr.record, y); real += ok; src_n[s] += 1
        out.append({'r': ring, 'h': round(h, 1), 'y': round(min(y, 2025.0), 2)}); sed_g.append(q)
print('[prep] sedimi', len(out), 'con altezza vera', real, flush=True)

# ---------- edifici nuovi (dopo la CTR): OSM lontani da ogni sedime ----------
osm_f = f'{SRC}/osm_buildings.geojson'
if os.path.exists(osm_f):
    tree = STRtree(sed_g)
    for ft in json.load(open(osm_f))['features']:
        t = ft['properties']
        if t.get('building') in ('roof', 'construction', 'ruins', 'no'): continue
        for q in polys(loc(shape(ft['geometry'])).buffer(0)):
            c = q.centroid
            if q.area < 100 or math.hypot(c.x, c.y) > R or len(tree.query(q.buffer(3), predicate='intersects')): continue
            q = q.simplify(0.6); ring = rings(q, 2)
            if len(ring) < 3 or not (land_prep.contains(q.centroid) and land_prep.contains(Point(*np.mean(ring, 0)))): continue
            try: h = float(str(t['height']).split()[0].replace(',', '.'))
            except (KeyError, ValueError):
                try: h = float(t['building:levels']) * 3.2 + 1.0
                except (KeyError, ValueError): h = rnd.uniform(6, 14)
            out.append({'r': ring, 'h': round(min(h, 90), 1), 'y': round(rnd.uniform(2003, 2025), 2)}); src_n['osm_nuovi'] += 1
else: print('[prep] AVVISO: osm_buildings.geojson assente, nessun edificio dopo la CTR', flush=True)
json.dump(out, open(f'{DATA}/buildings.json', 'w'))
ys = np.array([b['y'] for b in out])
per = {int(k): int(v) for k, v in zip(*np.unique((ys // 100) * 100, return_counts=True))}
json.dump({'edifici': len(out), 'fonte': dict(src_n), 'altezza_vera': real, 'per_secolo': per}, open(f'{DATA}/year_stats.json', 'w'), indent=1)
print('[prep] edifici', len(out), dict(src_n), 'per secolo:', per, flush=True)

# ---------- strade: anno = primo edificio vicino (cella 120 m) ----------
CELL = 120; cmin = {}
for b in out:
    k = (int(b['r'][0][0] // CELL), int(b['r'][0][1] // CELL)); cmin[k] = min(cmin.get(k, 9999), b['y'])
WID = {'motorway': 16, 'trunk': 14, 'primary': 11, 'secondary': 9, 'tertiary': 7.5, 'residential': 5.5, 'unclassified': 5,
       'living_street': 4, 'pedestrian': 5, 'service': 3.5, 'motorway_link': 7, 'trunk_link': 7, 'primary_link': 7, 'secondary_link': 6, 'tertiary_link': 6}
roads = []
for ft in json.load(open(f'{SRC}/osm_roads.geojson'))['features']:
    p = ft['properties']; hw = p.get('highway'); rail = 1 if p.get('railway') else 0
    if not rail and hw not in WID: continue
    if hw == 'service' and rnd.random() < 0.7: continue
    g = loc(shape(ft['geometry']))
    if g.geom_type != 'LineString' or not box(-R, -R, R, R).intersects(g): continue
    g = g.simplify(1.5); pts = list(g.coords)
    w = 6.0 if rail else WID[hw]
    y = min(cmin.get((int(x // CELL) + dx, int(yy // CELL) + dy), 9999)
            for x, yy in pts[::max(1, len(pts) // 4)] for dx in (-1, 0, 1) for dy in (-1, 0, 1))
    if y >= 9999: y = 1960 if hw in ('motorway', 'trunk', 'primary', 'motorway_link', 'trunk_link') else 9999
    if rail: y = max(y, 1848)   # ferrovia Leopolda (Firenze-Livorno), 1848
    if y >= 9999: continue
    n_ = max(1, int(g.length // 250) + 1)
    for i in range(n_):
        seg = substring(g, i * g.length / n_, (i + 1) * g.length / n_)
        if seg.length < 1: continue
        q = seg.buffer(w / 2, cap_style=2, join_style=2).simplify(0.5)
        if q.geom_type != 'Polygon' or q.area < 4 or water_prep.intersects(q): continue   # i ponti vengono dalla story
        roads.append({'r': rings(q), 'y': round(y, 1), 'rail': rail})
json.dump(roads, open(f'{DATA}/roads.json', 'w'))
print('[prep] strade', len(roads), flush=True)

# ---------- rilievo: Copernicus GLO-30 (DSM: apertura morfologica per togliere gli edifici), quota sopra dem_base ----------
C = 30.0; X0 = Y0 = -(R + 3000); n = int(2 * (R + 3000) / C) + 1
gx, gy = np.meshgrid(X0 + np.arange(n) * C, Y0 + np.arange(n) * C)
lon = LON0 + gx / KX; lat = LAT0 + gy / KY
Z = np.zeros(gx.shape)
for tif in glob.glob(f'{SRC}/dem/*.tif'):
    with rasterio.open(tif) as ds:
        cc, rr = ~ds.transform * (lon, lat); cc = np.floor(cc).astype(int); rr = np.floor(rr).astype(int)
        ok = (rr >= 0) & (rr < ds.height) & (cc >= 0) & (cc < ds.width)
        A = ds.read(1); Z[ok] = A[rr[ok], cc[ok]]
assert Z.max() > 100, 'DEM vuoto'
Z = ndimage.gaussian_filter(ndimage.grey_opening(Z, size=3), 1.0)
D = CFG.get('dem_exag', 2.0) * np.maximum(Z - CFG.get('dem_base', 45.0), 0)
D[contains_xy(W, gx, gy)] = 0
D = ndimage.gaussian_filter(D, 0.8)
np.savez_compressed(f'{DATA}/dem.npz', D=D.astype(np.float32), x0=X0, y0=Y0, cell=C)
print('[prep] rilievo max %.0f m (esagerato)' % D.max(), flush=True)
