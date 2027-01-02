"""SR-71 cutaway -> exploded -> rebuild. Original procedural model.
usage: python sr71.py OUTDIR WIDTH SAMPLES FRAME [FRAME...]   (FRAME may be a:b)"""
import bpy, bmesh, math, random, sys, json, os
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

FPS, N = 24, 240
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def mat(name, col, metal=0.0, rough=0.5, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    return m


SKIN = mat("skin", (0.018, 0.019, 0.023), 0.55, 0.32)
SKIN2 = mat("skin2", (0.021, 0.022, 0.027), 0.55, 0.34)
EDGE = mat("edge", (0.05, 0.05, 0.055), 0.6, 0.4)
TI = mat("titanium", (0.50, 0.50, 0.52), 0.9, 0.35)
TI2 = mat("titanium2", (0.34, 0.36, 0.40), 0.9, 0.4)
FUEL = mat("fuel", (0.75, 0.36, 0.05), 0.2, 0.3)
STEEL = mat("steel", (0.62, 0.62, 0.65), 1.0, 0.22)
HOT = mat("hot", (0.42, 0.18, 0.08), 0.9, 0.35)
BRASS = mat("brass", (0.65, 0.45, 0.18), 1.0, 0.3)
GLASS = mat("glass", (0.25, 0.45, 0.6), 0.1, 0.06, 0.38)
SUIT = mat("suit", (0.78, 0.22, 0.02), 0.0, 0.7)
HELM = mat("helmet", (0.8, 0.8, 0.8), 0.0, 0.25)
VISOR = mat("visor", (0.02, 0.03, 0.06), 0.8, 0.08)
DARK = mat("dark", (0.012, 0.012, 0.014), 0.2, 0.6)
SCREEN = mat("screen", (0.05, 0.4, 0.25), 0.0, 0.3)
RUBBER = mat("rubber", (0.015, 0.015, 0.015), 0.0, 0.85)
RED = mat("red", (0.55, 0.02, 0.02), 0.2, 0.4)

PIECES = []  # (object, group, order-key, explode vector)


def obj(name, verts, faces, m, smooth=True, solid=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    me.materials.append(m)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(38))
    if solid:
        md = o.modifiers.new("s", "SOLIDIFY")
        md.thickness = solid
        md.offset = 0
    return o


def piece(o, group, key, vec):
    PIECES.append((o, group, key, Vector(vec)))
    return o


def grid(rows, closed=False):
    n, k = len(rows), len(rows[0])
    v = [p for r in rows for p in r]
    f = []
    for i in range(n - 1):
        for j in range(k if closed else k - 1):
            a, b = i * k + j, i * k + (j + 1) % k
            f.append((a, b, b + k, a + k))
    return v, f


def box(name, c, s, m, bevel=0.03):
    cx, cy, cz = c
    x, y, z = [d / 2 for d in s]
    v = [(cx + i * x, cy + j * y, cz + k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = obj(name, v, f, m, smooth=False)
    if bevel:
        md = o.modifiers.new("b", "BEVEL")
        md.width = bevel
        md.segments = 2
    return o


def cyl(name, p0, p1, r0, r1, m, seg=24, caps=True):
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0).normalized()
    a = d.orthogonal().normalized()
    b = d.cross(a)
    rows = []
    for p, r in ((p0, r0), (p1, r1)):
        rows.append([p + (a * math.cos(t) + b * math.sin(t)) * r for t in [2 * math.pi * i / seg for i in range(seg)]])
    v, f = grid(rows, closed=True)
    if caps:
        f += [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))]
    return obj(name, v, f, m)


def torus(name, c, R, r, m, seg=40, sec=8):
    rows = []
    for i in range(seg + 1):
        t = 2 * math.pi * i / seg
        rows.append([(c[0] + r * math.sin(u), c[1] + (R + r * math.cos(u)) * math.cos(t),
                      c[2] + (R + r * math.cos(u)) * math.sin(t)) for u in [2 * math.pi * j / sec for j in range(sec)]])
    return obj(name, *grid(rows, closed=True), m)


def ellipsoid(name, c, s, m, seg=20):
    rows = []
    for i in range(seg // 2 + 1):
        a = -math.pi / 2 + math.pi * i / (seg // 2)
        rows.append([(c[0] + s[0] * math.cos(a) * math.cos(t), c[1] + s[1] * math.cos(a) * math.sin(t),
                      c[2] + s[2] * math.sin(a)) for t in [2 * math.pi * j / seg for j in range(seg)]])
    return obj(name, *grid(rows, closed=True), m)


def interp(tab, x):
    if x >= tab[0][0]:
        return tab[0][1]
    for (x0, v0), (x1, v1) in zip(tab, tab[1:]):
        if x1 <= x <= x0:
            t = (x0 - x) / (x0 - x1)
            return v0 + (v1 - v0) * t
    return tab[-1][1]


# ---------------- fuselage ----------------
R = [(16.4, .03), (14.5, .34), (12, .62), (9, .86), (4, .92), (-4, .86), (-9, .7), (-13, .42), (-16.4, .04)]
W = [(16.4, .05), (14.5, .75), (12, 1.25), (8, 1.62), (2, 1.38), (-3, 1.5), (-8, 1.35), (-12, .8), (-16.4, .06)]
BULGE = [(12.4, 0), (11.3, .42), (10.2, .55), (8.6, .52), (7.4, .25), (5, 0)]


def section(x, y, top):
    r, w = interp(R, x), interp(W, x)
    u = min(1.0, abs(y) / w)
    core = math.sqrt(max(0, 1 - min(1, abs(y) / (r * 1.25)) ** 2))
    chine = 0.09 * (1 - u) ** 0.7
    if top:
        b = interp(BULGE, x) if 5 < x < 12.4 else 0
        return r * 0.82 * core ** 1.1 + chine + b * math.sqrt(max(0, 1 - (y / 0.72) ** 2))
    return -(r * 0.72 * core ** 1.1 + chine * 0.7)


def strip(x0, x1, f0, f1, top, nx=5, ny=8):
    rows = []
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx
        w = interp(W, x)
        rows.append([Vector((x, w * (f0 + (f1 - f0) * j / ny), section(x, w * (f0 + (f1 - f0) * j / ny), top))) for j in range(ny + 1)])
    return grid(rows)


XS = [16.4, 13.8, 12.0, 10.9, 9.7, 8.4, 6.6, 4.4, 2.0, -0.6, -3.2, -5.8, -8.4, -11.0, -13.6, -16.4]
for i, (a, b) in enumerate(zip(XS, XS[1:])):
    canopy = 7.5 < (a + b) / 2 < 11.6
    for top in (True, False):
        bands = [(-1, -.36), (-.36, .36), (.36, 1)]
        for j, (f0, f1) in enumerate(bands):
            m = SKIN if (i + j) % 2 else SKIN2
            vec = (random.uniform(-.5, .5), (j - 1) * (2.6 + random.uniform(0, .8)), (4.6 if top else -3.4) + (j == 1) * (1.2 if top else -.8))
            if top and canopy and j == 1:
                for k, (g0, g1, mm) in enumerate([(-.36, -.24, m), (-.24, .24, GLASS), (.24, .36, m)]):
                    piece(obj(f"can{i}{k}", *strip(a, b, g0, g1, True), mm, solid=.05), "canopy", -(a + b) / 2, vec)
            else:
                piece(obj(f"fus{i}{j}{int(top)}", *strip(a, b, f0, f1, top), m, solid=.045), "skin", -(a + b) / 2 + (0 if not top else .3), vec)

# frames and longerons
for i, x in enumerate([15, 13.4, 11.6, 9.1, 7.4, 5.5, 3.4, 1.2, -1.2, -3.6, -6, -8.4, -10.8, -13.2, -15]):
    w = interp(W, x) * .93
    ys = [w * (-1 + 2 * j / 28) for j in range(29)]
    outer = [Vector((x, y, section(x, y, True) * .93 - (interp(BULGE, x) * .9 if 5 < x < 12.4 and abs(y) < .6 else 0))) for y in ys]
    outer += [Vector((x, y, section(x, y, False) * .93)) for y in reversed(ys)]
    cz = 0
    inner = [Vector((x, p.y * .82, cz + (p.z - cz) * .74)) for p in outer]
    piece(obj(f"frame{i}", *grid([outer, inner], closed=True), TI, smooth=False, solid=.09), "frame", -x, (x * .14, 0, 1.5))
for k, (fy, top) in enumerate([(.0, False), (.45, True), (-.45, True), (.97, True), (-.97, True), (.45, False), (-.45, False)]):
    pts = [Vector((x, interp(W, x) * fy, section(x, interp(W, x) * fy, top) * .86)) for x in [15.8 - 31.4 * i / 70 for i in range(71)]]
    if top and abs(fy) < .6:
        for p in pts:
            if 7 < p.x < 12.4:
                p.z = min(p.z, .35)
    for h in range(7):
        seg = pts[h * 10:h * 10 + 11]
        cu = bpy.data.curves.new(f"lg{k}_{h}", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = .045
        sp = cu.splines.new("POLY")
        sp.points.add(len(seg) - 1)
        for p, q in zip(sp.points, seg):
            p.co = (*q, 1)
        o = bpy.data.objects.new(f"lg{k}_{h}", cu)
        sc.collection.objects.link(o)
        cu.materials.append(TI2)
        piece(o, "frame", -seg[5].x + .1, (0, 0, 0))

# fuel tanks (integral tanks of the fuselage, simplified)
for i, (a, b) in enumerate([(6.4, 4.2), (4.0, 1.8), (1.6, -0.6), (-0.8, -3.0), (-3.2, -5.4), (-5.6, -7.8)]):
    rows = []
    for k, (x, s) in enumerate([(a, .25), (a - .12, .8), (a - .35, 1), (b + .35, 1), (b + .12, .8), (b, .25)]):
        rows.append([Vector((x, .66 * s * math.cos(t), .46 * s * math.sin(t))) for t in [2 * math.pi * j / 28 for j in range(28)]])
    v, f = grid(rows, closed=True)
    f += [tuple(range(28))[::-1], tuple(range(len(v) - 28, len(v)))]
    piece(obj(f"tank{i}", v, f, FUEL), "fuel", -a, ((a + b) / 2 * .22, 0, 2.6))

# ---------------- cockpit ----------------
for n, (x, nm) in enumerate([(10.35, "pilot"), (8.75, "rso")]):
    parts = []
    parts.append(box(nm + "seat", (x - .28, 0, .42), (.16, .52, .85), DARK, .06))
    parts.append(box(nm + "seatb", (x, 0, .06), (.55, .52, .14), DARK, .05))
    piece(parts[0], "cockpit", n, (0, 0, 5.6))
    piece(parts[1], "cockpit", n + .1, (0, 0, 5.0))
    piece(ellipsoid(nm + "torso", (x - .03, 0, .48), (.2, .25, .34), SUIT), "cockpit", n + .2, (0, -1.5, 5.9))
    for s in (-1, 1):
        piece(cyl(nm + f"leg{s}", (x - .02, s * .13, .18), (x + .45, s * .14, .2), .1, .09, SUIT), "cockpit", n + .3, (0, s * 1.6, 5.2))
        piece(cyl(nm + f"arm{s}", (x - .02, s * .27, .6), (x + .36, s * .2, .42), .08, .06, SUIT), "cockpit", n + .4, (0, s * 2.1, 5.9))
    piece(ellipsoid(nm + "helm", (x - .02, 0, .93), (.19, .18, .19), HELM), "cockpit", n + .5, (0, 0, 7.6))
    piece(ellipsoid(nm + "visor", (x + .1, 0, .94), (.11, .14, .1), VISOR), "cockpit", n + .6, (.8, 0, 7.9))
    piece(box(nm + "panel", (x + .68, 0, .34), (.1, .66, .34), DARK), "cockpit", n + .7, (1.2, 0, 5.4))
    for j in range(3):
        piece(box(nm + f"scr{j}", (x + .62, (j - 1) * .19, .39), (.03, .14, .12), SCREEN, .01), "cockpit", n + .8 + j * .01, (1.0 - .2, (j - 1) * .8, 6.3))

# sensor bays
for i, x in enumerate([13.6, 12.7]):
    piece(box(f"avion{i}", (x, 0, 0), (.62, .5 + .2 * i, .34), TI2, .06), "sensor", i, (1.5, (1 - 2 * i) * 2.4, 1.0))
for i, y in enumerate([-.5, .5]):
    piece(box(f"cam{i}", (6.9, y, -.18), (.75, .5, .44), DARK, .07), "sensor", 3 + i, (0, y * 5, -2.6))
    piece(cyl(f"lens{i}", (6.9, y, -.4), (6.9, y, -.62), .16, .18, BRASS), "sensor", 4 + i, (0, y * 5, -3.8))

# nose gear (stowed)
for k, y in enumerate((-.22, .22)):
    piece(cyl(f"nw{k}", (5.4, y - .09, -.36), (5.4, y + .09, -.36), .27, .27, RUBBER), "gear", k, (0, y * 8, -4.4))
piece(cyl("nstrut", (5.4, 0, -.36), (6.4, 0, -.2), .07, .07, STEEL), "gear", 2, (0, 0, -3.6))

# ---------------- wings ----------------
def lerp(a, b, t):
    return a + (b - a) * t


def wing_pt(s, y, c, dz):
    """c: 0 leading edge -> 1 trailing edge"""
    if y <= 4.3:
        le = interp([(4.3, -3.6), (2.6, -.9), (1.15, 2.6)], y)
        te = -11.6
    else:
        t = (y - 5.25) / (8.45 - 5.25)
        le = lerp(-4.9, -10.0, t) - (max(0, t - .82) / .18) ** 2 * .45
        te = lerp(-11.7, -11.15, t)
    th = .17 * (1 - .65 * max(0, (y - 1.2) / 7.3))
    z = dz * th * math.sin(math.pi * min(.97, max(.03, c))) ** .6
    return Vector((lerp(le, te, c), s * y, z - .02))


for s in (-1, 1):
    for span, (y0, y1) in enumerate([(1.15, 3.35), (5.25, 8.45)]):
        ny, nc = (2, 4) if span == 0 else (3, 3)
        for i in range(ny):
            for j in range(nc):
                for dz in (1, -1):
                    rows = [[wing_pt(s, lerp(y0, y1, (i + a / 4) / ny), (j + b / 5) / nc, dz) for b in range(6)] for a in range(5)]
                    m = (SKIN if (i + j) % 2 else SKIN2) if j else EDGE
                    vec = (.9 - j * .8, s * (1.1 + span * 1.6 + i * .7), dz * 3.4 + (.5 if dz > 0 else -.3))
                    piece(obj(f"w{s}{span}{i}{j}{dz}", *grid(rows), m, solid=.035), "wing", span * 10 + i + j * .1 - (dz < 0) * 40, vec)
        for c in (.14, .38, .62, .86):  # spars
            a = [wing_pt(s, lerp(y0, y1, k / 10), c, .7) for k in range(11)]
            b = [wing_pt(s, lerp(y0, y1, k / 10), c, -.7) for k in range(11)]
            piece(obj(f"spar{s}{span}{c}", *grid([a, b]), TI, smooth=False, solid=.08), "spar", span * 2 + c, ((.5 - c) * 2, s * (1 + span * 1.8), 0))
        for i in range(6 if span == 0 else 8):  # ribs
            y = lerp(y0, y1, (i + .5) / (6 if span == 0 else 8))
            a = [wing_pt(s, y, .05 + .9 * k / 12, .65) for k in range(13)]
            b = [wing_pt(s, y, .05 + .9 * k / 12, -.65) for k in range(13)]
            piece(obj(f"rib{s}{span}{i}", *grid([a, b]), TI2, smooth=False, solid=.06), "spar", 5 + span * 9 + i, (0, s * (1 + span * 1.8 + i * .16), .7))

# ---------------- nacelles + J58 ----------------
NR = [(.9, .80), (-1.5, .93), (-5, 1.0), (-9, .99), (-11.6, .93), (-13.2, .82)]
for s in (-1, 1):
    y = s * 4.3
    xs = [.9, -1.6, -4.4, -7.2, -10.0, -13.2]
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        for q in range(4):
            rows = []
            for k in range(5):
                x = lerp(a, b, k / 4)
                r = interp(NR, x)
                rows.append([Vector((x, y + r * math.cos(t), r * math.sin(t))) for t in [math.pi / 2 * (q + j / 10) + math.pi / 4 for j in range(11)]])
            t = math.pi / 2 * (q + .5) + math.pi / 4
            vec = (random.uniform(-.4, .4), s * 2.2 + math.cos(t) * 2.4, math.sin(t) * 3.2)
            piece(obj(f"nac{s}{i}{q}", *grid(rows), SKIN if (i + q) % 2 else SKIN2, solid=.05), "nacelle", -(a + b) / 2, vec)
    piece(torus(f"lip{s}", (.9, y, 0), .80, .045, TI2), "nacelle", -2, (2.4, s * 2.2, 0))
    for i, x in enumerate([.2, -2, -4.2, -6.4, -8.6, -10.8, -12.6]):
        piece(torus(f"nring{s}{i}", (x, y, 0), interp(NR, x) * .91, .045, TI), "frame", -x + .5, ((x + 6) * .25, s * 2.2, 0))

    def eng(o, key, dx, dz=0.0, dy=0.0):
        return piece(o, "engine", key, (dx, s * 2.2 + dy, dz))

    eng(cyl(f"spike{s}", (3.75, y, 0), (1.0, y, 0), .01, .6, TI2, 36), 0, 5.6, -.2)
    eng(cyl(f"spikeb{s}", (1.0, y, 0), (-.7, y, 0), .6, .3, TI2, 36), .5, 4.6)
    eng(cyl(f"shaft{s}", (-.7, y, 0), (-7.9, y, 0), .1, .1, STEEL), 1, 0, -2.4)
    for i in range(9):  # 9 compressor stages
        x = -1.35 - i * .38
        r = .70 - i * .027
        parts = [cyl(f"disc{s}{i}", (x, y, 0), (x - .09, y, 0), r * .42, r * .42, STEEL)]
        nb = 26
        v, f = [], []
        for k in range(nb):
            t = 2 * math.pi * k / nb
            M = Matrix.Rotation(t, 4, "X")
            q = [Vector((x + .03, -.035, r * .4)), Vector((x - .12, .04, r * .4)), Vector((x - .1, .085, r)), Vector((x + .07, -.05, r))]
            base = len(v)
            v += [M @ p + Vector((0, y, 0)) for p in q]
            f.append((base, base + 1, base + 2, base + 3))
        blades = obj(f"blades{s}{i}", v, f, STEEL if i % 2 else TI, smooth=False, solid=.02)
        eng(parts[0], 2 + i, 3.4 - i * .55)
        eng(blades, 2.2 + i, 3.4 - i * .55)
    for k in range(8):  # 8 combustion chambers
        t = 2 * math.pi * k / 8
        cy, cz = .4 * math.cos(t), .4 * math.sin(t)
        eng(cyl(f"comb{s}{k}", (-4.95, y + cy, cz), (-6.5, y + cy, cz), .15, .13, BRASS, 16), 12 + k * .1, -1.2, cz * 3.4, cy * 3.4)
    for i, x in enumerate([-6.8, -7.3]):  # 2 turbine stages
        eng(cyl(f"turbd{s}{i}", (x, y, 0), (x - .16, y, 0), .36, .36, HOT), 14 + i, -2.4 - i * .6)
        for k in range(30):
            pass
        eng(torus(f"turbr{s}{i}", (x - .08, y, 0), .55, .07, HOT), 14.2 + i, -2.4 - i * .6)
    eng(cyl(f"ab{s}", (-7.8, y, 0), (-12.2, y, 0), .66, .7, HOT, 40, caps=False), 17, -4.6, 2.6)
    for i, x in enumerate([-8.4, -8.9]):
        eng(torus(f"flame{s}{i}", (x, y, 0), .42 - .13 * i, .04, STEEL), 16 + i * .2, -4.0 - i * .5, -2.0)
    for k in range(16):  # nozzle petals
        t0, t1 = 2 * math.pi * k / 16, 2 * math.pi * (k + .9) / 16
        v = [(x, y + r * math.cos(t), r * math.sin(t)) for x, r, t in [(-13.2, .81, t0), (-13.2, .81, t1), (-14.1, .68, t1), (-14.1, .68, t0)]]
        tm = (t0 + t1) / 2
        eng(obj(f"petal{s}{k}", v, [(0, 1, 2, 3)], TI2, smooth=False, solid=.05), 18 + k * .05, -5.6, math.sin(tm) * 1.6, math.cos(tm) * 1.6)

    # fin, canted inward
    cant = math.radians(15)

    def finpt(c, h, off=0.0):
        le = lerp(-8.2, -11.6, h)
        te = lerp(-12.7, -13.4, h)
        return Vector((lerp(le, te, c), y - s * math.sin(cant) * h * 2.9 + off, .92 + math.cos(cant) * h * 2.9))

    for j in range(3):
        for off in (-.06, .06):
            rows = [[finpt((j + b / 4) / 3, a / 6, off * (1 - a / 9)) for b in range(5)] for a in range(7)]
            piece(obj(f"fin{s}{j}{off}", *grid(rows), SKIN if j != 1 else SKIN2, solid=.04), "fin", j, ((1 - j) * 1.1, s * 2.2 + off * 22, 4.6))
    for c in (.18, .5, .82):
        v = [finpt(c - .02, 0), finpt(c + .02, 0), finpt(c + .02, .95), finpt(c - .02, .95)]
        piece(obj(f"finsp{s}{c}", v, [(0, 1, 2, 3)], TI, smooth=False, solid=.07), "spar", 40 + c, ((.5 - c) * 2, s * 2.2, 3.4))
    # main gear (stowed)
    for k in range(3):
        yy = s * (2.05 + k * .24)
        piece(cyl(f"mw{s}{k}", (-5.2, yy - .09, -.02), (-5.2, yy + .09, -.02), .42, .42, RUBBER), "gear", 5 + k, (0, s * (k * 1.1), -4.6 - k * .2))

# ---------------- extra cockpit and nose detail ----------------
for n, (x, nm) in enumerate([(10.35, "pilot"), (8.75, "rso")]):
    piece(torus(nm + "collar", (x - .03, 0, .77), .1, .045, STEEL), "cockpit", n + .45, (0, 0, 0))
    o = PIECES[-1][0]
    o.data.transform(Matrix.Translation((x - .03, 0, .77)) @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Translation((-x + .03, 0, -.77)))
    piece(box(nm + "pack", (x + .15, 0, .48), (.1, .26, .24), DARK, .04), "cockpit", n + .46, (0, 0, 0))
    piece(box(nm + "floor", (x + .15, 0, -.06), (1.35, .8, .07), TI2, .02), "deck", n, (0, 0, 0))
    for sd in (-1, 1):
        piece(ellipsoid(nm + f"boot{sd}", (x + .52, sd * .14, .2), (.15, .09, .09), DARK), "cockpit", n + .47, (0, 0, 0))
        piece(ellipsoid(nm + f"glove{sd}", (x + .39, sd * .2, .42), (.08, .06, .06), DARK), "cockpit", n + .48, (0, 0, 0))
        piece(box(nm + f"console{sd}", (x + .12, sd * .47, .2), (.95, .15, .3), DARK, .03), "deck", n + .3 + sd * .1, (0, 0, 0))
        for j in range(5):
            piece(box(nm + f"knob{sd}{j}", (x - .22 + j * .17, sd * .47, .37), (.07, .07, .05), [RED, HELM, SCREEN, BRASS, HELM][j], .01), "deck", n + .5 + j * .02, (0, 0, 0))
piece(cyl("pitot", (17.9, 0, 0), (16.3, 0, 0), .015, .04, STEEL), "fin", 9, (0, 0, 0))

for o, *_ in PIECES:  # seamless skin: zero thickness panels
    if o.name.startswith(("fus", "can", "w", "nac", "fin")) and not o.name.startswith("finsp"):
        o.modifiers.clear()

# ---------------- origins at piece centre ----------------
HERO = ("pilotseat", "pilotseatb", "rsoseat", "rsoseatb", "pilottorso", "rsotorso", "pilothelm", "rsohelm", "pilotvisor",
        "rsovisor", "pilotleg", "rsoleg", "pilotarm", "rsoarm", "pilotcollar", "rsocollar", "pilotpack", "rsopack",
        "pilotboot", "rsoboot", "pilotglove", "rsoglove")
HOME, CEN = {}, {}
for o, g, k, v in PIECES:
    if o.type == "CURVE":
        pts = [Vector(p.co[:3]) for p in o.data.splines[0].points]
        c = sum(pts, Vector()) / len(pts)
        for p in o.data.splines[0].points:
            p.co = (p.co[0] - c.x, p.co[1] - c.y, p.co[2] - c.z, 1)
    else:
        c = sum((x.co for x in o.data.vertices), Vector()) / len(o.data.vertices)
        o.data.transform(Matrix.Translation(-c))
    o.location = c
    CEN[o.name] = c

# ---------------- timeline: burst, pilots alone, rebuild around them ----------------
def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


FLY = .55
PHASES = [("deck", 3.1, 3.7), ("cockpit", 3.3, 4.0), ("frame", 3.6, 5.3), ("spar", 4.6, 5.9), ("fuel", 5.4, 6.2), ("engine", 5.6, 7.0),
          ("gear", 6.3, 6.9), ("sensor", 6.5, 7.0), ("botskin", 6.8, 7.9), ("wing", 7.3, 8.4), ("nacelle", 7.7, 8.7),
          ("skin", 8.2, 9.3), ("fin", 9.0, 9.5), ("canopy", 9.5, 9.8)]
BUILD, RND = {}, {}
groups = {}
for o, g, k, v in PIECES:
    if o.name.startswith(HERO):
        continue
    c = CEN[o.name]
    if g == "skin" and c.z < -.05 or g == "wing" and o.name.endswith("-1"):
        g = "botskin"
    order = k if g in ("deck", "engine", "fin", "fuel") else -c.x + abs(c.y) * .15
    groups.setdefault(g, []).append((order, o.name))
for g, a, b in PHASES:
    l = sorted(groups.pop(g, []))
    for i, (_, n) in enumerate(l):
        BUILD[n] = a + (b - a) * i / max(1, len(l) - 1)
assert not groups, groups.keys()
for n in sorted(BUILD):
    RND[n] = (Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))),
              Vector((random.uniform(-3, 3), random.uniform(-3, 3), random.uniform(-3, 3))), random.random())


def place(o, t):
    n = o.name
    c = CEN[n]
    if n not in BUILD:
        return
    d, spin, r = RND[n]
    start = .7 + (16.4 - c.x) / 33 * .75 + r * .2
    land = BUILD[n] + FLY
    hide, off, rot = False, Vector(), Vector()
    radial = Vector((0, c.y, c.z + .15)).normalized()
    if t < 2.75:
        u = max(0, t - start)
        off = radial * (u * 9 + u * u * 5) + Vector((-u * 7 - u * u * 24, 0, 0)) + d * u * 3.5
        rot = spin * u
        hide = u > 1.15
    elif t < BUILD[n]:
        hide = True
    elif t < land:
        u = (t - BUILD[n]) / FLY
        q = (1 - u) ** 3
        off = (radial * 5.5 + Vector((-11, 0, 0)) + d * 2.0) * q
        rot = spin * q
    o.hide_render = hide
    o.location = c + off
    o.rotation_euler = rot


# ---------------- earth far below ----------------
def earth():
    m = bpy.data.materials.new("earth")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N_ = nt.nodes.new
    L = nt.links.new
    geo = N_("ShaderNodeNewGeometry")
    mp = N_("ShaderNodeMapping")
    L(geo.outputs["Position"], mp.inputs["Vector"])

    def noise(scale, detail, shift):
        a = N_("ShaderNodeVectorMath")
        a.inputs[1].default_value = (shift, shift * .7, 0)
        L(mp.outputs[0], a.inputs[0])
        n = N_("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = .62
        L(a.outputs[0], n.inputs["Vector"])
        return n.outputs["Fac"]

    def ramp(src, stops):
        r = N_("ShaderNodeValToRGB")
        e = r.color_ramp.elements
        while len(e) < len(stops):
            e.new(.5)
        for el, (p, col) in zip(e, stops):
            el.position, el.color = p, (*col, 1)
        L(src, r.inputs[0])
        return r.outputs[0]

    def mix(f, a, b):
        x = N_("ShaderNodeMix")
        x.data_type = "RGBA"
        L(f, x.inputs[0])
        L(a, x.inputs[6])
        x.inputs[7].default_value = (*b, 1)
        return x.outputs[2]

    land = ramp(noise(.0042, 9, 0), [(.40, (.006, .040, .11)), (.50, (.012, .085, .17)), (.545, (.045, .27, .27)),
                                     (.566, (.33, .34, .22)), (.585, (.055, .10, .045)), (.70, (.13, .14, .075))])
    cl = ramp(noise(.011, 12, 37), [(.52, (0, 0, 0)), (.72, (.8, .8, .8))])
    col = mix(cl, land, (.66, .71, .77))
    dist = N_("ShaderNodeCameraData")
    mr = N_("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 250, 1600
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = .06, .85
    L(dist.outputs["View Distance"], mr.inputs["Value"])
    col = mix(mr.outputs[0], col, (.25, .40, .62))
    em = N_("ShaderNodeEmission")
    L(col, em.inputs["Color"])
    out = N_("ShaderNodeOutputMaterial")
    L(em.outputs[0], out.inputs["Surface"])
    p = obj("earth", [(-5000, -5000, -230), (5000, -5000, -230), (5000, 5000, -230), (-5000, 5000, -230)], [(0, 1, 2, 3)], m, smooth=False)
    p.visible_shadow = False
    return mp


MAP = earth()

# ---------------- camera, light ----------------
cam = bpy.data.cameras.new("c")
cam.lens = 70
cam.clip_end = 20000
co = bpy.data.objects.new("c", cam)
sc.collection.objects.link(co)
sc.camera = co
KEYS = [  # t, azimuth, elevation, distance, target x, target z
    (0.0, 20, 50, 82, -.2, 0), (0.7, 22, 50, 80, 0, 0), (2.0, 34, 44, 55, 6.0, .3), (3.0, 46, 40, 17, 9.6, .45),
    (3.9, 58, 38, 20, 9.4, .4), (5.4, 40, 44, 55, 4.0, 0), (7.2, 30, 48, 80, -1.0, 0), (9.8, 24, 46, 86, -.3, 0),
    (12.0, 40, 27, 102, -.3, 0)]


def camera(t):
    for a, b in zip(KEYS, KEYS[1:]):
        if a[0] <= t <= b[0]:
            u = ease((t - a[0]) / (b[0] - a[0]))
            break
    else:
        a = b = KEYS[-1]
        u = 0
    az, el, d, tx, tz = [a[i] + (b[i] - a[i]) * u for i in (1, 2, 3, 4, 5)]
    az, el = math.radians(az), math.radians(el)
    tg = Vector((tx, 0, tz))
    co.location = tg + Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))) * d
    co.rotation_euler = (tg - co.location).to_track_quat("-Z", "Y").to_euler()


def sun(e, rx, ry, col, ang=8):
    l = bpy.data.lights.new("s", "SUN")
    l.energy, l.color, l.angle = e, col, math.radians(ang)
    o = bpy.data.objects.new("s", l)
    o.rotation_euler = (math.radians(rx), math.radians(ry), 0)
    sc.collection.objects.link(o)


sun(4.0, -38, 22, (1, .95, .88), 2)
sun(1.5, 55, -40, (.6, .75, 1))
sun(2.0, 75, 70, (1, 1, 1))
wo = bpy.data.worlds.new("w")
sc.world = wo
wo.use_nodes = True
wo.node_tree.nodes["Background"].inputs[0].default_value = (.32, .45, .62, 1)
wo.node_tree.nodes["Background"].inputs[1].default_value = .9

outdir, width, samples = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
sc.render.engine = "CYCLES"
sc.cycles.samples = samples
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.render.resolution_x, sc.render.resolution_y = width, width * 16 // 9
sc.render.use_persistent_data = True
sc.view_settings.view_transform = "Standard"

frames = []
for a in sys.argv[4:]:
    if ":" in a:
        p, q = map(int, a.split(":"))
        frames += range(p, q)
    else:
        frames.append(int(a))
for fr in frames:
    t = fr / FPS
    for o, *_ in PIECES:
        place(o, t)
    MAP.inputs["Location"].default_value = (t * 22, t * 3, 0)
    camera(t)
    sc.render.filepath = f"{outdir}/f{fr:04d}.png"
    bpy.ops.render.render(write_still=True)
print("pieces", len(PIECES), "done", len(frames))
