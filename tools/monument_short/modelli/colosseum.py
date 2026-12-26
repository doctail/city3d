# Colosseo per lo Short "si costruisce": 80 arcate su 3 ordini, attico, cavea. Metri, centro (0,0).
import math

STONE, TRIM, SEAT, DARK, SAND = '#cdbb98', '#dccdae', '#b9a789', '#241c16', '#b59a6c'
A, B, N, ROT = 94.0, 78.0, 80, math.radians(10)


def pt(i, off=0.0, n=N):
    t = i / n * 2 * math.pi; x, y = (A + off) * math.cos(t), (B + off) * math.sin(t)
    return (x * math.cos(ROT) - y * math.sin(ROT), x * math.sin(ROT) + y * math.cos(ROT))


def parts(y0, y1):
    out, H = [], 48.0
    year = lambda z: y0 + (y1 - y0) * min(1, z / 46)

    def seg(i, j, o0, o1, z0, z1, c, n=N):
        out.append(dict(t='prism', r=[pt(i, o0, n), pt(i, o1, n), pt(j, o1, n), pt(j, o0, n)], z0=z0, z1=z1, c=c, y=year(z0)))

    def arch(i, w, z0, z1, off):
        a, b = pt(i + .5 - w / 2, off), pt(i + .5 + w / 2, off); mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        ln = math.dist(a, b); u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln); v = (-u[1], u[0]); hw = ln / 2; zs = z1 - hw
        curve = [(hw * math.cos(k / 8 * math.pi), zs + hw * math.sin(k / 8 * math.pi)) for k in range(9)]
        prof = [(-hw, z0), (hw, z0)] + curve
        ring = [(mx + u[0] * s * hw + v[0] * d * .3, my + u[1] * s * hw + v[1] * d * .3) for s, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        out.append(dict(t='arch', prof=prof, u=u, v=v, m=(mx, my), dp=.3, z0=z0, z1=z1, r=ring, c=DARK, y=year(z0)))

    for k, (z0, z1) in enumerate(((0, 12), (12, 23.5), (23.5, 35))):
        for i in range(N):
            seg(i, i + 1, -5, 0, z0, z1 - 1.3, STONE)
            arch(i, .66, z0 + (.2 if k == 0 else 1.6), z1 - 2.4, .1)
            seg(i - .09, i + .09, 0, .9, z0, z1 - 1.3, TRIM)          # semicolonna
            seg(i, i + 1, -5, 1.3, z1 - 1.3, z1, TRIM)                 # cornice
    for i in range(N):                                                 # attico
        seg(i, i + 1, -4, 0, 35, 46.6, STONE)
        seg(i - .1, i + .1, 0, .7, 35, 46.6, TRIM)
        if i % 2 == 0: arch(i, .28, 39, 42.5, .1)
        seg(i, i + 1, -4, 1.4, 46.6, 48, TRIM)
    for k, (o, h) in enumerate(((-12, 27), (-19, 20), (-26, 14), (-33, 8), (-40, 4))):   # cavea
        for i in range(N // 2):
            seg(i, i + 1, o - 7, o, 0, h, SEAT, N // 2)
    out.append(dict(t='prism', r=[pt(i, -46) for i in range(N)], z0=0, z1=.6, c=SAND, y=year(0)))
    return out
