"""Monumenti di Parigi (profile_stack con 'prims'): Tour Eiffel, Notre-Dame, Arc de Triomphe, Sacre-Coeur, Invalides, Pantheon,
Tour Montparnasse, Centre Pompidou. Parametrici: quote e piante da fonti pubbliche (Wikipedia), orientamenti dai ring dei dati
(landmarks legacy da OSM) dove disponibili; il resto stimato (vedi cities/parigi/orbit/MONUMENTI.md, etichette conf).
Uso (radice repo): /home/user/venv/bin/python tools/paris_profiles.py [nome ...]  -> cities/parigi/models/<nome>.json
Coordinate: metri locali, origine Notre-Dame (city_parigi.json), x est, y nord. 'f' = frazione 0..1 della sequenza di cantiere."""
import json, math, os, sys, gzip
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prim_kit import R, Fr, circ, STO
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely import affinity

M = 'cities/parigi/models/'
os.makedirs(M, exist_ok=True)
LP = None
def legacy():
    global LP
    if LP is None: LP = json.load(gzip.open('data_parigi_src/landmarks.json.gz'))['parts']
    return LP


# ------------------------------------------------------------------ Tour Eiffel
def eiffel():
    r = R(); ex, ey = -4061.6, 596.9; F = Fr(ex, ey, 40.0)       # lati paralleli a un asse ~NE-SW [Guessing]
    IR, LG = '#6b5a43', '#4d4030'
    # curva delle gambe: semi-lato del centro-pilone a quota z (m): 47 a terra -> 23 a 57,6 -> 11 a 115,7; poi montanti uniti
    def cen(z):
        if z <= 57.6: return 47.0 - 24.0 * (z / 57.6) ** 1.25
        return 23.0 - 12.0 * ((z - 57.6) / 58.1) ** 1.2
    def wid(z): return max(1.2, 13.0 - 7.8 * (z / 115.7))               # semi-lato del singolo pilone (13 m a terra)
    segs = [(0 + i * 11.52, 11.52 * (i + 1)) for i in range(5)] + [(57.6 + i * 11.62, 57.6 + 11.62 * (i + 1)) for i in range(5)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z0, z1 in segs:
                f = 0.02 + 0.40 * z0 / 115.7 if z0 < 57.6 else 0.02 + 0.40 * z0 / 115.7
                c0, c1, w0, w1 = cen(z0), cen(z1), wid(z0), wid(z1)
                pts0 = [(sx * c0 + a * w0, sy * c0 + b * w0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                pts1 = [(sx * c1 + a * w1, sy * c1 + b * w1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                for k in range(4):
                    a, b = F.at(*pts0[k]), F.at(*pts1[k]); r.beam((a[0], a[1], z0), (b[0], b[1], z1), 1.5 if z0 < 57.6 else 1.0, 1.5 if z0 < 57.6 else 1.0, IR, STO, f, 'legs')
                for k in range(4):
                    k2 = (k + 1) % 4
                    pa, pb = F.at(*pts1[k]), F.at(*pts1[k2]); la, lb = F.at(*pts0[k]), F.at(*pts0[k2])
                    r.beam((pa[0], pa[1], z1), (pb[0], pb[1], z1), 0.5, 0.5, LG, STO, f + 0.003, 'lattice')
                    r.beam((la[0], la[1], z0), (pb[0], pb[1], z1), 0.4, 0.4, LG, STO, f + 0.004, 'lattice')
                    r.beam((lb[0], lb[1], z0), (pa[0], pa[1], z1), 0.4, 0.4, LG, STO, f + 0.004, 'lattice')
    # arcate tra i piloni (semiellisse alta ~ 40 m sotto il primo piano) e fascia del primo piano
    def arc(p0, p1, z0, H, n, f, w):
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            def pt(t):
                a = math.pi * t; x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t; return (x, y, z0 + H * math.sin(a))
            a, b = pt(t0), pt(t1); r.beam(a, b, w, w, IR, STO, f, 'arch')
    for k in range(4):
        sx, sy = [(1, 1), (-1, 1), (-1, -1), (1, -1)][k]; tx, ty = [(-1, 1), (-1, -1), (1, -1), (1, 1)][k]
        a = F.at(sx * 35.0, sy * 35.0); b = F.at(tx * 35.0, ty * 35.0)   # tra piloni vicini a quota z~10-12 m (ingresso)
        arc((a[0], a[1]), (b[0], b[1]), 6.0, 42.0, 14, 0.46, 1.1)
    # piattaforme: 1 (57,6 m, ~70 m di lato), 2 (115,7 m, ~35 m), 3 (276 m, ~16 m)
    for zp, h, th, ff in ((57.6, 35.0, 4.5, 0.47), (115.7, 17.5, 3.2, 0.66)):
        r.prism(F.rect(-h, h, -h, h), zp - th, zp, '#7a6850', STO, ff, 'deck', top='#8a7a62')
        r.prism(F.rect(-h, h, -h, h).difference(F.rect(-h + 0.5, h - 0.5, -h + 0.5, h - 0.5)), zp, zp + 1.4, LG, STO, ff + 0.004, 'deck')
    # fusto superiore: 4 montanti che convergono da 11 m (115,7) a 3 m (276), con X ogni ~12 m
    zs = [115.7 + (276.0 - 115.7) * (i / 13) ** 0.9 for i in range(14)]
    hw = lambda z: 3.0 + 8.0 * (1 - (z - 115.7) / 160.3) ** 1.6
    for i in range(13):
        z0, z1 = zs[i], zs[i + 1]; f = 0.64 + 0.25 * (z0 - 115.7) / 160.3; h0, h1 = hw(z0), hw(z1)
        cs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for k, (sx, sy) in enumerate(cs):
            a, b = F.at(sx * h0, sy * h0), F.at(sx * h1, sy * h1); r.beam((a[0], a[1], z0), (b[0], b[1], z1), 1.0, 1.0, IR, STO, f, 'upper')
        for k in range(4):
            (sx0, sy0), (sx1, sy1) = cs[k], cs[(k + 1) % 4]
            pa, pb = F.at(sx0 * h1, sy0 * h1), F.at(sx1 * h1, sy1 * h1); la, lb = F.at(sx0 * h0, sy0 * h0), F.at(sx1 * h0, sy1 * h0)
            r.beam((pa[0], pa[1], z1), (pb[0], pb[1], z1), 0.4, 0.4, LG, STO, f + 0.003, 'upperlat')
            r.beam((la[0], la[1], z0), (pb[0], pb[1], z1), 0.32, 0.32, LG, STO, f + 0.004, 'upperlat')
            r.beam((lb[0], lb[1], z0), (pa[0], pa[1], z1), 0.32, 0.32, LG, STO, f + 0.004, 'upperlat')
    # terza piattaforma, lanterna e asta (312 m con la bandiera: 1889)
    r.prism(F.rect(-6, 6, -6, 6), 272.0, 276.0, '#7a6850', STO, 0.91, 'deck', top='#8a7a62')
    r.prism(F.rect(-4.2, 4.2, -4.2, 4.2), 276.0, 286.0, '#d9c9a0', STO, 0.93, 'cabin')
    r.cone(ex, ey, 3.4, 0.5, 286.0, 296.0, '#4d4030', STO, 0.95, 'cabin', 4)
    r.cyl(ex, ey, 0.5, 296.0, 312.0, '#4d4030', STO, 0.98, 'cabin', 6)
    r.save(M + 'eiffel.json', src='fr/en.wikipedia: 312 m nel 1889, piattaforme 57,6/115,7/276 m, base 125 m; cantiere 28 gen 1887 - 31 mar 1889', conf='medium',
           note='traliccio parametrico (4 piloni, arcate, 3 piattaforme, fusto superiore, lanterna e asta); orientamento stimato')


# ------------------------------------------------------------------ Notre-Dame
def notredame():
    r = R(); P = [p for p in legacy() if p['name'].startswith(('nd_tower', 'nd_choir', 'nd_nave', 'nd_facade'))]
    tw = [Polygon(p['r']).centroid for p in P if p['name'] == 'nd_tower_base']
    allp = unary_union([Polygon(p['r']) for p in P if p.get('r')]); c = allp.centroid
    ang = 153.6; u = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
    tc = sum(((t.x - c.x) * u[0] + (t.y - c.y) * u[1]) for t in tw) / max(1, len(tw))
    if tc < 0: ang += 180   # u punta dalla facciata (torri) all'abside
    F = Fr(c.x, c.y, ang)
    ST, LEAD, DK = '#d9cdb2', '#6c7178', '#2b2d30'
    # asse s: facciata a -64, abside a +64; larghezza t
    # --- coro e abside (1163-1182): per primi
    r.prism(F.rect(30.0, 52.0, -8.0, 8.0), 0, 33.0, ST, STO, 0.04, 'body')
    r.gable(F, 30.0, 52.0, -8.4, 8.4, 33.0, 10.0, ST, LEAD, 0.05, 'roof', 'u')
    r.prism(F.rect(26.0, 52.0, -19.5, 19.5).difference(F.rect(26.0, 52.0, -8.0, 8.0)), 0, 17.0, ST, STO, 0.03, 'body')   # deambulatorio
    ap = F.ngon(52.0, 0, 19.5, 9, 0.0).intersection(F.rect(52.0, 80, -25, 25)); r.prism(ap, 0, 17.0, ST, STO, 0.04, 'body')
    ap2 = F.ngon(52.0, 0, 8.0, 7, 0.0).intersection(F.rect(52.0, 80, -25, 25)); r.prism(ap2, 17.0, 33.0, ST, STO, 0.05, 'body')
    ax_, ay_ = F.at(52.0, 0); r.cone(ax_, ay_, 9.0, 0.4, 33.0, 43.0, LEAD, STO, 0.06, 'roof', 7)
    # contrafforti volanti del coro (beam diagonali) e piloni
    for sb in (30.0, 38.0, 46.0):
        for sg in (-1, 1):
            a = F.at(sb, sg * 22.0); b = F.at(sb, sg * 9.0); r.prism(F.rect(sb - 0.8, sb + 0.8, sg * 22.0 - 1.2, sg * 22.0 + 1.2), 0, 20.0, ST, STO, 0.07, 'body')
            r.beam((a[0], a[1], 18.0), (b[0], b[1], 28.0), 1.3, 1.3, ST, STO, 0.08, 'buttress')
    # --- transetto (1190-1250): braccia poco sporgenti, timpani con rosoni
    r.prism(F.rect(14.0, 30.0, -24.0, 24.0), 0, 33.0, ST, STO, 0.18, 'body')
    r.gable(F, 14.0, 30.0, -24.4, 24.4, 33.0, 10.0, ST, LEAD, 0.2, 'roof', 'u')
    for sg in (-1, 1): r.prism(F.rect(21.0, 23.0, sg * 24.0 - 0.15, sg * 24.0 + 0.15) if False else F.rect(20.2, 23.8, sg * 24.0, sg * 24.0 + sg * 0.5), 14.0, 24.0, DK, STO, 0.22, 'body')
    # --- navata centrale e navate laterali (5 campate, dall'abside verso la facciata)
    for i in range(5):
        s1 = 14.0 - 16.0 * i; s0 = s1 - 16.0; f0 = 0.26 + 0.09 * i
        r.prism(F.rect(s0, s1, -8.0, 8.0), 0, 33.0, ST, STO, f0, 'body')
        r.gable(F, s0, s1, -8.4, 8.4, 33.0, 10.0, ST, LEAD, f0 + 0.015, 'roof', 'u')
        for sg in (-1, 1):
            r.prism(F.rect(s0, s1, sg * 8.0 if sg > 0 else -20.0, 20.0 if sg > 0 else -8.0), 0, 18.0, ST, STO, f0 + 0.01, 'body')
            r.lean(F, s0, s1, 8.0 if sg > 0 else -20.0, 20.0 if sg > 0 else -8.0, 18.0, 6.0, ST, LEAD, f0 + 0.02, 'roof', -sg)
            sm = (s0 + s1) / 2; a = F.at(sm, sg * 24.0); b = F.at(sm, sg * 9.0)
            r.prism(F.rect(sm - 0.8, sm + 0.8, sg * 22.5, sg * 25.5), 0, 22.0, ST, STO, f0 + 0.03, 'body')     # contrafforte
            r.beam((a[0], a[1], 20.0), (b[0], b[1], 30.0), 1.4, 1.4, ST, STO, f0 + 0.035, 'buttress')           # arco rampante
    # --- facciata occidentale (1200-1250): corpo, galleria dei re, rosone, tre portali, torri, galleria
    r.prism(F.rect(-80.0, -64.0, -20.5, 20.5), 0, 45.0, ST, STO, 0.55, 'body')
    r.prism(F.rect(-80.4, -63.6, -20.8, 20.8), 20.0, 21.8, '#bdae92', STO, 0.56, 'body')                       # galleria dei re
    r.prism(F.rect(-80.5, -79.8, -3.6, 3.6), 22.0, 36.0, DK, STO, 0.58, 'body')                                 # rosone (scuro)
    for k, tt in enumerate((-12.5, 0.0, 12.5)): r.prism(F.rect(-80.5, -79.7, tt - 3.0, tt + 3.0), 0, 12.0 if k != 1 else 14.0, DK, STO, 0.57, 'body')   # portali
    for sg, ff in ((-1, 0.64), (1, 0.7)):
        tx = sg * 14.0
        r.prism(F.rect(-80.0, -66.0, tx - 6.5, tx + 6.5), 0, 43.0, ST, STO, ff, 'body')
        r.prism(F.rect(-80.0, -66.0, tx - 6.5, tx + 6.5), 43.0, 69.0, ST, STO, ff + 0.12, 'body')
        for z0 in (47.0, 59.0): r.prism(F.rect(-80.4, -79.6, tx - 1.6, tx + 1.6), z0, z0 + 8.0, DK, STO, ff + 0.13, 'body')   # abbaini
        r.prism(F.rect(-80.5, -65.5, tx - 6.9, tx + 6.9), 69.0, 70.3, '#bdae92', STO, ff + 0.14, 'body')
    # --- tetti e guglia (staccati: vanno in fiamme nel 2019)
    # (i tetti a falda sopra sono nel gruppo 'roof'; la guglia e' gruppo 'spire')
    sx_, sy_ = F.at(8.0, 0)
    r.cone(sx_, sy_, 3.2, 0.2, 43.0, 96.0, LEAD, STO, 0.5, 'spire', 8)
    r.cone(sx_, sy_, 5.0, 3.2, 38.0, 43.0, LEAD, STO, 0.49, 'spire', 8)
    import copy
    for pr in [copy.deepcopy(q) for q in r.prims]:
        for k, v in enumerate(pr['a']):
            if v in ('roof', 'spire'): pr['a'][k] = v + '2'; r.prims.append(pr); break
    r.save(M + 'notredame.json', src='fr/en.wikipedia: lunghezza 128 m, larghezza 48 m, torri 69 m, volta 33 m, colmo 43 m, guglia 96 m; orientamento dai ring OSM legacy', conf='medium',
           note='volumi parametrici (coro con deambulatorio, transetto, 5 campate, facciata a due torri, contrafforti volanti); tetti gruppo roof, guglia gruppo spire')


# ------------------------------------------------------------------ Arc de Triomphe
def arc():
    r = R(); cx, cy = -4020.7, 2300.3; F = Fr(cx, cy, -25.2)    # u: lungo l'asse dei Champs-Elysees; v: attraverso
    S, FR = '#e3d9c3', '#cfc2a4'
    layers = [(0, 8), (8, 16), (16, 24), (24, 32), (32, 40), (40, 50)]
    for i, (z0, z1) in enumerate(layers):
        f = 0.04 + 0.8 * z1 / 50.0
        for sv in (-1, 1):
            v0, v1 = (7.3, 22.5) if sv > 0 else (-22.5, -7.3)
            for (u0, u1) in ((-11.0, -4.2), (4.2, 11.0)): r.prism(F.rect(u0, u1, v0, v1), z0, z1, S, STO, f, 'body')
            if z0 >= 18.7: r.prism(F.rect(-4.2, 4.2, v0, v1), z0, z1, S, STO, f, 'body')
            else: r.prism(F.rect(-4.2, 4.2, v0, v1), z0, min(z1, 18.7), S, STO, f, 'body') if False else None
        if z0 >= 29.2: r.prism(F.rect(-11.0, 11.0, -7.3, 7.3), z0, z1, S, STO, f, 'body')
        elif z1 > 29.2: r.prism(F.rect(-11.0, 11.0, -7.3, 7.3), 29.2, z1, S, STO, f, 'body')
    # architrave sopra le arcate laterali (z 18.7-24 gia' pieno sopra); fregio, cornicione e attico con rilievi
    r.prism(F.rect(-11.6, 11.6, -23.1, 23.1), 38.0, 40.0, FR, STO, 0.85, 'body')                          # cornicione
    r.prism(F.rect(-10.6, 10.6, -22.1, 22.1), 40.0, 50.0, S, STO, 0.9, 'body')                             # attico
    for sv in (-1, 1):
        for su in (-1, 1):
            r.prism(F.rect(su * 11.0 - 0.2 if su > 0 else su * 11.0 - 0.0, su * 11.0 + (0.5 if su > 0 else 0.0) if su > 0 else su * 11.0 + 0.0, sv * 12.0 - 4.0, sv * 12.0 + 4.0), 5.0, 27.0, FR, STO, 0.45, 'body') if False else None
    # gruppi scultorei (4) ai piedi dei piloni sulle due facce principali
    for su in (-1, 1):
        for sv in (-1, 1):
            r.prism(F.rect(su * 11.0 if su > 0 else su * 11.0 - 0.5, su * 11.0 + 0.5 if su > 0 else su * 11.0, sv * 14.9 - 4.5, sv * 14.9 + 4.5), 4.0, 24.0, FR, STO, 0.3 + 0.05 * (su + 1), 'body')
    r.prism(F.rect(-12.5, 12.5, -24.0, 24.0), 0, 2.5, '#b9ad92', STO, 0.01, 'found', top='#b9ad92')
    r.save(M + 'arc.json', src='fr/en.wikipedia: 50 m x 45 m x 22 m, arco principale 29,19 x 14,62 m, arcate trasversali 18,68 x 8,44 m, 1806-1836', conf='medium',
           note='quattro pilastri con arcate passanti, cornicione e attico; archi a tutto sesto approssimati con aperture rettangolari; gruppi scultorei come lastre')


# ------------------------------------------------------------------ Sacre-Coeur
def sacrecoeur():
    r = R(); cx, cy = -506.2, 3736.5; F = Fr(cx, cy, 75.0)   # u: dalla facciata (SSO) all'abside (NNE) [Guessing]
    W, GR = '#f1ede4', '#d9d3c4'
    r.prism(F.rect(-30, 36, -17, 17), 0, 3.0, GR, STO, 0.02, 'found')
    # navata (1875-1880 coro e cripta, poi navata 1880-1900)
    r.prism(F.rect(-14, 36, -9, 9), 0, 22.0, W, STO, 0.12, 'body')
    r.prism(F.rect(-14, 36, -17, -9), 0, 12.0, W, STO, 0.14, 'body'); r.prism(F.rect(-14, 36, 9, 17), 0, 12.0, W, STO, 0.14, 'body')
    # transetto con absidi
    r.prism(F.rect(10, 26, -26, 26), 0, 22.0, W, STO, 0.2, 'body')
    ax, ay = F.at(36, 0); r.prism(F.ngon(36, 0, 9.0, 12).intersection(F.rect(36, 50, -12, 12)), 0, 22.0, W, STO, 0.22, 'body')
    # facciata e portico (tre arcate, statue equestri)
    r.prism(F.rect(-34, -14, -15, 15), 0, 26.0, W, STO, 0.5, 'body')
    for tt in (-9.0, 0.0, 9.0): r.prism(F.rect(-34.4, -33.6, tt - 3.0, tt + 3.0), 0, 12.0 if tt else 14.0, '#35373a', STO, 0.52, 'body')
    r.prism(F.rect(-34.5, -13.5, -15.5, 15.5), 26.0, 28.0, GR, STO, 0.54, 'body')
    # cupola centrale: tamburo, calotta (a ogiva), lanterna, croce -> 83 m
    x, y = F.at(18.0, 0)
    r.cyl(x, y, 9.5, 22.0, 44.0, W, STO, 0.7, 'dome', 20)
    r.dome(x, y, 9.5, 44.0, 20.0, W, STO, 0.78, 'dome')
    r.cyl(x, y, 3.0, 64.0, 74.0, W, STO, 0.84, 'dome', 10)
    r.cone(x, y, 3.4, 0.4, 74.0, 83.0, W, STO, 0.88, 'dome', 10)
    # quattro cupole minori sugli angoli del transetto
    for su, sv in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        px, py = F.at(18.0 + su * 12.0, sv * 12.0); r.cyl(px, py, 4.5, 22.0, 30.0, W, STO, 0.6, 'dome', 12); r.dome(px, py, 4.5, 30.0, 9.0, W, STO, 0.66, 'dome'); r.cone(px, py, 1.2, 0.2, 39.0, 44.0, W, STO, 0.68, 'dome', 6)
    # campanile ("la Savoyarde"): 84 m, dietro l'abside, 1895-1905
    bx, by = F.at(42.0, -14.0)
    r.prism(F.rect(38.0, 46.0, -18.0, -10.0), 0, 55.0, W, STO, 0.9, 'tower'); r.prism(F.rect(38.4, 45.6, -17.6, -10.4), 55.0, 75.0, W, STO, 0.93, 'tower')
    r.cone(bx, by, 5.0, 0.4, 75.0, 84.0, W, STO, 0.96, 'tower', 4)
    r.save(M + 'sacrecoeur.json', src='fr/en.wikipedia: basilica 1875-1914, cupola 83 m, campanile 84 m, lunghezza ~85 m, pietra bianca di Chateau-Landon', conf='low',
           note='piante e quote stimate da proporzioni note; orientamento stimato')


# ------------------------------------------------------------------ Les Invalides (Dome)
def invalides():
    r = R(); cx, cy = -2738.8, 228.1; F = Fr(cx, cy, 85.0)    # u: verso nord (corte dell'hotel) [Guessing]
    ST, GD, RF = '#d9cdb2', '#e0b341', '#6c7178'
    r.prism(F.rect(-32, 32, -32, 32), 0, 2.5, '#bfb39a', STO, 0.02, 'found')
    # chiesa a croce greca (Hardouin-Mansart 1677-1706): corpo basso, quattro cappelle d'angolo, portico a colonne a sud
    r.prism(F.rect(-24, 24, -24, 24), 0, 27.0, ST, STO, 0.2, 'body')
    for su, sv in ((1, 1), (1, -1), (-1, 1), (-1, -1)): r.prism(F.rect(su * 24 if su > 0 else -34, 34 if su > 0 else su * 24, sv * 24 if sv > 0 else -34, 34 if sv > 0 else sv * 24), 0, 16.0, ST, STO, 0.24, 'body') if False else None
    for sg in (-1, 1):
        r.prism(F.rect(-14, 14, sg * 24, sg * 30), 0, 20.0, ST, STO, 0.25, 'body') if sg else None
    # portico meridionale: due ordini di colonne
    for ordine, (z0, z1, ff) in enumerate(((0.0, 14.0, 0.3), (14.0, 26.0, 0.34))):
        r.prism(F.rect(-24, -20.5, -14, 14), z0, z1, ST, STO, ff, 'body')
        for k in range(8):
            tt = -12.0 + k * 24.0 / 7; r.cyl(*F.at(-23.0, tt), 0.9, z0, z1, '#efe6cf', STO, ff + 0.01, 'body', 8)
    r.prism(F.rect(-25.5, -23.0, -15, 15), 26.0, 28.0, ST, STO, 0.36, 'body')
    # tamburo con colonne, calotta d'oro (doppia: sagoma + lanterna), guglia -> 107 m
    r.cyl(cx, cy, 16.5, 27.0, 48.0, ST, STO, 0.5, 'dome', 28)
    for k in range(16):
        a = 2 * math.pi * k / 16; r.cyl(cx + 17.0 * math.cos(a), cy + 17.0 * math.sin(a), 0.7, 28.0, 46.0, '#efe6cf', STO, 0.52, 'dome', 6)
    r.cyl(cx, cy, 15.0, 48.0, 52.0, ST, STO, 0.56, 'dome', 28)
    r.dome(cx, cy, 14.2, 52.0, 26.0, GD, STO, 0.7, 'dome')
    for k in range(12):   # costole dorate
        a = 2 * math.pi * k / 12
        r.beam((cx + 14.2 * math.cos(a), cy + 14.2 * math.sin(a), 52.0), (cx + 1.0 * math.cos(a), cy + 1.0 * math.sin(a), 78.0), 0.5, 0.5, '#f1cf62', STO, 0.72, 'dome')
    r.cyl(cx, cy, 3.6, 78.0, 90.0, ST, STO, 0.84, 'lantern', 12)
    r.cone(cx, cy, 4.2, 0.4, 90.0, 96.0, GD, STO, 0.9, 'lantern', 10)
    r.cyl(cx, cy, 0.5, 96.0, 107.0, GD, STO, 0.96, 'lantern', 6)
    r.save(M + 'invalides.json', src='fr/en.wikipedia: Eglise du Dome 1677-1706, 107 m, cupola dorata, croce greca; planimetria e quote secondarie stimate', conf='low',
           note='volumi parametrici (corpo a croce, portico a due ordini, tamburo a colonne, calotta con costole dorate, lanterna e guglia)')


# ------------------------------------------------------------------ Pantheon
def pantheon():
    r = R(); cx, cy = -280.4, -748.5; F = Fr(cx, cy, -18.4)    # u: dalla facciata (OSO... WNW) al retro; asse mrr dei ring OSM legacy
    ST, LD, DK = '#d9cdb2', '#59606b', '#2f3034'
    r.prism(F.rect(-52, 52, -42, 42), 0, 2.0, '#bfb39a', STO, 0.01, 'found')
    # corpo a croce greca: braccio principale (u) e trasversale (v), altezza 28 m + tetto
    for i, (s0, s1) in enumerate(((-40.0, -14.0), (-14.0, 14.0), (14.0, 40.0))):
        r.prism(F.rect(s0, s1, -14, 14), 0, 28.0, ST, STO, 0.2 + 0.07 * i, 'body'); r.hip(F.rect(s0, s1, -14, 14), 28.0, 4.5, LD, 0.22 + 0.07 * i, 'roof')
    r.prism(F.rect(-14, 14, -40, 40), 0, 28.0, ST, STO, 0.3, 'body'); r.hip(F.rect(-14, 14, -40, 40), 28.0, 4.5, LD, 0.32, 'roof')
    # portico: 22 colonne corinzie (6 in facciata, 3 file), frontone
    r.prism(F.rect(-52, -41, -17, 17), 0, 2.5, '#cfc2a4', STO, 0.1, 'body')
    k = 0
    for row, s in enumerate((-50.0, -46.0, -42.5)):
        for j in range(6 if row == 0 else 2):
            tt = -14.5 + 29.0 * j / 5.0 if row == 0 else (-14.5 if j == 0 else 14.5); r.cyl(*F.at(s, tt), 1.1, 2.5, 21.0, '#efe6cf', STO, 0.35 + 0.012 * k, 'body', 8); k += 1
    r.prism(F.rect(-51.5, -41.0, -16.5, 16.5), 21.0, 23.0, ST, STO, 0.46, 'body')
    r.gable(F, -51.5, -41.0, -16.5, 16.5, 23.0, 5.5, ST, LD, 0.5, 'roof', 'u')
    r.prism(F.rect(-41.0, -40.0, -14, 14), 2.5, 21.0, DK, STO, 0.36, 'body')
    # tamburo (peristilio di 32 colonne), triplice cupola, lanterna -> 83 m
    r.cyl(cx, cy, 15.0, 28.0, 36.0, ST, STO, 0.62, 'dome', 28)
    r.cyl(cx, cy, 17.0, 36.0, 58.0, ST, STO, 0.7, 'dome', 32)
    for t in range(32):
        a = 2 * math.pi * t / 32; r.cyl(cx + 17.8 * math.cos(a), cy + 17.8 * math.sin(a), 0.5, 37.0, 56.0, '#efe6cf', STO, 0.72, 'dome', 5)
    r.cyl(cx, cy, 16.0, 58.0, 60.0, ST, STO, 0.76, 'dome', 32)
    r.dome(cx, cy, 14.0, 60.0, 15.0, LD, STO, 0.82, 'dome')
    r.cyl(cx, cy, 3.4, 75.0, 82.0, ST, STO, 0.9, 'lantern', 10)
    r.cone(cx, cy, 3.6, 0.3, 82.0, 87.0, LD, STO, 0.94, 'lantern', 8)
    r.save(M + 'pantheon.json', src='fr/en.wikipedia: 1758-1790, 110 x 84 m, portico di 22 colonne, cupola ~83 m; orientamento dai ring OSM legacy', conf='low',
           note='croce greca, portico, tamburo con 32 colonne e triplice cupola semplificata')


# ------------------------------------------------------------------ Tour Montparnasse
def montparnasse():
    r = R(); cx, cy = -2047.4, -1200.2; ang = 50.7
    DK, CAP = '#2b3036', '#1f2328'
    # piano: ellisse "sfaccettata" 62 x 39 m (tre lobi), 210 m, 1969-1973; basamento commerciale basso
    def sec(L, W, n=3):
        e = affinity.scale(circ(0, 0, 1.0, 36), L / 2, W / 2)
        e = affinity.rotate(e, ang, origin=(0, 0)); return affinity.translate(e, cx, cy)
    r.prism(affinity.translate(affinity.rotate(affinity.scale(circ(0, 0, 1.0, 4), 60, 40), ang, origin=(0, 0)), cx, cy), 0, 10.0, '#8a8f98', STO, 0.04, 'podium', top='#6a6f77')
    zs = [10 + 19.0 * i for i in range(11)]
    for i in range(10):
        z0, z1 = zs[i], zs[i + 1]; k = 1.0 - 0.02 * (z0 - 10) / 190.0
        r.prism(sec(61.7 * k, 38.8 * k), z0, z1, DK, 0.5, 0.06 + 0.88 * z1 / 210.0, 'shaft', top=CAP)
    r.prism(sec(57.0, 36.0).buffer(0.0), 200.0, 210.0, CAP, 0.5, 0.97, 'crown')
    r.cyl(cx, cy, 1.0, 210.0, 217.0, '#6a6f77', STO, 0.99, 'crown', 6)
    r.save(M + 'montparnasse.json', src='fr/en.wikipedia: 210 m (209 m al tetto), 1969-1973, ~62 x 39 m; orientamento dai ring OSM legacy', conf='medium',
           note='sezione ellittica approssimata dei 3 lobi; vetro scuro bronzato')


# ------------------------------------------------------------------ Centre Pompidou
def pompidou():
    r = R(); cx, cy = 183.8, 835.7; F = Fr(cx, cy, 70.2)
    BL, GR, YL, RD, WH, GL = '#2a56c6', '#2f9a4d', '#e7c424', '#d8332a', '#e9ecef', '#aab6c2'
    L, Wd, H = 166.0, 60.0, 42.0
    for i in range(6):   # 6 piani, di cui la facciata ovest (+v) con struttura a vista
        z0, z1 = H * i / 6, H * (i + 1) / 6; f = 0.1 + 0.8 * z1 / H
        r.prism(F.rect(-L / 2, L / 2, -Wd / 2, Wd / 2), z0, z1 - 0.8, GL, 0.5, f, 'body', top=WH)
        r.prism(F.rect(-L / 2 - 0.4, L / 2 + 0.4, -Wd / 2 - 0.4, Wd / 2 + 0.4), z1 - 0.8, z1, WH, STO, f + 0.003, 'body')
    r.prism(F.rect(-L / 2, L / 2, -Wd / 2, Wd / 2), H, H + 0.6, WH, STO, 0.95, 'body')
    for j in range(15):   # montanti d'acciaio (struttura a vista) sul lato +v
        uu = -L / 2 + L * j / 14; a = F.at(uu, Wd / 2 + 3.0); r.cyl(a[0], a[1], 0.7, 0.0, H + 2.0, WH, STO, 0.2 + 0.05 * (j % 5), 'frame', 8)
    for z in (7.0, 14.0, 21.0, 28.0, 35.0, 42.0):   # travi reticolari
        a = F.at(-L / 2, Wd / 2 + 3.0); b = F.at(L / 2, Wd / 2 + 3.0); r.beam((a[0], a[1], z), (b[0], b[1], z), 0.9, 0.9, WH, STO, 0.4 + 0.08 * z / 7, 'frame')
    # tubi colorati: blu (aria), verde (acqua), giallo (elettricita'), rosso (circolazione/ascensori) sulla facciata +v e verticali sul -v
    for z, col in ((38.0, BL), (32.0, GR), (26.0, YL)):
        a = F.at(-L / 2 + 6, Wd / 2 + 4.5); b = F.at(L / 2 - 6, Wd / 2 + 4.5); r.beam((a[0], a[1], z), (b[0], b[1], z), 1.6, 1.6, col, STO, 0.6, 'pipes')
    for j in range(6):
        uu = -L / 2 + 14 + j * 28; a = F.at(uu, Wd / 2 + 4.5); r.beam((a[0], a[1], 2.0), (a[0], a[1], 40.0), 1.5, 1.5, RD if j % 2 == 0 else GR, STO, 0.65, 'pipes')
    # scala mobile a tubo (zig-zag lungo la facciata, vetro)
    pts = [(-L / 2 + 8, 0.5)]; z = 0.5; s = -L / 2 + 8
    for k in range(5):
        s2 = s + (L - 30) / 5 * (1 if k % 2 == 0 else -1) * 1.0; z2 = z + 7.0
        a = F.at(s, Wd / 2 + 7.0); b = F.at(s2 if k % 2 == 0 else s, Wd / 2 + 7.0); r.beam((a[0], a[1], z), (b[0], b[1], z2), 2.6, 2.6, '#f0f3f7', 0.5, 0.7, 'escalator'); s, z = (s2 if k % 2 == 0 else s), z2
    r.save(M + 'pompidou.json', src='fr/en.wikipedia: 166 x 60 x 42 m (6 piani), 1971-1977, tubi blu/verdi/gialli/rossi sulla facciata; orientamento dai ring OSM legacy', conf='medium',
           note='scatola a 6 piani con struttura a vista, tubi colorati e scala mobile a zig-zag; lato +v = facciata di Rue Beaubourg (stimata)')


if __name__ == '__main__':
    for n in (sys.argv[1:] or ['eiffel', 'notredame', 'arc', 'sacrecoeur', 'invalides', 'pantheon', 'montparnasse', 'pompidou']): globals()[n]()
