# Sagome di San Marco, Campanile e Palazzo Ducale (formato profile_stack: fette + primitive, metri locali). Forma stilizzata.
import json, math, os
from kit.geo import Proj, load_story
P = Proj.of(load_story('venezia')); OUT = 'cities/venezia/models'; ANG = math.radians(15)   # griglia di San Marco (da impronte OSM)
STONE = 0.0
class M:
    def __init__(s, x, y):
        s.x, s.y = x, y; s.u = (math.cos(ANG), math.sin(ANG)); s.v = (-s.u[1], s.u[0]); s.sl = []; s.pr = []; s.loc = []; s.H = 1.0
    def at(s, a, b): return (round(s.x + s.u[0] * a + s.v[0] * b, 2), round(s.y + s.u[1] * a + s.v[1] * b, 2))
    def box(s, a0, a1, b0, b1, z0, z1, c, top=None, g=None):
        s.H = max(s.H, z1); q = dict(z0=z0, z1=z1, r=[list(s.at(a, b)) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))], c=c, top=top or c, a=STONE)
        if g: q['g'] = g
        s.loc.append((a0, a1, b0, b1)); s.sl.append(q)
    def prim(s, m, args, f, g):
        s.pr.append(dict(m=m, a=args, k=dict(f=round(f, 3), g=g)))
    def dome(s, a, b, r, z, hz, c, f): x, y = s.at(a, b); s.prim('dome', [x, y, r, z, hz, c], f, 'dome'); s.H = max(s.H, z + hz)
    def cyl(s, a, b, r, z0, z1, c, f, g='drum'): x, y = s.at(a, b); s.prim('cyl', [x, y, r, z0, z1, c], f, g); s.H = max(s.H, z1)
    def cone(s, a, b, r0, r1, z0, z1, c, f, g='spire'): x, y = s.at(a, b); s.prim('cone', [x, y, r0, r1, z0, z1, c], f, g); s.H = max(s.H, z1)
    def save(s, n): json.dump(dict(height_m=s.H, slices=s.sl, prims=s.pr), open(f'{OUT}/{n}.json', 'w'))

# San Marco e Campanile: proporzioni dalla nuvola laser della piazza (tools/ref/FONTE.md, CC BY); geometria e colori nostri.
SM = (45.43455, 12.33975)
DOMES = ((0, 0, 10.5), (-23, 0, 8.6), (23, 0, 7.6), (0, -22.5, 8.0), (0, 22.5, 8.0))
PORTALS = ((-18.8, 3.3, 6.0), (-9.5, 3.3, 6.0), (0.0, 4.2, 6.8), (9.5, 3.3, 6.0), (18.8, 3.3, 6.0))   # (b, semiluce, imposta)
UPPER = ((-18.8, 3.6, 15.4), (-9.5, 3.6, 15.4), (0.0, 5.3, 18.6), (9.5, 3.6, 15.4), (18.8, 3.6, 15.4))
def _arch(r, n=7):                                   # semicerchio a gradini: (z0, z1, semilarghezza) sopra l'imposta
    for i in range(n): yield r * i / n, r * (i + 1) / n, r * math.sqrt(max(0.0, 1 - ((i + 0.45) / n) ** 2))
def san_marco():
    m = M(*P.L(*SM)); W, BK, MB, DK, LD, GD, RD, R = '#c4beb0', '#ab907f', '#ccc8bc', '#2e2420', '#848f97', '#b39a63', '#855a50', '#9aa4ac'
    m.box(-36, 36, -13, 13, 0, 20, BK, R); m.box(-13, 13, -34, -13, 0, 20, BK, R); m.box(-13, 13, 13, 34, 0, 20, BK, R)        # croce greca
    for a0, a1 in ((-34, -13), (13, 34)):
        for b0, b1 in ((-30, -13), (13, 30)): m.box(a0, a1, b0, b1, 0, 13, BK, R)                                              # cappelle d'angolo
    m.box(-40, -36, -26, 26, 0, 12.5, W, R)                                                  # fondo del nartece (pareti dei portali)
    edges = [-26.0] + [v for b, hw, _ in PORTALS for v in (b - hw, b + hw)] + [26.0]
    for b0, b1 in zip(edges[::2], edges[1::2]):                                              # piloni sporgenti con colonne
        m.box(-45, -40, b0, b1, 0, 12.5, W)
        for t in (b0 + 0.45, b1 - 0.45):
            m.cyl(-45.4, t, 0.4, 0.8, 4.6, RD, 0.25, 'body'); m.cyl(-45.4, t, 0.4, 5.4, 9.0, MB, 0.3, 'body')
        m.box(-45.9, -45, b0, b1, 4.6, 5.4, MB)
    for b, hw, hs in PORTALS:                                                                # cinque portali profondi: porta, lunetta d'oro, archivolto
        m.box(-40.5, -40, b - hw, b + hw, 0.2, hs, DK); m.box(-41.2, -40, b - hw, b + hw, hs - 0.6, hs, MB)
        for z0, z1, w in _arch(hw):
            m.box(-40.6, -40, b - w, b + w, hs + z0, hs + z1, GD)
            for sg in (-1, 1):
                m.box(-45, -40, *sorted((b + sg * w, b + sg * hw)), hs + z0, hs + z1, W)
                m.box(-45.35, -45, *sorted((b + sg * w, b + sg * (w + 0.55))), hs + z0, hs + z1 + 0.35, RD)
        if hs + hw < 12.5: m.box(-45, -40, b - hw, b + hw, hs + hw, 12.5, W)
        for t in (b - hw * 0.62, b + hw * 0.62): m.box(-42.2, -41.6, t - 0.25, t + 0.25, 0.2, hs - 0.6, MB)
    m.box(-46, -36, -27, 27, 12.5, 13.5, MB, R)                                              # terrazza (loggia dei cavalli)
    for i in range(35): m.cyl(-45.6, -26.3 + i * 52.6 / 34, 0.22, 13.5, 14.6, MB, 0.55, 'body')
    m.box(-45.9, -45.3, -26.8, 26.8, 14.6, 14.9, MB)
    for b, r, zs in UPPER:                                                                   # cinque lunette superiori, fondo mosaico oro
        for t in (b - r - 0.45, b + r + 0.45): m.box(-43, -40, t - 0.45, t + 0.45, 13.5, zs, W)
        m.box(-42, -40, b - r, b + r, 13.5, zs, GD if b else DK)
        for z0, z1, w in _arch(r):
            m.box(-42, -40, b - w, b + w, zs + z0, zs + z1, GD if b else '#57718a')
            for sg in (-1, 1): m.box(-43, -40, *sorted((b + sg * w, b + sg * (w + 0.9))), zs + z0, zs + z1 + 0.6, W)
        m.box(-43, -40, b - r * 0.36, b + r * 0.36, zs + r, zs + r + 0.8, W)
        if b == 0:                                                                           # grande finestrone centrale a raggiera
            for t in (-2.6, 0.0, 2.6): m.box(-42.3, -42, t - 0.2, t + 0.2, 13.5, zs + 3.6, MB)
            m.box(-42.3, -42, -r, r, zs - 0.2, zs + 0.3, MB)
    for a, b, r in DOMES:                                                                    # cupole basse in piombo (stato del 1094)
        m.cyl(a, b, r, 19, 24.5, BK, 0.55); m.cyl(a, b, r + 0.7, 24.5, 26, W, 0.6)
        for k in range(12):
            t = k * math.pi / 6; m.box(a + r * math.cos(t) - 0.5, a + r * math.cos(t) + 0.5, b + r * math.sin(t) - 0.5, b + r * math.sin(t) + 0.5, 21, 23.6, DK)
        m.dome(a, b, r + 0.2, 26, r * 0.66, LD, 0.75); m.cone(a, b, 0.5, 0.05, 26 + r * 0.66, 28.5 + r * 0.66, GD, 0.95)
    m.save('san_marco')

def san_marco_gothic():                              # aggiunte successive: cupole rialzate (XIII sec.), cavalli (1254), coronamento gotico (XIV-XV)
    m = M(*P.L(*SM)); W, LD, GD, BZ, DK = '#ccc8bc', '#8e999f', '#b39a63', '#8a7a4c', '#2e2420'
    for b in (-4.2, -1.45, 1.45, 4.2):                                                       # i quattro cavalli dorati sul bordo della loggia, muso a ovest
        m.box(-46.9, -44.6, b - 0.75, b + 0.75, 13.5, 15.2, W)
        for x in (-46.5, -45.0):
            for t in (-0.42, 0.42): m.box(x - 0.2, x + 0.2, b + t - 0.2, b + t + 0.2, 15.2, 17.0, BZ)
        m.box(-46.9, -44.6, b - 0.68, b + 0.68, 16.8, 18.3, BZ); m.box(-47.5, -46.5, b - 0.38, b + 0.38, 17.8, 19.5, BZ)
        m.box(-48.2, -47.0, b - 0.34, b + 0.34, 18.9, 19.8, BZ)
    for b, r, zs in UPPER:                                                                   # cuspidi fiorite con statue
        top = zs + r + 0.6; h = 5.2 if b == 0 else 3.6
        m.cone(-42.2, b, r * 0.62, 0.15, top, top + h, W, 0.8, 'gable'); m.cyl(-42.2, b, 0.35, top + h - 0.3, top + h + 2.0, W, 0.85, 'crown')
        m.cyl(-42.2, b, 0.55, top + h + 0.5, top + h + 1.2, GD, 0.87, 'crown')
        for sg in (-1, 1):
            for k in (0.45, 0.75):
                t = math.acos(k); m.cone(-42.6, b + sg * (r + 0.5) * math.cos(t), 0.45, 0.05, zs + (r + 0.5) * math.sin(t), zs + (r + 0.5) * math.sin(t) + 2.0, W, 0.82, 'gable')
    for b in (-25.2, -14.15, -6.0, 6.0, 14.15, 25.2):                                        # edicole-pinnacolo tra le lunette
        h = 23.5 if abs(b) < 7 else 21.5
        for da in (-0.8, 0.8):
            for db in (-0.8, 0.8): m.cyl(-42.6 + da, b + db, 0.28, h - 4, h, W, 0.7, 'body')
        m.box(-43.6, -41.6, b - 1.1, b + 1.1, 13.5, h - 4, W); m.box(-43.6, -41.6, b - 1.1, b + 1.1, h, h + 0.6, W)
        m.cone(-42.6, b, 1.25, 0.06, h + 0.6, h + 5.6, W, 0.75, 'spire')
    for a, b, r in DOMES:                                                                    # cupole rialzate in piombo con lanternino
        hz = r * 1.22
        m.cyl(a, b, r + 0.5, 26, 27.2, W, 0.6); m.dome(a, b, r + 0.6, 27.2, hz, LD, 0.75)
        z = 27.2 + hz; m.cyl(a, b, 1.6, z - 0.6, z + 2.8, W, 0.85, 'lantern'); m.dome(a, b, 2.2, z + 2.8, 2.6, LD, 0.9)
        m.cyl(a, b, 0.18, z + 5.2, z + 8.2, GD, 0.95, 'lantern'); m.box(a - 0.15, a + 0.15, b - 0.9, b + 0.9, z + 7.0, z + 7.3, GD)
    m.save('san_marco_gothic')

BR, BR2, CW, CDK = '#94604f', '#7f5244', '#cdc6b7', '#3c2f2a'
def _shaft(m):                                       # canna in mattoni (lato 13 m, cornice a 54.5 m) con lesene e cella
    m.box(-8, 8, -8, 8, 0, 2.5, CW)
    z = 2.5
    while z < 54.5 - 1e-6:
        z1 = min(54.5, z + 6.5); m.box(-6.5, 6.5, -6.5, 6.5, z, z1, BR)
        for t in (-3.9, -1.3, 1.3, 3.9):
            for sg in (-1, 1):
                m.box(t - 0.45, t + 0.45, sg * 6.75 - 0.3, sg * 6.75 + 0.3, z, min(z1, 52), BR2); m.box(sg * 6.75 - 0.3, sg * 6.75 + 0.3, t - 0.45, t + 0.45, z, min(z1, 52), BR2)
        z = z1
    m.box(-7.3, 7.3, -7.3, 7.3, 54.5, 56, CW)
    m.box(-5.6, 5.6, -5.6, 5.6, 56, 61.5, CDK)                                               # cella: quattro arcate per lato
    for t in (-6.2, -3.1, 0.0, 3.1, 6.2):
        for sg in (-1, 1):
            hw = 1.0 if abs(t) > 6 else 0.45
            m.box(t - hw, t + hw, sg * 6 - 0.5, sg * 6 + 0.5, 56, 61.5, CW); m.box(sg * 6 - 0.5, sg * 6 + 0.5, t - hw, t + hw, 56, 61.5, CW)
    for t in (-4.65, -1.55, 1.55, 4.65):                                                     # archi delle arcate
        for z0, z1, w in _arch(1.15, 4):
            for sg in (-1, 1):
                for q in (-1, 1):
                    p0, p1 = sorted((t + q * w, t + q * 1.15))
                    m.box(p0, p1, sg * 6 - 0.45, sg * 6 + 0.45, 60.3 + z0, 60.3 + z1, CW); m.box(sg * 6 - 0.45, sg * 6 + 0.45, p0, p1, 60.3 + z0, 60.3 + z1, CW)

def _top(m):                                         # coronamento del 1513: cornici, attico, cuspide verde, angelo
    GR, GD = '#708a7d', '#b39a63'
    m.box(-7.1, 7.1, -7.1, 7.1, 61.5, 63, CW); m.box(-6.6, 6.6, -6.6, 6.6, 63, 64.5, CW); m.box(-7.3, 7.3, -7.3, 7.3, 64.5, 65.2, CW)
    for i in range(9):
        t = -6.6 + i * 13.2 / 8
        for sg in (-1, 1): m.box(t - 0.22, t + 0.22, sg * 6.8 - 0.2, sg * 6.8 + 0.2, 65.2, 66.6, CW); m.box(sg * 6.8 - 0.2, sg * 6.8 + 0.2, t - 0.22, t + 0.22, 65.2, 66.6, CW)
    m.box(-5.6, 5.6, -5.6, 5.6, 65.2, 74, BR)
    for sg in (-1, 1):                                                                        # riquadri in pietra sulle facce dell'attico
        m.box(-3.8, 3.8, sg * 5.65 - 0.15, sg * 5.65 + 0.15, 68, 72.5, CW); m.box(sg * 5.65 - 0.15, sg * 5.65 + 0.15, -3.8, 3.8, 68, 72.5, CW)
    m.box(-6.3, 6.3, -6.3, 6.3, 74, 75, CW)
    n = 18
    for i in range(n):
        h = 4.9 * (1 - i / n) + 0.3; m.box(-h, h, -h, h, 75 + i * 20.6 / n, 75 + (i + 1) * 20.6 / n, GR, g='crown')
    m.cyl(0, 0, 0.7, 95.4, 96.6, GD, 0.97, 'crown'); m.cone(0, 0, 1.3, 0.1, 96.6, 98.6, GD, 0.99, 'crown')

def campanile():                                     # ricostruito (1912): forma del Cinquecento
    m = M(*P.L(45.43404, 12.33904)); _shaft(m); _top(m); m.save('campanile')
def campanile_old():                                 # prima del 1513: canna e cella con tetto basso a piramide
    m = M(*P.L(45.43404, 12.33904)); _shaft(m); m.box(-6.6, 6.6, -6.6, 6.6, 61.5, 62.2, CW)
    for i in range(8):
        h = 5.2 * (1 - i / 8) + 0.2; m.box(-h, h, -h, h, 62.2 + i * 0.7, 62.9 + i * 0.7, '#8d98a0', g='crown')
    m.save('campanile_old')
def campanile_top():
    m = M(*P.L(45.43404, 12.33904)); _top(m); m.save('campanile_top')

def _M(x, y, deg):
    m = M(x, y); a = math.radians(deg); m.u = (math.cos(a), math.sin(a)); m.v = (-m.u[1], m.u[0]); return m

def fenice():                                         # La Fenice: u verso il campo (facciata neoclassica), sala, torre scenica
    m = _M(71.8, -393.3, 20.7); W, BK, RF, DK, GD, W2 = '#d6d2c7', '#c2bcae', '#848f97', '#2e2420', '#b39a63', '#bab4a5'
    def gable(a0, a1, hw, z, h, c, n=6):
        for i in range(n): m.box(a0, a1, -hw * (1 - i / n), hw * (1 - i / n), z + h * i / n, z + h * (i + 1) / n, c)
    m.box(-20, 28, -17, 17, 0, 17, BK); gable(-20, 28, 17.6, 17, 7, RF)                        # sala
    m.box(-37, -20, -16, 16, 0, 28, BK); gable(-37.4, -19.6, 16.6, 28, 7, RF)                  # torre scenica
    m.box(28, 34, -16, 16, 0, 23, W)                                                           # avancorpo di facciata
    for b in (-7.5, -2.5, 2.5, 7.5): m.cyl(37.5, b, 1.15, 0.8, 9.5, W, 0.4, 'body')
    m.box(34, 39, -9.5, 9.5, 0, 0.8, W2); m.box(34, 39, -9.5, 9.5, 9.5, 11, W)                 # gradino e trabeazione
    for b in (-9, 0, 9): m.box(34, 34.4, b - 2, b + 2, 0.8 if b == 0 else 2.0, 7.5, DK); m.box(34, 34.4, b - 1.8, b + 1.8, 13.0, 19.5, DK)
    gable(32.5, 34.6, 17.0, 23, 8, W, 8)                                                       # frontone
    m.box(34.0, 35.0, -3.0, 3.0, 20.0, 22.6, GD); m.box(34.0, 35.0, -1.2, 1.2, 22.6, 25.0, GD)                                               # la fenice dorata
    m.save('fenice')

def redentore():                                      # Redentore (1577-1592): muri a corsi, facciata, poi tamburo, cupola e campanili (f = ordine di cantiere)
    m = _M(-65.0, -1306.1, 84.1); W, W2, RF, LD, DK, GD = '#dedacc', '#d0ccc0', '#8f5c4c', '#8a949c', '#3a3f45', '#b39a63'
    def q(a0, a1, b0, b1, z0, z1, c, f, g='shaft'): m.box(a0, a1, b0, b1, z0, z1, c, g=g); m.sl[-1]['f'] = f
    def walls(a0, a1, b0, b1, h, f0, f1, n=4, c=W):     # solo i quattro muri: il cantiere resta aperto in alto
        for i in range(n):
            z0, z1, f = h * i / n, h * (i + 1) / n, f0 + (f1 - f0) * i / n
            for r in ((a0, a1, b0, b0 + 1.6), (a0, a1, b1 - 1.6, b1), (a0, a0 + 1.6, b0, b1), (a1 - 1.6, a1, b0, b1)): q(*r, z0, z1, c, f)
    walls(-4, 20, -11, 11, 20, 0.02, 0.36); walls(-22, -4, -15, 15, 20, 0.05, 0.40)
    for b0, b1 in ((-17, -11), (11, 17)):
        walls(-4, 16, b0, b1, 12, 0.10, 0.34, 3); q(-4.3, 16.3, b0 - 0.3, b1 + 0.3, 12, 13.2, RF, 0.52)
    for i in range(5): h = 11.6 * (1 - i / 5); q(-4, 20, -h, h, 20 + i * 1.2, 21.2 + i * 1.2, RF, 0.55 + i * 0.008)
    q(-22.4, -3.6, -15.4, 15.4, 20, 21.6, RF, 0.56)
    for b in (-8.4, -5.0, 5.0, 8.4): q(20, 21.6, b - 0.9, b + 0.9, 0, 17, W2, 0.46)        # facciata: lesene, trabeazione, portale, frontoni
    q(20, 21.0, -11.6, 11.6, 0, 3, W2, 0.44); q(20, 21.8, -10, 10, 17, 19, W, 0.50)
    q(20.9, 21.3, -2.2, 2.2, 3, 11, DK, 0.52); q(20, 22, -3.6, 3.6, 11, 12.4, W, 0.53)
    for i in range(6): h = 9.6 * (1 - i / 6); q(20, 21.6, -h, h, 19 + i * 1.15, 20.15 + i * 1.15, W, 0.58 + i * 0.006)
    for b0, b1 in ((-17, -10.5), (10.5, 17)):
        q(16, 17.4, b0, b1, 0, 12.5, W, 0.48); q(16, 17.6, b0 + 1.5, b1 - 1.5, 12.5, 14.5, W, 0.54)
    m.cyl(-11, 0, 10.6, 21.6, 32, W, 0.66)
    for k in range(10):
        t = k * math.pi / 5; q(-11 + 10.6 * math.cos(t) - 0.6, -11 + 10.6 * math.cos(t) + 0.6, 10.6 * math.sin(t) - 0.6, 10.6 * math.sin(t) + 0.6, 24, 29, DK, 0.69, 'drum')
    m.cyl(-11, 0, 11.1, 32, 33, W2, 0.71); m.dome(-11, 0, 10.6, 33, 11.0, LD, 0.76)
    m.cyl(-11, 0, 2.1, 43.4, 49, W, 0.81, 'lantern'); m.dome(-11, 0, 2.5, 49, 2.6, LD, 0.84); m.cone(-11, 0, 0.6, 0.05, 51.4, 55, GD, 0.86)
    for b in (-11.5, 11.5):
        m.cyl(-19, b, 1.7, 20, 38, W, 0.74, 'body'); m.cone(-19, b, 2.1, 0.1, 38, 46, LD, 0.82)
    m.save('redentore')

def redentore_scaffold():                             # impalcature di legno (pali e tavolati) attorno al cantiere; spariscono a chiesa finita
    m = _M(-65.0, -1306.1, 84.1); WD, WD2 = '#8a6e4e', '#a08a68'
    def q(a0, a1, b0, b1, z0, z1, c, f): m.box(a0, a1, b0, b1, z0, z1, c, g='shaft'); m.sl[-1]['f'] = f
    pts = [(a, b) for a in (-24, -16.5, -9, -1.5, 6, 13.5, 22.4) for b in (-19, 19)] + [(a, b) for a in (-24, 22.4) for b in (-12, -4, 4, 12)]
    for a, b in pts:
        for i in range(4): q(a - 0.35, a + 0.35, b - 0.35, b + 0.35, i * 6.5, (i + 1) * 6.5, WD, 0.02 + i * 0.1)
    for i in range(4):
        z = 6.0 + i * 6.5
        for r in ((-24, 22.6, -19.6, -18.0), (-24, 22.6, 18.0, 19.6), (-24.6, -23.0, -19, 19), (21.9, 23.0, -19, 19)): q(*r, z, z + 0.45, WD2, 0.04 + i * 0.1)
    q(-12, -10, 17.5, 19.5, 26, 40, WD, 0.45); q(-12, -10, 0, 18.5, 39.4, 40, WD2, 0.46)   # antenna di cantiere (gru in legno)
    m.save('redentore_scaffold')

def campanile_rubble():                               # 14 luglio 1902: il cumulo di macerie ai piedi della piazza
    import random
    m = M(*P.L(45.43404, 12.33904)); r = random.Random(1902)
    for i in range(9): h = 15 * (1 - i / 9); m.box(-h, h, -h * 0.85, h * 0.85, i * 1.0, (i + 1) * 1.0, BR2 if i % 3 else BR)
    for i in range(110):
        a, b = r.uniform(-21, 21), r.uniform(-19, 19); z = max(0.0, 9 * (1 - math.hypot(a, b) / 19)); s = r.uniform(0.8, 2.6)
        m.box(a - s, a + s, b - s * 0.6, b + s * 0.6, z, z + r.uniform(0.6, 2.4), r.choice((BR, BR, BR2, CW, CW, '#b7ae9c')))
    m.save('campanile_rubble')

def stucky():                                         # Molino Stucky: fronte neogotico sul canale (v = nord), torre con cuspide, ali a timpani
    m = _M(-1013.0, -964.0, -19.0); BK, BK2, RF, W, DK = '#94604f', '#a37f6d', '#8f5c4c', '#ccc8bc', '#2e2420'
    def wins(a0, a1, z0, z1, dz=5.0, da=5.0, b=0.0):
        z = z0
        while z + 2.6 <= z1:
            a = a0 + 2.0
            while a + 1.8 <= a1: m.box(a, a + 1.8, b, b + 0.35, z, z + 2.6, DK); a += da
            z += dz
    m.box(-50, -18, -30, 0, 0, 30, BK); wins(-50, -18, 3, 28)
    for i in range(7): m.box(-50 + i * 5, -47.4 + i * 5, -2, 0, 30, 32.6, BK2)                  # merli
    m.box(-18, 2, -28, 2.5, 0, 45, BK); wins(-18, 2, 3, 36, b=2.5)                              # torre
    m.box(-19, 3, -29, 3.5, 36.5, 38, W); m.box(-19, 3, -29, 3.5, 45, 46.5, W)
    x, y = m.at(-8, -12.7); m.prim('cone', [x, y, 14.5, 0.3, 46.5, 66, RF], 0.95, 'spire'); m.H = max(m.H, 66)
    for a in (-17, 1):
        for b in (-27, 1.5): m.cyl(a, b, 2.2, 40, 51, BK2, 0.9, 'crown'); m.cone(a, b, 2.8, 0.1, 51, 58, RF, 0.96)
    m.box(2, 52, -34, 0, 0, 22, BK); wins(2, 52, 3, 20)                                         # ali: tre timpani a gradoni
    for c in (10, 27, 44):
        for i in range(6): m.box(c - 8 * (1 - i / 6), c + 8 * (1 - i / 6), -34, 0, 22 + 1.6 * i, 23.6 + 1.6 * i, BK if i % 2 else BK2)
        m.box(c - 0.9, c + 0.9, -1.5, 0.4, 31.6, 34.5, W)
    m.box(-50, 52, 0, 0.6, 14.5, 15.6, W)
    m.save('molino_stucky')

def ducale(save=True):
    m = M(*P.L(45.43397, 12.340307)); W, W2, PK, PK2, DK, RF = '#d6d2c7', '#c2bcae', '#c6aaa0', '#976e64', '#3a2c27', '#9aa0a5'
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
    if save: m.save('palazzo_ducale')
    return m

def palazzo_fasi():   # ali gotiche per data (sud 1340, piazzetta 1424, rio 1483) e il palazzo bizantino di Ziani che sostituiscono
    A, B, D = 35, 41, 14
    zone = {'s': (-99, 99, -99, -B + D), 'w': (-99, -A + D, -B + D, 99), 'e': (-A + D, 99, -B + D, 99)}
    full = ducale(save=False); ux, uy = full.u; vx, vy = full.v
    for k, (a0, a1, b0, b1) in zone.items():
        m = M(full.x, full.y)
        for q, (s0, s1, t0, t1) in zip(full.sl, full.loc):
            c0, c1, d0, d1 = max(s0, a0), min(s1, a1), max(t0, b0), min(t1, b1)
            if c1 - c0 > 0.05 and d1 - d0 > 0.05: m.box(c0, c1, d0, d1, q['z0'], q['z1'], q['c'], q['top'])
        for q in full.pr:
            dx, dy = q['a'][0] - full.x, q['a'][1] - full.y; a, b = dx * ux + dy * uy, dx * vx + dy * vy
            if a0 <= a < a1 and b0 <= b < b1: m.pr.append(q); m.H = max(m.H, 29.2)
        m.save('palazzo_' + k)
    walls = {'s': (-A, A, -B, -B + D), 'w': (-A, -A + D, -B + D, B), 'e': (A - D, A, -B + D, B)}
    for k, w in walls.items():
        m = M(full.x, full.y); boxes = [w] + ([(-A + D, A - D, B - D, B)] if k == 'e' else [])
        for a0, a1, b0, b1 in boxes:
            m.box(a0, a1, b0, b1, 0, 11, '#ab907f')
            for i in range(5): m.box(a0 + i * 0.9, a1 - i * 0.9, b0 + i * 0.9, b1 - i * 0.9, 11 + i * 0.8, 11.8 + i * 0.8, '#8f5c4c')
        if k in 'sw':
            for i in range(-7, 8):
                if k == 's': m.box(i * 4.6 - 1.2, i * 4.6 + 1.2, -B - 0.2, -B, 0, 4.5, '#3a2c27')
                else: m.box(-A - 0.2, -A, i * 3.6 + 6 - 1.0, i * 3.6 + 6 + 1.0, 0, 4.5, '#3a2c27')
        m.save('ziani_' + k)

san_marco(); san_marco_gothic(); campanile(); campanile_old(); campanile_top(); ducale(); palazzo_fasi(); redentore(); redentore_scaffold(); campanile_rubble()

def rialto():
    m = M(259.0, 102.0); ang = math.radians(141); m.u = (math.cos(ang), math.sin(ang)); m.v = (-m.u[1], m.u[0])
    W, RF, DK = '#cfc9ba', '#9fa6ab', '#4b3f36'; L2 = 24.0
    deck = lambda s: 1.2 + 6.3 * max(0.0, 1 - abs(s) / L2)
    under = lambda s: -1.5 + 7.4 * math.sqrt(max(0.0, 1 - (s / 14.0) ** 2))
    s = -L2
    while s < L2 - 1e-6:
        c = s + 1.0; z1 = round(deck(c), 2); z0 = round(min(under(c), z1 - 0.8), 2)
        m.box(s, s + 2, -11, 11, z0, z1, W)                                            # arco unico
        for sg in (-1, 1): m.box(s, s + 2, sg * 10.6 - 0.4, sg * 10.6 + 0.4, z1, z1 + 1.2, '#bab29f')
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
    W, W2, LD, DK, GD = '#d3cfc4', '#bab4a5', '#8f99a3', '#3f3833', '#b39a63'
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

rialto(); salute(); fenice(); stucky()
