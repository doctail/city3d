# Le strade tagliate nell'Ottocento (Alsace-Lorraine, Metz, Languedoc) non esistono prima della loro apertura:
# al loro posto case basse, demolite quando la via si apre (o quando sorge l'edificio di oggi). Idempotente.
# Uso: python percees.py RAW_OSM_DIR DATA_DIR
import json, math, random, sys
import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.strtree import STRtree

LAT0, LON0 = 43.6045, 1.4440
KX, KY = math.cos(math.radians(LAT0)) * 111320, 110540

def apertura(nome, lon):
    if nome == "Rue d'Alsace-Lorraine": return 1872
    if nome == 'Rue de Metz': return 1872 if lon <= 1.4460 else 1895
    if nome == 'Rue du Languedoc': return 1904
    return None

def main(raw, data):
    lines = []
    for r in json.load(open(f'{raw}/roads_raw.json')):
        y = apertura(r.get('n'), r['g'][0][0])
        if y: lines.append((LineString([((lo - LON0) * KX, (la - LAT0) * KY) for lo, la in r['g']]), y))
    B = [b for b in json.load(open(f'{data}/buildings.json')) if not str(b['i']).startswith('perc-')]
    polys = [Polygon(b['r']).buffer(0) for b in B]
    cen = np.array([(p.centroid.x, p.centroid.y) for p in polys]); yrs = np.array([b['y'] for b in B], float)
    old_xy, old_y = cen[yrs < 1850], yrs[yrs < 1850]

    def anno_locale(x, y):
        near = old_y[np.hypot(old_xy[:, 0] - x, old_xy[:, 1] - y) < 150]
        return int(np.percentile(near, 30)) if len(near) else 1500

    add = []
    tree = STRtree(polys); used = []; rnd = random.Random(1872)
    for ln, y_open in lines:   # due file di case dentro il tracciato, irregolari (misure, angolo, altezza, distanza)
        s = 3.0
        while s < ln.length - 3.0:
            passo = rnd.uniform(8.0, 17.0)
            p, q = ln.interpolate(s - 2), ln.interpolate(s + 2)
            dx, dy = q.x - p.x, q.y - p.y; n = math.hypot(dx, dy); c = ln.interpolate(s); s += passo
            if n < 0.1: continue
            for side in (-1, 1):
                ang = math.atan2(dy, dx) + rnd.uniform(-0.3, 0.3); ux, uy = math.cos(ang), math.sin(ang)
                off = rnd.uniform(3.5, 7.0); ox, oy = c.x - uy * side * off, c.y + ux * side * off
                w, d = rnd.uniform(3.5, 8.5), rnd.uniform(3.0, 6.5)
                ring = [(ox + ux * a - uy * b, oy + uy * a + ux * b) for a, b in ((-w, -d), (w, -d), (w, d), (-w, d))]
                poly = Polygon(ring)
                if any(poly.intersection(polys[i]).area > 6 and B[i]['y'] < y_open for i in tree.query(poly)): continue
                if any(poly.intersection(u).area > 1 for u in used): continue
                used.append(poly)
                add.append({'r': [[round(a, 2), round(b, 2)] for a, b in ring], 'h': round(rnd.uniform(5.5, 11.0), 2),
                            'y': anno_locale(ox, oy) + rnd.randint(-40, 40), 'd': y_open, 'dfine': 1, 'i': f'perc-{len(add)}', 'k': '31555', 'hs': 'ricostruito'})
    json.dump(B + add, open(f'{data}/buildings.json', 'w'), separators=(',', ':'))
    # il nastro della via: anno di apertura, marcato 'cut' (hist_kit non lo anticipa come vicolo)
    R = json.load(open(f'{data}/roads.json')); st = STRtree([l for l, _ in lines]); nr = 0
    for r in R:
        if r.get('rail'): continue
        c = Polygon(r['r']).centroid
        for i in st.query(c.buffer(10.0)):
            if lines[i][0].distance(c) < 10.0: r['y'] = max(r['y'], lines[i][1]); r['cut'] = 1; nr += 1; break
    json.dump(R, open(f'{data}/roads.json', 'w'), separators=(',', ':'))
    import os
    if os.path.exists(f'{data}/roads_orig.json'): os.remove(f'{data}/roads_orig.json')   # hist_kit la ricrea da questa
    print('percees: triangoli di strada', nr)
    print('percees: segmenti', len(lines), '| case ricostruite', len(add))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
