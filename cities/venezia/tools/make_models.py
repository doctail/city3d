# Sagome di San Marco, Campanile e Palazzo Ducale (formato profile_stack: fette + primitive, metri locali). Forma stilizzata.
import json, math, os
from kit.geo import Proj, load_story
P = Proj.of(load_story('venezia')); OUT = 'cities/venezia/models'; ANG = math.radians(15)   # griglia di San Marco (da impronte OSM)
STONE = 0.0
class M:
    def __init__(s, x, y):
        s.x, s.y = x, y; s.u = (math.cos(ANG), math.sin(ANG)); s.v = (-s.u[1], s.u[0]); s.sl = []; s.pr = []; s.H = 1.0
    def at(s, a, b): return (round(s.x + s.u[0] * a + s.v[0] * b, 2), round(s.y + s.u[1] * a + s.v[1] * b, 2))
    def box(s, a0, a1, b0, b1, z0, z1, c, top=None, g=None):
        s.H = max(s.H, z1); q = dict(z0=z0, z1=z1, r=[list(s.at(a, b)) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))], c=c, top=top or c, a=STONE)
        if g: q['g'] = g
        s.sl.append(q)
    def prim(s, m, args, f, g):
        s.pr.append(dict(m=m, a=args, k=dict(f=round(f, 3), g=g)))
    def dome(s, a, b, r, z, hz, c, f): x, y = s.at(a, b); s.prim('dome', [x, y, r, z, hz, c], f, 'dome'); s.H = max(s.H, z + hz)
    def cyl(s, a, b, r, z0, z1, c, f, g='drum'): x, y = s.at(a, b); s.prim('cyl', [x, y, r, z0, z1, c], f, g); s.H = max(s.H, z1)
    def cone(s, a, b, r0, r1, z0, z1, c, f, g='spire'): x, y = s.at(a, b); s.prim('cone', [x, y, r0, r1, z0, z1, c], f, g); s.H = max(s.H, z1)
    def save(s, n): json.dump(dict(height_m=s.H, slices=s.sl, prims=s.pr), open(f'{OUT}/{n}.json', 'w'))

def san_marco():
    m = M(*P.L(45.43455, 12.33975)); W, R, DK, LD, GD = '#efe6d4', '#9aa4ac', '#4a3a32', '#b8c2c8', '#e8b83a'
    m.box(-36, 36, -13, 13, 0, 20, W, R); m.box(-13, 13, -34, -13, 0, 20, W, R); m.box(-13, 13, 13, 34, 0, 20, W, R)              # croce greca
    for a0, a1 in ((-34, -13), (13, 34)):
        for b0, b1 in ((-30, -13), (13, 30)): m.box(a0, a1, b0, b1, 0, 13, '#e2d3bb', R)     # cappelle d'angolo
    m.box(-43, -36, -27, 27, 0, 14, W, R)                                                    # nartece a ovest
    for i, b in enumerate((-21, -10.5, 0, 10.5, 21)):                                        # cinque portali e lunette dorate
        hw = 4.6 if i == 2 else 3.8
        m.box(-43.6, -43, b - hw, b + hw, 0.3, 8.5 if i == 2 else 7.2, DK)
        m.box(-43.8, -43, b - hw, b + hw, 9.5, 13.5, GD)
        m.cone(-43, b, hw, 0.3, 14, 14 + hw * 1.5, W, 0.5, 'gable'); m.cone(-43, b + 5.2, 0.9, 0.1, 13, 23, W, 0.55, 'gable')
    m.cone(-43, -26, 0.9, 0.1, 13, 23, W, 0.55, 'gable')
    for a, b, r, hz in ((0, 0, 10.5, 13.5), (-23, 0, 8.6, 11.5), (23, 0, 7.6, 10), (0, -22.5, 8, 10.5), (0, 22.5, 8, 10.5)):
        m.cyl(a, b, r, 19, 25, W, 0.55); m.cyl(a, b, r + 0.7, 25, 26, '#d8c9ac', 0.6)
        m.dome(a, b, r + 0.4, 26, hz, LD, 0.75)
        z = 26 + hz; m.cyl(a, b, 1.7, z - 0.8, z + 3, W, 0.85, 'lantern'); m.dome(a, b, 2.3, z + 3, 2.6, LD, 0.9); m.cone(a, b, 0.6, 0.05, z + 5.4, z + 9, GD, 0.95)
    m.save('san_marco')

def campanile():
    m = M(*P.L(45.43404, 12.33904)); BR, BR2, W, DK, GR, GD = '#b5563a', '#99452f', '#eee6d6', '#3c2f2a', '#5f9a80', '#e8b83a'
    m.box(-8, 8, -8, 8, 0, 3, W)
    z = 3.0
    while z < 50 - 1e-6:
        z1 = min(50, z + 6.0); m.box(-6, 6, -6, 6, z, z1, BR)
        for t in (-3.6, 0.0, 3.6):                                   # lesene sulle quattro facce
            for sg in (-1, 1):
                m.box(t - 0.6, t + 0.6, sg * 6.25 - 0.3, sg * 6.25 + 0.3, z, z1, BR2); m.box(sg * 6.25 - 0.3, sg * 6.25 + 0.3, t - 0.6, t + 0.6, z, z1, BR2)
        z = z1
    m.box(-7, 7, -7, 7, 50, 51.5, W)
    m.box(-5.4, 5.4, -5.4, 5.4, 51.5, 59.5, DK)                       # cella campanaria: vano scuro dietro le colonne
    for t in (-6.0, -3.0, 0.0, 3.0, 6.0):
        for sg in (-1, 1):
            m.box(t - 0.55, t + 0.55, sg * 6 - 0.55, sg * 6 + 0.55, 51.5, 59.5, W); m.box(sg * 6 - 0.55, sg * 6 + 0.55, t - 0.55, t + 0.55, 51.5, 59.5, W)
    m.box(-7, 7, -7, 7, 59.5, 61.5, W); m.box(-5.8, 5.8, -5.8, 5.8, 61.5, 70, BR, W); m.box(-6.6, 6.6, -6.6, 6.6, 70, 71.5, W)
    n = 16
    for i in range(n):                                                 # cuspide piramidale
        h = 5.8 * (1 - i / n) + 0.3; m.box(-h, h, -h, h, 71.5 + i * 1.45, 71.5 + (i + 1) * 1.45, GR, g='crown')
    m.cyl(0, 0, 0.7, 94.7, 96, GD, 0.97, 'crown'); m.cone(0, 0, 1.3, 0.1, 96, 99.5, GD, 0.99, 'crown')
    m.save('campanile')

def ducale():
    m = M(*P.L(45.43397, 12.340307)); W, W2, PK, PK2, DK, RF = '#f3efe4', '#e2dccd', '#e8a996', '#b96a58', '#3a2c27', '#9aa0a5'
    A, B = 35, 41                                                      # semilati est-ovest (u) e nord-sud (v)
    D = 14                                                             # profondita' delle ali (cortile al centro)
    def face(side, t0, t1, out, inn, z0, z1, c):                       # pezzo su una facciata: t lungo il lato, da `out` m fuori a `inn` m dentro
        if side in 'sn':
            y = -B if side == 's' else B; k = -1 if side == 's' else 1
            m.box(t0, t1, min(y + k * out, y - k * inn), max(y + k * out, y - k * inn), z0, z1, c)
        else:
            x = -A if side == 'w' else A; k = -1 if side == 'w' else 1
            m.box(min(x + k * out, x - k * inn), max(x + k * out, x - k * inn), t0, t1, z0, z1, c)
    def on(side, t, inn):                                              # punto sulla facciata, `inn` m dentro
        return {'s': (t, -B + inn), 'n': (t, B - inn), 'w': (-A + inn, t), 'e': (A - inn, t)}[side]
    wings = ((-A, A, -B, -B + D), (-A, A, B - D, B), (-A, -A + D, -B + D, B - D), (A - D, A, -B + D, B - D))
    for a0, a1, b0, b1 in wings:                                       # corpo arretrato sotto (ombra di portico e loggia), pieno sopra
        ia0, ia1 = a0 + (3.5 if a0 == -A else 0), a1 - (3.5 if a1 == A else 0); ib0, ib1 = b0 + (3.5 if b0 == -B else 0), b1 - (3.5 if b1 == B else 0)
        m.box(ia0, ia1, ib0, ib1, 0, 12.6, DK); m.box(a0, a1, b0, b1, 12.6, 25, PK, RF)
        m.box(a0 + 2, a1 - 2, b0 + 2, b1 - 2, 25, 26.2, RF); m.box(a0 + 4.5, a1 - 4.5, b0 + 4.5, b1 - 4.5, 26.2, 27.6, RF)
    for side, L in (('s', A), ('n', A), ('w', B), ('e', B)):
        n = int(round(2 * L / 5.0)); st = 2 * L / n                    # portico: colonne tozze e archi a sesto acuto
        for i in range(n + 1):
            t = -L + i * st; t0, t1 = max(-L, t - 0.8), min(L, t + 0.8)
            x, y = on(side, t, 0.7)
            m.cyl(x, y, 0.8, 0, 3.8, W, 0.3); m.cone(x, y, 0.8, 2.0, 3.8, 5.4, W, 0.35, 'gable')
        face(side, -L, L, 0.3, 1.2, 5.4, 6.4, W)
        st2 = st / 2                                                   # loggia: colonnine fitte, trafori (occhi scuri) e cornice
        for i in range(2 * n + 1):
            t = -L + i * st2
            x, y = on(side, t, 0.4)
            m.cyl(x, y, 0.35, 6.4, 9.6, W, 0.45); m.cone(x, y, 0.35, 1.0, 9.6, 10.4, W, 0.5, 'gable')
        face(side, -L, L, 0.25, 0, 7.3, 7.6, W2)
        face(side, -L, L, 0, 0.9, 10.4, 12.6, W)
        for i in range(0, 2 * n, 2 if side in 'ne' else 1):
            t = -L + (i + 0.5) * st2
            face(side, t - 0.45, t + 0.45, 0.12, 0, 11.0, 12.1, DK)
        for r in range(5 if side in 'sw' else 0):                      # facciata alta: losanghe bianche e rosso scuro
            z = 13.9 + r * 2.2; t = -L + 1.5 + (2.0 if r % 2 else 0); j = 0
            while t < L - 1.0:
                c = W if (j + r // 2) % 2 == 0 else PK2
                face(side, t - 0.45, t + 0.45, 0.1, 0, z - 1.0, z + 1.0, c); face(side, t - 1.2, t + 1.2, 0.08, 0, z - 0.4, z + 0.4, c)
                t += 4.0; j += 1
        nw = int(2 * L // 12) if side in 'sw' else 0                                          # grandi finestre ogivali incorniciate, balcone al centro
        for i in range(nw):
            t = -L + (i + 0.5) * 2 * L / nw
            face(side, t - 2.0, t + 2.0, 0.3, 0, 15.4, 21.4, W); face(side, t - 1.4, t + 1.4, 0.4, 0, 16, 20.6, DK)
            face(side, t - 0.8, t + 0.8, 0.4, 0, 20.6, 21.9, DK); face(side, t - 0.15, t + 0.15, 0.5, 0, 16, 20.6, W)
        face(side, -4, 4, 1.4, 0, 14.6, 15.4, W); face(side, -0.5, 0.5, 0.7, 0, 21.9, 26, W)
        face(side, -L, L, 0.4, 0, 12.6, 13.0, W); face(side, -L, L, 0.5, 0.4, 24.6, 25.4, W)
        k = -L + 0.8                                                   # merlatura bianca fitta
        while k <= L - 0.6:
            x, y = on(side, k, 0.0)
            m.cyl(x, y, 0.55, 25.4, 26.8, W, 0.93, 'merlons'); m.cone(x, y, 0.75, 0.08, 26.8, 29.2, W, 0.95, 'merlons'); k += 2.4
    m.save('palazzo_ducale')

san_marco(); campanile(); ducale()

def rialto():
    m = M(259.0, 102.0); ang = math.radians(141); m.u = (math.cos(ang), math.sin(ang)); m.v = (-m.u[1], m.u[0])
    W, RF, DK = '#efe9da', '#9fa6ab', '#4b3f36'; L2 = 24.0
    deck = lambda s: 1.2 + 6.3 * max(0.0, 1 - abs(s) / L2)
    under = lambda s: -1.5 + 7.4 * math.sqrt(max(0.0, 1 - (s / 14.0) ** 2))
    s = -L2
    while s < L2 - 1e-6:
        c = s + 1.0; z1 = round(deck(c), 2); z0 = round(min(under(c), z1 - 0.8), 2)
        m.box(s, s + 2, -11, 11, z0, z1, W)                                            # arco unico
        for sg in (-1, 1): m.box(s, s + 2, sg * 10.6 - 0.4, sg * 10.6 + 0.4, z1, z1 + 1.2, '#d9d0bc')
        if 4 <= abs(c) <= 20:                                                          # due file di botteghe
            for sg in (-1, 1):
                m.box(s, s + 2, sg * 4.8 - 2.2, sg * 4.8 + 2.2, z1, z1 + 4.0, W, RF)
                m.box(s + 0.45, s + 1.55, sg * 7.0 - 0.15, sg * 7.0 + 0.15, z1 + 0.3, z1 + 2.8, DK)
                m.box(s, s + 2, sg * 4.8 - 2.5, sg * 4.8 + 2.5, z1 + 4.0, z1 + 4.6, RF)
        s += 2
    z = deck(0)
    for sg in (-1, 1): m.box(-3.5, 3.5, sg * 4.8 - 2.4, sg * 4.8 + 2.4, z, z + 6.5, W, RF)
    m.box(-3.8, 3.8, -7.4, 7.4, z + 6.5, z + 7.8, W, RF); m.box(-2.6, 2.6, -5, 5, z + 7.8, z + 9, RF)
    m.save('rialto')

def salute():
    global ANG
    old = ANG; ANG = math.radians(8); m = M(*P.L(45.43068, 12.33472)); ANG = old      # u = est, v = nord (facciata sul Canal Grande)
    W, W2, LD, DK, GD = '#f1ede2', '#d9d2c2', '#8f99a3', '#3f3833', '#e8b83a'
    def octa(r, z0, z1, c, top=None, g=None, b=0.0):
        m.H = max(m.H, z1)
        q = dict(z0=z0, z1=z1, c=c, top=top or c, a=STONE, r=[list(m.at(r * math.cos(math.pi / 8 + k * math.pi / 4), b + r * math.sin(math.pi / 8 + k * math.pi / 4))) for k in range(8)])
        if g: q['g'] = g
        m.sl.append(q)
    octa(24, 0, 1.5, W2); octa(22, 1.5, 17, W); octa(22.8, 17, 18.4, W2, LD)
    for k in range(8):                                                                # cappelle: finestre e timpani
        a = k * math.pi / 4; x, y = 20.6 * math.cos(a), 20.6 * math.sin(a)
        m.box(x - 1.6, x + 1.6, y - 1.6, y + 1.6, 4, 12, DK); m.cone(x, y, 4.2, 0.2, 18.4, 23, W, 0.4, 'gable')
    octa(13.5, 18.4, 24, W, LD)
    for k in range(16):                                                               # le volute (orecchioni)
        a = k * math.pi / 8 + math.pi / 16
        for r, z1 in ((17.5, 22.0), (15.8, 24.5), (14.2, 27.0)):
            x, y = r * math.cos(a), r * math.sin(a); m.cyl(x, y, 1.5, 18.4, z1, W, 0.5, 'drum')
        m.cone(17.5 * math.cos(a), 17.5 * math.sin(a), 0.8, 0.1, 22, 25, W, 0.55, 'gable')
    m.cyl(0, 0, 12, 24, 34, W, 0.6)
    for k in range(16):
        a = k * math.pi / 8; x, y = 12.1 * math.cos(a), 12.1 * math.sin(a); m.box(x - 0.7, x + 0.7, y - 0.7, y + 0.7, 26, 31.5, DK)
    m.cyl(0, 0, 13, 34, 35.5, W2, 0.65); m.dome(0, 0, 12.6, 35.5, 15, LD, 0.75)
    m.cyl(0, 0, 3.2, 49.8, 57, W, 0.85, 'lantern'); m.dome(0, 0, 3.8, 57, 4, LD, 0.9); m.cone(0, 0, 1.0, 0.05, 61, 66, GD, 0.95)
    m.box(-11, 11, 20, 24.5, 1.5, 22, W); m.box(-4, 4, 24.5, 24.9, 1.5, 13, DK)       # portale a nord
    for t in (-9, -6, 6, 9): m.cyl(t, 25.2, 0.9, 1.5, 19, W2, 0.3, 'body')
    m.box(-12, 12, 20, 25.8, 22, 23.6, W2); m.cone(0, 23, 9, 0.3, 23.6, 30, W, 0.45, 'gable')
    m.box(-12, 12, -41, -20, 0, 18, W, LD)                                            # presbiterio con seconda cupola
    m.cyl(0, -31, 7, 18, 27, W, 0.6); m.dome(0, -31, 7.4, 27, 9, LD, 0.75); m.cone(0, -31, 1.0, 0.05, 36, 41, W, 0.9)
    for sg in (-1, 1):                                                                # due campaniletti
        m.box(sg * 12 - 2.2, sg * 12 + 2.2, -44, -39.6, 0, 36, W); m.cone(sg * 12, -41.8, 2.8, 0.1, 36, 44, LD, 0.9)
    m.save('salute')

rialto(); salute()
