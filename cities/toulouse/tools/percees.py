# Le strade tagliate nell'Ottocento (Alsace-Lorraine, Metz, Languedoc) non esistono prima della loro apertura:
# al loro posto case basse, demolite quando la via si apre (o quando sorge l'edificio di oggi). Idempotente.
# Uso: python percees.py RAW_OSM_DIR DATA_DIR
import json, math, sys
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
    def casa(ring, x, y, fine):
        add.append({'r': [[round(a, 2), round(b, 2)] for a, b in ring], 'h': 7.0 + (len(add) % 4), 'y': anno_locale(x, y),
                    'd': fine, 'dfine': 1, 'i': f'perc-{len(add)}', 'k': '31555', 'hs': 'ricostruito'})

    tree = STRtree(polys); used = []
    for ln, y_open in lines:   # due file di case dentro il tracciato
        for s in np.arange(4.0, ln.length - 3.0, 11.0):
            p, q = ln.interpolate(s - 2), ln.interpolate(s + 2)
            dx, dy = q.x - p.x, q.y - p.y; n = math.hypot(dx, dy)
            if n < 0.1: continue
            ux, uy = dx / n, dy / n; c = ln.interpolate(s)
            for side in (-1, 1):
                ox, oy = c.x - uy * side * 4.6, c.y + ux * side * 4.6
                ring = [(ox + ux * a - uy * b, oy + uy * a + ux * b) for a, b in ((-4.8, -4.0), (4.8, -4.0), (4.8, 4.0), (-4.8, 4.0))]
                poly = Polygon(ring)
                if any(poly.intersection(polys[i]).area > 8 and B[i]['y'] < y_open for i in tree.query(poly)): continue
                if any(poly.intersection(u).area > 8 for u in used): continue
                used.append(poly); casa(ring, ox, oy, y_open)
    for i, b in enumerate(B):   # edifici di oggi lungo il taglio: prima c'era un'altra casa sullo stesso lotto
        for ln, y_open in lines:
            if b['y'] >= y_open - 5 and polys[i].distance(ln) < 22:
                if not any(polys[i].intersection(u).area > 0.3 * polys[i].area for u in used): casa(b['r'], cen[i][0], cen[i][1], b['y'])
                break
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
