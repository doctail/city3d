"""Monumenti di Valencia per la camera alta (profile_stack con 'prims'). Parametrici: piante dalle impronte del catasto
(data_valencia_src/buildings.json.gz), quote e forme da conoscenza generale del monumento, NON rilevate: conf medium/low.
Uso (radice repo): python tools/valencia_profiles.py [nome ...] -> cities/valencia/models/<nome>.json
Coordinate: metri locali di Valencia, x est, y nord. 'f' = frazione 0..1 della sequenza di cantiere."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prim_kit import R, Fr, circ, STO, WIN
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely import affinity

M = 'cities/valencia/models/'
os.makedirs(M, exist_ok=True)
ST, ST2, DK = '#d6c29a', '#b9a47c', '#2b2620'
GT = '#eedcae'
TILE, TILE2, WHITE, GLASS, BRICK = '#b0583a', '#8f4630', '#eeeee8', '#5f93b0', '#a8603f'


def crown(r, geom, z, c, f, mw=1.5, mh=2.0, gap=1.4, g='top', tip=False):
    """merli lungo il bordo di un poligono (tip = punta a piramide, merli 'a corona' della Llotja)."""
    ring = geom.buffer(-0.45, join_style=2).exterior
    n = max(4, int(ring.length / (mw + gap)))
    for i in range(n):
        p = ring.interpolate((i + 0.5) / n, normalized=True); q = ring.interpolate(((i + 0.5) / n + 0.002) % 1.0, normalized=True)
        F = Fr(p.x, p.y, math.degrees(math.atan2(q.y - p.y, q.x - p.x)))
        r.prism(F.rect(-mw / 2, mw / 2, -0.45, 0.45), z, z + mh, c, STO, f, g)
        if tip: r.cone(p.x, p.y, 0.7, 0.05, z + mh, z + mh + 1.2, c, STO, f + 0.001, g, 4)


def arch(r, F, a, t, w, h, z0, c, f, g, d=0.5):
    """portale/finestra ad arco scuro sulla faccia a t costante (rettangolo + ogiva a gradini)."""
    r.prism(F.rect(a - w / 2, a + w / 2, t - d / 2, t + d / 2), z0, z0 + h - w / 2, c, STO, f, g)
    for i in range(3):
        k = [0.9, 0.68, 0.36][i]
        r.prism(F.rect(a - w / 2 * k, a + w / 2 * k, t - d / 2, t + d / 2), z0 + h - w / 2 + i * w / 6, z0 + h - w / 2 + (i + 1) * w / 6, c, STO, f + 0.001, g)


# ------------------------------------------------------------------ Torres de Serrans (1392-98)
def serrans():
    r = R(); F = Fr(-18, 438, -22.0)          # u lungo il fronte, v+ verso il fiume (fuori)
    L = F.poly([(-27, -10), (-27, 6), (-19, 15), (-9, 15), (-5, 9), (-5, -10)])
    Rg = F.poly([(7, -10), (7, 9), (11, 15), (21, 15), (29, 6), (29, -10)])
    for T in (L, Rg):
        r.prism(T.buffer(1.2, join_style=2), 0, 3.0, ST2, STO, 0.02, 'found')
        r.prism(T, 3.0, 27.0, GT, STO, 0.1, 'towers')
        r.prism(T.buffer(1.5, join_style=2), 27.0, 28.4, ST2, STO, 0.35, 'towers')      # ballatoio su beccatelli
        r.prism(T.buffer(1.3, join_style=2), 28.4, 30.2, GT, STO, 0.36, 'towers', top='#9a866a')
        crown(r, T.buffer(1.3, join_style=2), 30.2, GT, 0.45, mw=1.9, mh=2.6, gap=1.7, g='towers')
    B = F.rect(-5, 7, -10, 9)
    r.prism(B, 0, 22.0, GT, STO, 0.12, 'body', top='#9a866a')
    arch(r, F, 1.0, 9.1, 9.6, 14.6, 0.0, ST2, 0.2, 'body', d=0.4)                     # ghiera chiara/scura attorno al portale
    arch(r, F, 1.0, 9.3, 7.2, 13.0, 0.0, DK, 0.24, 'body', d=0.6)
    arch(r, F, 1.0, -10.1, 7.0, 12.5, 0.0, DK, 0.24, 'body')
    r.prism(F.rect(-5.4, 7.4, 8.6, 10.4), 15.2, 20.0, ST2, STO, 0.3, 'body')           # galleria traforata sopra l'arco
    for i in range(6): r.prism(F.rect(-4.6 + i * 2.0, -3.4 + i * 2.0, 10.2, 10.7), 16.0, 19.2, DK, STO, 0.32, 'body')
    crown(r, B, 22.0, GT, 0.4)
    for T in (L, Rg):                                                                 # beccatelli scuri sotto il ballatoio
        ring = T.buffer(1.0, join_style=2).exterior
        n = int(ring.length / 3.0)
        for i in range(n):
            q = ring.interpolate((i + 0.5) / n, normalized=True)
            r.prism(circ(q.x, q.y, 0.75, 4), 24.6, 27.0, DK, STO, 0.34, 'towers')
    for a in (-17.0, 19.0):
        for z0 in (8.0, 18.0): arch(r, F, a, 15.1, 2.2, 4.5, z0, DK, 0.5, 'towers')
    for a in (-16.0, 1.0, 18.0):                                                        # retro aperto: arconi su piu' piani (lato citta')
        for z0 in (13.0, 20.0) if a != 1.0 else (14.0,): arch(r, F, a, -10.2, 8.0 if a != 1.0 else 6.0, 6.0, z0, DK, 0.55, 'towers')
    r.save(M + 'serrans.json', src='impronta catastale + conoscenza generale (due torri poligonali, ballatoio merlato, arco)', conf='medium')


# ------------------------------------------------------------------ Torres de Quart (1441-60)
def quart():
    r = R(); F = Fr(-697, 55, 89.0)           # u verso nord, v+ verso ovest (fuori)
    for a in (-16.0, 6.0):
        T = unary_union([F.rect(a - 8.5, a + 8.5, -6, 2), F.ngon(a, 2, 8.5, 20)])
        r.prism(T.buffer(1.0, join_style=1), 0, 3.0, ST2, STO, 0.02, 'found')
        r.prism(T, 3.0, 29.0, GT, STO, 0.1, 'towers')
        r.prism(T.buffer(0.9), 29.0, 30.4, ST2, STO, 0.6, 'top', top='#9a866a')
        r.prism(T.buffer(0.4).difference(T.buffer(-0.6)) if False else T.buffer(-1.5), 30.4, 31.0, '#8a765c', STO, 0.7, 'top')
        crown(r, T.buffer(0.9), 30.4, GT, 0.85, mw=1.2, mh=1.2)
        # buchi delle cannonate (1808): macchie scure sulla faccia tonda
        for j, (ang, z) in enumerate(((-50, 9), (-22, 15), (-5, 7), (12, 20), (30, 12), (48, 17), (-38, 22), (22, 5), (-12, 25), (40, 24), (2, 13))):
            x, y = F.at(a + 8.55 * math.sin(math.radians(ang)), 2 + 8.55 * math.cos(math.radians(ang)))
            r.prism(circ(x, y, 0.75 + 0.25 * (j % 3), 7), z, z + 1.3, DK, STO, 0.4, 'towers')
    B = F.rect(-9, -1, -8, 3)
    r.prism(B, 0, 22.0, GT, STO, 0.3, 'body', top='#9a866a')
    arch(r, F, -5.0, 3.1, 6.0, 11.0, 0.0, DK, 0.45, 'body')
    arch(r, F, -5.0, -8.1, 6.0, 11.0, 0.0, DK, 0.45, 'body')
    crown(r, B, 22.0, GT, 0.8, mw=1.2, mh=1.2)
    r.save(M + 'quart.json', src='impronta catastale + conoscenza generale (due torri semicilindriche, segni delle cannonate)', conf='medium')


# ------------------------------------------------------------------ Cattedrale (con Puerta de los Hierros 1703-41)
def cathedral():
    r = R(); F = Fr(61, 33, 58.0)             # u verso l'abside (NE), v+ verso NO; Micalet a (-51, +23)
    ROOF = '#a9573b'
    def wing(s0, s1, t0, t1, h, rh, f, g, along='u'):
        r.prism(F.rect(s0, s1, t0, t1), 0, h, ST, STO, f, g)
        r.gable(F, s0, s1, t0, t1, h, rh, ST, ROOF, f + 0.02, 'roof', along)
    wing(-50, 6, -11, 6, 26, 6, 0.15, 'body')                                   # navata centrale
    wing(20, 42, -11, 6, 26, 6, 0.08, 'body')                                   # presbiterio
    for t0, t1, up in ((-24, -11, 1), (6, 18, -1)):                             # navate laterali
        for s0, s1 in ((-50, 6), (20, 42)):
            r.prism(F.rect(s0, s1, t0, t1), 0, 16, ST, STO, 0.12, 'body')
            r.lean(F, s0, s1, t0, t1, 16, 4, ST, ROOF, 0.14, 'roof', up)
    wing(6, 20, -30, 29, 26, 6, 0.2, 'body', 'v')                               # transetto
    ap = F.ngon(42, -2.5, 20, 12).intersection(F.rect(42, 70, -30, 25))
    r.prism(ap, 0, 15, ST, STO, 0.05, 'body', top=ROOF)                          # deambulatorio
    ap2 = F.ngon(42, -2.5, 9.5, 10).intersection(F.rect(42, 60, -20, 15))
    r.prism(ap2, 15, 26, ST, STO, 0.06, 'body', top=ROOF)
    for k in range(5):                                                          # cappelle radiali
        a = math.radians(-70 + 35 * k); x, y = F.at(42 + 19 * math.cos(a), -2.5 + 19 * math.sin(a))
        r.prism(circ(x, y, 4.5, 8), 0, 17, ST, STO, 0.07, 'body', top=ROOF)
    # cappella del Santo Caliz: blocco quadrato alto con tetto a padiglione (SO, lato sud)
    r.prism(F.rect(-46, -30, -34, -22), 0, 22, ST2, STO, 0.3, 'body'); r.hip(F.rect(-46, -30, -34, -22), 22, 5, ROOF, 0.32, 'roof')
    # cimborrio: ottagono a due piani di grandi finestre gotiche
    cx, cy = F.at(13, -2.5)
    O = F.ngon(13, -2.5, 10.5, 8, 22.5)
    r.prism(O, 26, 32, ST, STO, 0.55, 'crossing')
    for lvl, (z0, z1, f) in enumerate(((32, 40, 0.62), (41.5, 49, 0.74))):
        r.prism(F.ngon(13, -2.5, 9.2, 8, 22.5), z0, z1, '#6f6656', STO, f, 'crossing')
        for i in range(8):
            a = math.radians(22.5 + 45 * i + 58)
            x, y = cx + 9.6 * math.cos(a), cy + 9.6 * math.sin(a)
            r.prism(circ(x, y, 1.15, 4), z0, z1 + 2.2, ST, STO, f + 0.01, 'crossing')
        r.prism(F.ngon(13, -2.5, 10.4, 8, 22.5), z1, z1 + 1.5, ST2, STO, f + 0.03, 'crossing')
    r.cone(cx, cy, 9.6, 1.0, 50.5, 55.0, ROOF, STO, 0.9, 'crossing', 8)
    # porta degli Apostoli (testata NO del transetto): rosone e portale
    arch(r, F, 13, 29.2, 6.5, 11.0, 0.0, DK, 0.5, 'facade')
    x, y = F.at(13, 29.4)
    r.prism(F.rect(10.2, 15.8, 29.0, 29.6), 16.0, 21.6, DK, STO, 0.52, 'facade')
    # Puerta de los Hierros: facciata barocca concava, chiara, con frontone ovale (gruppo 'hierros')
    HW = '#eadfc4'
    for k, (t0, t1, s) in enumerate(((-16, -10, -54.5), (-10, -5, -52.5), (-5, 3, -51.0), (3, 8, -52.5), (8, 14, -54.5))):
        r.prism(F.rect(s, -49.5, t0, t1), 0, 25 if k == 2 else (22 if k in (1, 3) else 17), HW, STO, 0.2 + 0.05 * k, 'hierros')
    arch(r, F, 0, 0, 0.1, 0.2, 0.0, DK, 0.5, 'hierros')
    r.prism(F.rect(-51.6, -50.9, -3.6, 1.6), 0.0, 10.0, DK, STO, 0.55, 'hierros')
    r.prism(F.rect(-51.6, -50.9, -3.0, 1.0), 14.0, 18.5, DK, STO, 0.6, 'hierros')
    r.prism(F.rect(-51.5, -49.5, -4.0, 2.0), 25, 28, HW, STO, 0.75, 'hierros'); r.prism(F.rect(-51.3, -49.7, -2.5, 0.5), 28, 30.5, HW, STO, 0.8, 'hierros')
    # ordini leggibili da lontano: cornicioni scuri, colonne chiare a tutta altezza, medaglione ovale sopra il portone
    CO = '#8a7458'
    for z in (11.5, 20.0):
        r.prism(F.rect(-52.0, -50.9, -5.4, 3.4), z, z + 1.1, CO, STO, 0.65, 'hierros')
        r.prism(F.rect(-53.4, -52.4, -10.2, -5.0), z, z + 1.0, CO, STO, 0.66, 'hierros'); r.prism(F.rect(-53.4, -52.4, 3.0, 8.2), z, z + 1.0, CO, STO, 0.66, 'hierros')
    for t in (-5.0, -3.9, 1.9, 3.0):
        x, y = F.at(-52.1, t); r.prism(circ(x, y, 0.55, 8), 0, 20.0, '#fbf3de', STO, 0.7, 'hierros')
    x, y = F.at(-51.8, -1); r.prism(circ(x, y, 1.9, 10), 20.8, 24.6, '#fbf3de', STO, 0.85, 'hierros', top=CO)
    r.prism(F.rect(-53.9, -53.4, -2.2, 0.2), 21.6, 23.8, DK, STO, 0.87, 'hierros')
    x, y = F.at(-50.5, -1); r.cone(x, y, 0.6, 0.1, 30.5, 33.5, '#c9a94a', STO, 0.95, 'hierros', 6)
    for t in (-15.0, 13.0, -9.0, 7.0):
        x, y = F.at(-53.0 if abs(t + 1) > 10 else -51.5, t); r.cone(x, y, 0.9, 0.1, 17 if abs(t + 1) > 10 else 22, 21 if abs(t + 1) > 10 else 26, HW, STO, 0.85, 'hierros', 6)
    r.save(M + 'cathedral.json', src='impronta catastale + conoscenza generale (croce latina, cimborrio ottagonale, Puerta de los Hierros)', conf='medium')


# ------------------------------------------------------------------ Llotja de la Seda (1483-98)
def llotja():
    r = R(); F = Fr(-223, -102, -49.0)        # v- verso la piazza del Mercat
    S = F.rect(-3, 21, -19, 19); C = F.rect(-31, -12, -19, -9); T = F.rect(-12, -3, -19, -8); Bk = F.rect(-30, -3, 11, 20)
    r.prism(S.buffer(0.8, join_style=2), 0, 1.5, ST2, STO, 0.02, 'found')
    r.prism(S, 0, 19.0, ST, STO, 0.1, 'body', top=TILE2)
    r.prism(S.buffer(0.5, join_style=2), 17.6, 19.0, ST2, STO, 0.4, 'body', top=TILE2)
    crown(r, S, 19.0, ST, 0.5, mw=1.6, mh=2.2, gap=1.8, tip=True)
    for a in (2.5, 9.0, 15.5):                                                 # grandi finestre e portali gotici
        arch(r, F, a, -19.1, 2.8, 8.0, 7.0, DK, 0.45, 'body'); arch(r, F, a, 19.1, 2.8, 8.0, 7.0, DK, 0.45, 'body')
    arch(r, F, 9.0, -19.2, 3.6, 6.0, 0.0, DK, 0.47, 'body')
    r.prism(T, 0, 29.0, ST, STO, 0.3, 'towers', top=TILE2); r.prism(T.buffer(0.6, join_style=2), 27.6, 29.0, ST2, STO, 0.6, 'towers', top=TILE2)
    crown(r, T, 29.0, ST, 0.8, mw=1.4, mh=1.8, gap=1.2, tip=True)
    for z0 in (12.0, 21.0): arch(r, F, -7.5, -19.2, 2.0, 4.5, z0, DK, 0.55, 'towers')
    r.prism(C, 0, 16.0, ST, STO, 0.55, 'body', top=TILE); r.prism(C.buffer(0.7, join_style=2), 15.0, 16.4, ST2, STO, 0.7, 'body', top=TILE)
    for i in range(7):                                                         # loggia del Consulado
        a = -29.0 + i * 2.6; arch(r, F, a, -19.1, 1.5, 3.4, 11.0, DK, 0.65, 'body')
        x, y = F.at(a, -18.6); r.cone(x, y, 0.55, 0.05, 16.4, 18.6, ST, STO, 0.9, 'top', 6)
    for a in (-26.0, -18.0): arch(r, F, a, -19.1, 2.4, 5.0, 2.0, DK, 0.68, 'body')
    r.prism(Bk, 0, 8.0, ST, STO, 0.75, 'body', top=TILE); r.prism(F.rect(-31, -30, -9, 11), 0, 7.0, ST, STO, 0.78, 'body', top=ST2)
    r.prism(F.rect(-29, -4, -8, 10), 0, 0.4, '#a89a72', STO, 0.8, 'court')
    for a in (-25, -18, -11):
        for t in (-3, 5):
            x, y = F.at(a, t); r.cyl(x, y, 0.4, 0.4, 2.4, '#6b4a2f', STO, 0.9, 'court', 6); r.dome(x, y, 2.4, 2.0, 3.0, '#4f7a37', STO, 0.92, 'court')
    r.save(M + 'llotja.json', src='impronta catastale + conoscenza generale (sala con merli a corona, torre centrale, Consulado, giardino)', conf='medium')


# ------------------------------------------------------------------ Mercat Central (1915-28)
def mercat():
    r = R(); F = Fr(-275, -198, 82.0)
    P = F.poly([(-55, 29), (-36, 38), (-27, 43), (-3, 44), (6, 36), (16, 43), (35, 44), (36, 36), (52, 20), (50, -23), (16, -60), (-3, -61), (-4, -42), (-21, -26), (-40, -27), (-55, -13)])
    r.prism(P, 0, 9.0, BRICK, WIN, 0.1, 'body', top='#8d8272')
    r.prism(P.buffer(0.7, join_style=2).difference(P.buffer(-1.2, join_style=2)) if False else P.buffer(0.6, join_style=2), 9.0, 10.0, '#dcc9a0', STO, 0.25, 'body', top='#8d8272')
    # navate a falde (tegole) affiancate, con lucernario chiaro sul colmo
    t = -58.0; i = 0
    while t < 44:
        clip = P.buffer(-2.0, join_style=2).intersection(F.rect(-60, 60, t, t + 12.0))
        for g in (clip.geoms if hasattr(clip, 'geoms') else [clip]):
            if g.is_empty or g.area < 25: continue
            pts = [F.to_local(x, y) for x, y in g.exterior.coords]
            s0, s1 = min(p[0] for p in pts), max(p[0] for p in pts); t0, t1 = min(p[1] for p in pts), max(p[1] for p in pts)
            if t1 - t0 < 4: continue
            r.gable(F, s0, s1, t0, t1, 10.0, 3.6, '#dcc9a0', TILE if i % 2 else '#bd6a45', 0.35 + 0.02 * i, 'roof', 'u')
            r.prism(F.rect(s0 + 2, s1 - 2, (t0 + t1) / 2 - 1.3, (t0 + t1) / 2 + 1.3), 12.6, 14.4, '#9fc2c4', STO, 0.4 + 0.02 * i, 'roof')
        t += 12.0; i += 1
    # cupola centrale: tamburo di vetrate, cupola ceramica, lanterna e la 'cotorra' segnavento
    cx, cy = F.at(0, 0)
    r.prism(F.ngon(0, 0, 17.0, 8, 22.5), 9.0, 19.0, BRICK, WIN, 0.55, 'domes')
    r.prism(F.ngon(0, 0, 18.0, 8, 22.5), 19.0, 20.4, '#dcc9a0', STO, 0.6, 'domes')
    r.cyl(cx, cy, 13.5, 20.4, 24.0, '#9fc2c4', STO, 0.65, 'domes', 16)
    r.dome(cx, cy, 14.0, 24.0, 10.0, '#3f7d86', STO, 0.75, 'domes')
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        for z0, z1, r0, r1 in ((24.0, 29.0, 14.3, 12.6), (29.0, 33.0, 12.6, 8.0), (33.0, 34.6, 8.0, 3.0)):
            r.beam((cx + r0 * math.cos(a), cy + r0 * math.sin(a), z0), (cx + r1 * math.cos(a), cy + r1 * math.sin(a), z1), 0.8, 0.8, '#e3b64f', STO, 0.8, 'domes')
    r.cyl(cx, cy, 3.0, 33.5, 39.0, '#e8d9b0', WIN, 0.88, 'domes', 8); r.cone(cx, cy, 3.6, 0.3, 39.0, 43.0, '#3f7d86', STO, 0.92, 'domes', 8)
    r.cyl(cx, cy, 0.3, 43.0, 47.0, DK, STO, 0.96, 'domes', 5); r.beam((cx - 2.2, cy, 46.5), (cx + 2.2, cy, 46.5), 0.5, 1.6, '#3fae4f', STO, 0.98, 'domes')
    for a, b in ((44, 22), (-40, 30), (0, -52), (-45, -12)):                  # cupolini
        x, y = F.at(a * 0.92, b * 0.92)
        r.cyl(x, y, 4.0, 9.0, 16.0, BRICK, WIN, 0.7, 'domes', 8); r.dome(x, y, 4.6, 16.0, 4.0, '#3f7d86', STO, 0.78, 'domes')
    r.save(M + 'mercat.json', src='impronta catastale + conoscenza generale (cupola centrale con segnavento a pappagallo)', conf='medium')


# ------------------------------------------------------------------ Estacio del Nord (1906-17)
def nord():
    r = R(); F = Fr(-141, -1000, 75.0)        # u+ = nord (facciata sulla calle de Xativa)
    CR, OR = '#e9dcb8', '#c8692f'
    r.prism(F.rect(-122, 76, -26, 20), 0, 8.0, BRICK, WIN, 0.05, 'shed', top='#6d6a66')
    for k, (z, w) in enumerate(((8.0, 23.0), (12.0, 19.0), (15.0, 13.0), (17.0, 6.0))):
        r.prism(F.rect(-122, 76, -3 - w, -3 + w), z, z + (4.0 if k == 0 else 3.0 if k == 1 else 2.0), '#8c9aa2' if k % 2 else '#7d8b93', STO, 0.2 + 0.05 * k, 'shed')
    for s in range(-118, 75, 14): r.beam((*F.at(s, -26), 10.0), (*F.at(s, -3), 19.5), 0.7, 0.7, '#3e4448', STO, 0.35, 'shed'); r.beam((*F.at(s, -3), 19.5), (*F.at(s, 20), 10.0), 0.7, 0.7, '#3e4448', STO, 0.35, 'shed')
    r.prism(F.rect(76, 92, -37, 33), 0, 15.0, CR, WIN, 0.45, 'body', top=TILE)
    r.prism(F.rect(75.6, 92.4, -37.4, 33.4), 15.0, 16.4, OR, STO, 0.55, 'body', top=TILE)
    for t0, t1, h in ((-38, -26, 21.0), (-9, 5, 23.0), (22, 34, 21.0)):        # tre padiglioni
        r.prism(F.rect(75.0, 94.0, t0, t1), 0, h, CR, WIN, 0.6, 'towers', top=TILE)
        r.prism(F.rect(74.6, 94.4, t0 - 0.4, t1 + 0.4), h, h + 1.4, OR, STO, 0.7, 'towers', top=TILE)
        tm = (t0 + t1) / 2
        for st in (t0 + 1.2, t1 - 1.2):                                        # pinnacoli a ceramica arancio
            x, y = F.at(92.8, st); r.cyl(x, y, 1.3, h + 1.4, h + 5.0, OR, STO, 0.85, 'top', 8); r.dome(x, y, 1.5, h + 5.0, 1.8, '#d9a03a', STO, 0.9, 'top')
        r.prism(F.rect(93.0, 94.2, tm - 3.5, tm + 3.5), h + 1.4, h + 4.6, CR, STO, 0.8, 'towers')
    x, y = F.at(93.6, -2); r.prism(F.rect(94.0, 94.6, -4.4, 0.4), 16.6, 21.0, '#f4f4ee', STO, 0.92, 'top')       # orologio
    r.cyl(x, y, 0.4, 27.6, 29.0, DK, STO, 0.94, 'top', 5); r.beam((*F.at(93.6, -6.5), 30.0), (*F.at(93.6, 2.5), 30.0), 0.6, 1.2, '#b58b32', STO, 0.96, 'top')   # aquila
    for t in (-19, -13, 11, 17):
        arch(r, F, 92.1, t, 0.1, 0.2, 0, DK, 0.6, 'body')
        r.prism(F.rect(91.8, 92.5, t - 2.2, t + 2.2), 0.0, 7.0, DK, STO, 0.6, 'body')
    r.prism(F.rect(93.8, 94.5, -6.0, 2.0), 0.0, 9.5, DK, STO, 0.62, 'body')
    r.save(M + 'nord.json', src='impronta catastale + conoscenza generale (facciata a tre padiglioni, aquila, tettoia di ferro)', conf='medium')


# ------------------------------------------------------------------ palazzi della piazza
def _east_edge(P, sign):
    """lato della pianta piu' esposto verso est (sign=1) o ovest (-1): (p0, p1) del lato lungo con x media estrema."""
    pts = list(P.exterior.coords)
    E = [(a, b) for a, b in zip(pts, pts[1:]) if math.dist(a, b) > 18]
    return max(E, key=lambda e: sign * (e[0][0] + e[1][0]) / 2)


def _palace(r, P, side, stone, roof, h):
    r.prism(P, 0, h, stone, WIN, 0.1, 'body', top=roof)
    r.prism(P.buffer(0.6, join_style=2), h, h + 1.2, '#efe6cf', STO, 0.45, 'body', top=roof)
    inner = P.buffer(-14, join_style=2)
    if not inner.is_empty:
        inner = max(getattr(inner, 'geoms', [inner]), key=lambda g: g.area)
        r.prism(inner, h + 1.2, h + 1.4, '#4a443c', STO, 0.5, 'court')
    a, b = _east_edge(P, side)
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    F = Fr(m[0], m[1], ang)                      # u lungo la facciata; v verso l'interno o l'esterno secondo il verso
    inward = 1 if P.contains(Point(*F.at(0, 4))) else -1
    return F, inward, math.dist(a, b)


def cityhall():
    r = R(); F0 = Fr(-138, -600, 69.0)
    P = F0.poly([(-40, 37), (48, 35), (44, -18), (-6, -42), (-38, -47)])
    CR, SL = '#e6d6ae', '#596069'
    F, k, L = _palace(r, P, 1, CR, TILE, 20.0)
    x, y = F.at(0, 6 * k)
    r.prism(F.rect(-7, 7, *sorted((0.3 * k, 12 * k))), 0, 30.0, CR, WIN, 0.55, 'towers')
    r.prism(F.rect(-7.6, 7.6, *sorted((-0.3 * k, 12.6 * k))), 30.0, 31.4, '#efe6cf', STO, 0.62, 'towers')
    r.cyl(x, y, 4.2, 31.4, 40.0, CR, STO, 0.68, 'towers', 8)
    r.prism(F.rect(-1.8, 1.8, *sorted((1.4 * k, 1.9 * k))), 33.5, 37.0, '#f7f7f0', STO, 0.7, 'towers')   # orologio
    r.cyl(x, y, 3.0, 40.0, 45.0, '#e6d6ae', WIN, 0.75, 'towers', 8); r.dome(x, y, 3.8, 45.0, 4.0, SL, STO, 0.82, 'towers'); r.cyl(x, y, 0.4, 49.0, 54.0, DK, STO, 0.95, 'towers', 5)
    for s in (-L / 2 + 6, L / 2 - 6):
        x, y = F.at(s, 6 * k); r.cyl(x, y, 6.0, 0, 26.0, CR, WIN, 0.6, 'towers', 12); r.cyl(x, y, 6.6, 26.0, 27.2, '#efe6cf', STO, 0.7, 'towers', 12)
        r.dome(x, y, 5.6, 27.2, 6.5, SL, STO, 0.8, 'towers'); r.cyl(x, y, 0.4, 33.7, 36.5, DK, STO, 0.95, 'towers', 5)
    r.save(M + 'cityhall.json', src='impronta catastale + conoscenza generale (torre dell\'orologio, due cupole angolari); pianta semplificata', conf='low')


def correos():
    r = R(); F0 = Fr(40, -641, -88.0)
    P = F0.poly([(-27, 21), (3, 19), (3, 22), (20, 22), (20, 10), (34, 12), (33, -10), (11, -18), (-26, -23)])
    CR = '#ded3bb'
    F, k, L = _palace(r, P, -1, CR, '#8b7f70', 20.0)
    x, y = F.at(0, 9 * k)
    r.cyl(x, y, 9.0, 0, 27.0, CR, WIN, 0.55, 'towers', 16); r.cyl(x, y, 9.8, 27.0, 28.4, '#efe6cf', STO, 0.62, 'towers', 16)
    r.dome(x, y, 8.4, 28.4, 6.0, '#7c6a8a', STO, 0.7, 'dome')
    # traliccio metallico con globo (antenna del telegrafo)
    for a in (45, 135, 225, 315):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        r.beam((x + 6 * ca, y + 6 * sa, 33.0), (x + 1.6 * ca, y + 1.6 * sa, 47.0), 0.8, 0.8, '#3b3f44', STO, 0.82, 'tower')
    for z, rr in ((37.0, 4.3), (42.0, 2.9), (47.0, 1.6)):
        for i in range(8):
            a0, a1 = math.radians(45 * i), math.radians(45 * (i + 1))
            r.beam((x + rr * math.cos(a0), y + rr * math.sin(a0), z), (x + rr * math.cos(a1), y + rr * math.sin(a1), z), 0.45, 0.45, '#3b3f44', STO, 0.86, 'tower')
    r.cyl(x, y, 1.0, 47.0, 49.0, '#3b3f44', STO, 0.9, 'tower', 8); r.dome(x, y, 2.6, 51.4, 2.6, '#c9a94a', STO, 0.93, 'tower')
    r.cyl(x, y, 2.6, 49.8, 51.4, '#c9a94a', STO, 0.93, 'tower', 12); r.cyl(x, y, 0.25, 54.0, 57.0, DK, STO, 0.97, 'tower', 5)
    r.save(M + 'correos.json', src='impronta catastale + conoscenza generale (torre metallica con globo)', conf='low')


# ------------------------------------------------------------------ Citta' delle arti e delle scienze
def _vesica(F, a, b, n=18, c=0.0):
    top = [(c - a + 2 * a * i / n, b * math.sin(math.pi * i / n) ** 0.8) for i in range(n + 1)]
    bot = [(c + a - 2 * a * i / n, -b * math.sin(math.pi * i / n) ** 0.8) for i in range(1, n)]
    return F.poly(top + bot)


def hemisferic():
    """l'occhio: sfera dell'IMAX sotto un guscio a mandorla, aperto ai lati (le 'palpebre')."""
    r = R(); F = Fr(1883, -2058, -41.0); W = '#f1f1ea'
    r.prism(_vesica(F, 50, 24), 0, 1.2, '#cfd3cf', STO, 0.02, 'found')
    cx, cy = F.at(0, 0)
    r.cyl(cx, cy, 13.0, 1.2, 4.0, '#8f9aa0', STO, 0.1, 'sphere', 20)
    r.dome(cx, cy, 13.5, 4.0, 15.0, '#aeb9bd', STO, 0.3, 'sphere')              # la pupilla
    n = 24
    def H(s): return 27.0 * max(0.0, 1 - (s / 52.0) ** 2) ** 0.85
    for sg in (-1, 1):                                                          # palpebre: bordo ad arco + costole
        def E(i):
            s = -50 + 100 * i / n; return s, sg * (3.0 + 21.0 * max(0.0, 1 - (s / 50.0) ** 2))
        for i in range(n):
            s0, t0 = E(i); s1, t1 = E(i + 1)
            r.beam((*F.at(s0, t0), 2.0 + H(s0) * 0.55), (*F.at(s1, t1), 2.0 + H(s1) * 0.55), 2.2, 1.6, W, STO, 0.55, 'lids')
            r.beam((*F.at(s0, t0 * 0.55), 1.0 + H(s0) * 0.93), (*F.at(s1, t1 * 0.55), 1.0 + H(s1) * 0.93), 3.6, 1.0, W, STO, 0.7, 'shell')
        for i in range(2, n - 1, 2):
            s, t = E(i)
            r.beam((*F.at(s, sg * 24.0 * max(0.0, 1 - (s / 50.0) ** 2)), 1.0), (*F.at(s, t), 2.0 + H(s) * 0.55), 0.7, 0.7, W, STO, 0.6, 'lids')
            r.beam((*F.at(s, t), 2.0 + H(s) * 0.55), (*F.at(s, t * 0.55), 1.0 + H(s) * 0.93), 1.4, 0.8, W, STO, 0.65, 'lids')
    for i in range(n):                                                          # guscio di copertura (solo la calotta)
        s0, s1 = -50 + 100 * i / n, -50 + 100 * (i + 1) / n; sm = (s0 + s1) / 2
        w = 0.55 * (3.0 + 21.0 * max(0.0, 1 - (sm / 50.0) ** 2))
        r.prism(F.rect(s0, s1, -w, w), H(sm) * 0.93 + 0.2, H(sm) + 1.0, W, STO, 0.8, 'shell')
    for i in range(n):
        s0, s1 = -54 + 108 * i / n, -54 + 108 * (i + 1) / n
        r.beam((*F.at(s0, 0), H(s0) + 2.6), (*F.at(s1, 0), H(s1) + 2.6), 1.4, 1.4, '#dfe2dc', STO, 0.95, 'crest')
    r.save(M + 'hemisferic.json', src='impronta catastale + conoscenza generale (occhio: guscio, palpebre, sfera IMAX)', conf='medium')


def museu():
    """Museu de les Ciencies: lungo corpo a 'scheletro', vetrata a nord, contrafforti a sud."""
    r = R(); F = Fr(2075, -2157, -40.0); W, G = '#f1f1ea', '#5f93b0'
    r.prism(F.rect(-104, 104, -34, 40), 0, 1.0, '#cfd3cf', STO, 0.02, 'found')
    r.prism(F.rect(-98, 98, -18, 22), 1.0, 28.0, G, 0.5, 0.15, 'body', top=W)
    n = 14
    for j in range(n + 1):
        s = -98 + 196 * j / n; f = 0.25 + 0.6 * j / n
        def bm(t0, z0, t1, z1, w=2.0, g='ribs', df=0.0): r.beam((*F.at(s, t0), z0), (*F.at(s, t1), z1), w, w, W, STO, f + df, g)
        bm(34, 1, 27, 22); bm(27, 22, 20, 38); bm(27, 22, 20, 28, 1.4)          # albero a nord (vetrata)
        bm(-32, 1, -20, 31, 2.6); bm(-24, 1, -20, 16, 1.6); bm(-20, 31, -8, 40, 1.8)   # contrafforte a sud (costole)
        bm(20, 38, -8, 40, 1.4, df=0.02)
    for j in range(n):                                                          # copertura a denti di sega
        s0 = -98 + 196 * j / n; s1 = s0 + 196 / n
        r.wedge(F.rect(s0, s1, -18, 22), 28.0, 29.5, 37.0, F.u, W, W, STO, 0.55 + 0.02 * j, 'roof')
    for sg in (-1, 1): r.wedge(F.rect(*sorted((sg * 98, sg * 122)), -12, 18), 0, 26.0 if sg < 0 else 3.0, 3.0 if sg < 0 else 26.0, F.u, W, W, STO, 0.85, 'ends')
    r.save(M + 'museu.json', src='impronta catastale + conoscenza generale (corpo lungo con costole bianche)', conf='medium')


def oceanografic():
    """l'edificio a ninfea: 8 petali bianchi sottili che salgono verso l'esterno (Los Submarinos)."""
    r = R(); cx, cy = 2457.0, -2454.0; W = '#f3f3ec'
    r.cyl(cx, cy, 27.0, 0, 1.0, '#e4e2da', STO, 0.02, 'found', 32)
    r.cyl(cx, cy, 10.0, 1.0, 6.5, '#8fb4c4', WIN, 0.1, 'body', 16)
    Fo = Fr(cx, cy, -40.0)
    x, y = Fo.at(-72, -18)                                                    # voliera: sfera a reticolo
    r.cyl(x, y, 17.0, 0, 2.0, '#cfd3cf', STO, 0.04, 'found', 24); r.dome(x, y, 16.0, 2.0, 24.0, '#8fa6ad', STO, 0.15, 'sphere')
    for k in range(10):
        a = math.radians(36 * k)
        pts = [(16.4, 2.0), (15.0, 11.0), (11.5, 19.0), (6.0, 24.5), (0.2, 26.6)]
        for (r0, z0), (r1, z1) in zip(pts, pts[1:]):
            r.beam((x + r0 * math.cos(a), y + r0 * math.sin(a), z0), (x + r1 * math.cos(a), y + r1 * math.sin(a), z1), 0.7, 0.7, W, STO, 0.2, 'sphere')
    # padiglioni (22 dic sera): gusci a mandorla con base vetrata verde-acqua, volta curva a fette e costole bianche (prima: tre scatole)
    for u, v, L, Wd, ang, f in ((58, 30, 52, 22, -8, 0.2), (28, -60, 66, 20, 6, 0.25), (-30, 58, 42, 20, -16, 0.3)):
        x, y = Fo.at(u, v); G_ = Fr(x, y, -40.0 + ang); a_, b_ = L / 2, Wd / 2
        r.prism(_vesica(G_, a_ + 2, b_ + 2), 0, 0.8, '#cfd3cf', STO, 0.04, 'found')
        r.prism(_vesica(G_, a_ - 2, b_ - 2), 0.8, 4.0, '#5f93b0', WIN, f, 'body')
        n = 7
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            k = math.sqrt(max(0.0, 1 - t0 * t0))
            r.prism(_vesica(G_, a_ * (1 - 0.22 * t0 * t0), b_ * (0.16 + 0.84 * k)), 4.0 + 6.5 * t0, 4.0 + 6.5 * t1, W, STO, f + 0.02 + 0.01 * i, 'roof')
        for j in range(-3, 4):
            s_ = a_ * 0.24 * j; w_ = b_ * math.cos(math.pi * s_ / (2 * a_)) ** 0.8
            top = 10.8 * (1 - 0.16 * (s_ / a_) ** 2)
            for sg in (-1, 1):
                r.beam((*G_.at(s_, sg * (w_ + 1.2)), 0.8), (*G_.at(s_, sg * w_ * 0.45), top), 0.5, 0.5, W, STO, f + 0.1, 'ribs')
        r.beam((*G_.at(-a_ * 0.8, 0), 11.2), (*G_.at(a_ * 0.8, 0), 11.2), 0.9, 0.9, '#9fc0cf', STO, f + 0.12, 'ribs')
    x, y = Fo.at(-20, -16); r.cyl(x, y, 9.0, 0, 3.5, '#cfd3cf', STO, 0.3, 'body', 24); r.cyl(x, y, 7.4, 3.5, 3.9, '#4f9fc0', STO, 0.34, 'body', 24)   # vasca rotonda
    for k in range(8):
        a = math.radians(45 * k + 1)
        def P(rr, da=0.0, z=None): q = (cx + rr * math.cos(a + da), cy + rr * math.sin(a + da)); return q if z is None else (*q, z)
        # volta: tre fasce sottili a quota crescente verso la punta
        for i, (r0, w0, z0, r1, w1, z1) in enumerate(((1, 0.05, 7.0, 9, 0.34, 7.4), (9, 0.34, 7.4, 18, 0.30, 10.0), (18, 0.30, 10.0, 26, 0.03, 15.0))):
            f = 0.3 + 0.07 * k + 0.01 * i
            for j in range(6):
                t = (j + 0.5) / 6 * 2 - 1
                lift = 1.6 * (1 - t * t)
                r.beam(P(r0, w0 * t, z0 + lift * (i > 0)), P(r1, w1 * t, z1 + lift * (i < 2)), 2.2 if i else 1.2, 0.5, W, STO, f, 'petals')
        for s in (-1, 1): r.beam(P(18, s * 0.30, 10.0), P(12, s * 0.20, 1.0), 0.8, 0.8, W, STO, 0.35 + 0.07 * k, 'petals')
        r.beam(P(8, 0, 8.0), P(20, 0, 4.0), 5.0, 0.4, '#5f93b0', STO, 0.32 + 0.07 * k, 'petals')
    r.save(M + 'oceanografic.json', src='impronta catastale (stella a 8 lobi) + conoscenza generale', conf='medium')


def agora():
    """Agora: mandorla blu alta, con cresta di costole bianche."""
    r = R(); F = Fr(2240, -2363, -40.0); BL, W = '#2f63a8', '#eef0ee'
    r.prism(_vesica(F, 46, 34), 0, 1.0, '#cfd3cf', STO, 0.02, 'found')
    levels = [(1, 18, 1.0), (18, 32, 0.96), (32, 44, 0.87), (44, 54, 0.74), (54, 62, 0.56), (62, 68, 0.34)]
    for i, (z0, z1, k) in enumerate(levels): r.prism(_vesica(F, 43 * (0.55 + 0.45 * k), 31 * k), z0, z1, BL, STO, 0.1 + 0.1 * i, 'body', top='#3a74bd')
    def H(s): return 72.0 * max(0.0, 1 - (s / 46.0) ** 2) ** 0.45
    n = 16
    for i in range(n):
        s0, s1 = -46 + 92 * i / n, -46 + 92 * (i + 1) / n
        r.beam((*F.at(s0, 0), H(s0) + 1), (*F.at(s1, 0), H(s1) + 1), 2.0, 2.0, W, STO, 0.75 + 0.01 * i, 'crest')
    for j in range(1, n, 2):
        s = -46 + 92 * j / n
        for sg in (-1, 1):
            w = 31 * math.sin(math.pi * (s + 46) / 92) ** 0.8
            r.beam((*F.at(s, sg * (w + 1)), 1.0), (*F.at(s, sg * w * 0.7), H(s) * 0.72), 1.0, 1.0, W, STO, 0.9, 'ribs')
            r.beam((*F.at(s, sg * w * 0.7), H(s) * 0.72), (*F.at(s, 0), H(s) + 1), 1.0, 1.0, W, STO, 0.92, 'ribs')
    r.save(M + 'agora.json', src='conoscenza generale (ellisse appuntita alta ~70 m, rivestimento blu); orientamento stimato', conf='low')


# ------------------------------------------------------------------ strutture demolite e vasche (22 dic)
CITADEL = [(39.4725, -0.36582), (39.47422, -0.36767), (39.47356, -0.37067), (39.47144, -0.37067), (39.47078, -0.36767)]   # S31, conf low
CONVENT_RING = None


def _xy(ll):
    from kit import geo
    P = geo.Proj.of(json.load(open('cities/valencia/story.json')))
    return P.ring([list(p) for p in ll])


def _strip(a, b, w):
    """muro di larghezza w sul segmento a-b."""
    dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy); nx, ny = -dy / l * w / 2, dx / l * w / 2
    return Polygon([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)])


def citadel():
    r = R(); V = _xy(CITADEL); n = len(V)
    cx, cy = sum(p[0] for p in V) / n, sum(p[1] for p in V) / n
    mix = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    V = [(p[0] - 22, p[1] - 26) for p in (mix((cx, cy), v, 0.83) for v in V)]                                   # baluardi fuori dall'alveo del fiume
    cx, cy = cx - 22, cy - 26
    I = [mix((cx, cy), v, 0.70) for v in V]                                   # angoli della cortina
    WL, WD, TOP, IN = '#d2bd92', '#8d7a58', '#8a9a55', '#cdbb93'
    r.prism(Polygon(I), 0, 0.5, IN, STO, 0.02, 'found')
    bast = []
    for i in range(n):
        a, v, p, q = I[i], V[i], I[i - 1], I[(i + 1) % n]
        s0, s1 = mix(a, p, 0.26), mix(a, q, 0.26)
        out = (v[0] - a[0], v[1] - a[1])
        e0 = (s0[0] + out[0] * 0.45, s0[1] + out[1] * 0.45); e1 = (s1[0] + out[0] * 0.45, s1[1] + out[1] * 0.45)
        bast.append((s0, e0, v, e1, s1))
        B = Polygon([s0, e0, v, e1, s1, a])
        r.prism(B.buffer(2.5, join_style=2), 0, 3.0, WD, STO, 0.04, 'found')
        r.prism(B, 3.0, 9.0, WL, STO, 0.2, 'body', top=TOP)
        for k, (x0, x1) in enumerate(((s0, e0), (e0, v), (v, e1), (e1, s1))):
            r.prism(_strip(x0, x1, 5.0), 9.0, 13.5, WL, STO, 0.5, 'body', top=WD)
        r.cyl(v[0], v[1], 4.5, 9.0, 17.0, WL, STO, 0.7, 'top', 8); r.cone(v[0], v[1], 5.2, 0.3, 17.0, 22.0, TILE2, STO, 0.75, 'top', 8)   # garitta
    for i in range(n):
        a, b = bast[i][4], bast[(i + 1) % n][0]
        r.prism(_strip(a, b, 14.0), 0, 10.0, WL, STO, 0.3, 'body', top=WD)
        r.prism(_strip(a, b, 4.0), 10.0, 13.0, WL, STO, 0.6, 'body', top=WD)
        m = mix(I[i], I[(i + 1) % n], 0.5)
        s0, s1 = mix((cx, cy), I[i], 0.72), mix((cx, cy), I[(i + 1) % n], 0.72)
        h0, h1 = mix(s0, s1, 0.14), mix(s0, s1, 0.86)                        # caserme attorno alla piazza d'armi
        ang = math.degrees(math.atan2(h1[1] - h0[1], h1[0] - h0[0])); L = math.hypot(h1[0] - h0[0], h1[1] - h0[1])
        F = Fr((h0[0] + h1[0]) / 2, (h0[1] + h1[1]) / 2, ang)
        r.prism(F.rect(-L / 2, L / 2, -9, 9), 0, 11.0, '#e6d6ae', WIN, 0.55, 'towers', top=TILE)
        r.gable(F, -L / 2, L / 2, -9, 9, 11.0, 5.0, '#e6d6ae', TILE, 0.65, 'roof')
    F = Fr(cx, cy, 20.0)
    r.prism(F.rect(-14, 14, -9, 9), 0, 13.0, '#efe6cf', STO, 0.75, 'towers'); r.gable(F, -14, 14, -9, 9, 13.0, 6.0, '#efe6cf', TILE, 0.8, 'roof')
    r.save(M + 'citadel.json', src='pentagono S31 + conoscenza generale delle cittadelle bastionate (mura, baluardi, piazza d\'armi)', conf='low')


def convent():
    r = R(); F = Fr(-111.5, -575.0, 0.0)
    ST_ = '#d9c7a0'
    r.prism(F.rect(-44, 44, -30, 30), 0, 0.4, '#c2ae88', STO, 0.02, 'found')
    r.prism(F.rect(-44, 44, -29, -12), 0, 16.0, ST_, STO, 0.15, 'body'); r.gable(F, -44, 44, -29, -12, 16.0, 7.0, ST_, TILE2, 0.4, 'roof')   # chiesa
    for s0, s1, t0, t1, al in ((-44, 44, 16, 29, 'u'), (-44, -31, -12, 16, 'v'), (13, 26, -12, 16, 'v'), (31, 44, -12, 16, 'v')):   # chiostro
        r.prism(F.rect(s0, s1, t0, t1), 0, 9.5, '#e6d6ae', WIN, 0.3, 'body'); r.gable(F, s0, s1, t0, t1, 9.5, 3.6, '#e6d6ae', TILE, 0.55, 'roof', al)
    r.prism(F.rect(-31, 13, -12, 16), 0.4, 0.8, '#5f7a3a', STO, 0.6, 'court')
    x, y = F.at(-9, 2); r.cyl(x, y, 3.0, 0.8, 1.8, '#5f93b5', STO, 0.65, 'court', 12)
    T = F.rect(30, 42, -29, -17)
    r.prism(T, 0, 26.0, ST_, STO, 0.7, 'towers'); r.hip(T, 26.0, 8.0, TILE2, 0.8, 'roof')
    for a, t in ((36, -29.1), (36, -16.9)): arch(r, F, a, t, 3.0, 5.0, 19.0, DK, 0.75, 'towers')
    r.save(M + 'convent.json', src='area del convento (S22) + pianta generica di convento (chiesa, chiostro, campanile)', conf='low')


def arts_pools():
    """vasche basse e pulite della Citta' delle Arti, lungo l'asse (u verso SE, v verso il Jardi)."""
    r = R(); F = Fr(1883, -2058, -41.0); WA, RIM = '#5f93b5', '#eceae2'
    def pool(u0, u1, v0, v1, rr, f, hole=None):
        g = F.rect(u0 + rr, u1 - rr, v0 + rr, v1 - rr).buffer(rr, 8)
        r.prism(g.buffer(3.0), 0, 0.25, RIM, STO, f, 'found')
        r.prism(g, 0, 0.45, WA, STO, f + 0.01, 'found')
    from shapely.ops import unary_union as uu
    st = json.load(open('cities/valencia/story.json'))
    from kit import geo
    P = geo.Proj.of(st)
    jardi = uu([Polygon(P.ring(w['ring'])).buffer(0) for w in st['history']['water'] if w['name'].startswith('Jardi')])
    G = F.poly([(-370, -90), (-330, -120), (760, -120), (790, -60), (760, 100), (-300, 100), (-370, 60)]).difference(jardi)
    for g in getattr(G, 'geoms', [G]):
        if g.area > 500: r.prism(g.simplify(2), 0, 0.19, '#bfb6a2', STO, 0.0, 'found')
    pool(-340, -135, -62, 56, 50, 0.02)       # attorno al Palau
    pool(-82, 98, -48, 46, 30, 0.1)           # specchio dell'Hemisferic
    pool(108, 322, -46, 4, 14, 0.2)           # lato sud del museo
    cx, cy = F.to_local(2457.0, -2454.0)
    pool(cx - 62, cx + 66, cy - 44, cy + 40, 36, 0.3)   # laguna dell'Oceanografic
    # giardini: aiuole lunghe e filari di palme ai bordi del piazzale (schematici, non rilevati)
    cx_, cy_ = F.to_local(2457.0, -2454.0)
    free = G.buffer(-6)
    wet = uu([F.rect(u0, u1, v0, v1) for u0, u1, v0, v1 in ((-345, -130, -68, 62), (-90, 106, -54, 52), (102, 328, -52, 10),
                                                              (cx_ - 100, cx_ + 110, cy_ - 90, cy_ + 92))])
    ag = Point(2240.0, -2363.0).buffer(62.0)
    for u0, u1, v0, v1 in ((130, 330, 18, 34), (130, 330, 50, 66), (356, 452, -58, -40), (356, 452, 34, 52), (-200, -20, 68, 82), (20, 100, 66, 80)):
        g_ = F.rect(u0, u1, v0, v1)
        if free.contains(g_) and not g_.intersects(wet) and not g_.intersects(ag):
            r.prism(g_, 0, 0.55, '#6f8a3c', STO, 0.45, 'court')
    for v_, u0, u1 in ((84, -330, 110), (-76, -300, 90), (42, 135, 340), (-24, 356, 455), (16, 356, 455), (-66, 356, 455), (62, 356, 455)):
        u_ = float(u0)
        while u_ <= u1:
            q = Point(*F.at(u_, v_))
            if free.contains(q) and not wet.contains(q) and not ag.contains(q):
                r.cyl(q.x, q.y, 0.45, 0.2, 7.0, '#8a7458', STO, 0.6, 'court', 6)
                r.cone(q.x, q.y, 3.4, 0.3, 6.6, 9.4, '#4d6b24', STO, 0.7, 'court', 8)
            u_ += 16.0
    r.save(M + 'arts_pools.json', src='conoscenza generale: vasche, aiuole e palme semplificate, non rilevate', conf='low')


ALL = dict(serrans=serrans, quart=quart, cathedral=cathedral, llotja=llotja, mercat=mercat, nord=nord, cityhall=cityhall, correos=correos,
           hemisferic=hemisferic, museu=museu, oceanografic=oceanografic, agora=agora,
           citadel=citadel, convent=convent, arts_pools=arts_pools)
if __name__ == '__main__':
    for n in sys.argv[1:] or ALL: ALL[n]()
