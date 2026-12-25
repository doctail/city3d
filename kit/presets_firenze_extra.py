"""Firenze, soggetti delle schede (opt-in, usati solo dalla story di Firenze): David in marmo, loggia aperta del Mercato Nuovo,
recinto del ghetto, lanterne della Rificolona, case-torri, borgo di Fiesole. Forme stilizzate, scala del David e delle lanterne
esagerata per leggerle dall'alto [non verificata]."""
import math, random
from shapely.geometry import Point, Polygon
from kit.landmarks_kit import Builder, preset, Frame

MARBLE, MARBLE2, BRONZE = '#f4f1e8', '#d9d3c4', '#3f5c4d'
PALE, STONE, ROOF, TOWER, TOWER2 = '#e4dccb', '#c9b794', '#a87460', '#b59572', '#a47f60'


def _frame(ctx, dflt=0.0):
    return Frame(ctx.F.cx, ctx.F.cy, float(ctx.g('ang', dflt)))


@preset('firenze_david')
def david(ctx):
    """David di Michelangelo (copia davanti a Palazzo Vecchio): contrapposto, braccio sinistro alla spalla, ceppo dietro la gamba destra."""
    B = Builder(ctx); F = _frame(ctx); k = float(ctx.g('k', 3.0)); x, y = F.cx, F.cy
    def p(u, v, z): return F.p3(u * k, v * k, z * k)
    def bm(a, b, w, f, c=MARBLE, g='statue'): B.beam(p(*a), p(*b), w * k, w * k, c, f=f, g=g)
    for r, z0, z1 in ((1.9, 0.0, 0.35), (1.25, 0.35, 2.3), (1.45, 2.3, 2.65)):
        B.prism(F.rect(-r * k, r * k, -r * k, r * k), z0 * k, z1 * k, MARBLE2, f=0.1, g='base', simp=0)
    z = 2.65
    bm((0.05, -0.55, z), (0.0, -0.32, z + 2.3), 0.46, 0.2)      # gamba destra (portante)
    bm((0.3, 0.75, z), (0.05, 0.32, z + 2.3), 0.46, 0.2)        # gamba sinistra, scartata
    bm((-0.35, -0.6, z), (-0.2, -0.55, z + 1.3), 0.4, 0.25)     # ceppo
    bm((0.0, -0.05, z + 2.2), (0.0, 0.08, z + 3.0), 0.8, 0.4)   # bacino
    bm((0.0, 0.08, z + 2.9), (0.0, -0.02, z + 4.1), 0.9, 0.5)   # torace
    bm((0.0, -0.62, z + 3.95), (0.0, 0.62, z + 4.05), 0.36, 0.6)   # spalle
    bm((0.0, -0.75, z + 3.95), (0.08, -0.92, z + 2.9), 0.28, 0.7)  # braccio destro lungo il fianco
    bm((0.08, -0.92, z + 2.9), (0.15, -0.85, z + 2.0), 0.24, 0.7)
    bm((0.0, 0.75, z + 3.95), (0.35, 1.2, z + 3.25), 0.28, 0.75)   # braccio sinistro piegato: la mano torna alla spalla
    bm((0.35, 1.2, z + 3.25), (0.3, 0.62, z + 4.25), 0.24, 0.8)
    B.cyl(x, y, 0.2 * k, (z + 4.1) * k, (z + 4.45) * k, MARBLE, f=0.85, g='statue', seg=8)
    B.cyl(x, y, 0.42 * k, (z + 4.45) * k, (z + 4.95) * k, MARBLE, f=0.9, g='statue', seg=10)
    B.dome(x, y, 0.48 * k, (z + 4.95) * k, 0.45 * k, MARBLE2, f=1.0, g='statue')
    B.clear_geoms = [Point(x, y).buffer(float(ctx.g('clear_r', 10.0))), F.rect(-75, 9, -35, 35)]   # piazza aperta a ovest
    return B


@preset('firenze_loggia')
def loggia(ctx):
    """Loggia aperta: colonne e archi, tetto a padiglione; al centro la ruota di marmo, sul lato sud il Porcellino (scala esagerata)."""
    B = Builder(ctx); F = _frame(ctx); l = float(ctx.g('l', 34.0)); w = float(ctx.g('w', 25.0)); h = float(ctx.g('h', 12.0))
    B.prism(F.rect(-l / 2 - 2, l / 2 + 2, -w / 2 - 2, w / 2 + 2), 0, 0.6, '#cfc6b2', f=0.0, g='found', simp=0)
    nx, ny = 5, 4
    pts = [(-l / 2 + l * i / (nx - 1), s * w / 2) for i in range(nx) for s in (-1, 1)]
    pts += [(s * l / 2, -w / 2 + w * j / (ny - 1)) for j in range(1, ny - 1) for s in (-1, 1)]
    for u, v in pts:
        px, py = F.at(u, v); B.cyl(px, py, 0.85, 0.6, h - 1.5, PALE, f=0.3, g='body', seg=8)
    for s in (-1, 1):
        B.prism(F.rect(-l / 2 - 1.2, l / 2 + 1.2, s * w / 2 - 1.1, s * w / 2 + 1.1), h - 1.5, h + 0.8, STONE, f=0.55, g='body', simp=0)
        B.prism(F.rect(s * l / 2 - 1.1, s * l / 2 + 1.1, -w / 2 + 1.1, w / 2 - 1.1), h - 1.5, h + 0.8, STONE, f=0.55, g='body', simp=0)
    B.hip(F.rect(-l / 2 - 2.2, l / 2 + 2.2, -w / 2 - 2.2, w / 2 + 2.2), h + 0.8, 4.5, ROOF, f=0.95, g='roof')
    x, y = F.cx, F.cy
    B.cyl(x, y, 3.4, 0.6, 0.95, '#f2efe6', f=0.4, g='body', seg=20); B.cyl(x, y, 1.7, 0.95, 1.1, '#3f5c4d', f=0.45, g='body', seg=20)
    # Porcellino: cinghiale seduto in bronzo sul basamento, lato sud
    bx, by = F.at(0.0, -w / 2 - 5.0); G = Frame(bx, by, float(ctx.g('ang', 0.0)))
    B.prism(G.rect(-2.6, 2.6, -1.6, 1.6), 0.0, 1.6, PALE, f=0.5, g='body', simp=0)
    B.beam(G.p3(-1.4, 0, 2.4), G.p3(0.8, 0, 4.0), 2.2, 2.2, BRONZE, f=0.6, g='body')
    B.beam(G.p3(0.8, 0, 4.2), G.p3(2.5, 0, 4.4), 1.3, 1.3, BRONZE, f=0.7, g='body')
    for s in (-0.7, 0.7): B.beam(G.p3(0.9, s, 1.6), G.p3(0.9, s, 3.4), 0.6, 0.6, BRONZE, f=0.65, g='body')
    B.clear_geoms = [F.rect(-l / 2 - 16, l / 2 + 16, -w / 2 - 48, w / 2 + 14)]   # piazzetta del mercato
    return B


@preset('ghetto_recinto')
def ghetto(ctx):
    """Il ghetto: recinto alto e continuo con due porte, case strette e alte all'interno."""
    B = Builder(ctx); F = _frame(ctx); l = float(ctx.g('l', 100.0)); w = float(ctx.g('w', 80.0)); h = float(ctx.g('h', 22.0))
    wall = '#f6efd9'
    def seg(u0, u1, v0, v1):
        B.prism(F.rect(u0, u1, v0, v1), 0, h, wall, f=0.3, g='body', top='#5a1f1a', simp=0)
        B.prism(F.rect(u0 - 0.4, u1 + 0.4, v0 - 0.4, v1 + 0.4), h, h + 2.0, '#5a1f1a', f=0.35, g='body', simp=0)
    t = 3.0
    for s in (-1, 1):
        v = s * w / 2
        seg(-l / 2, -5, v - t / 2, v + t / 2); seg(5, l / 2, v - t / 2, v + t / 2)
        u = s * l / 2
        seg(u - t / 2, u + t / 2, -w / 2, w / 2)
        B.prism(F.rect(-7, -5, v - 3, v + 3), 0, h + 5, '#8d3f32', f=0.5, g='body', simp=0)
        B.prism(F.rect(5, 7, v - 3, v + 3), 0, h + 5, '#8d3f32', f=0.5, g='body', simp=0)
        B.prism(F.rect(-7, 7, v - 2, v + 2), h - 4, h + 2, '#8d3f32', f=0.6, g='body', simp=0)
    rnd = random.Random(1571)
    for i in range(6):
        for j in range(4):
            u = -l / 2 + 8 + i * (l - 16) / 5.0; v = -w / 2 + 11 + j * (w - 22) / 3.0
            if abs(u) < 9 and abs(v) < 9: continue
            hh = rnd.uniform(17, 27); q = F.rect(u - 6, u + 6, v - 6.5, v + 6.5)
            B.prism(q, 0, hh, rnd.choice(['#d8b98a', '#c99a72', '#e0cfa8']), a=0.6, f=0.4, g='body', simp=0)
            B.hip(q, hh, 2.6, ROOF, f=0.8, g='roof')
    B.clear_geoms = [F.rect(-l / 2 - 9, l / 2 + 9, s * w / 2 - 9, s * w / 2 + 9) for s in (-1, 1)] + \
        [F.rect(s * l / 2 - 9, s * l / 2 + 9, -w / 2 + 9, w / 2 - 9) for s in (-1, 1)]   # solo il vicolo lungo il muro
    return B


@preset('lanterne')
def lanterne(ctx):
    """Rificolona: file di lanterne di carta accese su pertiche (scala esagerata)."""
    B = Builder(ctx); F = _frame(ctx); l = float(ctx.g('l', 80.0)); w = float(ctx.g('w', 60.0))
    rnd = random.Random(907)
    cols = ['#ff5a36', '#ffc233', '#ff8b1f', '#f23d6d', '#fff1b0', '#47b7d8']
    nx, ny = int(ctx.g('nx', 9)), int(ctx.g('ny', 7))
    for i in range(nx):
        for j in range(ny):
            u = -l / 2 + l * i / (nx - 1) + rnd.uniform(-2.5, 2.5); v = -w / 2 + w * j / (ny - 1) + rnd.uniform(-2.5, 2.5)
            x, y = F.at(u, v); z = rnd.uniform(5.5, 9.0); c = rnd.choice(cols); f = rnd.random()
            B.cyl(x, y, 0.22, 0.0, z, '#4a3b30', f=f, g='body', seg=4)
            B.cyl(x, y, 1.5, z, z + 2.6, c, f=f, g='body', seg=8)
            B.cone(x, y, 1.6, 0.2, z + 2.6, z + 3.6, c, f=f, g='body', seg=8)
    B.clear_geoms = [F.rect(-l / 2 - 3, l / 2 + 3, -w / 2 - 3, w / 2 + 3)]
    return B


@preset('case_torri')
def case_torri(ctx):
    """Selva di case-torri. params: n, r (raggio), z0, z1 (fascia di quota: fino a 30 m = base, sopra = cima da abbattere)."""
    B = Builder(ctx); F = _frame(ctx); n = int(ctx.g('n', 24)); r = float(ctx.g('r', 190.0))
    z0 = float(ctx.g('z0', 0.0)); z1 = float(ctx.g('z1', 30.0)); rnd = random.Random(1250); pts = []
    while len(pts) < n:
        u, v = rnd.uniform(-r, r), rnd.uniform(-r, r)
        if math.hypot(u, v) <= r and all(math.hypot(u - a, v - b) > 34 for a, b in pts): pts.append((u, v))
    clear = []
    for u, v in pts:
        d = rnd.uniform(9.0, 12.0); top = rnd.uniform(0.75, 1.0); c = rnd.choice([TOWER, TOWER2, '#c6a983'])
        q = F.rect(u - d / 2, u + d / 2, v - d / 2, v + d / 2)
        hi = z0 + (z1 - z0) * (top if z0 > 0 else 1.0)
        B.prism(q, z0, hi, c, f=rnd.random(), g='body', simp=0)
        B.prism(F.rect(u - d / 2 - 0.7, u + d / 2 + 0.7, v - d / 2 - 0.7, v + d / 2 + 0.7), hi - 1.6, hi, '#7d5f49', f=1.0, g='body', simp=0)
        clear.append(q.buffer(3.0))
    B.clear_geoms = clear
    return B


@preset('borgo_collina')
def borgo(ctx):
    """Borgo in collina (Fiesole): case sparse che seguono il terreno, teatro romano, cattedrale con campanile, cinta di pietra."""
    B = Builder(ctx); F = _frame(ctx); r = float(ctx.g('r', 230.0)); rnd = random.Random(854); pts = []
    tries = 0
    while len(pts) < int(ctx.g('n', 110)) and tries < 6000:
        tries += 1; u, v = rnd.uniform(-r, r), rnd.uniform(-r * 0.65, r * 0.65)
        if (u / r) ** 2 + (v / (r * 0.65)) ** 2 > 1 or (abs(u) < 42 and abs(v) < 34): continue
        if all(math.hypot(u - a, v - b) > 24 for a, b in pts): pts.append((u, v))
    for u, v in pts:
        a, b, h = rnd.uniform(7, 11), rnd.uniform(5, 7), rnd.uniform(7, 12); q = F.rect(u - a, u + a, v - b, v + b)
        B.prism(q, -3, h, rnd.choice(['#d9c6a0', '#c9b38d', '#e3d6b8']), a=0.6, f=rnd.random(), g='body', simp=0)
        B.hip(q, h, 3.4, rnd.choice(['#b0674e', '#9d5a45']), f=1.0, g='body')
    q = F.rect(-30, 16, -13, 13)
    B.prism(q, -3, 17, PALE, f=0.5, g='body', simp=0); B.hip(q, 17, 6, ROOF, f=0.9, g='body')
    t = F.rect(19, 29, -5, 5)
    B.prism(t, -3, 46, STONE, f=0.6, g='body', simp=0); B.hip(t, 46, 6, ROOF, f=1.0, g='body')
    for k in range(64):     # cinta
        a0, a1 = 2 * math.pi * k / 64, 2 * math.pi * (k + 1) / 64
        p0 = F.p3((r + 16) * math.cos(a0), (r * 0.65 + 16) * math.sin(a0), 2.5)
        p1 = F.p3((r + 16) * math.cos(a1), (r * 0.65 + 16) * math.sin(a1), 2.5)
        B.beam(p0, p1, 4.0, 7.0, '#a9987a', f=0.2, g='body')
    B.clear_geoms = [Point(F.cx, F.cy).buffer(r + 25)]
    return B
