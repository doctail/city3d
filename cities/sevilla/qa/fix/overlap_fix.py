"""Siviglia: nessuna casa dentro l'impronta di un corpo grande (monumenti, mura, isolati scomparsi, palazzi >= 1500 m2) mentre il corpo esiste.
Uso: python overlap_fix.py DATA_DIR city_sevilla.json [--check]   (--check conta soltanto; atteso 0). Lo chiama water_fix.py."""
import json, math, sys, collections
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely.strtree import STRtree

BIG, INF = 1500.0, 99999.0


def bodies(D, C, items, story):
    out = []   # (nome, geometria, anno_inizio, anno_fine, indice_proprio)
    g = collections.defaultdict(list)
    for p in json.load(open(f'{D}/landmarks.json'))['parts']:
        if p.get('z0', 0) > 3: continue
        if 'r' in p and len(p['r']) > 2: s = Polygon(p['r']).buffer(0)
        elif 'rad' in p: s = Point(p['cx'], p['cy']).buffer(p['rad'])
        else: continue
        g[(p['name'], p['y'], p.get('d') or INF)].append(s)
    out += [('M ' + n, unary_union(s), y, d, None) for (n, y, d), s in g.items()]
    MP = 111320 * math.cos(math.radians(C['lat0']))
    for lm in story['landmarks']:   # impronta intera (cortili compresi), dal primo pezzo alla demolizione
        fp = lm.get('footprint'); ys = [y for n, y, d in g if n == lm['name']]
        if not ys or not isinstance(fp, list) or lm.get('kind') in ('wall_segment', 'bridge_arches') or lm.get('water_ok'): continue
        dm = lm.get('demolished')
        end = INF if dm is None else float(dm[-1] if isinstance(dm, list) else dm)
        poly = Polygon([((lo - C['lon0']) * MP, (la - C['lat0']) * 110540) for la, lo in fp]).buffer(0)
        out.append(('F ' + lm['name'], poly, min(ys), end, None))
    for k, (G, b) in enumerate(items):
        if b.get('kit') == 'lost': out.append(('L ' + b['name'], G, b['y'], b.get('d') or INF, k))
        elif G.area >= BIG: out.append(('palazzo grande', G, b['y'], b.get('d') or INF, k))
    return out


def run(D, C, check=False):
    story = json.load(open(__file__.rsplit('/qa/', 1)[0] + '/story.json'))
    B = json.load(open(f'{D}/buildings.json')); H = json.load(open(f'{D}/hist.json'))
    items = [(Polygon(b['r']).buffer(0), b) for b in B + H]
    tree = STRtree([G for G, _ in items]); win = collections.defaultdict(list); names = collections.defaultdict(set)
    for name, G, ys, ye, own in bodies(D, C, items, story):
        for i in tree.query(G):
            i = int(i); h, b = items[i]
            if b.get('kit') == 'lost' or i == own: continue
            if own is not None and (h.area > items[own][0].area or (h.area == items[own][0].area and i < own)): continue
            y, d = b['y'], b.get('d') or INF
            if min(d, ye) - max(y, ys) <= 0.5: continue
            a = G.intersection(h).area
            if a > 4 and a > 0.05 * h.area: win[i].append((ys, ye)); names[name].add(i)
    if check:
        print(f'[overlap] case dentro corpi grandi: {len(win)}')
        for n, s in sorted(names.items(), key=lambda x: -len(x[1]))[:15]: print(f'   {n}: {len(s)}')
        return len(win)
    out_b, out_h, cut, gone = [], [], 0, 0
    for i, (_, b) in enumerate(items):
        out = out_b if i < len(B) else out_h
        if i not in win: out.append(b); continue
        d0 = b.get('d') or INF; free = [(b['y'], d0)]
        for s, e in win[i]:
            free = [p for a, z in free for p in ((a, min(z, s)), (max(a, e), z)) if p[1] - p[0] >= 1]
        if not free: gone += 1; continue
        cut += 1
        for a, z in free:
            n = dict(b, y=a)
            if z < INF: n['d'] = z
            else: n.pop('d', None)
            out.append(n)
    json.dump(out_b, open(f'{D}/buildings.json', 'w')); json.dump(out_h, open(f'{D}/hist.json', 'w'))
    print(f'[overlap] corpi grandi: {cut} case accorciate, {gone} tolte', flush=True)
    return 0


if __name__ == '__main__':
    n = run(sys.argv[1], json.load(open(sys.argv[2])), '--check' in sys.argv)
    sys.exit(1 if n else 0)
