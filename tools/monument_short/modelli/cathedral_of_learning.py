# Cathedral of Learning (Pittsburgh): torre gotica a gradoni, 163 m, 42 piani. Metri, centro (0,0).
import math

STONE, TRIM, ROOF, DARK = '#c9bb9d', '#d9cdb2', '#8d8674', '#27231e'


def parts(y0, y1):
    out, H = [], 163.0
    year = lambda z: y0 + (y1 - y0) * min(1, z / 155)

    def box(x, y, hx, hy, z0, z1, c):
        out.append(dict(t='prism', r=[(x - hx, y - hy), (x + hx, y - hy), (x + hx, y + hy), (x - hx, y + hy)], z0=z0, z1=z1, c=c, y=year(z0)))

    def window(x, y, u, hw, z0, z1):                                   # finestra ogivale alta
        v = (-u[1], u[0]); zs = z1 - hw * 2.2
        side = [(hw * (1 - (k / 8) ** 1.7), zs + (z1 - zs) * math.sin(k / 8 * math.pi / 2)) for k in range(9)]
        prof = [(-hw, z0), (hw, z0)] + side + [(-a, z) for a, z in reversed(side[:-1])]
        ring = [(x + u[0] * s * hw + v[0] * d * .3, y + u[1] * s * hw + v[1] * d * .3) for s, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        out.append(dict(t='arch', prof=prof, u=u, v=v, m=(x, y), dp=.3, z0=z0, z1=z1, r=ring, c=DARK, y=year(z0)))

    def block(x, y, hx, hy, z0, z1):                                   # corpo + finestre + contrafforti + pinnacoli
        box(x, y, hx, hy, z0, z1, STONE)
        for face, half, depth, u in (((0, -1), hx, hy, (1, 0)), ((0, 1), hx, hy, (-1, 0)), ((-1, 0), hy, hx, (0, -1)), ((1, 0), hy, hx, (0, 1))):
            n = max(1, int(half * 2 / 7))
            for i in range(n + 1):
                s = -half + 2 * half * i / n
                px, py = x + u[0] * s + face[0] * (depth + .5), y + u[1] * s + face[1] * (depth + .5)
                box(px, py, .8, .8, z0, z1 + 2.5, TRIM)                 # contrafforte
                box(px, py, .4, .4, z1 + 2.5, z1 + 6, TRIM)             # pinnacolo
                if i < n:
                    m = s + half / n
                    wx, wy = x + u[0] * m + face[0] * (depth + .05), y + u[1] * m + face[1] * (depth + .05)
                    for k in range(max(1, int((z1 - z0) // 17))):
                        za = z0 + 3 + 17 * k
                        if za + 8 < z1: window(wx, wy, u, 1.5, za, min(z1 - 2, za + 14))
        box(x, y, hx + .6, hy + .6, z1, z1 + 1, TRIM)

    block(0, 0, 40, 27, 0, 26)
    for sx in (-1, 1):
        for sy in (-1, 1): block(sx * 25, sy * 17, 10, 8, 26, 56)
    block(0, 0, 22, 19, 26, 80)
    for sx in (-1, 1): block(sx * 17, 0, 6, 12, 80, 104)
    block(0, 0, 17, 15, 80, 122)
    block(0, 0, 14, 12.5, 122, 148)
    block(0, 0, 11.5, 10, 148, 160)
    box(0, 0, 8, 7, 161, 163, ROOF)
    return out
