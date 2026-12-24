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
    m.box(-36, 36, -13, 13, 0, 20, W, R); m.box(-13, 13, -34, 34, 0, 20, W, R)              # croce greca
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
    m = M(*P.L(45.43397, 12.340307)); W, PK, DK, RF = '#f3efe4', '#e3b2a0', '#4b3930', '#a9aeb2'
    A, B = 35, 41                                                      # semilati est-ovest (u) e nord-sud (v)
    wings = ((-A, A, -B, -B + 16), (-A, A, B - 16, B), (-A, -A + 16, -B + 16, B - 16), (A - 16, A, -B + 16, B - 16))
    for a0, a1, b0, b1 in wings:
        m.box(a0, a1, b0, b1, 0, 12, W); m.box(a0, a1, b0, b1, 12, 25, PK, RF); m.box(a0 + 3, a1 - 3, b0 + 3, b1 - 3, 25, 28, RF)
    def openings(z0, z1, step, w, c):                                  # facciate sud (acqua) e ovest (piazzetta)
        a = -A + 4
        while a <= A - 4: m.box(a - w / 2, a + w / 2, -B - 0.35, -B, z0, z1, c); a += step
        b = -B + 4
        while b <= B - 4: m.box(-A - 0.35, -A, b - w / 2, b + w / 2, z0, z1, c); b += step
    openings(0.3, 5.0, 4.6, 3.0, DK); openings(6.6, 10.6, 2.3, 1.3, DK); openings(16, 21.5, 9.0, 3.4, DK)
    for a0, a1, b0, b1 in ((-A - 0.5, A + 0.5, -B - 0.5, -B), (-A - 0.5, -A, -B, B + 0.5)):
        m.box(a0, a1, b0, b1, 5.6, 6.4, W); m.box(a0, a1, b0, b1, 11.4, 12.4, W); m.box(a0, a1, b0, b1, 24.6, 25.6, W)
    for k in range(-A + 1, A, 4): m.cone(k, -B + 0.2, 0.8, 0.1, 25.6, 28.6, W, 0.95, 'merlons')
    for k in range(-B + 1, B, 4): m.cone(-A + 0.2, k, 0.8, 0.1, 25.6, 28.6, W, 0.95, 'merlons')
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
