"""Profilo a fette di un monumento da OpenStreetMap (building + building:part con height/min_height/levels).
Equivalente di nyc3d_profile.py dove non c'e' un modello 3D pubblico (Lione: download.data.grandlyon.com e' bloccato).
Uso: python3 tools/osm_profile.py <slug> "<nome>" lat lon raggio_m [--h H] [--file export_overpass_locale.json] [--out cities/<slug>/models/<file>.json]
Scrive {bin, height_m, step, slices:[{z0,z1,r}], n_parts, n_with_height}; r = anello in metri locali (stessa convenzione di kit.geo)."""
import json, math, sys, subprocess
from shapely.geometry import Polygon
from shapely.ops import unary_union

MIRRORS = ['https://overpass.private.coffee/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://overpass-api.de/api/interpreter']


def overpass(q):
    last = None
    for m in MIRRORS:
        try:   # curl (rispetta proxy e CA dell'ambiente; urllib viene resettato)
            r = subprocess.run(['curl', '-s', '-m', '90', '--data-urlencode', 'data=' + q, m], capture_output=True, text=True)
            return json.loads(r.stdout)
        except Exception as e:
            last = e
    raise SystemExit(f'overpass: {last}')


def num(v, d=None):
    try: return float(str(v).replace('m', '').replace(',', '.').split(';')[0].strip())
    except Exception: return d


def rings(el):
    out = []
    if el['type'] == 'way' and 'geometry' in el: out.append([(g['lon'], g['lat']) for g in el['geometry']])
    elif el['type'] == 'relation':
        for m in el.get('members', []):
            if m.get('role') == 'outer' and 'geometry' in m: out.append([(g['lon'], g['lat']) for g in m['geometry']])
    return [r for r in out if len(r) >= 4]


def fetch(lat, lon, rad):
    q = f'[out:json][timeout:80];(way["building:part"](around:{rad},{lat},{lon});way["building"](around:{rad},{lat},{lon});relation["building"](around:{rad},{lat},{lon});relation["building:part"](around:{rad},{lat},{lon}););out geom tags;'
    return overpass(q)['elements']


def fetch_file(path, lat, lon, rad):
    """elementi di un export Overpass locale ('out geom tags') con centro entro rad m dal punto (niente rete)"""
    d = json.load(open(path)); els = d['elements'] if isinstance(d, dict) else d; out = []
    KX, KY = math.cos(math.radians(lat)) * 111320, 110540
    for e in els:
        g = e.get('geometry') or [p for m in e.get('members', []) for p in m.get('geometry', [])]
        if not g: continue
        cy = sum(p['lat'] for p in g) / len(g); cx = sum(p['lon'] for p in g) / len(g)
        if math.hypot((cx - lon) * KX, (cy - lat) * KY) <= rad: out.append(e)
    return out


def build(lat0, lon0, lat, lon, rad, H=None, step=3.0, min_levels_m=3.2, file=None):
    KX, KY = math.cos(math.radians(lat0)) * 111320, 110540
    loc = lambda p: [round((p[0] - lon0) * KX, 2), round((p[1] - lat0) * KY, 2)]
    els = fetch_file(file, lat, lon, rad) if file else fetch(lat, lon, rad); parts = []
    for e in els:
        t = e.get('tags', {}); isp = 'building:part' in t
        h = num(t.get('height')); lv = num(t.get('building:levels')); rh = num(t.get('roof:height'), 0) or 0
        if h is None and lv: h = lv * min_levels_m + rh
        mh = num(t.get('min_height'), 0) or 0
        for r in rings(e):
            try: pg = Polygon([loc(p) for p in r])
            except Exception: continue
            if not pg.is_valid: pg = pg.buffer(0)
            if pg.is_empty or pg.area < 4: continue
            parts.append({'pg': pg, 'h': h, 'mh': mh, 'part': isp, 'name': t.get('name', '')})
    # se esistono building:part, i building contenitori vengono ignorati (le parti ne descrivono il volume)
    if any(p['part'] for p in parts): parts = [p for p in parts if p['part'] or p['h'] is None]
    wh = [p for p in parts if p['h']]
    if not wh: return None
    Ht = max(p['h'] for p in wh)
    if H: k = H / Ht; [p.__setitem__('h', p['h'] * k) for p in wh]; [p.__setitem__('mh', p['mh'] * k) for p in wh]; Ht = H
    sl = []; z = 0.0
    while z < Ht - 1e-6:
        z1 = min(z + step, Ht); zm = (z + z1) / 2
        act = [p['pg'] for p in wh if p['mh'] <= zm < p['h']]
        if act:
            u = unary_union(act).buffer(0.05)
            for g in (u.geoms if hasattr(u, 'geoms') else [u]):
                if g.area > 4: sl.append({'z0': round(z, 2), 'z1': round(z1, 2), 'r': [[round(x, 2), round(y, 2)] for x, y in g.simplify(0.4).exterior.coords][:-1]})
        z = z1
    return {'height_m': round(Ht, 1), 'step': step, 'slices': sl, 'n_parts': len(parts), 'n_with_height': len(wh)}


if __name__ == '__main__':
    a = sys.argv[1:]; slug, name, lat, lon, rad = a[0], a[1], float(a[2]), float(a[3]), float(a[4])
    H = float(a[a.index('--h') + 1]) if '--h' in a else None
    out = a[a.index('--out') + 1] if '--out' in a else f'cities/{slug}/models/{name.lower().replace(" ", "_")}_profile.json'
    st = json.load(open(f'cities/{slug}/story.json'))['city']
    FILE = a[a.index('--file') + 1] if '--file' in a else None
    d = build(st['lat0'], st['lon0'], lat, lon, rad, H, file=FILE)
    if not d: raise SystemExit('nessuna parte con altezza')
    d['bin'] = 'osm:' + name; import os; os.makedirs(os.path.dirname(out), exist_ok=True); json.dump(d, open(out, 'w'))
    print(f'{name}: h={d["height_m"]} m, {len(d["slices"])} fette, parti {d["n_parts"]} (con altezza {d["n_with_height"]}) -> {out}')
