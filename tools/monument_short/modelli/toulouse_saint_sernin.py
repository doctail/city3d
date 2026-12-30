# Saint-Sernin di Tolosa. Fonti in RIFERIMENTI_TOLOSA.md: campanile, fianco sud, ovest da foto; abside (5 cappelle) da testo.
# Metri, x = est (abside), y = nord. Campanile sulla crociera, x = 23.
import math

BRICK, BRICK2, STONE, STONE2, ROOF, SPIRE, DOOR, GLASS = '#c0765a', '#b0674e', '#ddcbac', '#c9b596', '#a0583f', '#a89878', '#1b1714', '#2b2a2c'
TX = 23.0


def parts(y0, y1):
    out = []
    body = lambda z: 1080 + 40 * min(1, max(0, z) / 27)

    def prism(r, z0, z1, c, y=None, **kw): out.append(dict(t='prism', r=r, z0=z0, z1=z1, c=c, y=body(z0) if y is None else y, **kw))
    def box(x0, x1, ya, yb, z0, z1, c, y=None, **kw): prism([(x0, ya), (x1, ya), (x1, yb), (x0, yb)], z0, z1, c, y, **kw)
    def cyl(x, y_, r0, r1, z0, z1, c, y=None, seg=12): out.append(dict(t='cyl', cx=x, cy=y_, r0=r0, r1=r1, z0=z0, z1=z1, c=c, y=body(z0) if y is None else y, seg=seg))
    def hip(x0, x1, ya, yb, z0, rh, y=1119): out.append(dict(t='hip', r=[(x0, ya), (x1, ya), (x1, yb), (x0, yb)], z0=z0, rh=rh, c=ROOF, y=y))

    def panel(x, y_, n, prof, depth, fill, y, lit=0):          # sagoma verticale su una parete con normale n
        u = (-n[1], n[0]); v = n; hw = max(abs(a) for a, _ in prof); z0 = min(z for _, z in prof); z1 = max(z for _, z in prof)
        ring = [(x + u[0] * s * hw + v[0] * d * depth, y_ + u[1] * s * hw + v[1] * d * depth) for s, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        out.append(dict(t='arch', prof=prof, u=u, v=v, m=(x, y_), dp=depth, z0=z0, z1=z1, r=ring, c=DOOR, fill=fill, lit=lit, y=y))

    def A(hw, z0, z1, pointed=False):
        if pointed: return [(-hw, z0), (hw, z0), (hw, z1 - hw * 1.2), (0, z1), (-hw, z1 - hw * 1.2)]
        return [(-hw, z0), (hw, z0)] + [(hw * math.cos(k / 8 * math.pi), z1 - hw + hw * math.sin(k / 8 * math.pi)) for k in range(9)]

    def window(x, y_, n, hw, z0, z1, y=None, lit=1.8, pointed=False):
        y = body(z0) if y is None else y
        panel(x + n[0] * .05, y_ + n[1] * .05, n, A(hw + .35, z0 - .3, z1 + .4, pointed), .18, STONE, y)
        panel(x + n[0] * .12, y_ + n[1] * .12, n, A(hw, z0, z1, pointed), .2, GLASS, y + .1, lit)

    def side(x0, x1, yy, s, z_low=True):                         # fianco: bifore d'aisle, contrafforti, tribune, occhi sottogronda
        k = int((x1 - x0) // 6.4); st = (x1 - x0) / k
        for i in range(k + 1):
            box(x0 + i * st - .55, x0 + i * st + .55, min(yy, yy + s * .9), max(yy, yy + s * .9), 0, 13.2, STONE2)
        for i in range(k):
            x = x0 + (i + .5) * st
            window(x, yy, (0, s), .95, 4.0, 9.6)

    # navata (cinque navate): collaterali bassi, tribune, navata alta
    for x0, x1 in ((-55, TX - 9),):
        for s in (-1, 1):
            box(x0, x1, min(s * 11, s * 17), max(s * 11, s * 17), 0, 13, BRICK); side(x0, x1, s * 17, s)
            box(x0, x1, min(s * 17, s * 17.5), max(s * 17, s * 17.5), 12.6, 13.2, STONE)
            hip(x0, x1, min(s * 10, s * 17.6), max(s * 10, s * 17.6), 13.2, 1.8, 1100)
            box(x0, x1, min(s * 6, s * 11), max(s * 6, s * 11), 13, 20.6, BRICK)
            k = int((x1 - x0) // 3.6)
            for i in range(k):
                window(x0 + (i + .5) * (x1 - x0) / k, s * 11, (0, s), .5, 17.6, 19.2, lit=1.2)
            box(x0, x1, min(s * 11, s * 11.4), max(s * 11, s * 11.4), 20.2, 20.8, STONE)
        box(x0, x1, -6, 6, 0, 22, BRICK)
        hip(x0 - .5, x1 + 1, -11.6, 11.6, 20.8, 5.6)
    # facciata ovest: due porte, galleria di cinque archi, contrafforti (foto)
    box(-57, -55, -11, 11, 0, 22, BRICK)
    for s in (-1, 1): box(-57, -55, min(s * 11, s * 17), max(s * 11, s * 17), 0, 13, BRICK)
    box(-58, -57, -6, 6, 0, 10, STONE)
    for yy in (-2.6, 2.6):
        panel(-58.1, yy, (-1, 0), A(2.0, 0, 7.6), .25, STONE2, 1085); panel(-58.25, yy, (-1, 0), A(1.4, 0, 6.6), .25, DOOR, 1086)
    for i in range(5): window(-57, -5 + 2.5 * i, (-1, 0), .75, 11.4, 14.4)
    for yy in (-11, -6.6, 6.6, 11): box(-58, -56, yy - .8, yy + .8, 0, 20, STONE2)
    # transetto
    for s in (-1, 1):
        box(TX - 9, TX + 9, min(0, s * 32), max(0, s * 32), 0, 20, BRICK)
        box(TX - 9.4, TX + 9.4, min(s * 31.4, s * 32.4), max(s * 31.4, s * 32.4), 19.4, 20.2, STONE)
        hip(TX - 9.8, TX + 9.8, min(0, s * 32.8), max(0, s * 32.8), 20.2, 5.2)
        for dx in (-5, 0, 5): window(TX + dx, s * 32, (0, s), .9, 12.5, 16.8)
        for dx in (-8.6, -2.6, 2.6, 8.6): box(TX + dx - .6, TX + dx + .6, min(s * 32, s * 32.9), max(s * 32, s * 32.9), 0, 18.5, STONE2)
        for yy in (s * 21, s * 27):
            for sx in (-1, 1): window(TX + sx * 9, yy, (sx, 0), .9, 12.5, 16.8)
        cyl(TX - 9, s * 17.5, 2.6, 2.6, 0, 24, BRICK); cyl(TX - 9, s * 17.5, 3.0, .2, 24, 27, ROOF)          # torretta scalare
        for yy in (s * 20, s * 27.5):                              # absidiole sul lato est del transetto
            cyl(TX + 9, yy, 3.0, 3.0, 0, 9, BRICK); cyl(TX + 9, yy, 3.4, .2, 9, 11.6, ROOF)
            window(TX + 12, yy, (1, 0), .6, 3.5, 6.8)
    # Porte Miègeville (sud): portale in pietra con timpano
    mx = -14
    box(mx - 4.6, mx + 4.6, -19.2, -17, 0, 10.5, STONE)
    panel(mx, -19.3, (0, -1), A(3.0, 0, 8.4), .25, STONE2, 1105); panel(mx, -19.45, (0, -1), A(2.1, 0, 6.6), .25, DOOR, 1106)
    panel(mx, -19.3, (0, -1), [(-4.8, 10.5), (4.8, 10.5), (0, 13)], .3, STONE, 1110)
    # coro e abside: deambulatorio con cinque cappelle radiali
    cx = 44.0
    box(TX + 9, cx, -11, 11, 0, 20.6, BRICK); hip(TX + 8, cx + 1, -11.6, 11.6, 20.6, 5.2)
    for s in (-1, 1):
        box(TX + 9, cx, min(s * 11, s * 15), max(s * 11, s * 15), 0, 13, BRICK)
        for dx in (37, 41.5): window(dx, s * 15, (0, s), .8, 4.0, 9.0); window(dx, s * 11, (0, s), .5, 16.4, 18.4)
    half = lambda r, n=12: [(cx + r * math.cos(a), r * math.sin(a)) for a in [-math.pi / 2 + math.pi * k / n for k in range(n + 1)]]
    prism(half(15), 0, 12, BRICK); prism(half(15.5), 12, 12.7, STONE); prism(half(12.5), 12.7, 14, ROOF)
    prism(half(9), 0, 19, BRICK); prism(half(9.4), 19, 19.8, STONE)
    out.append(dict(t='cyl', cx=cx, cy=0, r0=9.6, r1=.3, z0=19.8, z1=25.5, c=ROOF, y=1118, seg=16))
    for k in range(5):
        a = math.radians(-64 + 32 * k); n = (math.cos(a), math.sin(a)); px, py = cx + 15 * n[0], 15 * n[1]
        cyl(px, py, 3.8, 3.8, 0, 8.6, BRICK); cyl(px, py, 4.0, 4.0, 8.6, 9.1, STONE); cyl(px, py, 4.3, .2, 9.1, 12.4, ROOF)
        window(px + 3.8 * n[0], py + 3.8 * n[1], n, .6, 3.0, 6.6)
    for k in range(10):
        a = math.radians(-81 + 18 * k); window(cx + 9 * math.cos(a), 9 * math.sin(a), (math.cos(a), math.sin(a)), .55, 14.8, 17.6)

    # campanile ottagonale: tamburo, cinque ordini di arcate gemine, balaustra con pinnacoli, guglia
    def octa(ap): R_ = ap / math.cos(math.pi / 8); return [(TX + R_ * math.cos(math.pi / 8 + k * math.pi / 4), R_ * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    box(TX - 8.5, TX + 8.5, -8.5, 8.5, 18, 26.5, BRICK, 1101)
    z = 26.5
    for i, (ap, h) in enumerate(((7.6, 6.2), (7.2, 5.8), (6.7, 5.4), (6.2, 5.0), (5.7, 4.6))):
        yy = 1104 + 6 * i if i < 3 else 1260 + 10 * (i - 3)
        prism(octa(ap), z, z + h - .7, BRICK if i % 2 == 0 else BRICK2, yy); prism(octa(ap + .45), z + h - .7, z + h, STONE, yy + .5)
        fw = 2 * ap * math.tan(math.pi / 8)
        for k in range(8):
            a = k * math.pi / 4; n = (math.cos(a), math.sin(a)); u = (-n[1], n[0])
            for s in (-1, 1):
                window(TX + n[0] * ap + u[0] * s * fw * .22, n[1] * ap + u[1] * s * fw * .22, n, fw * .12, z + .7, z + h - 1.3, yy + 1, .9, pointed=i >= 3)
        for x_, y_ in octa(ap + .1): cyl(x_, y_, .38, .38, z, z + h - .7, STONE2, yy + 1.5, 6)
        z += h
    prism(octa(5.6), z, z + .5, STONE, 1279)
    for k, (x_, y_) in enumerate(octa(5.5)):
        cyl(x_, y_, .45, .45, z + .5, z + 2.0, BRICK, 1279.5, 6); cyl(x_, y_, .5, .05, z + 2.0, z + 3.6, SPIRE, 1280, 6)
        x2, y2 = octa(5.5)[(k + 1) % 8]
        for j in range(1, 4): cyl(x_ + (x2 - x_) * j / 4, y_ + (y2 - y_) * j / 4, .16, .16, z + .5, z + 1.4, STONE, 1280, 6)
        out.append(dict(t='beam', p0=[x_, y_, z + 1.5], p1=[x2, y2, z + 1.5], w=.35, h=.25, c=STONE, y=1280))
    # guglia in cinque conci, fino a 65 m
    zz = z + .5; top = 64.0; st = (top - zz) / 5
    for i in range(5):
        out.append(dict(t='cyl', cx=TX, cy=0, r0=4.6 * (1 - i / 5.15), r1=4.6 * (1 - (i + 1) / 5.15), z0=zz + st * i, z1=zz + st * (i + 1), c=SPIRE, y=1478 + .1 * i, seg=8))
    cyl(TX, 0, .14, .14, top, top + 2.2, '#c9a84c', 1479, 6)
    return out


# la camera resta sul lato sud e sull'abside, quelli documentati
VIEW = dict(sweep=110, z0=.26, z1=.40)
