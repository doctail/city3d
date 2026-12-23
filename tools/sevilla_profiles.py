"""Monumenti di Siviglia (profile_stack con 'prims').
Uso (radice repo):  python tools/sevilla_profiles.py [nome ...] [--wire]
  -> cities/sevilla/models/<nome>.json ; --wire aggiorna la sezione landmarks di cities/sevilla/story.json (idempotente).
Coordinate: metri locali, origine = (lat0, lon0) della story, x est, y nord. 'f' = frazione 0..1 dentro la fase.
Dati reali: data_sevilla_src/buildings.json.gz (impronte del Catasto), osm_export.geojson.gz (ponti, ria, mura).
Misure e affidabilita' in cities/sevilla/MONUMENTI.md."""
import json, math, os, sys, gzip
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prim_kit import R, Fr, circ, STO
from shapely.geometry import Polygon, Point, LineString, box, shape
from shapely.ops import unary_union

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
M = os.path.join(ROOT, 'cities/sevilla/models') + '/'
STORY = os.path.join(ROOT, 'cities/sevilla/story.json')
os.makedirs(M, exist_ok=True)
_C = json.load(open(STORY))['city']
LAT0, LON0 = _C['lat0'], _C['lon0']
KX, KY = math.cos(math.radians(LAT0)) * 111320, 110540
WIN, GLS = 1.0, 0.5


def xy(la, lo): return ((lo - LON0) * KX, (la - LAT0) * KY)
def ll(x, y): return [round(LAT0 + y / KY, 6), round(LON0 + x / KX, 6)]


_B = _F = None
def cad(x, y, minarea=50):
    """impronta del Catasto (la piu' grande >= minarea) che contiene o quasi (x, y)"""
    global _B
    if _B is None: _B = json.load(gzip.open(os.path.join(ROOT, 'data_sevilla_src/buildings.json.gz')))
    best = None
    for b in _B:
        r = b['r']
        if abs(r[0][0] - x) > 400 or abs(r[0][1] - y) > 400: continue
        g = Polygon(r).buffer(0)
        if g.area >= minarea and g.distance(Point(x, y)) < 8 and (best is None or g.area > best.area): best = g
    if best is None: raise SystemExit(f'nessuna impronta a {x},{y}')
    return best


def osm(pred):
    global _F
    if _F is None: _F = json.load(gzip.open(os.path.join(ROOT, 'data_sevilla_src/osm_export.geojson.gz')))['features']
    out = []
    for f in _F:
        g = shape(f['geometry'])
        if g.geom_type not in ('Polygon', 'MultiPolygon'): continue
        for q in polys(g):
            p = Polygon([xy(la, lo) for lo, la in q.exterior.coords]).buffer(0)
            if pred(f['properties'], p): out.append(p)
    return out


def polys(g):
    if g is None or g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [q for gg in getattr(g, 'geoms', []) for q in polys(gg)]


def solid(r, g, z0, z1, c, f, grp, a=STO, top=None):
    for p in polys(g):
        if p.area < 0.3: continue
        if p.interiors:   # niente buchi: si taglia in due a meta'
            b = p.bounds; xm = p.interiors[0].centroid.x
            for q in (p.intersection(box(b[0] - 1, b[1] - 1, xm, b[3] + 1)), p.intersection(box(xm, b[1] - 1, b[2] + 1, b[3] + 1))):
                solid(r, q, z0, z1, c, f, grp, a, top)
        else: r.prism(p, z0, z1, c, a, f, grp, top=top)


def arch(F, s, t, w, z, h, ds, dt, depth=0.35):
    """finestra ad arco (pezzi: rettangolo + semicerchio a gradini) su una faccia di normale (ds, dt)"""
    out = []
    for dz0, dz1, k in ((0, h - w / 2, 1.0), (h - w / 2, h - w * 0.2, 0.82), (h - w * 0.2, h, 0.45)):
        hw = w * k / 2
        a, b = abs(dt) * hw + abs(ds) * depth, abs(ds) * hw + abs(dt) * depth
        out.append((F.rect(s - a, s + a, t - b, t + b), z + dz0, z + dz1))
    return out
FACES = ((1, 0), (0, 1), (-1, 0), (0, -1))
def arches_face(r, F, s0, t0, half, k, offs, w, z, h, c, f, grp, depth=0.3):
    ds, dt = FACES[k]
    for o in offs:
        for q, z0, z1 in arch(F, s0 + ds * half - dt * o, t0 + dt * half + ds * o, w, z, h, ds, dt, depth):
            r.prism(q, z0, z1, c, STO, f, grp)


def save(r, name, at, phases, src, conf, note, **k):
    r.save(M + name + '.json', at=ll(*at), at_xy=[round(at[0], 1), round(at[1], 1)], phases=phases, src=src, conf=conf, note=note, **k)


def ball(r, x, y, rad, zc, c, f, grp):
    r.cone(x, y, rad * 0.35, rad, zc - rad, zc, c, STO, f, grp, 10); r.dome(x, y, rad, zc, rad, c, STO, f, grp)


# ------------------------------------------------------------------ Giralda: minareto 1184-1198, campanario 1558-1568
GIR = (-12.2, -0.3); ANG = 5.57   # asse dall'incavo della torre nel Catasto della Cattedrale
def giralda():
    r = R(); F = Fr(*GIR, ANG); x, y = GIR
    BR, BR2, BRL, ST, WH, DK, GD, TL = '#c98a5c', '#b9774d', '#dfb083', '#e8d6b0', '#f2e9d4', '#4a3428', '#e0aa3e', '#c0583a'
    def sq(h): return F.rect(-h, h, -h, h)
    r.prism(sq(7.8), 0, 0.8, '#b8a684', STO, 0.0, 'found')
    # fusto almohade: 13,6 m di lato, 50,51 m
    n = 8
    for i in range(n):
        r.prism(sq(6.8), 50.5 * i / n, 50.5 * (i + 1) / n, BR, STO, 0.05 + 0.75 * (i + 1) / n, 'shaft', top=BR2)
    for k in range(4):
        ds, dt = FACES[k]
        for o in (-4.3, 4.3):   # pannelli a rombi (sebka)
            cs, ct = ds * 6.8 - dt * o, dt * 6.8 + ds * o
            r.prism(F.rect(cs - abs(dt) * 1.7 - abs(ds) * 0.15, cs + abs(dt) * 1.7 + abs(ds) * 0.15, ct - abs(ds) * 1.7 - abs(dt) * 0.15, ct + abs(ds) * 1.7 + abs(dt) * 0.15), 22, 47.5, BRL, STO, 0.82, 'shaft')
            for z in (25, 29.5, 34, 38.5, 43):
                arches_face(r, F, 0, 0, 6.95, k, (o,), 1.3, z, 2.6, BR2, 0.83, 'shaft', 0.12)
        for j, z in enumerate((8, 17, 26, 35, 44)):   # bifore al centro di ogni faccia
            arches_face(r, F, 0, 0, 6.85, k, (0,), 2.0, z, 3.6, WH, 0.84, 'shaft', 0.22)
            arches_face(r, F, 0, 0, 6.95, k, (-0.45, 0.45), 0.65, z + 0.2, 2.6, DK, 0.85, 'shaft', 0.22)
    r.prism(sq(7.15), 49.6, 50.6, WH, STO, 0.86, 'shaft')
    for k in range(4):
        ds, dt = FACES[k]
        for o in range(-5, 6, 2):
            r.prism(F.rect(ds * 6.7 - dt * o - 0.45, ds * 6.7 - dt * o + 0.45, dt * 6.7 + ds * o - 0.45, dt * 6.7 + ds * o + 0.45), 50.6, 51.9, ST, STO, 0.87, 'almo')
    # secondo corpo almohade (6,83 m x 14,39 m), sostituito nel 1558
    r.prism(sq(3.42), 50.5, 63.9, BRL, STO, 0.9, 'almo', top=BR2)
    for k in range(4): arches_face(r, F, 0, 0, 3.45, k, (0,), 2.2, 53, 7.5, BR2, 0.92, 'almo', 0.2)
    r.prism(sq(3.75), 63.9, 64.9, WH, STO, 0.94, 'almo')
    # yamur con 4 sfere dorate (cadute nel 1356)
    r.cyl(x, y, 0.3, 64.9, 73.5, '#5a5048', STO, 0.96, 'yamur', 6)
    for rad, z in ((1.7, 66.6), (1.3, 69.3), (0.95, 71.4), (0.65, 73.0)): ball(r, x, y, rad, z, GD, 0.98, 'yamur')
    # croce e campana (1400)
    r.cone(x, y, 1.1, 0.5, 65.6, 67.6, '#6d5a3a', STO, 0.5, 'cross', 10)
    r.beam(F.rect(-0.01, 0.01, -0.01, 0.01).centroid.coords[0] + (64.9,), (x, y, 71.5), 0.35, 0.35, '#5a5048', STO, 0.6, 'cross')
    a0, a1 = F.at(-1.3, 0), F.at(1.3, 0); r.beam((*a0, 70.0), (*a1, 70.0), 0.35, 0.35, '#5a5048', STO, 0.7, 'cross')
    # punto in cima (tiene l'etichetta sopra il campanario, che sta in un modello a parte)
    r.cyl(x, y, 0.06, 94.4, 94.7, '#8f7a3d', STO, 0.5, 'pin', 4)
    main = r.prims; r = R()
    # campanario di Hernan Ruiz: cella campanaria (terrazza delle azucenas a 65,3 m)
    r.prism(sq(7.0), 50.5, 52.0, ST, STO, 0.02, 'ren')
    r.prism(sq(6.5), 52.0, 62.5, WH, STO, 0.1, 'ren')
    for k in range(4):
        arches_face(r, F, 0, 0, 6.55, k, (0,), 3.6, 52.6, 8.2, DK, 0.12, 'ren', 0.2)
        arches_face(r, F, 0, 0, 6.55, k, (-4.1, 4.1), 1.9, 52.6, 6.0, DK, 0.13, 'ren', 0.2)
    r.prism(sq(7.1), 62.5, 63.6, ST, STO, 0.2, 'ren', top=TL)
    r.prism(sq(6.7), 63.6, 65.3, WH, STO, 0.24, 'ren')
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = F.at(sx * 6.2, sy * 6.2)
            r.cyl(px, py, 0.35, 65.3, 66.6, ST, STO, 0.28, 'ren', 8); ball(r, px, py, 0.7, 67.1, '#7a9a72', 0.29, 'ren')
    # corpo dell'orologio (6,8 m, fino a 74,4)
    r.prism(sq(3.5), 65.3, 73.2, ST, STO, 0.35, 'ren'); r.prism(sq(4.1), 73.2, 74.4, WH, STO, 0.4, 'ren')
    for k in range(4):
        arches_face(r, F, 0, 0, 3.55, k, (0,), 2.6, 66.5, 5.2, TL, 0.37, 'ren', 0.15)
        ds, dt = FACES[k]; a_, b_ = F.at(ds * 3.7, dt * 3.7)
        r.cyl(a_, b_, 0.8, 71.0, 72.6, '#f7f1dc', STO, 0.38, 'ren', 10)
    # corpo delle stelle
    r.prism(sq(2.9), 74.4, 77.8, WH, STO, 0.46, 'ren'); r.prism(sq(3.25), 77.8, 78.4, ST, STO, 0.48, 'ren')
    for k in range(4): arches_face(r, F, 0, 0, 2.95, k, (0,), 1.8, 74.6, 3.0, DK, 0.47, 'ren', 0.15)
    # carambolas (tondo 4,5 m, fino a 81) e penacho con cupola (fino a 87)
    r.cyl(x, y, 2.25, 78.4, 81.0, WH, STO, 0.56, 'ren', 16)
    for k in range(8):
        a = math.tau * k / 8
        r.cyl(x + 2.25 * math.cos(a), y + 2.25 * math.sin(a), 0.4, 78.8, 80.4, DK, STO, 0.58, 'ren', 6)
    r.cyl(x, y, 2.5, 81.0, 81.5, ST, STO, 0.62, 'ren', 16)
    r.cyl(x, y, 1.7, 81.5, 83.8, WH, STO, 0.68, 'ren', 16)
    r.dome(x, y, 1.9, 83.8, 3.2, ST, STO, 0.74, 'ren')
    ball(r, x, y, 0.75, 87.6, '#8a7a45', 0.82, 'ren')
    # Giraldillo (banderuola di bronzo, statua): 4 m, cima 94,7
    r.cone(x, y, 0.75, 0.35, 88.3, 91.2, '#8f7a3d', STO, 0.9, 'ren', 8)
    r.cyl(x, y, 0.35, 91.2, 92.4, '#8f7a3d', STO, 0.92, 'ren', 8)
    ball(r, x, y, 0.4, 92.8, '#8f7a3d', 0.93, 'ren')
    r.prism(F.rect(0.4, 2.2, -0.15, 0.15), 90.6, 92.4, '#a58a42', STO, 0.95, 'ren')   # vessillo
    r.cyl(*F.at(-0.9, 0), 0.18, 90.6, 94.4, '#a58a42', STO, 0.97, 'ren', 6)            # palma
    save(r, 'giralda_belfry', GIR, [{'y': 1558, 'y1': 1568}], ['S3', 'S4'], 'medium',
         'Campanario rinascimentale di Hernan Ruiz (1558-1568), 50,5 -> 94,7 m.', clear_poly=F.rect(-7.5, 7.5, -7.5, 7.5))
    r = R(); r.prims = main
    save(r, 'giralda', GIR, [
        {'y': 1184, 'y1': 1198, 'groups': ['found', 'shaft']}, {'y': 1196, 'y1': 1198, 'groups': ['almo'], 'd': 1558},
        {'y': 1197, 'y1': 1198, 'groups': ['yamur'], 'd': 1356}, {'y': 1400, 'y1': 1401, 'groups': ['cross'], 'd': 1558},
        {'y': 1568, 'y1': 1568.01, 'groups': ['pin']}], ['S3', 'S4'], 'medium',
        'Minareto 1184-1198 (13,6 x 50,51 m + corpo 6,83 x 14,39 m, sfere), sfere cadute 1356, croce e campana 1400, campanario 1558-1568, cima 94,7 m (es.wikipedia Giralda).')


# ------------------------------------------------------------------ Grande Moschea (1182-1198) e Cattedrale (1402-1506)
CATH_AT = (-60.0, -44.0)
def _cath_site():
    C = cad(-60, -44, 10000); F = Fr(*GIR, ANG)
    hall = C.intersection(F.rect(-300, 300, -300, 6.5)); court = C.intersection(F.rect(-300, 300, 6.5, 300))
    loc = [F.to_local(*p) for p in max(polys(hall), key=lambda q: q.area).exterior.coords]
    return C, F, hall, court, loc


def _patio(r, F, court, grp, f):
    """sahn / Patio de los Naranjos: pavimento, muro merlato, porta a nord (Perdon), filari di aranci"""
    W1, TP = '#d6bd8e', '#b5764c'
    court = max(polys(court.buffer(-0.2)), key=lambda q: q.area)
    solid(r, court, 0, 0.35, '#c9b08a', f, grp, top='#d9c6a2')
    inner = court.buffer(-7.0, join_style=2)
    solid(r, court.difference(inner), 0.35, 8.5, W1, f, grp, top=TP)
    s0, t0, s1, t1 = Polygon([F.to_local(*p) for p in court.exterior.coords]).bounds
    sm = (s0 + s1) / 2
    for k in range(int((s1 - s0) // 4)):   # merli sul muro nord
        s = s0 + 2 + 4 * k; r.prism(F.rect(s - 0.8, s + 0.8, t1 - 1.6, t1 - 0.6), 8.5, 9.8, W1, STO, f, grp)
    r.prism(F.rect(sm - 7, sm + 7, t1 - 6, t1 + 0.6), 0, 15.0, '#e0c99c', STO, f, grp, top=TP)   # Puerta del Perdon
    for q, z0, z1 in arch(F, sm, t1 + 0.6, 6.0, 0.3, 11.0, 0, 1, 0.4): r.prism(q, z0, z1, '#5a3d28', STO, f, grp)
    free = inner.buffer(-2.5)
    t = t0 + 10
    while t < t1 - 8:
        s = s0 + 10
        while s < s1 - 6:
            p = F.at(s, t)
            if free.contains(Point(p)):
                r.cyl(*p, 0.35, 0.35, 2.2, '#5a4632', STO, f, grp, 5); r.dome(*p, 2.3, 1.9, 2.8, '#4d7030', STO, f, grp)
            s += 6.6
        t += 6.6
    r.cyl(*F.at(sm, (t0 + t1) / 2), 2.6, 0.35, 1.1, '#e6ddca', STO, f, grp, 14)


def great_mosque():
    r = R(); C, F, hall, court, loc = _cath_site()
    s0, s1 = min(p[0] for p in loc), max(p[0] for p in loc)
    _patio(r, F, court, 'court', 0.0)
    W1, RF, DK = '#d6bd8e', '#b5683f', '#5a3d28'
    n = 17; dw = (s1 - s0) / n   # 17 navate parallele nord-sud, ognuna col suo tetto a due falde di coppi
    for i in range(n):
        a, b = s0 + dw * i, s0 + dw * (i + 1)
        f = 0.95 - 0.6 * i / n   # l'ovest ha f alta: la demolizione (top-down) parte da ovest, come il cantiere gotico
        for q in polys(hall.intersection(F.rect(a, b, -300, 6.5))):
            if q.area < 30: continue
            solid(r, q, 0, 10.5, W1, f, f'hall', top=RF)
            _, t0, _, t1 = Polygon([F.to_local(*p) for p in q.exterior.coords]).bounds
            hh = 4.2 if i == n // 2 else 2.8
            r.gable(F, a + 0.25, b - 0.25, t0 + 0.3, t1 - 0.3, 10.5, hh, W1, RF, f, 'hall', 'v')
            for tt, sg in ((t0 + 0.3, -1), (t1 - 0.3, 1)):
                for qq, z0, z1 in arch(F, (a + b) / 2, tt, 2.6, 0.2, 5.5, 0, sg, 0.5): r.prism(qq, z0, z1, DK, STO, f, 'hall')
    save(r, 'great_mosque', CATH_AT, [{'y': 1182, 'y1': 1198}], ['S4'], 'medium',
         'Moschea almohade: sala a 17 navate (tetti a due falde) e sahn a nord con aranci, sull\'impronta catastale della Cattedrale; altezze [Guessing].', clear_poly=C)


def cathedral():
    r = R(); C, F, hall, court, loc = _cath_site()
    s0, s1 = min(p[0] for p in loc), max(p[0] for p in loc); t0, t1 = min(p[1] for p in loc), max(p[1] for p in loc)
    W1, W2, W3, RF, DK, GL = '#dccb9f', '#cdbb8e', '#e8d9b0', '#b9ab88', '#4a3a2a', '#56708a'
    a, b = s0 + 12, s0 + 128                     # corpo di 116 m
    tm = -52.0; hw = 38.0                        # 76 m di larghezza
    core = F.rect(a, b, tm - hw, tm + hw)
    def ff(s): return 0.08 + 0.78 * min(1.0, max(0.0, (s - s0) / (s1 - s0)))
    n = 10; dw = (b - a) / n
    for q in polys(hall):
        r.prism(q, 0, 0.6, '#b8a684', STO, 0.0, 'main')
    for i in range(n):
        u, v = a + dw * i, a + dw * (i + 1); um = (u + v) / 2; f = ff(um)
        # cappelle perimetrali (17 m), navate laterali (26 m), navata maggiore (36 m)
        for sg in (-1, 1):
            r.prism(F.rect(u, v, *sorted((tm + sg * 29, tm + sg * hw))), 0.6, 17.0, W1, STO, f - 0.05, 'main', top=RF)
            r.prism(F.rect(u, v, *sorted((tm + sg * 8.5, tm + sg * 29))), 0.6, 25.0, W2, STO, f, 'main', top=RF)
            r.gable(F, u, v, *sorted((tm + sg * 8.5, tm + sg * 29)), 25.0, 2.2, W2, RF, f + 0.02, 'main', 'u')
        r.prism(F.rect(u, v, tm - 8.5, tm + 8.5), 0.6, 34.0, W1, STO, f + 0.03, 'main', top=RF)
        r.gable(F, u, v, tm - 8.5, tm + 8.5, 34.0, 3.0, W1, RF, f + 0.05, 'main', 'u')
        for sg in (-1, 1):
            for k in (-1, 1):   # finestre del claristorio e delle navate
                for q, z0, z1 in arch(F, um + k * 2.6, tm + sg * 8.55, 2.4, 27.0, 5.5, 0, sg, 0.3): r.prism(q, z0, z1, GL, STO, f + 0.05, 'main')
            for q, z0, z1 in arch(F, um, tm + sg * hw, 3.0, 6.0, 8.0, 0, sg, 0.3): r.prism(q, z0, z1, DK, STO, f, 'main')
    for i in range(n + 1):   # contrafforti con pinnacoli e archi rampanti
        u = a + dw * i; f = min(0.95, ff(u) + 0.06)
        for sg in (-1, 1):
            for tt, top in ((hw + 0.6, 22.0), (29.0, 30.0)):
                t = tm + sg * tt
                r.prism(F.rect(u - 0.9, u + 0.9, t - 1.1, t + 1.1), 0.6, top, W3, STO, f, 'main')
                p = F.at(u, t); r.cone(*p, 1.1, 0.05, top, top + 6.0, W3, STO, f, 'main', 4)
            r.beam((*F.at(u, tm + sg * hw), 20.0), (*F.at(u, tm + sg * 29), 26.5), 0.9, 1.3, W3, STO, f, 'main')
            r.beam((*F.at(u, tm + sg * 29), 27.0), (*F.at(u, tm + sg * 8.5), 33.0), 0.9, 1.3, W3, STO, f, 'main')
            r.cone(*F.at(u, tm + sg * 8.5), 0.7, 0.05, 34.0, 39.5, W3, STO, f, 'main', 4)
    # transetto
    uc = a + dw * 5
    r.prism(F.rect(uc - 8.5, uc + 8.5, tm - hw - 1.0, tm + hw + 1.0), 0.6, 34.4, W1, STO, ff(uc) + 0.05, 'main', top=RF)
    r.gable(F, uc - 8.5, uc + 8.5, tm - hw - 1.0, tm + hw + 1.0, 34.4, 3.0, W1, RF, ff(uc) + 0.07, 'main', 'v')
    for sg in (-1, 1):   # portali del transetto e rosoni
        t = tm + sg * (hw + 1.0)
        for q, z0, z1 in arch(F, uc, t, 7.0, 0.6, 13.0, 0, sg, 0.5): r.prism(q, z0, z1, DK, STO, ff(uc) + 0.1, 'main')
        for w_, z_ in ((3.0, 23.0), (4.8, 24.2), (3.0, 27.8)): r.prism(F.rect(uc - w_ / 2, uc + w_ / 2, t - 0.4, t + 0.4), z_, z_ + 1.4, GL, STO, ff(uc) + 0.1, 'main')
        for du in (-9.5, 9.5):
            r.prism(F.rect(uc + du - 1.3, uc + du + 1.3, t - 2, t + 0.6), 0.6, 38.0, W3, STO, ff(uc) + 0.08, 'main')
            r.cone(*F.at(uc + du, t - 0.7), 1.6, 0.05, 38.0, 45.0, W3, STO, ff(uc) + 0.09, 'main', 4)
    # facciata ovest: tre portali gotici, rosone, frontone
    for t_, w_, h_ in ((tm, 8.0, 15.0), (tm - 22, 5.0, 10.0), (tm + 22, 5.0, 10.0)):
        for g_, c_, dp in ((2.4, W3, 0.5), (0.0, DK, 0.8)):
            for q, z0, z1 in arch(F, a, t_, w_ + g_, 0.6, h_ + g_, -1, 0, dp): r.prism(q, z0, z1, c_, STO, 0.16, 'main')
    for w_, z_ in ((3.6, 22.0), (6.0, 23.5), (6.0, 25.0), (3.6, 26.5)): r.prism(F.rect(a - 0.5, a + 0.5, tm - w_ / 2, tm + w_ / 2), z_, z_ + 1.5, GL, STO, 0.18, 'main')
    for sg in (-1, 1):
        r.prism(F.rect(a - 1, a + 2, tm + sg * 8.5 - 1.4, tm + sg * 8.5 + 1.4), 0.6, 38.0, W3, STO, 0.2, 'main')
        r.cone(*F.at(a + 0.5, tm + sg * 8.5), 1.7, 0.05, 38.0, 46.0, W3, STO, 0.21, 'main', 4)
    # annessi sul resto dell'impronta (sagrestie, sala capitolare)
    rest = hall.difference(core.buffer(0.6, join_style=2))
    for q in polys(rest.buffer(-0.3, join_style=2)):
        if q.area < 25: continue
        f = ff(q.centroid.x * 1.0 if False else F.to_local(*q.centroid.coords[0])[0])
        solid(r, q, 0.6, 14.0 if q.area < 500 else 16.0, W2, min(0.95, f + 0.04), 'main', top=RF)
    # Cimborrio del transetto (rifatto, finito 1519)
    p = F.at(uc, tm)
    r.prism(F.ngon(uc, tm, 11.5, 8, 22.5), 34.0, 43.0, W3, STO, 0.2, 'crossing', top=RF)
    for k in range(8):
        an = math.tau * (k + 0.5) / 8 + math.radians(ANG + 22.5)
        r.cyl(p[0] + 10.9 * math.cos(an), p[1] + 10.9 * math.sin(an), 1.1, 36.5, 41.0, GL, STO, 0.4, 'crossing', 6)
        r.cone(p[0] + 11.5 * math.cos(an - math.tau / 16), p[1] + 11.5 * math.sin(an - math.tau / 16), 1.0, 0.05, 43.0, 49.0, W3, STO, 0.6, 'crossing', 4)
    r.cone(*p, 9.5, 2.0, 43.0, 47.5, RF, STO, 0.7, 'crossing', 8)
    r.cyl(*p, 1.8, 47.5, 51.0, W3, STO, 0.85, 'crossing', 8); r.cone(*p, 1.9, 0.05, 51.0, 55.0, W3, STO, 0.95, 'crossing', 8)
    # Capilla Real (abside est, 1551-1575): volume semicircolare con cupola
    cs = b + 1.0
    apse = F.rect(cs, cs + 12, tm - 13, tm + 13).union(Point(F.at(cs + 12, tm)).buffer(10, 16))
    solid(r, apse, 0.6, 24.0, W3, 0.2, 'royal', top=RF)
    q = F.at(cs + 9, tm)
    r.cyl(*q, 9.5, 24.0, 29.0, W1, STO, 0.45, 'royal', 16); r.dome(*q, 9.5, 29.0, 9.0, '#c8b58a', STO, 0.65, 'royal')
    r.cyl(*q, 2.0, 37.6, 41.5, W3, STO, 0.85, 'royal', 8); r.dome(*q, 2.2, 41.5, 2.2, RF, STO, 0.95, 'royal')
    _patio(r, F, court, 'patio', 0.0)
    save(r, 'cathedral', CATH_AT, [{'y': 1402, 'y1': 1506}, {'y': 1434, 'y1': 1434.6, 'groups': ['patio']},
                                   {'y': 1513, 'y1': 1519, 'groups': ['crossing']}, {'y': 1551, 'y1': 1575, 'groups': ['royal']}],
         ['S4', 'S1'], 'medium', 'Gotico a 5 navate 116 x 76 m con archi rampanti, cimborrio (1513-1519), Capilla Real 1551-1575 (es.wikipedia), Patio de los Naranjos; altezze 25/34-37 m [Likely].', clear_poly=C)


# ------------------------------------------------------------------ Torre del Oro
def torre_del_oro():
    r = R(); P = cad(-344, -418, 100); x, y = P.centroid.coords[0]
    S, S2, S3, DK, TL = '#d9b77c', '#e3c68f', '#ecd9ac', '#5a4230', '#e0aa3e'
    def poly(rad): return Polygon([(x + rad * math.cos(math.tau * k / 12), y + rad * math.sin(math.tau * k / 12)) for k in range(12)])
    def merl(rad, z, f, g, w):
        for k in range(12):
            for t in (0.2, 0.5, 0.8):
                a0, a1 = math.tau * k / 12, math.tau * (k + 1) / 12
                px = x + rad * ((1 - t) * math.cos(a0) + t * math.cos(a1)); py = y + rad * ((1 - t) * math.sin(a0) + t * math.sin(a1))
                r.prism(circ(px, py, w, 4), z, z + 1.4, S2, STO, f, g)
    def holes(rad, z, h, w, f, g, c=DK):
        for k in range(12):
            a = math.tau * (k + 0.5) / 12; d = rad * math.cos(math.pi / 12)
            F = Fr(x + d * math.cos(a), y + d * math.sin(a), math.degrees(a))
            r.prism(F.rect(-0.2, 0.2, -w / 2, w / 2), z, z + h, c, STO, f, g); r.cone(x + d * math.cos(a), y + d * math.sin(a), w / 2, 0.05, z + h, z + h + w * 0.6, c, STO, f, g, 4)
    r.prism(poly(8.3), 0, 1.0, '#b39f7c', STO, 0.0, 'b1')
    for i in range(4): r.prism(poly(7.6), 1.0 + 19.0 * i / 4, 1.0 + 19.0 * (i + 1) / 4, S, STO, 0.1 + 0.2 * i, 'b1', top=S2)
    holes(7.6, 6.0, 2.2, 0.7, 0.85, 'b1'); holes(7.6, 14.0, 2.4, 1.0, 0.86, 'b1')
    r.prism(poly(8.0), 20.0, 21.0, S3, STO, 0.9, 'b1', top=S2); merl(7.5, 21.0, 0.95, 'b1', 0.65)
    r.prism(poly(4.4), 21.0, 28.0, S2, STO, 0.4, 'b2', top=S3)
    holes(4.4, 22.5, 3.2, 1.3, 0.7, 'b2', '#a8663f')
    r.prism(poly(4.7), 28.0, 28.8, S3, STO, 0.85, 'b2'); merl(4.35, 28.8, 0.95, 'b2', 0.4)
    r.cyl(x, y, 2.5, 28.8, 32.6, S3, STO, 0.2, 'b3', 16)
    for k in range(8):
        a = math.tau * k / 8; r.cyl(x + 2.4 * math.cos(a), y + 2.4 * math.sin(a), 0.35, 29.6, 31.4, DK, STO, 0.3, 'b3', 6)
    r.cyl(x, y, 2.8, 32.6, 33.0, S2, STO, 0.4, 'b3', 16); r.dome(x, y, 2.5, 33.0, 2.3, TL, STO, 0.6, 'b3')
    r.cyl(x, y, 0.5, 35.2, 36.0, S3, STO, 0.8, 'b3', 8); r.dome(x, y, 0.55, 36.0, 0.75, TL, STO, 0.9, 'b3')
    full = r.prims
    r.cyl(x, y, 0.06, 36.6, 36.75, S3, STO, 0.5, 'pin', 4)
    pin = r.prims.pop()
    save(r, 'torre_del_oro_1760', (x, y), [{'y': 1760, 'y1': 1760.01, 'groups': ['b1', 'b2']}, {'y': 1760, 'y1': 1760.6, 'groups': ['b3']}],
         ['S5'], 'medium', 'La torre com\'e\' dal 1760 (tre corpi).', clear_poly=P.buffer(1.5))
    r = R()
    r.prims = [q for q in full if 'b3' not in q['a']] + [pin]
    save(r, 'torre_del_oro', (x, y), [{'y': 1220, 'y1': 1221, 'groups': ['b1'], 'd': 1760.01}, {'y': 1364, 'y1': 1369, 'groups': ['b2'], 'd': 1760.01}, {'y': 1760, 'y1': 1760.01, 'groups': ['pin']}],
         ['S5'], 'medium', 'Dodecagono 15,2 m, totale 36,75 m (es.wikipedia); 2o corpo regno di Pietro I (anni 1364-1369 [Guessing] nella seconda meta\' del XIV sec.), 3o corpo 1760.', clear_poly=P.buffer(1.5))


# ------------------------------------------------------------------ Real Alcazar (complesso: posizioni interne [Guessing])
ALC = (108.0, -300.0)
def alcazar():
    r = R(); F = Fr(*ALC, ANG)
    WL, OC, TL, RD, WH, DK, GR, GR2, WA, AZ = '#d8b882', '#e4b55a', '#bd6340', '#a9462f', '#f0e6d0', '#4f3626', '#587a34', '#6e9440', '#4aa3c4', '#2f6fb3'
    def wall(s0, s1, t0, t1, f, h=10.5, g='almo'):
        r.prism(F.rect(s0, s1, t0, t1), 0, h, WL, STO, f, g, top='#c6a671')
        horiz = (s1 - s0) > (t1 - t0); L = (s1 - s0) if horiz else (t1 - t0)
        for k in range(int(L // 3.2)):
            o = 1.6 + 3.2 * k
            q = F.rect(s0 + o - 0.7, s0 + o + 0.7, t0, t1) if horiz else F.rect(s0, s1, t0 + o - 0.7, t0 + o + 0.7)
            r.prism(q, h, h + 1.2, WL, STO, f, g)
    def tower(s, t, w, h, f, g='almo'):
        r.prism(F.rect(s - w / 2, s + w / 2, t - w / 2, t + w / 2), 0, h, WL, STO, f, g, top='#c6a671')
        for ds in (-1, 0, 1):
            for dt in (-1, 0, 1):
                if ds or dt: r.prism(F.rect(s + ds * (w / 2 - 0.6) - 0.55, s + ds * (w / 2 - 0.6) + 0.55, t + dt * (w / 2 - 0.6) - 0.55, t + dt * (w / 2 - 0.6) + 0.55), h, h + 1.3, WL, STO, f, g)
    def wing(s0, s1, t0, t1, h, f, g, c=OC, rh=3.2, win=True):
        r.prism(F.rect(s0, s1, t0, t1), 0, h, c, STO, f, g, top=TL)
        r.gable(F, s0, s1, t0, t1, h, rh, c, TL, f + 0.02, g, 'u' if (s1 - s0) >= (t1 - t0) else 'v')
        if win:
            for s in range(int(s0) + 3, int(s1) - 2, 5):
                for tt, sg in ((t0, -1), (t1, 1)):
                    for q, z0, z1 in arch(F, s, tt, 1.6, h * 0.5, 2.8, 0, sg, 0.2): r.prism(q, z0, z1, DK, STO, f + 0.03, g)
    # recinto almohade
    wall(-55, 55, 43, 45.5, 0.2); wall(-55, 55, -45.5, -43, 0.3); wall(-55, -52.5, -43, 43, 0.4); wall(52.5, 55, -43, 43, 0.5)
    for s in (-54, -18, 18, 54):
        for t in (-44, 44): tower(s, t, 6.5, 14.0, 0.6)
    for s in (-54, 54): tower(s, 0, 6.5, 13.0, 0.65)
    # Puerta del Leon (lato nord-ovest): porta rossa nel muro
    r.prism(F.rect(-41, -30, 42, 47.5), 0, 14.0, RD, STO, 0.7, 'almo', top='#c6a671')
    for q, z0, z1 in arch(F, -35.5, 47.5, 4.6, 0.0, 8.0, 0, 1, 0.4): r.prism(q, z0, z1, DK, STO, 0.72, 'almo')
    r.prism(F.rect(-37.5, -33.5, 47.3, 47.9), 9.5, 12.5, WH, STO, 0.73, 'almo')
    # ali almohadi intorno al patio de la Monteria (lato ovest) e Patio del Yeso
    wing(-52, -12, 27, 42, 8.0, 0.75, 'almo'); wing(-52, -40, -20, 27, 8.0, 0.78, 'almo'); wing(12, 52, 27, 42, 8.0, 0.8, 'almo'); wing(-52, -12, -42, -26, 8.0, 0.82, 'almo')
    r.prism(F.rect(-39, -9, -20, 26), 0, 0.25, '#d9c49a', STO, 0.85, 'almo')
    # giardini: aiuole di siepi e vasche
    for i in range(3):
        for j in range(4):
            s, t = 62 + 17 * i, -40 + 22 * j
            r.prism(F.rect(s, s + 14, t, t + 18), 0, 0.4, '#c9b183', STO, 0.9, 'almo')
            for ds, dt in ((0.8, 0.8), (7.4, 0.8), (0.8, 9.4), (7.4, 9.4)):
                r.prism(F.rect(s + ds, s + ds + 5.8, t + dt, t + dt + 7.8), 0.4, 1.3, GR, STO, 0.92, 'almo', top=GR2)
            r.cyl(*F.at(s + 7, t + 9), 1.6, 0.4, 1.0, WA, STO, 0.94, 'almo', 10)
    # Palazzo di Pietro I (1364-1366): facciata sulla Monteria, patio de las Doncellas 21 x 15 m, Salon de Embajadores
    wing(-7, 40, 12.5, 24, 10.0, 0.2, 'peter'); wing(-7, 40, -24, -12.5, 10.0, 0.3, 'peter'); wing(28, 45, -12.5, 12.5, 10.0, 0.4, 'peter', win=False)
    r.prism(F.rect(-8, 4, -12.5, 12.5), 0, 13.0, OC, STO, 0.55, 'peter', top=TL)
    for t, w, h in ((0, 3.6, 7.0), (-5.6, 1.8, 4.6), (5.6, 1.8, 4.6)):
        for q, z0, z1 in arch(F, -8, t, w, 0.0, h, -1, 0, 0.35): r.prism(q, z0, z1, DK, STO, 0.6, 'peter')
    for t in (-7.5, -5, -2.5, 0, 2.5, 5, 7.5):
        for q, z0, z1 in arch(F, -8, t, 1.4, 8.2, 3.0, -1, 0, 0.3): r.prism(q, z0, z1, WH, STO, 0.65, 'peter')
    r.prism(F.rect(-8.6, -7.9, -9, 9), 11.4, 12.2, AZ, STO, 0.68, 'peter')
    r.prism(F.rect(-11, -7.5, -11, 11), 13.0, 13.6, '#5e3c22', STO, 0.72, 'peter')   # grande gronda di legno
    r.hip(F.rect(-10, 4, -12.5, 12.5), 13.6, 4.0, TL, 0.75, 'peter')
    r.prism(F.rect(5.5, 26.5, -7.5, 7.5), 0, 0.3, WH, STO, 0.45, 'peter')
    r.prism(F.rect(8, 24, -4, 4), 0.3, 0.45, GR, STO, 0.8, 'peter'); r.prism(F.rect(8, 24, -1.3, 1.3), 0.45, 0.6, WA, STO, 0.82, 'peter')
    for t in (-8.8, 8.8):
        r.prism(F.rect(5, 27, *sorted((t, t * 1.4))), 5.2, 7.4, WH, STO, 0.7, 'peter', top=TL)
        for k in range(8): r.cyl(*F.at(6 + 2.85 * k, t * 0.9), 0.28, 0.3, 5.2, WH, STO, 0.62, 'peter', 8)
    r.prism(F.rect(30, 43, -6.5, 6.5), 0, 17.0, OC, STO, 0.85, 'peter', top=TL)
    r.cyl(*F.at(36.5, 0), 5.0, 17.0, 19.0, WL, STO, 0.9, 'peter', 8); r.dome(*F.at(36.5, 0), 5.0, 19.0, 4.6, TL, STO, 0.95, 'peter')
    r.cyl(*F.at(36.5, 0), 0.7, 23.4, 25.2, WH, STO, 0.98, 'peter', 8)
    save(r, 'alcazar', ALC, [{'y': 1150, 'y1': 1200, 'groups': ['almo']}, {'y': 1364, 'y1': 1366, 'groups': ['peter']}],
         ['S6'], 'low', 'Recinto almohade merlato con Puerta del Leon, giardini, palazzo di Pietro I (1364-1366) con patio de las Doncellas 21 x 15 m; disposizione interna [Guessing] (nessuna impronta catastale).')


# ------------------------------------------------------------------ Maestranza (1761-1881)
def maestranza():
    r = R(); P = cad(-530, -29, 5000); cx, cy = P.centroid.coords[0]
    WH, OC, TL, SE, AL, RD, DK, WD = '#f4efe2', '#e0a93c', '#b9603c', '#cbbda0', '#e3b35a', '#a8362b', '#43302a', '#8a623c'
    N = 30; R0 = 31.5; inner = P.buffer(-5.0, join_style=2)
    def pt(rad, a): return (cx + rad * math.cos(a), cy + rad * math.sin(a))
    def wedge(a0, a1, r0, r1): return Polygon([pt(r0, a0), pt(r1, a0), pt(r1, (a0 + a1) / 2), pt(r1, a1), pt(r0, a1), pt(r0, (a0 + a1) / 2)])
    r.cyl(cx, cy, R0, 0, 0.3, AL, STO, 0.0, 'p1', 40)
    for i in range(N):
        a0, a1 = math.tau * i / N, math.tau * (i + 1) / N; am = math.degrees((a0 + a1) / 2)
        grp = 'p1' if 132 <= am <= 228 else ('p2' if 48 <= am < 132 else 'p3')
        k = i / N
        if grp == 'p1': f = 0.1 + 0.8 * (am - 132) / 96
        elif grp == 'p2': f = 0.1 + 0.8 * (132 - am) / 84
        else: f = 0.1 + 0.8 * ((am - 228) % 360) / 180
        solid(r, wedge(a0, a1, R0, R0 + 0.8), 0, 1.7, RD, f, grp)   # barrera
        for r0, r1, h in ((33.3, 37.5, 2.4), (37.5, 41.5, 4.0), (41.5, 45.5, 5.6)):
            solid(r, wedge(a0, a1, r0, r1).intersection(inner), 0, h, SE, f, grp, top=SE)
        out = wedge(a0, a1, 45.5, 90).intersection(P)
        solid(r, out, 0, 9.0, WH, f, grp, top=TL)
        solid(r, out.intersection(inner.buffer(-1.0)), 9.0, 10.2, WH, f + 0.02, grp)
        solid(r, out.difference(inner.buffer(-1.5)), 9.0, 12.4, WH, f + 0.03, grp, top=TL)
        solid(r, out.difference(P.buffer(-1.2)).buffer(0.25, join_style=2), 12.4, 13.2, OC, f + 0.05, grp)
        for da in (-0.25, 0.25):   # arcate verso l'arena e finestre sul fronte esterno
            a = (a0 + a1) / 2 + da * (a1 - a0); F = Fr(cx, cy, math.degrees(a))
            for q, z0, z1 in arch(F, 45.5, 0, 3.2, 5.8, 3.0, -1, 0, 0.3): r.prism(q, z0, z1, DK, STO, f + 0.04, grp)
            hit = LineString([(cx, cy), pt(90, a)]).intersection(P.exterior)
            pts = [hit] if hit.geom_type == 'Point' else list(getattr(hit, 'geoms', []))
            if pts:
                d = max(math.hypot(p.x - cx, p.y - cy) for p in pts)
                for q, z0, z1 in arch(F, d, 0, 2.2, 1.2, 4.6, 1, 0, 0.35): r.prism(q, z0, z1, DK, STO, f + 0.04, grp)
                r.prism(F.rect(d - 0.3, d + 0.35, -1.4, 1.4), 6.8, 7.4, OC, STO, f + 0.04, grp)
        if grp != 'p1':   # gradinate di legno provvisorie dove il recinto in muratura non c'e' ancora
            solid(r, wedge(a0 + 0.008, a1 - 0.008, 33.3, 39.5).intersection(inner), 0.3, 3.0, WD, 0.5, 'wood')
            solid(r, wedge(a0 + 0.008, a1 - 0.008, 39.5, 46.0).intersection(inner), 0.3, 5.0, '#9a7248', 0.6, 'wood')
    # Puerta del Principe (ovest) e palco reale (est)
    hit = LineString([(cx, cy), (cx - 90, cy)]).intersection(P.exterior)
    d = max(cx - p.x for p in ([hit] if hit.geom_type == 'Point' else hit.geoms)); F = Fr(cx, cy, 180)
    r.prism(F.rect(d - 4, d + 0.8, -7, 7), 0, 15.0, WH, STO, 0.6, 'p1', top=TL)
    for g_, c_, dp in ((2.0, OC, 0.5), (0.0, DK, 0.8)):
        for q, z0, z1 in arch(F, d + 0.8, 0, 5.0 + g_, 0.0, 9.5 + g_, 1, 0, dp): r.prism(q, z0, z1, c_, STO, 0.65, 'p1')
    r.gable(F, d - 4, d + 1.2, -7, 7, 15.0, 3.4, OC, TL, 0.8, 'p1', 'u')
    for t in (-6, 6): ball(r, *F.at(d, t), 0.9, 16.4, OC, 0.85, 'p1')
    G = Fr(cx, cy, 0)
    r.prism(G.rect(40, 47, -6, 6), 0, 12.0, OC, STO, 0.2, 'p3', top=TL)
    for t in (-3.6, 0, 3.6):
        for q, z0, z1 in arch(G, 40, t, 2.6, 6.0, 4.4, -1, 0, 0.35): r.prism(q, z0, z1, DK, STO, 0.25, 'p3')
    r.hip(G.rect(39, 48, -7, 7), 12.0, 3.5, '#4f7a62', 0.3, 'p3')
    save(r, 'maestranza', (cx, cy), [{'y': 1761, 'y1': 1766, 'groups': ['p1']}, {'y': 1767, 'y1': 1768, 'groups': ['wood'], 'd': 1881},
                                     {'y': 1781, 'y1': 1785, 'groups': ['p2']}, {'y': 1845, 'y1': 1881, 'groups': ['p3']}],
         ['S37', 'S60'], 'medium', 'Impronta del Catasto, 30 campate, arena 63 m [Guessing]; Puerta del Principe a ovest; 1761-66, 1781-85, 1845-81 (scheda/realmaestranza); quali settori per fase e gradinate di legno [Guessing].', clear_poly=P)


# ------------------------------------------------------------------ Plaza de Espana (1914-1929)
def plaza_espana():
    r = R(); P = cad(590, -990, 10000); cx, cy = 488.0, -1007.0
    BR, BR2, WH, TL, DK, AZ, WA, PV, GD = '#c0613f', '#a94f33', '#f2ead8', '#b96a45', '#4a2f24', '#2f6fb3', '#3f9cc4', '#d9b98e', '#e0aa3e'
    pts = [(math.atan2(y - cy, x - cx), math.hypot(x - cx, y - cy), x, y) for x, y in P.exterior.coords]
    far = [a for a, d, _, _ in pts if d > 80]; A0, A1 = min(far), max(far)
    def pt(rad, a): return (cx + rad * math.cos(a), cy + rad * math.sin(a))
    def sector(a0, a1, r0=5, r1=260): return Polygon([pt(r0, a0), pt(r1, a0), pt(r1, (a0 + a1) / 2), pt(r1, a1), pt(r0, a1), pt(r0, (a0 + a1) / 2)])
    def radii(a):
        hit = LineString([(cx, cy), pt(260, a)]).intersection(P)
        ds = [math.hypot(x - cx, y - cy) for g in getattr(hit, 'geoms', [hit]) if not g.is_empty for x, y in g.coords]
        return (min(ds), max(ds)) if ds else None
    N = 34
    for i in range(N):
        a0, a1 = A0 + (A1 - A0) * i / N, A0 + (A1 - A0) * (i + 1) / N; am = (a0 + a1) / 2
        f = 0.15 + 0.65 * abs(i - N / 2) / (N / 2); f = 0.95 - f    # prima il centro, poi le ali
        q = P.intersection(sector(a0, a1))
        solid(r, q, 0, 4.0, WH, f, 'main')
        solid(r, q, 4.0, 14.0, BR, f + 0.02, 'main', WIN, top=TL)
        solid(r, q.buffer(0.3, join_style=2).intersection(sector(a0, a1)), 14.0, 15.0, WH, f + 0.04, 'main')
        solid(r, q.buffer(-2.5, join_style=2), 15.0, 17.0, TL, f + 0.05, 'main')
        solid(r, q.buffer(-5.0, join_style=2), 17.0, 18.4, TL, f + 0.06, 'main')
        rr = radii(am)
        if rr is None: continue
        ri = rr[0]; F = Fr(cx, cy, math.degrees(am)); hw = ri * (a1 - a0) / 2
        for o in (-hw, 0):   # portico: colonne bianche e galleria sul lato della piazza
            r.cyl(*F.at(ri - 4.5, o), 0.5, 0, 5.0, WH, STO, f + 0.05, 'main', 8)
        r.prism(F.rect(ri - 5.2, ri + 0.3, -hw, hw), 5.0, 6.6, WH, STO, f + 0.06, 'main', top=TL)
        r.prism(F.rect(ri - 5.2, ri - 4.6, -hw, hw), 6.6, 7.7, AZ if i % 2 else GD, STO, f + 0.07, 'main')
        for o in (-hw / 2, hw / 2):
            for q_, z0, z1 in arch(F, ri - 0.1, o, 2.4, 0.2, 4.4, -1, 0, 0.3): r.prism(q_, z0, z1, DK, STO, f + 0.05, 'main')
            for q_, z0, z1 in arch(F, ri - 0.1, o, 2.2, 8.2, 4.0, -1, 0, 0.35): r.prism(q_, z0, z1, WH, STO, f + 0.06, 'main')
    # torri nord e sud (70 m) alle estremita' dell'emiciclo
    for a in (A1 - 0.085, A0 + 0.085):
        rr = radii(a); rad = (rr[0] + rr[1]) / 2; x, y = pt(rad, a); F = Fr(x, y, math.degrees(a))
        def sq(h): return F.rect(-h, h, -h, h)
        for k in range(5): r.prism(sq(5.5), 46.0 * k / 5, 46.0 * (k + 1) / 5, BR, STO, 0.45 + 0.07 * k, 'towers', top=BR2)
        for k in range(4):
            for z in (19, 27, 35): arches_face(r, F, 0, 0, 5.55, k, (0,), 2.0, z, 4.2, WH, 0.8, 'towers', 0.2)
        r.prism(sq(6.3), 46.0, 47.5, WH, STO, 0.82, 'towers')
        r.prism(sq(4.7), 47.5, 54.5, WH, STO, 0.84, 'towers', top=TL)
        for k in range(4): arches_face(r, F, 0, 0, 4.75, k, (-2.1, 2.1), 2.4, 48.2, 5.4, DK, 0.86, 'towers', 0.2)
        for sx in (-1, 1):
            for sy in (-1, 1): r.cone(*F.at(sx * 5.4, sy * 5.4), 0.7, 0.05, 47.5, 52.5, WH, STO, 0.87, 'towers', 6)
        r.prism(F.ngon(0, 0, 3.8, 8, 22.5), 54.5, 59.0, BR, STO, 0.88, 'towers', top=WH)
        r.cyl(x, y, 3.0, 59.0, 61.5, WH, STO, 0.9, 'towers', 8)
        r.cone(x, y, 3.2, 0.5, 61.5, 67.0, '#4f7f9a', STO, 0.93, 'towers', 8)
        r.cyl(x, y, 0.6, 67.0, 68.5, WH, STO, 0.95, 'towers', 8); r.cone(x, y, 0.5, 0.05, 68.5, 70.0, GD, STO, 0.97, 'towers', 8)
    # corpo centrale: avancorpo piu' alto con due torrette
    a = math.radians(14); am = a
    rr = radii(a); F = Fr(cx, cy, math.degrees(am)); ri = rr[0]
    r.prism(F.rect(ri - 6, ri + 16, -17, 17), 0, 21.0, BR, WIN, 0.7, 'main', top=TL)
    r.prism(F.rect(ri - 6.6, ri + 16.6, -17.6, 17.6), 21.0, 22.4, WH, STO, 0.74, 'main')
    r.hip(F.rect(ri - 5, ri + 15, -16, 16), 22.4, 7.0, TL, 0.78, 'main')
    for o in (-8, 0, 8):
        for q_, z0, z1 in arch(F, ri - 6, o, 5.0, 0.0, 11.0, -1, 0, 0.5): r.prism(q_, z0, z1, DK, STO, 0.75, 'main')
        for q_, z0, z1 in arch(F, ri - 6, o, 3.4, 13.0, 6.0, -1, 0, 0.5): r.prism(q_, z0, z1, WH, STO, 0.76, 'main')
    for o in (-17, 17):
        r.prism(F.rect(ri - 6.5, ri - 1.5, o - 2.5, o + 2.5), 0, 29.0, BR, STO, 0.82, 'main', top=WH)
        p = F.at(ri - 4, o); r.cyl(*p, 2.2, 29.0, 32.0, WH, STO, 0.85, 'main', 8); r.dome(*p, 2.4, 32.0, 2.8, AZ, STO, 0.9, 'main')
    # piazza, ria (canale OSM), 4 ponti, fontana
    water = [w for w in osm(lambda p, g: p.get('natural') == 'water' or p.get('waterway') == 'riverbank' or p.get('water') is not None) if 800 < g_area(w) < 30000 and w.centroid.distance(Point(cx, cy)) < 120]
    floor = Polygon([pt(radii(A0 + (A1 - A0) * i / 40)[0] - 0.5, A0 + (A1 - A0) * i / 40) for i in range(41) if radii(A0 + (A1 - A0) * i / 40)])
    solid(r, floor, 0, 0.15, PV, 0.0, 'canal')
    for w in water:
        solid(r, w.buffer(0.9), 0.15, 0.3, WH, 0.1, 'canal'); solid(r, w, 0.3, 0.45, WA, 0.2, 'canal', top=WA)
    for b in osm(lambda p, g: p.get('name') is None and 60 < g.area < 500 and g.centroid.distance(Point(cx, cy)) < 110 and p.get('man_made') == 'bridge'):
        mr = list(b.minimum_rotated_rectangle.exterior.coords)[:4]
        e = sorted([(math.dist(mr[0], mr[1]), 0, 1), (math.dist(mr[1], mr[2]), 1, 2)])[1]
        ang = math.degrees(math.atan2(mr[e[2]][1] - mr[e[1]][1], mr[e[2]][0] - mr[e[1]][0]))
        c = b.centroid; G = Fr(c.x, c.y, ang); L = e[0] + 3; h = [0.9, 1.8, 2.4, 2.7, 2.4, 1.8, 0.9]
        for k, z in enumerate(h):
            s0, s1 = -L / 2 + L * k / 7, -L / 2 + L * (k + 1) / 7
            r.prism(G.rect(s0, s1, -3.2, 3.2), max(0.3, z - 0.8), z, WH, STO, 0.6, 'canal')
            for sg in (-1, 1): r.prism(G.rect(s0, s1, *sorted((sg * 2.7, sg * 3.3))), z, z + 1.2, AZ, STO, 0.7, 'canal')
    r.cyl(cx, cy, 12.0, 0.15, 1.0, WH, STO, 0.8, 'canal', 24); r.cyl(cx, cy, 10.8, 1.0, 1.1, WA, STO, 0.85, 'canal', 24)
    r.cyl(cx, cy, 2.0, 1.1, 3.0, WH, STO, 0.9, 'canal', 10); r.cone(cx, cy, 0.8, 0.1, 3.0, 9.0, '#cfe8f0', STO, 0.95, 'canal', 8)
    clear = P.union(floor).convex_hull
    save(r, 'plaza_espana', (cx, cy), [{'y': 1914, 'y1': 1919, 'groups': ['canal']}, {'y': 1915, 'y1': 1928, 'groups': ['main', 'towers']}],
         ['S15', 'S40', 'S61'], 'medium', 'Emiciclo dall\'impronta del Catasto, torri 70 m, ria di OSM e 4 ponti (es.wikipedia: lavori 1914, ria 1919, edificio 1928).', clear_poly=clear)
def g_area(g): return g.area


# ------------------------------------------------------------------ Metropol Parasol (2005-2011)
def metropol():
    r = R(); mx, my = 56.0, 764.0
    W1, W2, ST, DK, WH = '#e4c98e', '#d2b176', '#cfc8ba', '#5b5348', '#f0ece2'
    base = cad(56, 797, 2000)
    solid(r, base, 0, 4.6, ST, 0.0, 'base', top='#bdb6a8'); solid(r, base.buffer(0.3), 4.6, 5.2, WH, 0.05, 'base')
    for k in range(int(base.exterior.length // 5)):
        p = base.exterior.interpolate(2.5 + 5 * k); r.cyl(p.x, p.y, 1.3, 0.2, 3.4, DK, STO, 0.1, 'base', 8)
    save(r, 'metropol_podium', (56, 797), [{'y': 2005.5, 'y1': 2008}], ['S20'], 'medium', 'Basamento (impronta del Catasto 2011).', clear_poly=base)
    r = R()
    # sei funghi e chioma a graticcio (waffle) 150 x 70 m, cima 26-28 m
    heads = [(-12, 57, 19, 17), (12, 30, 22, 19), (-10, 4, 24, 20), (10, -20, 22, 19), (-10, -44, 21, 18), (9, -61, 18, 14)]   # (dx, dy, rx, ry)
    canopy = unary_union([Polygon([(mx + dx + rx * math.cos(math.tau * j / 28), my + dy + ry * math.sin(math.tau * j / 28)) for j in range(28)]) for dx, dy, rx, ry in heads])
    canopy = canopy.intersection(box(mx - 35, my - 75, mx + 35, my + 75))
    def hz(x, y): return 25.2 + 1.7 * math.sin((x - mx) / 9.0) * math.cos((y - my) / 17.0) + 0.9 * math.sin((y - my) / 11.0)
    for k, (dx, dy, rx, ry) in enumerate(heads):
        x, y = mx + dx * 0.9, my + dy
        f = 0.1 + 0.1 * k
        r.cyl(x, y, 4.2, 0.0, 12.0, W2, STO, f, 'trunk', 12)
        r.cone(x, y, 4.2, 6.5, 12.0, 17.0, W1, STO, f + 0.03, 'trunk', 14)
        r.cone(x, y, 6.5, 12.5, 17.0, hz(x, y) - 2.6, W2, STO, f + 0.06, 'trunk', 16)
        for j in range(10):
            a = math.tau * j / 10
            r.beam((x + 4.3 * math.cos(a), y + 4.3 * math.sin(a), 6.0), (x + rx * 0.82 * math.cos(a), y + ry * 0.82 * math.sin(a), hz(x, y) - 2.2), 0.5, 0.7, W1, STO, f + 0.08, 'trunk')
    for axis, ang in ((0, 45), (1, 135)):   # due famiglie di lamelle, a 45 gradi
        d = (math.cos(math.radians(ang)), math.sin(math.radians(ang))); n = (-d[1], d[0])
        o = -90.0
        while o <= 90:
            line = LineString([(mx + n[0] * o - d[0] * 130, my + n[1] * o - d[1] * 130), (mx + n[0] * o + d[0] * 130, my + n[1] * o + d[1] * 130)]).intersection(canopy)
            for s in getattr(line, 'geoms', [line]):
                if s.is_empty or s.length < 1: continue
                m = max(1, int(math.ceil(s.length / 4.5)))
                for i in range(m):
                    p0 = s.interpolate(s.length * i / m); p1 = s.interpolate(s.length * (i + 1) / m)
                    z = hz((p0.x + p1.x) / 2, (p0.y + p1.y) / 2)
                    f = 0.2 + 0.7 * min(1, max(0, (my + 75 - p0.y) / 150))
                    r.beam((p0.x, p0.y, z - 0.9), (p1.x, p1.y, z - 0.9 + 0.001), 0.55, 2.2, W1 if axis else '#eed8a6', STO, f, 'canopy')
            o += 4.6
    # passerella panoramica sopra la chioma
    path = [(-14, 62), (8, 48), (16, 26), (-2, 8), (-18, -8), (2, -24), (14, -40), (-6, -50), (4, -66)]
    for (a, b), (c, d) in zip(path, path[1:]):
        p0 = (mx + a, my + b); p1 = (mx + c, my + d)
        r.beam((*p0, hz(*p0) + 1.0), (*p1, hz(*p1) + 1.0), 2.6, 0.5, WH, STO, 0.95, 'walk')
        r.cyl(*p0, 0.3, hz(*p0) - 0.5, hz(*p0) + 1.0, WH, STO, 0.95, 'walk', 6)
    save(r, 'metropol', (56, 762), [{'y': 2005.5, 'y1': 2011.3}], ['S20'], 'medium',
         '6 parasoli, 150 x 70 m, 26-28 m (es.wikipedia); posizione dei funghi e onde [Guessing].', clear_poly=canopy.convex_hull)


# ------------------------------------------------------------------ Torre Sevilla (2008-2015)
def torre_sevilla():
    r = R(); cx, cy = -1586.0, 562.0
    GL, TC, TC2, CO = '#a9cbd8', '#d18a62', '#bd744f', '#cfccc4'
    ca, sa = math.cos(math.radians(-15)), math.sin(math.radians(-15))
    def ell(a, b, n=36): return Polygon([(cx + a * math.cos(t) * ca - b * math.sin(t) * sa, cy + a * math.cos(t) * sa + b * math.sin(t) * ca) for t in (math.tau * i / n for i in range(n))])
    r.prism(ell(30, 25), 0, 1.0, CO, STO, 0.0, 'found')
    N = 40; H = 157.2; fh = H / N
    for i in range(N):
        k = 1.0 - 0.15 * (i / N) ** 2; z = i * fh; f = 0.03 + 0.85 * (i + 1) / N
        r.prism(ell(21.0 * k, 17.0 * k), z, z + fh * 0.68, GL, GLS, f, 'body', top=GL)
        r.prism(ell(22.0 * k, 18.0 * k), z + fh * 0.68, z + fh, TC if i % 2 else TC2, STO, f, 'body', top=TC)
    for j in range(36):   # lamelle verticali color terracotta, proseguono nella corona aperta
        t = math.tau * j / 36
        def p(k, z): a, b = 22.3 * k, 18.3 * k; return (cx + a * math.cos(t) * ca - b * math.sin(t) * sa, cy + a * math.cos(t) * sa + b * math.sin(t) * ca, z)
        for i in range(8):
            z0, z1 = H * i / 8, H * (i + 1) / 8
            r.beam(p(1.0 - 0.15 * (i / 8) ** 2, z0), p(1.0 - 0.15 * ((i + 1) / 8) ** 2, z1), 0.45, 0.45, TC, STO, 0.1 + 0.8 * (i + 1) / 8, 'body')
        r.beam(p(0.85, H), p(0.80, 180.5), 0.6, 0.6, TC, STO, 0.95, 'crown')
    for z in (164.0, 172.0, 180.0):
        k = 0.85 - 0.05 * (z - H) / (180.5 - H)
        pts = list(ell(22.3 * k, 18.3 * k, 24).exterior.coords)
        for a, b in zip(pts, pts[1:]): r.beam((*a, z), (*b, z), 0.5, 0.9, TC2, STO, 0.98, 'crown')
    r.prism(ell(13, 10), H, H + 9, GL, GLS, 0.93, 'crown', top=CO)
    save(r, 'torre_sevilla', (cx, cy), [{'y': 2008.2, 'y1': 2015}], ['S21'], 'medium',
         '180,5 m, ultimo piano 157,2 m, pianta ellittica, lamelle color terracotta (es.wikipedia); diametri 44 x 36 m e rastremazione [Guessing].', clear_poly=ell(27, 23))


# ------------------------------------------------------------------ ponti
def _axis(a, b):
    d = math.dist(a, b); ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    return Fr((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ang), d
def _outline(name):
    g = max(osm(lambda p, g: p.get('name') == name and p.get('man_made') == 'bridge'), key=lambda q: q.area)
    m = list(g.minimum_rotated_rectangle.exterior.coords)[:4]
    if math.dist(m[0], m[1]) > math.dist(m[1], m[2]): m = m[1:] + m[:1]
    a = ((m[0][0] + m[1][0]) / 2, (m[0][1] + m[1][1]) / 2); b = ((m[2][0] + m[3][0]) / 2, (m[2][1] + m[3][1]) / 2)
    if a[0] > b[0]: a, b = b, a
    return a, b
def _wet(F, L):
    water = unary_union(osm(lambda p, g: (p.get('natural') == 'water' or p.get('waterway') == 'riverbank') and g.area > 20000))
    w = LineString([F.at(-L / 2, 0), F.at(L / 2, 0)]).intersection(water)
    ss = [F.to_local(*c)[0] for q in getattr(w, 'geoms', [w]) if not q.is_empty for c in q.coords]
    return (min(ss), max(ss)) if ss else (-L * 0.35, L * 0.35)


def isabel_ii():
    r = R(); a, b = _outline('Puente de Isabel II'); F, L = _axis(a, b)
    s0, s1 = _wet(F, L); s0 = max(s0, -L / 2 + 8); s1 = min(s1, L / 2 - 8)
    ST, IR, IR2, DK, AS, WH = '#c9b894', '#5f7a6c', '#7d978a', '#3f4f47', '#7d7a74', '#efe9da'
    Z, W = 7.0, 15.0
    def P(s, t, z): return (*F.at(s, t), z)
    span = (s1 - s0) / 3
    for k, s in enumerate((s0, s0 + span, s0 + 2 * span, s1)):   # pile e spalle di pietra
        r.prism(F.rect(s - 2.4, s + 2.4, -W / 2 - 0.5, W / 2 + 0.5), -3.0, Z - 0.8, ST, STO, 0.05 + 0.08 * k, 'piers')
        for sg in (-1, 1): r.cyl(*F.at(s, sg * (W / 2 + 0.5)), 2.4, -3.0, 2.0, ST, STO, 0.05 + 0.08 * k, 'piers', 10)
    for k in range(3):
        u, v = s0 + span * k + 2.4, s0 + span * (k + 1) - 2.4; f = 0.4 + 0.15 * k
        def za(x): t = (x - u) / (v - u) * 2 - 1; return 0.2 + (Z - 1.9) * math.sqrt(max(0.0, 1 - 0.93 * t * t)) - (Z - 1.9) * math.sqrt(0.07) * t * t
        for t in (-W / 2 + 0.3, -W / 4, 0, W / 4, W / 2 - 0.3):
            pts = [(u + (v - u) * i / 16, za(u + (v - u) * i / 16)) for i in range(17)]
            for (x0, z0), (x1, z1) in zip(pts, pts[1:]): r.beam(P(x0, t, z0), P(x1, t, z1), 0.6, 0.9, IR, STO, f, 'arches')
        for t in (-W / 2 + 0.3, W / 2 - 0.3):   # anelli di ghisa nei timpani: la firma del ponte di Triana
            for side, x_, dr in ((u, u, 1), (v, v, -1)):
                x = x_ + dr * 0.4
                for _ in range(5):
                    rad = None
                    for q in (2.4, 1.9, 1.5, 1.15, 0.85, 0.6, 0.45):
                        c = x + dr * q; top = Z - 0.9
                        if 2 * q <= top - za(c) + 0.15 and (c - u) * (v - c) > 0: rad = q; break
                    if rad is None: break
                    c = x + dr * rad; zc = Z - 0.9 - rad
                    for i in range(12):
                        a0, a1 = math.tau * i / 12, math.tau * (i + 1) / 12
                        r.beam(P(c + rad * math.cos(a0), t, zc + rad * math.sin(a0)), P(c + rad * math.cos(a1), t, zc + rad * math.sin(a1)), 0.3, 0.3, IR2, STO, f + 0.05, 'arches')
                    x += dr * 2 * rad
    r.prism(F.rect(-L / 2, L / 2, -W / 2, W / 2), Z - 0.8, Z, IR2, STO, 0.85, 'deck', top=AS)
    for sg in (-1, 1):
        r.prism(F.rect(-L / 2, L / 2, *sorted((sg * (W / 2 - 0.3), sg * W / 2))), Z, Z + 1.0, DK, STO, 0.9, 'deck')
        for i in range(9):
            s = -L / 2 + 6 + (L - 12) * i / 8
            r.cyl(*F.at(s, sg * (W / 2 - 0.15)), 0.18, Z + 1.0, Z + 4.0, DK, STO, 0.95, 'deck', 6)
            ball(r, *F.at(s, sg * (W / 2 - 0.15)), 0.35, Z + 4.3, WH, 0.96, 'deck')
    for s0_, s1_ in ((-L / 2, s0), (s1, L / 2)):
        r.prism(F.rect(s0_, s1_, -W / 2, W / 2), -1.0, Z - 0.8, ST, STO, 0.3, 'piers')
    # Capilla del Carmen (Anibal Gonzalez, 1924-1928) sul lato di Triana [posizione Likely]
    q = F.at(-L / 2 - 4, W / 2 + 4); G = Fr(*q, F.a)
    r.prism(G.rect(-3.5, 3.5, -3, 3), 0, 9.5, '#b9573a', STO, 0.2, 'chapel', top=WH)
    for q_, z0, z1 in arch(G, 3.5, 0, 2.6, 0.0, 5.0, 1, 0, 0.3): r.prism(q_, z0, z1, '#4a2f24', STO, 0.3, 'chapel')
    r.prism(G.ngon(0, 0, 2.3, 8, 22.5), 9.5, 13.0, WH, STO, 0.6, 'chapel'); r.dome(*q, 2.4, 13.0, 2.4, '#2f6fb3', STO, 0.8, 'chapel')
    r.cyl(*q, 0.4, 15.3, 16.6, WH, STO, 0.95, 'chapel', 6)
    save(r, 'isabel_ii', F.at(0, 0), [{'y': 1845, 'y1': 1852, 'groups': ['piers', 'arches', 'deck']}, {'y': 1924, 'y1': 1928, 'groups': ['chapel']}],
         ['S9', 'S39'], 'high', '3 arcate di ghisa con anelli nei timpani su pile di pietra; asse e lunghezza dal contorno OSM, pelo dell\'acqua da OSM; Capilla del Carmen 1924-28 (es.wikipedia).', water_ok=True)


def pontoon():
    r = R(); a, b = _outline('Puente de Isabel II'); F, L = _axis(a, b)
    nx, ny = F.v
    if ny < 0: nx, ny = -nx, -ny
    F = Fr(F.x + nx * 40, F.y + ny * 40, F.a); s0, s1 = _wet(F, L + 40)
    WD, WD2, DK = '#8a623c', '#a8804f', '#4a3220'
    n = 11
    for i in range(n):
        s = s0 + 5 + (s1 - s0 - 10) * i / (n - 1); f = 0.1 + 0.7 * i / n
        hull = F.poly([(s - 2.6, -5.5), (s - 2.6, 5.5), (s, 9.5), (s + 2.6, 5.5), (s + 2.6, -5.5), (s, -9.5)])
        r.prism(hull, -2.0, 0.2, DK, STO, f, 'boats', top=WD)
        r.prism(hull.buffer(-0.7, join_style=2), 0.2, 0.5, WD, STO, f, 'boats')
        r.prism(F.rect(s - 0.5, s + 0.5, -3, 3), 0.5, 1.0, DK, STO, f, 'boats')
    r.prism(F.rect(s0 - 4, s1 + 4, -2.75, 2.75), 1.0, 1.5, WD2, STO, 0.9, 'deck', top=WD2)
    k = int((s1 - s0) // 6)
    for i in range(k + 1):
        s = s0 + (s1 - s0) * i / k
        for t in (-2.6, 2.6): r.cyl(*F.at(s, t), 0.2, 1.5, 2.8, DK, STO, 0.95, 'deck', 5)
    for t in (-2.6, 2.6): r.beam((*F.at(s0, t), 2.7), (*F.at(s1, t), 2.7), 0.25, 0.25, DK, STO, 0.97, 'deck')
    save(r, 'pontoon', F.at(0, 0), [{'y': 1171, 'y1': 1172}], ['S9', 'S62'], 'low', 'Ponte di barche 40 m a monte del ponte di ferro (posizione [Guessing]); demolito nel 1852.', water_ok=True)


def alamillo():
    r = R(); a, b = (33.0, 3001.5), (295.0, 3001.5); F, L = _axis(a, b)
    WH, AS, DK, CO = '#f6f6f2', '#8a8883', '#6c6a66', '#e6e4dc'
    Z, W = 10.0, 30.0
    r.prism(F.rect(-L / 2, L / 2, -W / 2, W / 2), Z - 1.8, Z, CO, STO, 0.3, 'deck', top=AS)
    r.prism(F.rect(-L / 2, L / 2, -2.6, 2.6), Z, Z + 1.6, WH, STO, 0.4, 'deck', top='#d8d5cc')   # passerella centrale
    for sg in (-1, 1): r.prism(F.rect(-L / 2, L / 2, *sorted((sg * (W / 2 - 0.4), sg * W / 2))), Z, Z + 1.0, WH, STO, 0.45, 'deck')
    s0, s1 = _wet(F, L)
    for s in (-L / 2 + 3, L / 2 - 3): r.prism(F.rect(s - 3, s + 3, -W / 2 + 2, W / 2 - 2), -3.0, Z - 1.8, CO, STO, 0.1, 'deck')
    # pilone di 140 m inclinato di 32 gradi all'indietro (verso ovest), senza stralli posteriori
    sb = -L / 2 + 22; H = 140.0; dx = math.tan(math.radians(32)) * H
    def py(fr): return (*F.at(sb - dx * fr, 0), -1.0 + (H + 1.0) * fr)
    n = 7
    for i in range(n):
        k = (i + 0.5) / n
        r.beam(py(i / n), py((i + 1) / n), 9.5 - 5.5 * k, 13.0 - 8.0 * k, WH, STO, 0.05 + 0.6 * (i + 1) / n, 'pylon')
    r.prism(F.rect(sb - 9, sb + 9, -8, 8), -3.0, 4.0, CO, STO, 0.0, 'pylon')
    r.cone(*py(1.0)[:2], 1.6, 0.2, H - 1, H + 2.5, WH, STO, 0.7, 'pylon', 4)
    for k in range(13):   # 13 coppie di stralli, campata 200 m
        fr = 0.42 + 0.55 * k / 12
        ax_, ay_, az_ = py(fr); s = sb + 32 + (200 - 32) * k / 12
        for t in (-1.7, 1.7):
            r.beam((ax_, ay_ + t * F.u[0], az_), (*F.at(s, t), Z + 1.6), 0.65, 0.65, WH, STO, 0.7 + 0.28 * k / 12, 'cables')
    save(r, 'alamillo', F.at(0, 0), [{'y': 1989, 'y1': 1992}], ['S17'], 'high',
         'Pilone 140 m inclinato 32 gradi, 13 coppie di stralli, campata 200 m (wikipedia); asse dal contorno OSM.', water_ok=True)


def barqueta():
    r = R(); a, b = _outline('Puente de la Barqueta'); F, L = _axis(a, b)
    WH, AS, CO = '#f6f6f2', '#8a8883', '#d9d7d0'
    Z, W = 8.0, 21.5
    r.prism(F.rect(-L / 2, L / 2, -W / 2, W / 2), Z - 1.5, Z, CO, STO, 0.3, 'deck', top=AS)
    for sg in (-1, 1): r.prism(F.rect(-L / 2, L / 2, *sorted((sg * (W / 2 - 0.5), sg * W / 2))), Z, Z + 1.0, WH, STO, 0.4, 'deck')
    half = 84.0; k = 25.0
    for s in (-half, half): r.prism(F.rect(s - 3, s + 3, -W / 2 - 0.5, W / 2 + 0.5), -3.0, Z - 1.5, CO, STO, 0.05, 'deck')
    def P(s, t, z): return (*F.at(s, t), z)
    def za(s): u = (s + half) / (2 * half); return Z + 30 * 4 * u * (1 - u)
    n = 16; ss = [-half + k + (2 * half - 2 * k) * i / n for i in range(n + 1)]
    for x0, x1 in zip(ss, ss[1:]): r.beam(P(x0, 0, za(x0)), P(x1, 0, za(x1)), 2.6, 2.8, WH, STO, 0.6, 'arch')
    for se, si in ((-half, ss[0]), (half, ss[-1])):
        for t in (-W / 2 + 0.8, W / 2 - 0.8): r.beam(P(se, t, Z), P(si, 0, za(si)), 1.9, 2.2, WH, STO, 0.55, 'arch')
    for i in range(1, n):
        r.beam(P(ss[i], 0, Z), P(ss[i], 0, za(ss[i])), 0.5, 0.5, WH, STO, 0.8, 'arch')
    save(r, 'barqueta', F.at(0, 0), [{'y': 1989, 'y1': 1992}], ['S18'], 'high', 'Arco centrale che si apre in due gambe per estremita\', pendini; asse dal contorno OSM, freccia 30 m [Guessing].', water_ok=True)


# ------------------------------------------------------------------ Expo 92: Padiglione della Navigazione e Torre Schindler
def expo_navigation():
    r = R(); P = cad(-1370, 880, 5000); T = cad(-1298, 791, 5)
    WH, CO, RF, RF2, DK, GL = '#f1efe8', '#c9c5ba', '#9aa3a8', '#8b949a', '#4a4f55', '#8fbad0'
    m = list(P.minimum_rotated_rectangle.exterior.coords)[:4]
    if math.dist(m[0], m[1]) < math.dist(m[1], m[2]): m = m[1:] + m[:1]
    ang = math.degrees(math.atan2(m[1][1] - m[0][1], m[1][0] - m[0][0])) % 180
    c = P.minimum_rotated_rectangle.centroid; F = Fr(c.x, c.y, ang)   # u verso nord (lungo), v verso ovest
    loc = Polygon([F.to_local(*p) for p in P.exterior.coords]); s0, t0, s1, t1 = loc.bounds
    solid(r, P, 0, 7.0, WH, 0.1, 'pav', top=CO)
    n = 14   # copertura curva (convessa verso la citta', cioe' est = v negativo), max 20 m
    for i in range(n):
        a, b = t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + 1) / n
        h = 7.0 + 13.0 * math.sin(math.pi * (0.12 + 0.82 * ((i + 0.5) / n) ** 0.75))
        solid(r, P.intersection(F.rect(s0 - 1, s1 + 1, a, b)), 7.0, h, RF if i % 2 else RF2, 0.3 + 0.04 * i, 'pav', top=RF if i % 2 else RF2)
    for k in range(5):
        s = s0 + (s1 - s0) * (k + 0.5) / 5
        r.prism(F.rect(s - 5, s + 5, t0 - 2.5, t0 + 2), 7.0, 13.5, GL, GLS, 0.9, 'pav', top=WH)
    x, y = T.centroid.coords[0]; G = Fr(x, y, ang)
    r.prism(G.rect(-4.5, 4.5, -4.5, 4.5), -2.0, 1.0, CO, STO, 0.0, 'tower')
    for i in range(6):
        r.prism(G.rect(-3.4, 3.4, -3.4, 3.4), 1.0 + 8.0 * i, 1.0 + 8.0 * (i + 1), WH, STO, 0.1 + 0.1 * i, 'tower')
        for q_, z0, z1 in arch(G, 0, -3.4, 2.0, 3.0 + 8.0 * i, 3.5, 0, -1, 0.3): r.prism(q_, z0, z1, DK, STO, 0.75, 'tower')
    r.prism(G.rect(-5.0, 5.0, -5.0, 5.0), 49.0, 50.0, CO, STO, 0.8, 'tower')
    r.prism(G.rect(-4.2, 4.2, -4.2, 4.2), 50.0, 55.0, GL, GLS, 0.85, 'tower')
    r.prism(G.rect(-5.4, 5.4, -5.4, 5.4), 55.0, 56.0, WH, STO, 0.9, 'tower')
    r.prism(G.rect(-1.8, 1.8, -1.8, 1.8), 56.0, 60.0, RF2, STO, 0.95, 'tower')
    q = P.exterior.interpolate(P.exterior.project(Point(x, y)))
    r.beam((q.x, q.y, 6.0), (x, y, 6.0), 3.0, 0.8, CO, STO, 0.6, 'tower')
    save(r, 'expo_navigation', (c.x, c.y), [{'y': 1990, 'y1': 1992}], ['S16'], 'medium',
         'Padiglione della Navigazione (Vazquez Consuegra, copertura curva, max 20 m) e torre Schindler ~60 m: impronte del Catasto (1992), es.wikipedia Pabellon de la Navegacion.', clear_poly=P.union(T).buffer(1.0))


ALL = {'giralda': 'Giralda', 'great_mosque': 'Great Mosque', 'cathedral': 'Cathedral', 'torre_del_oro': 'Torre del Oro', 'alcazar': 'Real Alcázar',
       'maestranza': 'Maestranza Bullring', 'pontoon': 'Pontoon bridge', 'isabel_ii': 'Isabel II Bridge', 'plaza_espana': 'Plaza de España',
       'barqueta': 'Barqueta Bridge', 'alamillo': 'Alamillo Bridge', 'metropol': 'Metropol Parasol', 'torre_sevilla': 'Torre Sevilla',
       'expo_navigation': 'Navigation Pavilion', 'giralda_belfry': 'Belfry of the Giralda', 'torre_del_oro_1760': 'Golden Tower of 1760',
       'metropol_podium': 'Parasol podium'}
# un nome prodotto da una sola funzione (senza argomenti si eseguono solo queste)
MODELS = [k for k in ALL if k not in ('giralda_belfry', 'torre_del_oro_1760', 'metropol_podium')]
EXTRA = ('Navigation Pavilion', 'Belfry of the Giralda', 'Golden Tower of 1760', 'Parasol podium')


# ------------------------------------------------------------------ wiring: solo story['landmarks']
_CLEAR = {}
def _save_clear(name, g):
    g = max(polys(g), key=lambda q: q.area).simplify(0.5)
    _CLEAR[name] = [ll(x, y) for x, y in list(g.exterior.coords)[:-1]]
_save0 = save
def save(r, name, at, phases, src, conf, note, clear_poly=None, **k):
    if clear_poly is not None: k['footprint'] = [ll(x, y) for x, y in list(max(polys(clear_poly), key=lambda q: q.area).simplify(0.5).exterior.coords)[:-1]]
    _save0(r, name, at, phases, src, conf, note, **k)


def wire():
    raw = open(STORY).read(); story = json.loads(raw)
    lms = story['landmarks']
    for n in EXTRA:
        if not any(l['name'] == n for l in lms): lms.append({'name': n, 'label': False})
    for fn, name in ALL.items():
        d = json.load(open(M + fn + '.json')); lm = next(l for l in lms if l['name'] == name)
        lm.update(kind='profile_stack', at=d['at'], footprint=d.get('footprint', 'none'), params={'file': f'cities/sevilla/models/{fn}.json'},
                  phases=d['phases'], conf=d['conf'], src=d['src'], note=d['note'])
        lm.pop('line', None)
        if name in ('Great Mosque', 'Cathedral'): lm['clear'] = True
        if d.get('water_ok'): lm['water_ok'] = True
    out = json.dumps(story, indent=1, ensure_ascii=False) + ('\n' if raw.endswith('\n') else '')
    open(STORY, 'w').write(out)
    print('wiring: story aggiornata,', len(ALL), 'monumenti')


# ------------------------------------------------------------------ modelli Sketchfab (CC BY): preparazione per build_render 'real_models'
SK = M + 'sketchfab/'
def sketchfab():
    """originali (.glb) -> *_prep.glb in metri veri, z su, materiali piatti; scrive models/real_models.json (richiede bpy)"""
    import bpy, bmesh
    from mathutils import Matrix, Vector
    def lin(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    def prep(src, out, L, H, cut=None, paint=lambda z: '#d9b77c'):
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=SK + src)
        big = bmesh.new()
        for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
            me = o.data.copy(); me.transform(o.matrix_world); big.from_mesh(me)
        xs, ys, zs = ([v.co[i] for v in big.verts] for i in range(3))
        k = L / max(max(xs) - min(xs), max(ys) - min(ys)); kz = H / (max(zs) - min(zs))
        big.transform(Matrix.Diagonal((k, k, kz, 1)) @ Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs))))
        if cut:
            bmesh.ops.bisect_plane(big, geom=list(big.verts) + list(big.edges) + list(big.faces), plane_co=(0, 0, cut), plane_no=(0, 0, 1), clear_inner=True)
            big.transform(Matrix.Translation((0, 0, -cut)))
        big.faces.ensure_lookup_table(); me = bpy.data.meshes.new('m'); cols = []
        for f in big.faces:
            c = paint(f.calc_center_median().z + (cut or 0))
            if c not in cols:
                cols.append(c); m = bpy.data.materials.new(c); m.use_nodes = True
                b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(c), 1); b.inputs['Roughness'].default_value = 0.85
                me.materials.append(m)
            f.material_index = cols.index(c)
        big.to_mesh(me); big.free()
        while me.color_attributes: me.color_attributes.remove(me.color_attributes[0])   # i colori vertice originali (neri) coprono i materiali
        for o in list(bpy.context.scene.objects): bpy.data.objects.remove(o)
        o = bpy.data.objects.new(out, me); bpy.context.scene.collection.objects.link(o)
        bpy.ops.export_scene.gltf(filepath=SK + out, export_format='GLB')
        print(out, len(me.polygons), 'facce', round(os.path.getsize(SK + out) / 1e6, 1), 'MB')
    # Giralda: larghezza 14,9 -> 13,6 m; solo sopra 50,5 m (il fusto almohade resta procedurale)
    prep('giralda_tesshs.glb', 'giralda_belfry_prep.glb', 13.8, 94.7, cut=50.5,
         paint=lambda z: '#c98a5c' if z < 52 else ('#efe4c8' if z < 87 else '#8f7a3d'))
    prep('oro_davsersan.glb', 'torre_del_oro_prep.glb', 15.6, 36.75, paint=lambda z: '#cfa45f' if z < 22 else ('#e3c68f' if z < 33 else '#e0aa3e'))
    mp = M + 'giralda.json'; g = json.load(open(mp))['at_xy']; o = json.load(open(M + 'torre_del_oro.json'))['at_xy']
    D = 'cities/sevilla/models/sketchfab/'
    cfg = [{'replace': 'Belfry of', 'nm': 'Giralda', 'file': D + 'giralda_belfry_prep.glb', 'x': g[0], 'y': g[1], 'height': 44.2, 'rot': ANG, 'y0': 1558, 'span': 10, 'bands': 24, 'fix_normals': False},
           {'replace': 'Golden Tower', 'nm': 'Torre del Oro', 'file': D + 'torre_del_oro_prep.glb', 'x': o[0], 'y': o[1], 'height': 36.75, 'rot': 0, 'y0': 1760, 'span': 0.01, 'bands': 8, 'fix_normals': False}]
    json.dump(cfg, open(M + 'real_models.json', 'w'), indent=1)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    for n in (args or ([] if '--only-wire' in sys.argv else MODELS)):
        globals()[n]()
    if '--sketchfab' in sys.argv: sketchfab()
    if '--wire' in sys.argv: wire()
