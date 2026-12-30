"""Torri di Chicago con la forma vera (Long e Short): willis (9 tubi), hancock (rastremata con le X), marina_city (pannocchia).
Misure: pubblicate (CTBUH / schede degli edifici); posizione: impronta del catasto (footprint auto)."""
import math
from shapely.geometry import Polygon
from kit.landmarks_kit import preset, Builder, Frame, A_WIN, A_STONE


def _frame(ctx):   # asse u = est (griglia di Chicago), al centro dell'impronta
    return Frame(ctx.F.cx, ctx.F.cy, float(ctx.g('ang', 0.0)))


def _stack(B, geom, z0, z1, c, a, H, step=13.0, g='shaft', top=None):
    n = max(1, int(math.ceil((z1 - z0) / step)))
    for i in range(n):
        za, zb = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
        B.prism(geom, za, zb, c, a, 0.96 * zb / H, g, top=top)


@preset('willis')
def willis(ctx):
    B, F = Builder(ctx), _frame(ctx)
    s = 22.9; c = ctx.g('c', '#454a52')
    #       (colonna O->E, riga S->N): cime vere per tubo
    top = {(-1, 1): 205, (1, -1): 205, (1, 1): 270, (-1, -1): 270, (0, 1): 368, (1, 0): 368, (0, -1): 368, (-1, 0): 442, (0, 0): 442}
    for (i, j), h in sorted(top.items()):
        g = F.rect((i - 0.5) * s + 0.25, (i + 0.5) * s - 0.25, (j - 0.5) * s + 0.25, (j + 0.5) * s - 0.25)
        _stack(B, g, 0, h - 4, c, A_WIN, 442, top='#6b7078')
        B.prism(g, h - 4, h, '#2b2f35', A_STONE, 0.96 * h / 442, 'shaft', top='#6b7078')
    for i in (-1, 0):
        x, y = F.at(i * s, 0)
        B.cyl(x, y, 1.6, 442, 490, '#d8d8d4', f=0.98, g='crown', seg=8)
        B.cyl(x, y, 0.8, 490, 527, '#d8d8d4', f=1.0, g='crown', seg=6)
    return B


@preset('hancock')
def hancock(ctx):
    B, F = Builder(ctx), _frame(ctx)
    H = 344.0; L0, W0, L1, W1 = 80.8, 50.3, 48.8, 30.5
    size = lambda z: (L0 + (L1 - L0) * z / H, W0 + (W1 - W0) * z / H)
    n = 34
    for i in range(n):
        za, zb = H * i / n, H * (i + 1) / n
        l, w = size((za + zb) / 2)
        B.prism(F.rect(-l / 2, l / 2, -w / 2, w / 2), za, zb, ctx.g('c', '#3f434a'), A_WIN, 0.94 * zb / H, 'shaft', top='#666b72')
    bc = ctx.g('brace_c', '#8b9097'); zs = [0, 66, 130, 190, 246, 298, H]
    for za, zb in zip(zs, zs[1:]):
        (la, wa), (lb, wb) = size(za), size(zb)
        f = 0.95 * zb / H
        for sg in (-1, 1):
            for e in (-1, 1):   # facce lunghe (N, S) e corte (E, O)
                B.beam(F.p3(-e * la / 2, sg * (wa / 2 + 0.7), za), F.p3(e * lb / 2, sg * (wb / 2 + 0.7), zb), 1.7, 1.7, bc, f=f, g='shaft')
                B.beam(F.p3(sg * (la / 2 + 0.7), -e * wa / 2, za), F.p3(sg * (lb / 2 + 0.7), e * wb / 2, zb), 1.7, 1.7, bc, f=f, g='shaft')
            B.beam(F.p3(-lb / 2, sg * (wb / 2 + 0.7), zb), F.p3(lb / 2, sg * (wb / 2 + 0.7), zb), 1.5, 1.5, bc, f=f, g='shaft')
            B.beam(F.p3(sg * (lb / 2 + 0.7), -wb / 2, zb), F.p3(sg * (lb / 2 + 0.7), wb / 2, zb), 1.5, 1.5, bc, f=f, g='shaft')
    for s in (-9.0, 9.0):
        x, y = F.at(s, 0)
        B.cyl(x, y, 1.5, H, H + 55, '#d8d8d4', f=0.97, g='crown', seg=8)
        B.cyl(x, y, 0.7, H + 55, H + 110, '#d8d8d4', f=1.0, g='crown', seg=6)
    return B


@preset('marina_city')
def marina_city(ctx):
    B, F = Builder(ctx), _frame(ctx)
    x, y = F.cx, F.cy; H = 179.0; R = float(ctx.g('rad', 17.5))
    conc = ctx.g('c', '#b4aea2'); dark = '#34383e'
    ring = lambda r, amp, k=16, n=128: Polygon([(x + (r + amp * abs(math.sin(k / 2 * t))) * math.cos(t), y + (r + amp * abs(math.sin(k / 2 * t))) * math.sin(t))
                                                for t in (2 * math.pi * i / n for i in range(n))])
    for i in range(18):   # rimessa a spirale: solette sottili, vuoto scuro tra l'una e l'altra
        z = i * 3.2
        B.cyl(x, y, R - 2.6, z, z + 2.3, dark, f=0.3 * (i + 0.5) / 18, g='shaft', seg=32)
        B.cyl(x, y, R, z + 2.3, z + 3.2, conc, f=0.3 * (i + 1) / 18, g='shaft', seg=32)
    B.cyl(x, y, R - 6, 57.6, 64, dark, f=0.32, g='shaft', seg=24)
    n = 32; fh = (170 - 64) / n
    for i in range(n):   # alloggi: 16 balconi a petalo per piano
        z = 64 + i * fh; f = 0.33 + 0.6 * (i + 1) / n
        B.prism(ring(R - 4.2, 0.0), z, z + fh - 1.1, '#5a6068', A_WIN, f - 0.005, 'shaft', simp=0.05)
        B.prism(ring(R - 1.8, 2.6), z + fh - 1.1, z + fh, conc, A_STONE, f, 'shaft', simp=0.05)
    B.cyl(x, y, 6.5, 170, H, conc, f=0.97, g='crown', seg=24)
    B.cyl(x, y, 3.0, H, H + 4, dark, f=1.0, g='crown', seg=12)
    return B
