"""Monumenti di Rotterdam (profile_stack con 'prims'), per il canale Timelapse Cities.
Uso (radice repo):  python tools/rotterdam_profiles.py [nome ...]  -> cities/rotterdam/models/<nome>.json  (+ _check/<nome>.png con --check)
Coordinate: metri locali, origine = (lat0, lon0) di city_rotterdam.json (51.9221, 4.4795), x est, y nord; stessa conversione di
build_render.py: x = (lon - lon0) * cos(lat0) * 111320, y = (lat - lat0) * 110540. 'f' = frazione 0..1 della sequenza di cantiere
(dentro la fase). Fonti: OSM (data_rotterdam_osm/*.json.gz: footprint, altezze, assi dei ponti), 3DBAG (data_rotterdam_src/buildings.json.gz:
parti con footprint, altezza, bouwjaar), dimensioni pubbliche (Wikipedia). Etichette [Certain]/[Likely]/[Guessing] in cities/rotterdam/MONUMENTI.md.
Ogni modello salva anche 'phases' (anni reali) e 'at' (lat, lon) per il wiring nella story."""
import json, math, os, sys, gzip
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prim_kit import R, Fr, circ, STO
from shapely.geometry import Polygon, Point, LineString, box, MultiPolygon, MultiPoint
from shapely.ops import unary_union
from shapely import affinity

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
M = os.path.join(ROOT, 'cities/rotterdam/models') + '/'
os.makedirs(M, exist_ok=True)
LAT0, LON0 = 51.9221, 4.4795
KX, KY = math.cos(math.radians(LAT0)) * 111320, 110540
WIN, GLS = 1.0, 0.5


def xy(la, lo): return ((lo - LON0) * KX, (la - LAT0) * KY)
def ll(x, y): return (round(LAT0 + y / KY, 6), round(LON0 + x / KX, 6))


# ------------------------------------------------------------------ dati
_OSM = None; _BAG = None
def osm_el(t, i):
    global _OSM
    if _OSM is None:
        _OSM = {}
        for f in ('monumenti', 'ponti', 'edifici_nome', 'attrazioni'):
            for e in json.load(gzip.open(os.path.join(ROOT, f'data_rotterdam_osm/{f}.json.gz')))['elements']: _OSM[(e['type'][0], e['id'])] = e
    return _OSM[(t, i)]
def _pts(g): return [xy(p['lat'], p['lon']) for p in g]
def osm_line(t, i): return LineString(_pts(osm_el(t, i)['geometry']))
def osm_poly(t, i):
    e = osm_el(t, i)
    if e['type'] == 'way': return Polygon(_pts(e['geometry'])).buffer(0)
    from shapely.ops import polygonize
    out = [LineString(_pts(m['geometry'])) for m in e['members'] if m['type'] == 'way' and m.get('role') == 'outer' and m.get('geometry')]
    inn = [LineString(_pts(m['geometry'])) for m in e['members'] if m['type'] == 'way' and m.get('role') == 'inner' and m.get('geometry')]
    o = unary_union(list(polygonize(unary_union(out))))
    if inn:
        i_ = unary_union(list(polygonize(unary_union(inn)))); o = o.difference(i_)
    return o
def bag(P, buf=2.0, frac=0.5):
    """parti 3DBAG (Polygon, h, anno) che stanno (per frac della loro area) dentro P+buf"""
    global _BAG
    if _BAG is None: _BAG = json.load(gzip.open(os.path.join(ROOT, 'data_rotterdam_src/buildings.json.gz')))
    x0, y0, x1, y1 = P.buffer(buf).bounds; out = []; PB = P.buffer(buf)
    for b in _BAG:
        r = b['r']
        if not (x0 - 150 < r[0][0] < x1 + 150 and y0 - 150 < r[0][1] < y1 + 150): continue
        Q = Polygon(r).buffer(0)
        if Q.is_empty or Q.area < 1: continue
        if Q.intersection(PB).area > frac * Q.area: out.append((Q, b['h'], b['y']))
    return out
def bag_near(x, y, R_, minh=0, y0=0, y1=9999):
    global _BAG
    if _BAG is None: _BAG = json.load(gzip.open(os.path.join(ROOT, 'data_rotterdam_src/buildings.json.gz')))
    out = []
    for b in _BAG:
        r = b['r']
        if abs(r[0][0] - x) > R_ + 120 or abs(r[0][1] - y) > R_ + 120 or b['h'] < minh or not (y0 <= b['y'] <= y1): continue
        Q = Polygon(r).buffer(0)
        if not Q.is_empty and Q.distance(Point(x, y)) <= R_: out.append((Q, b['h'], b['y']))
    return out


# ------------------------------------------------------------------ geometria
def polys(g):
    if g is None or g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [q for gg in getattr(g, 'geoms', []) for q in polys(gg)]
def orient(P):
    """(cx, cy, ang gradi dell'asse lungo da est, L, W) del rettangolo minimo"""
    r = P.minimum_rotated_rectangle; c = list(r.exterior.coords)
    d1, d2 = math.dist(c[0], c[1]), math.dist(c[1], c[2])
    a = math.degrees(math.atan2(c[1][1] - c[0][1], c[1][0] - c[0][0])) if d1 >= d2 else math.degrees(math.atan2(c[2][1] - c[1][1], c[2][0] - c[1][0]))
    return r.centroid.x, r.centroid.y, a % 180, max(d1, d2), min(d1, d2)
def nohole(g, ang=0.0):
    """spezza una geometria con buchi in pezzi senza buchi (strisce tagliate lungo u all'estremita' dei buchi)"""
    out = []
    for p in polys(g):
        if not p.interiors: out.append(p); continue
        q = affinity.rotate(p, -ang, origin=(0, 0)); us = set()
        for h in q.interiors: us.update((h.bounds[0], h.bounds[2]))
        b = q.bounds; cuts = sorted({b[0] - 1, b[2] + 1} | us)
        for a, c in zip(cuts, cuts[1:]):
            for s in polys(q.intersection(box(a, b[1] - 1, c, b[3] + 1))):
                s = affinity.rotate(s, ang, origin=(0, 0))
                if s.interiors: out.extend(nohole(s.buffer(-0.01).buffer(0.01), ang + 17))   # raro: fine ulteriore
                elif s.area > 0.3: out.append(s)
    return out
def solid(r, g, z0, z1, c, f, grp, a=STO, top=None, ang=0.0):
    """prisma di una geometria qualsiasi (con buchi -> pezzi)"""
    for p in nohole(g, ang): r.prism(p, z0, z1, c, a, f, grp, top=top)
def ring_frame(P):
    cx, cy, a, L, W = orient(P); return Fr(cx, cy, a), L, W
def tower_prisms(r, P, z0, z1, c, f0, f1, grp, a=WIN, step=12.0, top=None, ang=0.0):
    n = max(1, int(round((z1 - z0) / step)))
    for i in range(n):
        solid(r, P, z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n, c, f0 + (f1 - f0) * (i + 1) / n, grp, a, top=top if i == n - 1 else None, ang=ang)
def meta(name, at, phases, src, conf, note, **k): return dict(src=src, conf=conf, note=note, at=list(ll(*at)), at_xy=[round(at[0], 1), round(at[1], 1)], phases=phases, **k)
def save(r, name, at, phases, src, conf, note, **k):
    r.save(M + name + '.json', **meta(name, at, phases, src, conf, note, **k))


# ------------------------------------------------------------------ Markthal (2009-2014)
def markthal():
    r = R(); P = osm_poly('w', 437982193); cx, cy, ang, L, W = orient(P); F = Fr(cx, cy, ang)
    # [Certain] 120 x 70 m, 40 m, arco a ferro di cavallo, 2 facciate di vetro a cavi; [Likely] sezione ellittica; [Guessing] spessori
    L, W = 120.0, 70.0; H = 40.0; wo0 = W / 2; hin_w, hin_h = 21.0, 31.0
    ST, RF, GL = '#a39a8c', '#8d949b', '#b9d2de'
    # fondazione/parcheggio interrato emerso: basamento 0..2
    r.slab(F.rect(-L / 2, L / 2, -W / 2, W / 2), '#8a8478', 'found')
    r.prism(F.rect(-L / 2, L / 2, -W / 2, W / 2), 0, 1.5, '#8a8478', STO, 0.02, 'found')
    n = 20; dz = H / n
    for i in range(n):
        z0, z1 = i * dz, (i + 1) * dz; zm = (z0 + z1) / 2; f = 0.05 + 0.80 * (i + 1) / n
        wo = wo0 if zm <= 24 else max(9.0, wo0 * math.sqrt(max(0.0, 1 - ((zm - 24) / (H - 24 + 1.5)) ** 2)))
        wi = hin_w * math.sqrt(1 - (zm / hin_h) ** 2) if zm < hin_h else 0.0
        top = RF if i == n - 1 else None
        if wi > 0.8:
            for sg in (-1, 1):
                a, b = (wi, wo) if sg > 0 else (-wo, -wi)
                r.prism(F.rect(-L / 2, L / 2, a, b), z0, z1, ST, WIN, f, 'body', top=top)
            for e in (-1, 1):   # facciate di vetro (cavi) alle due estremita'
                s0, s1 = (e * (L / 2 - 1.2), e * (L / 2)) if e > 0 else (-L / 2, -L / 2 + 1.2)
                r.prism(F.rect(s0, s1, -wi, wi), z0, z1, GL, GLS, 0.86 + 0.1 * (i + 1) / n, 'glass', top=GL)
        else:
            r.prism(F.rect(-L / 2, L / 2, -wo, wo), z0, z1, ST, WIN, f, 'body', top=top)
    # copertura: fascia di tetto grigia sopra la volta (spessa) e lucernari
    r.prism(F.rect(-L / 2 + 2, L / 2 - 2, -9.0, 9.0), H - 0.2, H + 0.6, RF, STO, 0.93, 'body')
    save(r, 'markthal', (cx, cy), [{'y': 2009.5, 'y1': 2014.5}], 'OSM w437982193 (footprint 8269 m2, 2014); en.wikipedia Market Hall: aperta 1 ott 2014, 228 appartamenti', 'medium',
         'arco a ferro di cavallo 120x70x40 m orientato sul footprint OSM; due facciate di vetro; cantiere 2009-2014', ang=round(ang, 1))


# ------------------------------------------------------------------ Euromast (1960, Space Tower 1970)
def euromast():
    r = R(); cx, cy = -885.0, -1845.5
    CO, CN, RD, WH = '#cfcac0', '#8c8f94', '#c8372d', '#f1f1ee'
    # 1958-1960: fusto di cemento (diam. int. 9 m, parete 30 cm: esterno ~ 10 m), base 'a conca' larga alla base, nido d'aquila a 96 m, mast a 101 m
    r.slab(circ(cx, cy, 16.0, 24), '#9a9588', 'found')
    r.cone(cx, cy, 15.0, 6.0, 0.0, 10.0, '#b9b4a8', STO, 0.03, 'base', 24)
    # piedistallo e fusto in rocchi (tronchi di cono cavi -> cilindri pieni a fette)
    nseg = 8
    for i in range(nseg):
        z0 = 10 + (85.0 - 10) * i / nseg; z1 = 10 + (85.0 - 10) * (i + 1) / nseg
        rad = 5.2 - 0.5 * (z0 - 10) / 75.0
        r.cyl(cx, cy, rad, z0, z1, CO, STO, 0.06 + 0.5 * (i + 1) / nseg, 'shaft', 20)
    # nido d'aquila: due anelli (cono di raccordo + disco a 91-96 m + vetrata a 96-100 + tetto)
    r.cone(cx, cy, 4.7, 11.5, 85.0, 91.0, CO, STO, 0.62, 'nest', 24)
    r.cyl(cx, cy, 13.5, 91.0, 94.0, CO, STO, 0.64, 'nest', 28)
    r.cyl(cx, cy, 12.0, 94.0, 96.0, '#9fb6c4', GLS, 0.66, 'nest', 28)
    r.cyl(cx, cy, 12.8, 96.0, 97.0, WH, STO, 0.68, 'nest', 28)
    r.cone(cx, cy, 6.0, 3.0, 97.0, 99.5, CO, STO, 0.70, 'nest', 20)
    r.cyl(cx, cy, 0.5, 99.5, 101.0, RD, STO, 0.72, 'mast', 6)
    # 1970 Space Tower: traliccio di acciaio dalla cima a 185 m (anelli, 'Euroscoop' a cabina vetrata che sale sul fusto)
    for i in range(12):
        z0 = 99.5 + (185.0 - 99.5) * i / 12; z1 = z0 + (185.0 - 99.5) / 12; rad = 3.2 - 1.6 * i / 12
        r.cyl(cx, cy, rad, z0, z1, CN, STO, 0.05 + 0.6 * (i + 1) / 12, 'space', 12)
    for k in range(4):   # montanti inclinati
        a = math.radians(45 + 90 * k)
        r.beam((cx + 3.6 * math.cos(a), cy + 3.6 * math.sin(a), 99.5), (cx + 1.0 * math.cos(a), cy + 1.0 * math.sin(a), 178.0), 0.7, 0.7, WH, STO, 0.85, 'space')
    r.cyl(cx, cy, 5.0, 130.0, 136.0, '#9fb6c4', GLS, 0.9, 'space', 16)   # cabina Euroscoop (a quota intermedia)
    r.cyl(cx, cy, 2.4, 170.0, 178.0, WH, STO, 0.96, 'space', 10)
    r.cyl(cx, cy, 0.4, 178.0, 185.0, RD, STO, 0.98, 'space', 6)
    save(r, 'euromast', (cx, cy), [{'y': 1958.5, 'y1': 1960.4, 'groups': ['found', 'base', 'shaft', 'nest']}, {'y': 1960.2, 'y1': 1960.4, 'groups': ['mast'], 'd': 1970.3}, {'y': 1969.5, 'y1': 1970.8, 'groups': ['space']}],
         'OSM w238220164 (h 97); en.wikipedia Euromast: 1958-60, nido a 96 m, 101 m (1960), Space Tower +85 m = 185 m (1970), diametro interno 9 m', 'medium',
         'fusto cilindrico di cemento, nido d\'aquila a 96 m, mast 101 m; Space Tower (1970) con cabina e antenna rossa: quote [Certain], forme [Likely], colori [Guessing]', height_note='101 m fino al 1970, 185 m dopo')



def gable_on(r, P, F, z0, rh, c, roof, f, grp):
    """tetto a due falde sul rettangolo P (cresta lungo u di F)"""
    cx, cy, a, L, W = orient(P)
    G = Fr(cx, cy, a); r.gable(G, -L / 2, L / 2, -W / 2 - 0.3, W / 2 + 0.3, z0, rh, c, roof, f, grp, 'u')


# ------------------------------------------------------------------ Stadhuis (1914-1920)
def stadhuis():
    r = R(); P = max(bag_near(25, 84, 40, y0=1920, y1=1920), key=lambda t: t[0].area)[0]; cx, cy, ang, L, W = orient(P)
    WL, SL, CP = '#d7d0be', '#4f5a60', '#6f9a86'
    outer = Polygon(P.exterior)
    # blocco a due corti [Certain: footprint 3DBAG 8171 m2, 107 x 88 m]; 4 piani fino alla gronda (17 m) + mansarda (26,6 m)
    r.slab(outer, '#8c867a', 'found')
    solid(r, P, 0, 17.0, WL, 0.1, 'body', WIN, ang=ang)
    solid(r, P.buffer(-1.0), 17.0, 19.5, '#c9c1ac', 0.55, 'body', STO, ang=ang)
    solid(r, P.buffer(-1.8), 19.5, 23.0, SL, 0.62, 'roof', STO, ang=ang)
    solid(r, P.buffer(-4.5), 23.0, 26.6, SL, 0.66, 'roof', STO, ang=ang)
    # ali/avancorpi (parti 3DBAG alte del blocco)
    for Q, h, y in bag(P, 1.0, 0.8):
        if Q.area > 100 and h > 22 and Q.area < 1000: solid(r, Q, 17.0, min(h, 30.0), WL, 0.6, 'body', WIN)
    # torre dell'orologio (3DBAG: 69,9 m): fusto, cella con orologio, lanterna di rame
    tx, ty = 3.0, 76.0; Ft = Fr(tx, ty, ang)
    r.prism(Ft.rect(-4.8, 4.8, -4.2, 4.2), 0, 45.0, WL, WIN, 0.7, 'tower')
    r.prism(Ft.rect(-5.2, 5.2, -4.6, 4.6), 45.0, 47.0, '#c9c1ac', STO, 0.74, 'tower')
    r.prism(Ft.rect(-3.6, 3.6, -3.2, 3.2), 47.0, 58.0, WL, WIN, 0.78, 'tower')
    for k in range(4):
        ds, dt = [(1, 0), (0, 1), (-1, 0), (0, -1)][k]; a_, b_ = Ft.at(ds * 3.7, dt * 3.3); r.cyl(a_, b_, 1.3, 51.0, 52.2, '#f3ecc8', STO, 0.8, 'tower', 10)   # quadranti
    r.hip(Ft.rect(-4.0, 4.0, -3.6, 3.6), 58.0, 8.0, CP, 0.85, 'tower')
    r.cyl(tx, ty, 0.4, 66.0, 70.0, '#d6b24a', STO, 0.95, 'tower', 6)
    save(r, 'stadhuis', (cx, cy), [{'y': 1914.0, 'y1': 1920.5}], '3DBAG parti 1920 (blocco 8171 m2, torre 69,9 m); en.wikipedia Rotterdam City Hall: 1914-1920 (Henri Evers)', 'medium',
         'blocco a due corti con mansarda e torre dell\'orologio; colori pietra chiara/ardesia/rame [Likely]', ang=round(ang, 1))


# ------------------------------------------------------------------ Het Witte Huis (1897-1898)
def witte_huis():
    r = R(); P = osm_poly('w', 54078027); cx, cy, ang, L, W = orient(P); F = Fr(cx, cy, ang)
    WH, RF = '#efe9d6', '#586066'
    # [Certain] 43 m, 12 livelli (OSM), 1897-1898; [Likely] pianta 21 x 21, rivestimento di piastrelle smaltate bianche, tetto a padiglione con torretta
    r.slab(F.rect(-L / 2, L / 2, -W / 2, W / 2), '#a49d8c', 'found')
    nst = 10; zt = 33.0
    for i in range(nst):
        z0, z1 = zt * i / nst, zt * (i + 1) / nst; r.prism(F.rect(-L / 2, L / 2, -W / 2, W / 2), z0, z1, WH, WIN, 0.05 + 0.75 * (i + 1) / nst, 'body', top='#d6cfb8' if i == nst - 1 else None)
        r.prism(F.rect(-L / 2 - 0.35, L / 2 + 0.35, -W / 2 - 0.35, W / 2 + 0.35), z1 - 0.5, z1, '#d6cfb8', STO, 0.05 + 0.75 * (i + 1) / nst, 'body')
    for sx in (-1, 1):
        for sy in (-1, 1):   # torrette d'angolo
            a, b = F.at(sx * (L / 2 - 1.0), sy * (W / 2 - 1.0)); r.cyl(a, b, 1.9, zt, zt + 5.0, WH, STO, 0.82, 'roof', 10); r.cone(a, b, 2.3, 0.2, zt + 5.0, zt + 10.0, RF, STO, 0.86, 'roof', 10)
    r.prism(F.rect(-L / 2 - 0.6, L / 2 + 0.6, -W / 2 - 0.6, W / 2 + 0.6), zt, zt + 1.0, '#d6cfb8', STO, 0.8, 'roof')
    r.hip(F.rect(-L / 2 + 1.5, L / 2 - 1.5, -W / 2 + 1.5, W / 2 - 1.5), zt + 1.0, 7.0, RF, 0.9, 'roof')
    r.cyl(cx, cy, 0.4, zt + 8.0, 43.0, '#d6b24a', STO, 0.97, 'roof', 6)
    save(r, 'witte_huis', (cx, cy), [{'y': 1897.0, 'y1': 1898.6}], 'OSM w54078027 (h 43, 12 livelli, 1897); wikipedia Het Witte Huis: 1898, 43 m, tra i primi grattacieli d\'Europa', 'medium',
         '10 piani rivestiti di piastrelle bianche + 4 torrette d\'angolo e tetto a padiglione; footprint OSM; rivestimento [Likely]', ang=round(ang, 1))


_LAND = None
def clipland(Q, buf=1.0):
    """toglie da Q la parte su acqua (land.json); evita edifici sull'acqua (R16)"""
    global _LAND
    if _LAND is None:
        L = json.load(gzip.open(os.path.join(ROOT, 'data_rotterdam_src/land.json.gz'))); _LAND = [Polygon(q['ext'], q.get('holes', [])).buffer(0) for q in L]
    b = Q.buffer(30)
    lg = unary_union([g for g in _LAND if g.intersects(b)]).buffer(buf)
    return Q.intersection(lg)
def _bag_stack(r, parts, c, f0, f1, grp, top_c='#7d8790', step=14.0, a=WIN, hmax=None):
    hmax = hmax or max(h for _, h, _ in parts)
    for Q, h, y in sorted(parts, key=lambda t: t[1]):
        Q = clipland(Q)
        if Q.is_empty: continue
        n = max(1, int(round(h / step)))
        for i in range(n):
            z0, z1 = h * i / n, h * (i + 1) / n
            solid(r, Q, z0, z1, c, f0 + (f1 - f0) * z1 / hmax, grp, a, top=top_c if i == n - 1 else None)


# ------------------------------------------------------------------ Maastoren (2006-2009)
def maastoren():
    r = R(); P = osm_poly('w', 84465867); cx, cy, ang, L, W = orient(P)
    parts = [t for t in bag(P, 2.0, 0.6) if t[0].area > 20]
    GL = '#46586a'
    r.slab(clipland(P.buffer(0.5)), '#8c8c88', 'found')
    _bag_stack(r, parts, GL, 0.05, 0.95, 'shaft', top_c='#cfd5da', hmax=165.0)
    # mast/antenna cima 165 m [Certain: OSM h 169 con antenna; 165 m al tetto]
    top = max(parts, key=lambda t: t[1])[0]; r.cyl(top.centroid.x, top.centroid.y, 0.6, 158.0, 169.0, '#cfd5da', STO, 0.98, 'mast', 6)
    save(r, 'maastoren', (cx, cy), [{'y': 2006.8, 'y1': 2009.8}], 'OSM w84465867 (h 169, 44 livelli); 3DBAG parti a 105/158/165 m; wikipedia Maastoren: 165 m, 2009', 'medium',
         'torre di vetro a volumi sfalsati (105/158/165 m) da 3DBAG; colori [Guessing]', ang=round(ang, 1))


# ------------------------------------------------------------------ De Rotterdam (OMA, 2009-2013)
def derotterdam():
    r = R(); P = osm_poly('w', 244022370); cx, cy, ang, L, W = orient(P)
    parts = [t for t in bag(P, 2.0, 0.6) if t[0].area > 25]
    GL = '#a9b3ba'
    r.slab(P.buffer(0.5), '#8c8c88', 'found')
    _bag_stack(r, parts, GL, 0.05, 0.95, 'shaft', top_c='#e2e6e9', step=15.0, hmax=152.0)
    # fasce bianche dei solai di collegamento tra le torri (ogni 15 m) sui volumi alti
    for Q, h, y in parts:
        if h > 140 and Q.area > 500:
            for z in range(15, int(h), 15): solid(r, Q.buffer(0.35), z - 0.5, z + 0.3, '#eef0f1', 0.05 + 0.9 * z / 152.0, 'shaft', STO)
    save(r, 'derotterdam', (cx, cy), [{'y': 2009.5, 'y1': 2013.4}], 'OSM w244022370 (h 151,3, 45 livelli, 2013); 3DBAG 3 torri 145-147 m + basamento 28 m', 'medium',
         'tre torri impilate su basamento comune, footprint e altezze reali; sfalsamento verticale tra le torri non modellato [Likely: volumi, Guessing: fasce]', ang=round(ang, 1))


# ------------------------------------------------------------------ Laurenskerk (1449-1525, bombardata 1940, ricostruita 1952-1968)
def laurenskerk():
    r = R(); P = osm_poly('r', 3419078); cx, cy, ang, L, W = orient(P); F = Fr(cx, cy, ang)
    # asse u dal fondo (torre a ovest, u<0) al coro; controllo che la torre sia a u<0
    big = max(bag(P), key=lambda t: t[1] if t[0].area < 400 else 0)[0]
    if F.to_local(big.centroid.x, big.centroid.y)[0] > 0: F = Fr(cx, cy, ang + 180)
    ST, ST2, TL, CU = '#8a7a68', '#7c6d5c', '#9b4f3a', '#6e8279'
    # piano dai dati: pianta OSM (3996 m2), tre quote reali dal 3DBAG (navate laterali 17,5 m, navata 22,5 m, culmine 31,3 m, torre 62,2 m)
    r.slab(P.buffer(0.5), '#9a9488', 'found')
    # fase 1 (1449-1525): corpo = pianta fino a 17,5 m; navata centrale 22,5 m; torre
    solid(r, P, 0, 17.5, ST, 0.1, 'body', WIN, ang=F.a)
    nave = F.rect(-30.0, 36.0, -9.5, 9.5).intersection(P.buffer(1.0)); choir = F.rect(30.0, 47.5, -7.0, 7.0).intersection(P.buffer(1.0))
    solid(r, unary_union([nave, choir]), 17.5, 22.5, ST, 0.5, 'body', WIN, ang=F.a)
    r.prism(F.rect(-47.5, -30.5, -8.0, 6.0), 0, 54.0, ST2, WIN, 0.2, 'tower')            # torre ovest
    r.prism(F.rect(-47.0, -31.0, -7.5, 5.5), 54.0, 56.5, '#9a8a76', STO, 0.45, 'tower')
    for sg, rf in (('roof', TL), ('roof2', CU)):
        fo = 0.55 if sg == 'roof' else 0.15
        # navata: tetto a due falde, cresta a 31,3 m
        r.gable(F, -30.0, 36.0, -10.0, 10.0, 22.5, 8.8, rf, rf, fo, sg, 'u') if False else None
        for (s0, s1) in ((-30.0, 36.0),):
            tm = 0.0
            r.wedge(F.rect(s0, s1, -10.0, tm), 22.5, 22.5, 31.3, F.v, rf, rf, STO, fo, sg); r.wedge(F.rect(s0, s1, tm, 10.0), 22.5, 22.5, 31.3, (-F.v[0], -F.v[1]), rf, rf, STO, fo, sg)
        r.wedge(F.rect(36.0, 47.0, -7.5, 0), 22.5, 22.5, 29.0, F.v, rf, rf, STO, fo + 0.02, sg); r.wedge(F.rect(36.0, 47.0, 0, 7.5), 22.5, 22.5, 29.0, (-F.v[0], -F.v[1]), rf, rf, STO, fo + 0.02, sg)
        # navate laterali: falda unica che sale verso la navata (da 17,5 a 22 m)
        for sgn in (-1, 1):
            a0, a1 = (9.5, 27.0) if sgn > 0 else (-23.5, -9.5)
            seg = F.rect(-44.0, 32.0, a0, a1).intersection(P)
            if not seg.is_empty:
                for q in polys(seg): r.wedge(q, 17.5, 17.5 if sgn > 0 else 22.0, 22.0 if sgn > 0 else 17.5, (-F.v[0] * sgn, -F.v[1] * sgn), rf, rf, STO, fo + 0.01, sg) if False else r.wedge(q, 17.5, 22.0, 17.5, (F.v[0] * sgn, F.v[1] * sgn), rf, rf, STO, fo + 0.01, sg)
        r.hip(F.rect(-47.0, -31.0, -7.5, 5.5), 56.5, 5.7, rf, fo + 0.1, 'troof' if sg == 'roof' else 'tower2')
    save(r, 'laurenskerk', (cx, cy), [
        {'y': 1449.0, 'y1': 1525.0, 'groups': ['found', 'body', 'tower']},
        {'y': 1500.0, 'y1': 1525.0, 'groups': ['roof', 'troof'], 'd': 1940.37},
        {'y': 1952.0, 'y1': 1968.0, 'groups': ['roof2', 'tower2']}],
         'OSM r3419078 (footprint 3996 m2); 3DBAG parti 1640 (quote 17,5/22,5/31,3/62,2 m); nl/en.wikipedia Laurenskerk: 1449-1525, 14 mag 1940 bombardata, ricostruita 1952-1968',
         'medium', 'chiesa gotica a sala: pianta OSM, torre ovest 62 m; fase 2: tetti di rame; 14 mag 1940: i tetti vecchi (roof, troof) spariscono con d=1940.37, mura e torre restano come rovina; ricostruzione 1952-68 con roof2/tower2', ang=round(F.a, 1),
         wiring_d={'roof': 1940.37}, phases_note='mura e torre restano in piedi dopo il 1940 (rovina); roof2/tower2 = tetti di rame 1952-68')



def pick(x, y, tol=25, **k):
    c = bag_near(x, y, tol, **k)
    return max(c, key=lambda t: t[0].area) if c else None


# ------------------------------------------------------------------ Kubuswoningen (Piet Blom, 1977-1984)
def _cube_section(a, t):
    """sezione orizzontale (poligono locale) di un cubo di spigolo a appoggiato su uno spigolo-vertice, a quota t dal vertice basso"""
    import itertools
    V = [(x, y, z) for x in (0, a) for y in (0, a) for z in (0, a)]
    # asse verticale = diagonale (1,1,1)/sqrt3; coordinate: h = (x+y+z)/sqrt3
    E = [(p, q) for p, q in itertools.combinations(V, 2) if sum(abs(p[i] - q[i]) for i in range(3)) == a]
    n3 = math.sqrt(3); pts = []
    for p, q in E:
        hp, hq = sum(p) / n3, sum(q) / n3
        if (hp - t) * (hq - t) < 0 or abs(hp - t) < 1e-9:
            k = (t - hp) / (hq - hp) if hq != hp else 0; P_ = [p[i] + k * (q[i] - p[i]) for i in range(3)]
            # base ortonormale del piano orizzontale
            e1 = (1 / math.sqrt(2), -1 / math.sqrt(2), 0); e2 = (1 / math.sqrt(6), 1 / math.sqrt(6), -2 / math.sqrt(6))
            pts.append((sum(P_[i] * e1[i] for i in range(3)), sum(P_[i] * e2[i] for i in range(3))))
    return MultiPoint(pts).convex_hull if len(pts) > 2 else None
def kubuswoningen():
    r = R(); a = 6.6; hc = a * math.sqrt(3); zb = 7.0; ang0 = 20.0
    spine = [(718, -172), (730, -188), (748, -205), (765, -216), (779, -225), (795, -233)]
    south = [(730, -188), (736, -230), (742, -285)]
    def along(pl, step):
        out = []; 
        for (x0, y0), (x1, y1) in zip(pl, pl[1:]):
            L = math.dist((x0, y0), (x1, y1)); n = max(1, int(L / step))
            for i in range(n): out.append((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, math.degrees(math.atan2(y1 - y0, x1 - x0))))
        out.append((*pl[-1], out[-1][2])); return out
    sites = []
    for x, y, an in along(spine, 12.0):
        for off in (-6.5, 6.5):
            sites.append((x - off * math.sin(math.radians(an)), y + off * math.cos(math.radians(an))))
    for x, y, an in along(south, 12.5)[1:]:
        sites.append((x, y))
    sites = [q for q in sites if not Point(q).within(Point(0, 0).buffer(0))][:40]
    # evita acqua: scarta siti fuori dalla terraferma
    sites = [q for q in sites if not clipland(Point(q).buffer(5.5), 0.5).is_empty and clipland(Point(q).buffer(5.5), 0.5).area > 0.9 * Point(q).buffer(5.5).area]
    r.slab(unary_union([Point(q).buffer(7.5) for q in sites]).buffer(1), '#8f8a80', 'found')
    nsl = 9
    for k, (x, y) in enumerate(sites):
        f0 = 0.05 + 0.9 * k / len(sites); f1 = f0 + 0.9 / len(sites)
        r.prism(Fr(x, y, ang0).ngon(0, 0, 2.7, 6), 0, zb, '#8e8d89', STO, f0, 'pylon')            # pilastro esagonale in cemento
        r.prism(Fr(x, y, ang0).ngon(0, 0, 3.4, 6), zb - 0.8, zb, '#9b9a96', STO, f0, 'pylon')
        for i in range(nsl):
            t0, t1 = hc * i / nsl, hc * (i + 1) / nsl; sec = _cube_section(a, (t0 + t1) / 2)
            if sec is None or sec.is_empty: continue
            sec = affinity.translate(affinity.rotate(sec, ang0, origin=(0, 0)), x - sec.centroid.x * 0 , y)
            cen = sec.centroid; sec = affinity.translate(sec, x - cen.x, y - cen.y)
            top_c = '#4a4a50' if i == nsl - 1 else None
            r.prism(sec, zb + t0, zb + t1, '#dcaa22', WIN if 1 <= i <= nsl - 2 else STO, f0 + (f1 - f0) * (i + 1) / nsl, 'cubes', top=top_c)
    ctr = (sum(q[0] for q in sites) / len(sites), sum(q[1] for q in sites) / len(sites))
    save(r, 'kubuswoningen', (730, -189), [{'y': 1982.0, 'y1': 1984.8}], 'OSM node Kubuswoningen + 3DBAG Overblaak (4845 m2, h 20,4); en.wikipedia Cube houses: Piet Blom, 1977-1984, cubi ruotati di 45 gradi su pilastro esagonale; 38 cubi', 'medium',
         f'{len(sites)} cubi giallo ocra (spigolo 6,6 m, inclinati sul vertice) su pilastri esagonali; ALLINEAMENTO fine sui centri esagonali [Guessing], forma e colore [Certain]', n_cubi=len(sites))


# ------------------------------------------------------------------ Van Nelle Fabriek (1926-1931)
def vannelle():
    r = R(); P = osm_poly('w', 54087035); cx, cy, ang, L, W = orient(P)
    parts = [t for t in bag(P, 2.0, 0.6) if t[0].area > 40]
    GLASS, SLAB = '#8fb2bf', '#eeeeea'
    r.slab(clipland(P.buffer(0.5)), '#8c8c88', 'found')
    parts.sort(key=lambda t: -t[0].area)
    for k, (Q, h, y) in enumerate(parts):
        Q = clipland(Q)
        if Q.is_empty: continue
        f0 = 0.05 + 0.9 * k / len(parts); f1 = f0 + 0.9 / len(parts)
        n = max(1, int(round(h / 4.2)))
        for i in range(n):
            z0, z1 = h * i / n, h * (i + 1) / n
            solid(r, Q, z0, z1 - 0.7, GLASS, f0 + (f1 - f0) * (i + 1) / n, 'glass', GLS, ang=ang)
            solid(r, Q.buffer(0.3), z1 - 0.7, z1, SLAB, f0 + (f1 - f0) * (i + 1) / n, 'glass', STO, top='#9aa3a8' if i == n - 1 else None, ang=ang)
    save(r, 'vannelle', (cx, cy), [{'y': 1926.0, 'y1': 1931.0}], 'OSM w54087035 (14817 m2); 3DBAG parti 9-37 m; en.wikipedia Van Nelle Factory: 1925-1931, Brinkman & Van der Vlugt, facciate continue di vetro/acciaio', 'medium',
         'complesso funzionalista: volumi a facciata continua di vetro con solai bianchi ogni 4,2 m; torri/ponte-trasporto non modellate [Likely: volumi, Guessing: dettagli]', ang=round(ang, 1))


# ------------------------------------------------------------------ Rotterdam Centraal (1957 + 2014)
def centraal():
    r = R()
    hall = pick(-690, 309, 30, y0=2013, y1=2016) or pick(-690, 309, 30)
    con = pick(-655, 196, 25, y0=2013, y1=2016) or pick(-655, 196, 25)
    can = pick(-642, 172, 20)
    mid = pick(-644, 249, 20)
    STEEL, GL, ALU = '#b9c1c7', '#cfdde3', '#a7b0b6'
    cx, cy = -660, 240
    # nuova stazione 2014 (Benthem Crouwel/MVSA/West 8): ala a punta sul fronte
    r.slab(clipland(unary_union([t[0] for t in (hall, con, can, mid) if t]).buffer(1)), '#8c8c88', 'found')
    for item, grp, f0, f1 in ((hall, 'hall', 0.05, 0.5), (mid, 'hall', 0.3, 0.5), (con, 'conc', 0.45, 0.8)):
        if not item: continue
        Q, h, y = item; Q = clipland(Q); c_, d_, an, Lx, Wx = orient(Q); F = Fr(c_, d_, an)
        zw = h * 0.62
        solid(r, Q, 0, zw, GL, f0 + (f1 - f0) * 0.4, grp, GLS, ang=an)
        # copertura a falde (tetto "a volta" a gradini): due falde sul lato corto
        r.wedge(F.rect(-Lx / 2, Lx / 2, -Wx / 2, 0), zw, zw, h, F.v, ALU, ALU, STO, f1, grp + 'roof'); r.wedge(F.rect(-Lx / 2, Lx / 2, 0, Wx / 2), zw, zw, h, (-F.v[0], -F.v[1]), ALU, ALU, STO, f1, grp + 'roof')
    if can:  # ala-pensilina a punta sul fronte, inclinata verso la citta'
        Q, h, y = can; Q = clipland(Q); c_, d_, an, Lx, Wx = orient(Q); F = Fr(c_, d_, an)
        r.wedge(Q, 8.0, 12.0, h, F.v, STEEL, STEEL, STO, 0.9, 'canopy'); solid(r, Q.buffer(-1.5), 0, 8.0, GL, 0.85, 'canopy', GLS, ang=an)
    # vecchia stazione 1957 (Van Ravesteyn/Koomans): atrio basso modernista + torre con scritta
    Fo = Fr(-650, 205, 18)
    r.prism(Fo.rect(-50, 50, -14, 14), 0, 11.0, '#c9c1ae', WIN, 0.2, 'old'); r.prism(Fo.rect(-52, 52, -15, 15), 11.0, 12.0, '#7c7c78', STO, 0.4, 'old')
    r.prism(Fo.rect(-4, 4, -5, 5), 12.0, 31.0, '#c9c1ae', WIN, 0.6, 'old'); r.prism(Fo.rect(-4.5, 4.5, -5.5, 5.5), 31.0, 33.0, '#d33', STO, 0.7, 'old')
    save(r, 'centraal', (cx, cy), [
        {'y': 1954.0, 'y1': 1957.5, 'groups': ['old'], 'd': 2007.0},
        {'y': 2008.5, 'y1': 2014.2, 'groups': ['found', 'hall', 'hallroof', 'conc', 'concroof', 'canopy']}],
         'OSM w469665150/w222027439/w385454277; 3DBAG 2013 (sala 239x114 h 17,9; atrio 84x60 h 22,9; pensilina 90x21 h 23,9); wikipedia Rotterdam Centraal: 1957 (Van Ravesteyn), nuova stazione 2007-2014 (aperta 2014)', 'medium',
         'stazione 2014: sala di vetro con tetto a falde e ala a punta; vecchia stazione 1957 (gruppo old) sparisce con d=2007: forme [Likely], vecchio edificio [Guessing]')


# ------------------------------------------------------------------ Hotel New York (ex Holland America Lijn, 1901-1917)
def hotelnewyork():
    r = R(); it = pick(350, -1985, 25); P, h, y = it; P = clipland(P); cx, cy, ang, L, W = orient(P); F = Fr(cx, cy, ang)
    BR, TL = '#8e4b3a', '#5b4a44'
    r.slab(clipland(P.buffer(0.5)), '#8c8c88', 'found')
    solid(r, P, 0, 15.5, BR, 0.1, 'body', WIN, ang=ang)
    solid(r, P.buffer(0.4), 15.5, 16.4, '#c9b99a', 0.5, 'body', STO, ang=ang)
    r.gable(F, -L / 2, L / 2, -W / 2, W / 2, 16.4, 5.5 if W < 22 else 7.0, BR, TL, 0.6, 'roof', 'u')
    ax, ay = F.at(-L / 2 + 5.0, 0)   # torre d'angolo con lanterna (lato ovest)
    Ft = Fr(ax, ay, ang); r.prism(Ft.rect(-4, 4, -4, 4), 0, 26.0, BR, WIN, 0.8, 'tower'); r.hip(Ft.rect(-4.6, 4.6, -4.6, 4.6), 26.0, 9.0, '#4f6f66', 0.9, 'tower'); r.cyl(ax, ay, 0.3, 35.0, 40.0, '#d6b24a', STO, 0.97, 'tower', 6)
    save(r, 'hotelnewyork', (cx, cy), [{'y': 1901.0, 'y1': 1903.5}], 'OSM n2790953172; 3DBAG (350,-1985) 1939 m2 h 19,9 anno 1900; wikipedia Hotel New York: ex sede Holland America Lijn, 1901-1917 sulla Wilhelminapier', 'low',
         'mattone rosso, tetto a due falde, torre angolare con lanterna; torre e volumi [Guessing] (nessun rilievo trovato)', ang=round(ang, 1))


# ------------------------------------------------------------------ Oude Kerk / Pelgrimvaderskerk, Delfshaven (1417)
def delfshaven():
    r = R(); n = pick(-2083, -1498, 20); t_ = pick(-2101, -1496, 12, minh=18)
    P, h, y = n; cx, cy, ang, L, W = orient(P); F = Fr(cx, cy, ang)
    ST, TL = '#a05a44', '#6a4a40'
    solid(r, P, 0, 9.5, ST, 0.1, 'body', WIN, ang=ang); r.gable(F, -L / 2, L / 2, -W / 2, W / 2, 9.5, h - 9.5, ST, TL, 0.5, 'roof', 'u')
    if t_:
        Q, hh, yy = t_; tc = Q.centroid; Ft = Fr(tc.x, tc.y, ang)
        r.prism(Q, 0, hh - 4.0, ST, WIN, 0.8, 'tower'); r.hip(Q.buffer(0.3), hh - 4.0, 8.0, '#59695f', 0.9, 'tower')
    save(r, 'delfshaven', (cx, cy), [{'y': 1417.0, 'y1': 1425.0}], 'OSM nodo Oude Kerk (Pelgrimvaderskerk); 3DBAG navata h 14,8 / torre 20,9; wikipedia: costruita 1417', 'low',
         'chiesa a navata unica con torre; priorita bassa [Guessing: dettagli]', ang=round(ang, 1))


# ------------------------------------------------------------------ Erasmusbrug (1990-1996)
def _axis(a_, b_):
    return Fr((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2, math.degrees(math.atan2(b_[1] - a_[1], b_[0] - a_[0]))), math.dist(a_, b_)
def _water_u(F, L):
    """intervalli u (dalla fine NO) in cui l'asse e' su acqua"""
    ax = LineString([F.at(-L / 2 - 200, 0), F.at(L / 2 + 200, 0)]); land, w = _land(ax.bounds, 30)
    wat = w.difference(land).intersection(ax.buffer(0.1)); us = []
    for g in polys(wat):
        b = [F.to_local(*q)[0] for q in g.exterior.coords]; us.append((min(b), max(b)))
    return sorted(us, key=lambda t: -(t[1] - t[0]))
def erasmusbrug():
    r = R(); A = (189, -1159); B = (737, -1602); F, L = _axis(A, B)
    # [Certain] asse da way OSM 45664765/45662382; u cresce da nord-ovest (citta') a sud-est (Kop van Zuid)
    wu = _water_u(F, L); w0, w1 = wu[0] if wu else (-140, 140)
    DK, WH, RED = '#bfc3c6', '#f2f2f2', '#d8d8d8'
    ZD, TH, WD = 9.0, 1.8, 30.0
    pu = w0 + 28.0                               # pilone sulla sponda nord
    # impalcato: rampa nord, campata centrale, ponte levatoio sud, rampa sud
    def deck(u0, u1, z0, f0, grp='deck'):
        r.prism(F.rect(u0, u1, -WD / 2, WD / 2), z0, z0 + TH, DK, STO, f0, grp, top='#7a7e82')
    # rampe d'accesso
    r.wedge(F.rect(-L / 2, w0 + 6, -WD / 2, WD / 2), 0, TH, ZD + TH, F.u, DK, '#7a7e82', STO, 0.1, 'deck')
    nseg = 8
    for i in range(nseg):
        u0 = w0 + 6 + (w1 - w0 - 100) * i / nseg; u1 = w0 + 6 + (w1 - w0 - 100) * (i + 1) / nseg
        deck(u0, u1, ZD, 0.15 + 0.35 * (i + 1) / nseg)
    bu0 = w1 - 100 + 0; deck(bu0, w1 - 10, ZD, 0.55)                                    # campata apribile
    r.prism(F.rect(w1 - 10, w1 - 3, -WD / 2, WD / 2), ZD - 6, ZD + TH + 8, '#c9c9c4', STO, 0.55, 'deck')   # torre di contrappeso
    r.wedge(F.rect(w1 - 3, L / 2, -WD / 2, WD / 2), 0, ZD + TH, TH, F.u, DK, '#7a7e82', STO, 0.1, 'deck')
    # pilone: due gambe inclinate all'indietro che si fondono in un unico fuso, bianco 139 m
    for sgn in (-1, 1):
        r.beam((*F.at(pu, sgn * 6.0), 2.0), (*F.at(pu - 12.0, sgn * 1.4), 100.0), 4.0, 4.0, WH, STO, 0.6, 'pylon')
    r.beam((*F.at(pu - 12.0, 0), 98.0), (*F.at(pu - 15.0, 0), 139.0), 3.2, 3.2, WH, STO, 0.7, 'pylon')
    for sgn in (-1, 1):
        r.prism(F.rect(pu - 4, pu + 4, sgn * 6.0 - 2.2, sgn * 6.0 + 2.2), 0, 9.0, '#a6a6a2', STO, 0.2, 'pylon')
    # stralli: ventaglio in avanti sulla campata (dal pilone a quote 70-135) e controstralli indietro
    n = 16
    for k in range(n):
        zt = 139.0 - 4.0 * k; ux = pu - 14.0 + 0.05 * (139 - zt)
        ud = pu + 14.0 + (w1 - 100 - pu - 14.0) * (k + 1) / n
        for sgn in (-1, 1):
            r.beam((*F.at(ux, sgn * 0.8), zt), (*F.at(ud, sgn * 13.0), ZD + TH), 0.45, 0.45, '#e6e6e6', STO, 0.7 + 0.2 * k / n, 'stays')
    for k in range(6):
        zt = 139.0 - 7.0 * k
        for sgn in (-1, 1):
            r.beam((*F.at(pu - 15.0, sgn * 0.8), zt), (*F.at(pu - 15.0 - 60.0 - 12.0 * k, sgn * 13.0), ZD + TH), 0.5, 0.5, '#e6e6e6', STO, 0.7, 'stays')
    save(r, 'erasmusbrug', (F.x, F.y), [{'y': 1990.0, 'y1': 1996.5}], 'OSM ponti.json way 45664765/45662382/315069710 (asse reale); wikipedia Erasmusbrug: 802 m, campata 284 m, pilone 139 m, 1996', 'medium',
         'ponte strallato: pilone bianco inclinato e ventaglio asimmetrico, campata apribile sul lato sud; posizione del pilone dedotta dalla riva [Likely]; water_ok: true nel wiring', ang=round(F.a, 1), water_ok=True, axis_len=round(L, 1))


# ------------------------------------------------------------------ De Hef / Koningshavenbrug (1925-1927)
def hef():
    r = R(); A = (1407, -1041); B = (1258, -897); F, L = _axis(A, B)
    ST, TR, MH = '#9aa0a3', '#8a9094', '#c7c9c5'
    ZD = 11.0; span = 58.0; ut = span / 2 + 3.0          # campata sollevabile e torri
    # approcci a viadotto
    for s_ in (-1, 1):
        u0, u1 = s_ * (ut + 3.0), s_ * L / 2
        r.wedge(F.rect(min(u0, u1), max(u0, u1), -4.5, 4.5), 0, 1.4 if s_ < 0 else ZD + 1.4, ZD + 1.4 if s_ < 0 else 1.4, F.u if s_ < 0 else (-F.u[0], -F.u[1]), ST, '#555', STO, 0.1, 'deck') if False else r.prism(F.rect(min(u0, u1), max(u0, u1), -4.5, 4.5), ZD, ZD + 1.4, ST, STO, 0.1, 'deck', top='#555')
        for u in range(int(abs(u0)) + 6, int(abs(u1)), 18):
            r.prism(F.rect(s_ * u - 1.2, s_ * u + 1.2, -3.5, 3.5), 0, ZD, '#7d8387', STO, 0.1, 'deck')
    # campata di sollevamento: traliccio basso a quota di chiusura
    r.prism(F.rect(-span / 2, span / 2, -4.5, 4.5), ZD, ZD + 1.4, ST, STO, 0.4, 'span', top='#555')
    for sgn in (-1, 1): r.prism(F.rect(-span / 2, span / 2, sgn * 4.5 - 0.3, sgn * 4.5 + 0.3), ZD + 1.4, ZD + 7.0, TR, STO, 0.45, 'span')
    # due torri a quattro gambe (struttura a traliccio) con sala macchine in cima e contrappesi
    for s_ in (-1, 1):
        for du in (-3.2, 3.2):
            for sgn in (-1, 1):
                r.prism(F.rect(s_ * ut + du - 0.9, s_ * ut + du + 0.9, sgn * 5.2 - 0.9, sgn * 5.2 + 0.9), 0, 42.0, TR, STO, 0.1 + 0.3 * (0 if s_ < 0 else 1), 'tower')
        for z in (12.0, 24.0, 36.0, 42.0):
            r.prism(F.rect(s_ * ut - 4.1, s_ * ut + 4.1, -6.1, 6.1), z, z + 0.8, TR, STO, 0.3 + 0.1 * z / 42.0, 'tower')
        for sgn in (-1, 1):   # controventi diagonali
            r.beam((*F.at(s_ * ut - 3.2, sgn * 5.2), 0.0), (*F.at(s_ * ut + 3.2, sgn * 5.2), 36.0), 0.6, 0.6, TR, STO, 0.35, 'tower')
        r.prism(F.rect(s_ * ut - 4.6, s_ * ut + 4.6, -6.6, 6.6), 42.0, 46.5, MH, WIN, 0.45, 'tower', top='#555')
        r.prism(F.rect(s_ * ut - 2.0, s_ * ut + 2.0, -3.5, 3.5), 12.0, 38.0, '#6e7378', STO, 0.4, 'tower')  # contrappeso
    save(r, 'hef', (F.x, F.y), [{'y': 1925.0, 'y1': 1927.6}], 'OSM r6679897 (h 46,5), way 450218390/450218393 (asse 207 m); wikipedia Koningshavenbrug "De Hef": 1927, ponte ferroviaria a sollevamento verticale, dismessa 1993', 'medium',
         'due torri a traliccio (46,5 m) con sala macchine e contrappesi, campata di 58 m a quota chiusa, viadotti d\'accesso; dimensioni di campata [Likely]; water_ok: true nel wiring', ang=round(F.a, 1), water_ok=True)


# ------------------------------------------------------------------ controlli: rendering 2D e acqua
def _col(c):
    return c if isinstance(c, str) and c.startswith('#') else '#999999'
def _land(bb, pad=60):
    L = json.load(gzip.open(os.path.join(ROOT, 'data_rotterdam_src/land.json.gz'))); w = box(bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad)
    return unary_union([Polygon(q['ext'], q.get('holes', [])).buffer(0).intersection(w) for q in L if Polygon(q['ext']).intersects(w)]), w
def _geom(p):
    m, a = p['m'], p['a']
    if m in ('prism', 'wedge', 'hip'): return Polygon(a[0]['p'])
    if m in ('cone', 'cyl'): return Point(a[0], a[1]).buffer(max(a[2], a[3]) if m == 'cone' else a[2], 8)
    if m == 'dome': return Point(a[0], a[1]).buffer(a[2], 8)
    if m == 'beam': return LineString([a[0][:2], a[1][:2]]).buffer(max(a[2], 0.3) / 2, cap_style=2)
def _zr(p):
    m, a = p['m'], p['a']
    if m == 'prism': return a[1], a[2]
    if m == 'wedge': return a[1], max(a[2], a[3])
    if m == 'hip': return a[1], a[1] + a[2]
    if m == 'cone': return a[4], a[5]
    if m == 'cyl': return a[3], a[4]
    if m == 'dome': return a[3], a[3] + a[4]
    return min(a[0][2], a[1][2]), max(a[0][2], a[1][2])
def check(name, water_ok=False):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP
    d = json.load(open(M + name + '.json')); pr = d['prims']; gs = [(_geom(p), p) for p in pr]
    allg = unary_union([g for g, _ in gs if g is not None]); bb = allg.bounds; land, w = _land(bb)
    water = w.difference(land); ov = 0.0 if water_ok else allg.intersection(water).area
    os.makedirs(M + '_check', exist_ok=True)
    fig, axs = plt.subplots(1, 3, figsize=(21, 7)); ax = axs[0]; ax.set_facecolor('#9ccbe6')
    for g in polys(land): ax.add_patch(MP(list(g.exterior.coords), fc='#f1eed9', ec='#777', lw=.5))
    for g, p in sorted(gs, key=lambda t: _zr(t[1])[1]):
        if g is None: continue
        z = _zr(p[1] if False else p)[1]; c = p['a'][3] if p['m'] in ('prism',) else None
        col = _col({'prism': p['a'][3], 'wedge': p['a'][5], 'hip': p['a'][3], 'cone': p['a'][6], 'cyl': p['a'][5], 'dome': p['a'][5], 'beam': p['a'][4]}[p['m']])
        for q in polys(g): ax.add_patch(MP(list(q.exterior.coords), fc=col, ec='k', lw=.15, alpha=.9))
    ax.set_xlim(bb[0] - 40, bb[2] + 40); ax.set_ylim(bb[1] - 40, bb[3] + 40); ax.set_aspect('equal'); ax.set_title(f"{name} top  h={d['height_m']} m  acqua={ov:.0f} m2")
    for k, (axn, lab) in enumerate((('x', 'est'), ('y', 'nord')), start=1):
        a2 = axs[k]; a2.set_facecolor('#e6eef5')
        for g, p in sorted(gs, key=lambda t: _zr(t[1])[0]):
            z0, z1 = _zr(p); b = g.bounds; lo, hi = (b[0], b[2]) if axn == 'x' else (b[1], b[3])
            col = _col({'prism': p['a'][3], 'wedge': p['a'][5], 'hip': p['a'][3], 'cone': p['a'][6], 'cyl': p['a'][5], 'dome': p['a'][5], 'beam': p['a'][4]}[p['m']])
            if p['m'] == 'cone': rr = (p['a'][2], p['a'][3]); cc = (p['a'][0] if axn == 'x' else p['a'][1]); a2.add_patch(MP([(cc - rr[0], z0), (cc + rr[0], z0), (cc + rr[1], z1), (cc - rr[1], z1)], fc=col, ec='k', lw=.1))
            elif p['m'] == 'beam': a2.plot([p['a'][0][0 if axn == 'x' else 1], p['a'][1][0 if axn == 'x' else 1]], [p['a'][0][2], p['a'][1][2]], color=col, lw=max(.5, p['a'][2] * .6))
            else: a2.add_patch(MP([(lo, z0), (hi, z0), (hi, z1), (lo, z1)], fc=col, ec='k', lw=.1, alpha=.85))
        a2.set_xlim(bb[0] - 20 if axn == 'x' else bb[1] - 20, bb[2] + 20 if axn == 'x' else bb[3] + 20); a2.set_ylim(0, d['height_m'] * 1.05); a2.set_aspect('equal'); a2.set_title(f'vista da sud ({lab})' if axn == 'x' else 'vista da ovest (nord)')
    fig.savefig(M + '_check/' + name + '.png', dpi=60, bbox_inches='tight'); plt.close(fig)
    print(f'  check {name}: acqua {ov:.0f} m2 -> _check/{name}.png')
    return ov


ALL = ['markthal', 'euromast', 'erasmusbrug', 'hef', 'kubuswoningen', 'derotterdam', 'maastoren', 'vannelle', 'stadhuis', 'laurenskerk', 'centraal', 'witte_huis', 'hotelnewyork', 'delfshaven']
if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    for n in (args or ALL):
        globals()[n]()
        if '--check' in sys.argv: check(n, water_ok=n in ('erasmusbrug', 'hef'))
