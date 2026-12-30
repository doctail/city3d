"""Firenze, soggetti delle schede (opt-in, usati solo dalla story di Firenze): David in marmo, loggia aperta del Mercato Nuovo,
recinto del ghetto, lanterne della Rificolona, case-torri, borgo di Fiesole. Forme stilizzate, scala del David e delle lanterne
esagerata per leggerle dall'alto [non verificata]."""
import math, random
from shapely.geometry import Point, Polygon
from kit.landmarks_kit import Builder, preset, Frame

MARBLE2 = '#d9d3c4'
PALE, STONE, ROOF, TOWER, TOWER2 = '#e4dccb', '#c9b794', '#a87460', '#b59572', '#a47f60'


def _frame(ctx, dflt=0.0):
    return Frame(ctx.F.cx, ctx.F.cy, float(ctx.g('ang', dflt)))


@preset('firenze_david')
def david(ctx):
    """David di Michelangelo (copia davanti a Palazzo Vecchio): qui solo il basamento; la figura e' la scansione in
    cities/firenze/models/real (tools/firenze_real_models.py), posata sopra da build_render."""
    B = Builder(ctx); F = _frame(ctx); x, y = F.cx, F.cy
    for r, z0, z1, f in ((8.0, 0.0, 1.0, 0.0), (5.6, 1.0, 5.4, 0.1), (6.4, 5.4, 6.0, 0.2)):   # f piccoli: basamento pronto prima del cartello
        B.prism(F.rect(-r, r, -r, r), z0, z1, MARBLE2, f=f, g='base', simp=0)
    B.prism(F.rect(-0.5, 0.5, -0.5, 0.5), 5.9, 6.0, MARBLE2, f=1.0, g='base', simp=0)
    B.clear_geoms = [Point(x, y).buffer(float(ctx.g('clear_r', 10.0))), F.rect(-75, 9, -35, 35)]   # piazza aperta a ovest
    return B


@preset('firenze_porcellino')
def porcellino(ctx):
    """Basamento del Porcellino; il cinghiale e' la scansione della statua vera (cities/firenze/models/real)."""
    B = Builder(ctx); F = _frame(ctx)
    B.prism(F.rect(-11.6, 11.6, -9.2, 9.2), 0.0, 1.4, '#b9ab92', f=0.3, g='base', simp=0)
    B.prism(F.rect(-10.2, 10.2, -7.8, 7.8), 1.4, 3.0, PALE, f=0.6, g='base', simp=0)
    B.clear_geoms = []   # la piazzetta la libera la loggia
    return B


@preset('firenze_loggia')
def loggia(ctx):
    """Loggia aperta: colonne e archi, tetto a padiglione; davanti la ruota di marmo (scala esagerata)."""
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
    # la "pietra dello scandalo": ruota di marmo bianco e verde a sei raggi. Vera: al centro, sotto il tetto; qui nella
    # piazzetta davanti (e ingrandita) perche' dall'alto il tetto la nascondeva
    x, y = F.at(-14.0, -w / 2 - 17.0); G = Frame(x, y, float(ctx.g('ang', 0.0)))
    B.cyl(x, y, 10.0, 0.0, 0.5, '#b7a98f', f=0.2, g='body', seg=32)
    B.cyl(x, y, 9.0, 0.5, 1.1, '#2f5745', f=0.3, g='body', seg=32)
    B.cyl(x, y, 7.3, 1.1, 1.3, '#d8d3c4', f=0.4, g='body', seg=32)
    for k in range(6):
        a = math.pi * k / 3 + math.pi / 6
        B.beam(G.p3(0, 0, 1.45), G.p3(8.0 * math.cos(a), 8.0 * math.sin(a), 1.45), 1.2, 0.5, '#2f5745', f=0.6, g='body')
    B.cyl(x, y, 2.3, 1.1, 1.9, '#2f5745', f=0.7, g='body', seg=20)
    B.clear_geoms = [F.rect(-l / 2 - 16, l / 2 + 16, -w / 2 - 48, w / 2 + 14)]   # piazzetta del mercato
    return B


@preset('ghetto_recinto')
def ghetto(ctx):
    """Il ghetto: un isolato fitto di case alte e strette, il muro e' la cortina continua delle case stesse (stesso intonaco),
    due porte (nord e sud), vicoli stretti e una piazzetta. Nessuna fascia vuota attorno."""
    B = Builder(ctx); F = _frame(ctx); l = float(ctx.g('l', 100.0)); w = float(ctx.g('w', 80.0))
    walls = ['#cbb98a', '#d2c497', '#d7d0ba', '#c2ab7d', '#cebf93', '#b89f7a', '#d5cfbc', '#c8b283']   # intonaci e tetti della citta'
    roofs = ['#b38263', '#a8775a', '#bb8b6a', '#ae7e60', '#c09272', '#9f7056', '#b68566', '#aa7b5e']
    rnd = random.Random(1571)

    def house(u0, u1, v0, v1, h, along):
        B.prism(F.rect(u0, u1, v0, v1), 0, h, rnd.choice(walls), a=1.0, f=rnd.uniform(0.05, 0.6), g='body', simp=0)
        B.gable(F, u0, u1, v0, v1, h, rnd.uniform(1.8, 3.0), rnd.choice(walls), rnd.choice(roofs), f=0.8, g='roof', along=along)

    def row(a0, a1, b0, b1, along, lo=26.0, hi=33.0):   # fila di case contigue da a0 ad a1 (along='u' o 'v'), profonde b0..b1
        a = a0
        while a < a1 - 0.1:
            a2 = min(a1, a + rnd.uniform(6.5, 10.5))
            if a1 - a2 < 5.0: a2 = a1
            if along == 'u': house(a, a2, b0, b1, rnd.uniform(lo, hi), 'v')
            else: house(b0, b1, a, a2, rnd.uniform(lo, hi), 'u')
            a = a2
    D, G = 12.0, 4.0                                  # profondita' della cortina, mezza porta
    for v0, v1, sg in ((-w / 2, -w / 2 + D, -1), (w / 2 - D, w / 2, 1)):
        row(-l / 2, -G, v0, v1, 'u'); row(G, l / 2, v0, v1, 'u')
        B.prism(F.rect(-G, G, v0, v1), 9.0, 29.0, '#b89f7a', a=1.0, f=0.5, g='body', simp=0)   # casa sopra la porta
        B.gable(F, -G, G, v0, v1, 29.0, 3.0, '#b89f7a', '#9f7056', f=0.85, g='roof', along='v')
        face = v1 - 0.6 if sg < 0 else v0 + 0.6
        B.prism(F.rect(-G, G, face - 0.6, face + 0.6), 0, 9.0, '#3b3027', f=0.3, g='body', simp=0)   # fondo scuro dell'androne
    for u0, u1 in ((-l / 2, -l / 2 + D), (l / 2 - D, l / 2)):
        row(-w / 2 + D, w / 2 - D, u0, u1, 'v')
    vi0, vi1 = -w / 2 + D + 2.5, w / 2 - D - 2.5      # interno: tre isolati per due, vicoli di 2,5 m
    ui0, ui1 = -l / 2 + D + 2.5, l / 2 - D - 2.5
    du, dv = (ui1 - ui0 - 2 * 2.5) / 3.0, (vi1 - vi0 - 2.5) / 2.0
    for i in range(3):
        for j in range(2):
            u0, v0 = ui0 + i * (du + 2.5), vi0 + j * (dv + 2.5)
            if i == 1:                                 # al centro la piazzetta
                if j == 0: row(u0, u0 + du, v0, v0 + dv - 6.0, 'u', 23.0, 33.0)
                else: row(u0, u0 + du, v0 + 6.0, v0 + dv, 'u', 23.0, 33.0)
                continue
            row(u0, u0 + du, v0, v0 + dv / 2 - 0.2, 'u', 23.0, 33.0); row(u0, u0 + du, v0 + dv / 2 + 0.2, v0 + dv, 'u', 23.0, 33.0)
    B.clear_geoms = [F.rect(-l / 2 - 2, l / 2 + 2, -w / 2 - 2, w / 2 + 2)]
    B.clear_until = 1569.5                             # si toglie solo il tessuto di prima; la citta' dopo resta come nel render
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
