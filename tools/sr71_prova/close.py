"""Close-up assembly: SR-71 front cockpit (0-4 s) and J58 engine (4-8 s).
usage: python close.py OUTDIR WIDTH SAMPLES FRAME|a:b ..."""
import bpy, bmesh, math, random, sys
from mathutils import Vector, Matrix

FPS, N, CUT = 24, 192, 4.0
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
V = Vector


def mat(name, col, metal=0.0, rough=0.5, alpha=1.0, emit=0.0, bump=0.0, var=0.0, scale=14.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = emit
    if bump or var:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        no = nt.nodes.new("ShaderNodeTexNoise")
        no.inputs["Scale"].default_value = scale
        no.inputs["Detail"].default_value = 6
        nt.links.new(tc.outputs["Object"], no.inputs["Vector"])
        if var:  # roughness variation breaks the plastic look
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .3, .7
            mr.inputs["To Min"].default_value = max(0, rough - var)
            mr.inputs["To Max"].default_value = min(1, rough + var)
            nt.links.new(no.outputs["Fac"], mr.inputs["Value"])
            nt.links.new(mr.outputs[0], b.inputs["Roughness"])
        if bump:
            bu = nt.nodes.new("ShaderNodeBump")
            bu.inputs["Strength"].default_value = bump
            bu.inputs["Distance"].default_value = .02
            nt.links.new(no.outputs["Fac"], bu.inputs["Height"])
            nt.links.new(bu.outputs[0], b.inputs["Normal"])
    return m


TI = mat("ti", (.45, .45, .47), .95, .34, var=.14)
TI2 = mat("ti2", (.22, .24, .27), .9, .42, var=.12)
STEEL = mat("steel", (.62, .62, .64), 1, .22, var=.1, scale=9)
NICKEL = mat("nickel", (.46, .42, .36), 1, .3, var=.15)
HOT = mat("hot", (.36, .17, .09), .95, .38, var=.18, scale=5)
BLUED = mat("blued", (.16, .17, .32), .95, .3, var=.12)
BRASS = mat("brass", (.68, .48, .2), 1, .3, var=.1)
COPPER = mat("copper", (.7, .3, .16), 1, .28)
SKIN = mat("skin", (.02, .021, .026), .55, .34, var=.08)
DARK = mat("dark", (.018, .018, .02), .3, .55, bump=.25, scale=40)
PANEL = mat("panel", (.035, .038, .042), .35, .5)
GREY = mat("grey", (.14, .15, .16), .4, .5)
SUIT = mat("suit", (.72, .17, .012), 0, .72, bump=.8, scale=9)
STRAP = mat("strap", (.045, .06, .03), 0, .85, bump=.5, scale=60)
HELM = mat("helm", (.75, .75, .74), 0, .18)
VISOR = mat("visor", (.012, .016, .03), .9, .04)
GLOVE = mat("glove", (.03, .025, .02), 0, .6, bump=.4, scale=30)
WHITE = mat("white", (.75, .75, .72), 0, .5)
RED = mat("red", (.5, .015, .01), .2, .35)
YEL = mat("yel", (.8, .55, .02), .1, .45)
FACE = mat("face", (.006, .007, .008), 0, .15)
GREEN = mat("green", (.1, .9, .35), 0, .4, emit=1.6)
AMBER = mat("amber", (1, .5, .05), 0, .4, emit=2.0)
GLASS = mat("glass", (.35, .55, .7), 0, .03, .14)

PIECES = []  # [obj, land_time, direction, spin]
CUR = {"shot": 0}


def obj(name, verts, faces, m, smooth=True, solid=0.0, bevel=0.0):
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
        me.set_sharp_from_angle(angle=math.radians(35))
    if solid:
        md = o.modifiers.new("s", "SOLIDIFY")
        md.thickness, md.offset = solid, 0
    if bevel:
        md = o.modifiers.new("b", "BEVEL")
        md.width, md.segments = bevel, 2
        md.limit_method = "ANGLE"
    return o


def join(objs):
    """merge parts into a single mesh object (one assembly piece)"""
    dg = bpy.context.evaluated_depsgraph_get()
    mats, verts, faces, fm, sm, tmp = [], [], [], [], [], []
    for o in objs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        base = len(verts)
        mw = o.matrix_world
        verts += [mw @ v.co for v in me.vertices]
        mm = o.data.materials[0]
        if mm not in mats:
            mats.append(mm)
        for p in me.polygons:
            faces.append([base + i for i in p.vertices])
            fm.append(mats.index(mm))
            sm.append(p.use_smooth)
        ev.to_mesh_clear()
    me = bpy.data.meshes.new("j")
    me.from_pydata(verts, [], faces)
    for m in mats:
        me.materials.append(m)
    for p, i, s in zip(me.polygons, fm, sm):
        p.material_index, p.use_smooth = i, s
    me.update()
    me.set_sharp_from_angle(angle=math.radians(35))
    for o in objs:
        bpy.data.objects.remove(o)
    o = bpy.data.objects.new("j", me)
    sc.collection.objects.link(o)
    return o


def piece(parts, t, d=(0, 0, 3), spin=(0, 0, 0)):
    if isinstance(parts, list):
        bpy.context.view_layer.update()
        o = join(parts)
    else:
        o = parts
    PIECES.append([o, t, V(d), V(spin), CUR["shot"]])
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


def box(c, s, m, bevel=.012, rot=None):
    x, y, z = [d / 2 for d in s]
    R = rot or Matrix.Identity(3)
    v = [V(c) + R @ V((i * x, j * y, k * z)) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return obj("b", v, f, m, smooth=False, bevel=bevel)


def lathe(profile, m, axis=(1, 0, 0), c=(0, 0, 0), seg=48, closed_profile=False):
    """profile: [(along axis, radius)]"""
    d = V(axis).normalized()
    a = d.orthogonal().normalized()
    b = d.cross(a)
    rows = [[V(c) + d * h + (a * math.cos(t) + b * math.sin(t)) * r for t in [2 * math.pi * i / seg for i in range(seg)]]
            for h, r in profile]
    if closed_profile:
        rows.append(rows[0])
    return obj("l", *grid(rows, closed=True), m)


def cyl(p0, p1, r0, r1, m, seg=20, bev=.006):
    p0, p1 = V(p0), V(p1)
    L = (p1 - p0).length
    return lathe([(0, 0), (0, max(0, r0 - bev)), (bev, r0), (L - bev, r1), (L, max(0, r1 - bev)), (L, 0)], m, (p1 - p0), p0, seg)


def tube(pts, r, m, res=10):
    cu = bpy.data.curves.new("t", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", r, 5, res
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for p, q in zip(sp.bezier_points, pts):
        p.co = q
        p.handle_left_type = p.handle_right_type = "AUTO"
    o = bpy.data.objects.new("t", cu)
    sc.collection.objects.link(o)
    cu.materials.append(m)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new("t", me)
    sc.collection.objects.link(o)
    if not me.materials:
        me.materials.append(m)
    return o


def ell(c, s, m, seg=32):
    rows = []
    for i in range(seg // 2 + 1):
        a = -math.pi / 2 + math.pi * i / (seg // 2)
        rows.append([V((c[0] + s[0] * math.cos(a) * math.cos(t), c[1] + s[1] * math.cos(a) * math.sin(t),
                        c[2] + s[2] * math.sin(a))) for t in [2 * math.pi * j / seg for j in range(seg)]])
    return obj("e", *grid(rows, closed=True), m)


def soft(chain, m, voxel=.018):
    """smooth organic shape: tapered capsules fused by voxel remesh. chain: [(p, r)]"""
    parts = [ell(p, (r, r, r), m, 20) for p, r in chain]
    for (p0, r0), (p1, r1) in zip(chain, chain[1:]):
        parts.append(lathe([(0, r0), ((V(p1) - V(p0)).length, r1)], m, V(p1) - V(p0), p0, 20))
    bpy.context.view_layer.update()
    o = join(parts)
    md = o.modifiers.new("r", "REMESH")
    md.mode, md.voxel_size, md.use_smooth_shade = "VOXEL", voxel, True
    md2 = o.modifiers.new("sm", "SMOOTH")
    md2.factor, md2.iterations = .6, 6
    bpy.context.view_layer.update()
    o2 = join([o])
    return o2


# =====================================================================
# SHOT 0: front cockpit (x forward, seat pan near origin)
# =====================================================================
def pilot():
    P = []
    P.append(soft([((-.08, 0, .16), .17), ((-.1, 0, .38), .18), ((-.09, 0, .6), .215), ((-.09, 0, .7), .19)], SUIT))
    for s in (-1, 1):
        P.append(soft([((-.08, s * .1, .16), .13), ((.24, s * .15, .22), .095), ((.4, s * .16, .25), .085), ((.52, s * .16, .02), .07), ((.6, s * .16, -.2), .06)], SUIT))
        hand = (.3, -.33, .33) if s < 0 else (.4, .02, .34)
        elbow = (.02, s * .34, .34) if s < 0 else (.08, .27, .32)
        P.append(soft([((-.09, s * .19, .66), .11), (elbow, .075), (hand, .052)], SUIT, .012))
        P.append(soft([(hand, .05), ((hand[0] + .06, hand[1], hand[2]), .045), ((hand[0] + .08, hand[1] + .02, hand[2] - .04), .025)], GLOVE, .008))
        P.append(soft([((.6, s * .16, -.22), .075), ((.74, s * .16, -.24), .06)], GLOVE, .012))
        for a, b in ((elbow, .078), (hand, .06)):
            d = V(hand) - V(elbow)
            P.append(lathe([(-.018, b), (.018, b)], DARK, d, a, 24))
        P.append(tube([(.085, s * .07, .68), (.11, s * .1, .52), (.1, s * .09, .34), (.0, s * .12, .22)], .018, STRAP))
        P.append(box((.1, s * .097, .47), (.03, .05, .06), STEEL, .006))
    P.append(tube([(.06, -.17, .24), (.14, 0, .25), (.06, .17, .24)], .022, STRAP))
    P.append(box((.14, 0, .25), (.035, .09, .07), STEEL, .01))
    P.append(box((.115, 0, .5), (.06, .15, .12), DARK, .02))
    P.append(cyl((.15, .03, .52), (.17, .03, .52), .022, .022, RED))
    P.append(cyl((.15, -.03, .52), (.17, -.03, .52), .022, .022, STEEL))
    return P


def helmet():
    c = V((-.06, 0, .9))
    P = [ell(c, (.16, .148, .16), HELM)]
    P.append(lathe([(-.03, .12), (0, .14), (.03, .12)], STEEL, (0, 0, 1), c + V((0, 0, -.13)), 32))
    # visor: front cap of a slightly bigger ellipsoid
    rows = []
    for i in range(13):
        a = -.42 + .84 * i / 12
        rows.append([c + V((.168 * math.cos(a) * math.cos(t), .154 * math.cos(a) * math.sin(t), .168 * math.sin(a))) for t in [-1.05 + 2.1 * j / 24 for j in range(25)]])
    P.append(obj("v", *grid(rows), VISOR, solid=.008))
    for a in (-.43, .43):
        P.append(tube([c + V((.172 * math.cos(a) * math.cos(t), .158 * math.cos(a) * math.sin(t), .172 * math.sin(a))) for t in [-1.1, -.6, 0, .6, 1.1]], .008, GREY))
    for s in (-1, 1):
        P.append(cyl(c + V((0, s * .135, 0)), c + V((0, s * .17, 0)), .04, .035, GREY))
    P.append(tube([c + V((.12, .06, -.1)), c + V((.2, .12, -.22)), c + V((.14, .2, -.42)), (-.1, .25, .3), (-.3, .25, .1)], .024, DARK))
    return P


def gauge(c, r, normal=(-1, 0, .22)):
    n = V(normal).normalized()
    u = n.orthogonal().normalized()
    w = n.cross(u)
    c = V(c)
    P = [lathe([(0, r), (.008, r * 1.14), (.022, r * 1.1), (.022, r * .96), (.01, r * .94)], GREY, n, c, 32),
         cyl(c, c + n * .011, r * .95, r * .95, FACE, 32, .001)]
    for k in range(12):
        a = k * math.pi / 6
        dv = u * math.cos(a) + w * math.sin(a)
        P.append(tube([c + n * .014 + dv * r * .68, c + n * .014 + dv * r * .86], r * .025, WHITE, 2))
    a = random.uniform(0, 6.28)
    P.append(tube([c + n * .018, c + n * .018 + (u * math.cos(a) + w * math.sin(a)) * r * .8], r * .04, WHITE, 2))
    P.append(cyl(c + n * .012, c + n * .022, r * .1, r * .1, STEEL, 12, .002))
    return P


def bulkhead(x, w, zlo, zhi, t, d):
    """C-shaped frame with lightening holes, open at the top"""
    angs = [math.radians(-200 + 220 * i / 44) for i in range(45)]
    outer = [V((x, w * math.cos(a), zlo + (-zlo) + .12 + (.12 - zlo) * math.sin(a))) for a in angs]
    inner = [V((x, w * .84 * math.cos(a), .12 + (.12 - zlo) * .8 * math.sin(a))) for a in angs]
    o = obj("bh", *grid([outer, inner]), TI, smooth=False, solid=.03, bevel=.004)
    parts = [o]
    for i in range(3, 44, 4):
        p = (outer[i] + inner[i]) / 2
        parts.append(lathe([(-.022, .026), (-.022, .036), (.022, .036), (.022, .026)], TI2, (1, 0, 0), p, 16, True))
    for i in range(1, 45, 2):
        p = outer[i].lerp(inner[i], .14)
        parts.append(ell(p + V((-.018, 0, 0)), (.008, .008, .008), STEEL, 8))
    piece(parts, t, d)


def build_cockpit():
    CUR["shot"] = 0
    # the pilot is there from the first frame
    for o in pilot() + helmet():
        PIECES.append([o, -9, V((0, 0, 0)), V((0, 0, 0)), 0])
    # ejection seat, behind and under him
    piece([box((-.32, 0, .45), (.09, .46, .9), DARK, .03), box((-.27, 0, .38), (.06, .34, .5), STRAP, .05),
           box((-.28, 0, .98), (.13, .3, .18), DARK, .04)], .25, (-2.5, 0, .5), (0, .8, 0))
    for s in (-1, 1):
        piece([box((-.33, s * .27, .45), (.07, .05, 1.1), TI2), tube([(-.36, s * .2, .0), (-.38, s * .2, 1.12), (-.3, s * .12, 1.18)], .022, STEEL)]
              + [cyl((-.33, s * .3, z), (-.33, s * .33, z), .014, .014, STEEL, 10, .002) for z in (.1, .3, .5, .7, .9)], .36, (-1, s * 2.5, 0))
        piece(tube([(-.29, s * .06, 1.08), (-.16, s * .1, 1.1), (-.17, s * .03, 1.13)], .016, YEL), .52, (0, 0, 2.2))
    piece([box((-.04, 0, -.02), (.52, .42, .07), DARK, .025), box((-.04, 0, .03), (.44, .34, .05), STRAP, .04),
           tube([(.19, -.06, -.02), (.25, 0, -.06), (.19, .06, -.02)], .018, YEL)], .45, (0, 0, -2.5))
    # floor and rudder pedals
    piece([box((.28, 0, -.38), (1.5, .84, .035), TI2)] + [box((.28 + k * .16, 0, -.355), (.04, .78, .016), TI, .004) for k in range(-4, 5)], .62, (0, 0, -3))
    for s in (-1, 1):
        piece([box((.82, s * .16, -.27), (.05, .13, .18), STEEL, .012, Matrix.Rotation(-.45, 3, "Y")), tube([(.82, s * .16, -.3), (.98, s * .16, -.24), (1.02, s * .16, -.36)], .016, TI2)], .74, (2, s, -1))
    # control stick
    piece([cyl((.4, 0, -.36), (.4, 0, -.28), .075, .045, DARK), tube([(.4, 0, -.3), (.41, 0, .05), (.4, .01, .27)], .022, STEEL),
           tube([(.4, .01, .25), (.42, .015, .33), (.44, .02, .4)], .036, DARK), cyl((.43, .02, .4), (.47, .025, .43), .014, .012, RED),
           box((.46, .0, .355), (.025, .016, .04), RED, .004)], .9, (0, 0, 3))
    # side consoles
    for s, t0 in ((-1, 1.0), (1, 1.18)):
        y = s * .42
        piece([box((.12, y, .03), (.98, .19, .38), PANEL, .025), box((.12, y, .228), (.94, .17, .014), GREY, .004)], t0, (0, s * 3, 0))
        sw = []
        for i in range(8):
            for j in range(3):
                p = V((-.3 + i * .11, y + (j - 1) * .052, .238))
                if s > 0 and i in (5, 6, 7):
                    continue
                k = random.random()
                if k < .55:
                    sw.append(cyl(p, p + V((0, 0, .012)), .013, .013, STEEL, 10, .002))
                    sw.append(cyl(p + V((0, 0, .01)), p + V((random.choice([-.012, .012]), 0, .045)), .005, .007, STEEL, 8, .001))
                elif k < .82:
                    sw.append(cyl(p, p + V((0, 0, .03)), .02, .017, random.choice([DARK, DARK, GREY]), 16))
                    sw.append(box(p + V((0, .008, .032)), (.004, .02, .003), WHITE, 0))
                else:
                    sw.append(box(p + V((0, 0, .01)), (.04, .028, .018), random.choice([AMBER, GREEN, RED, WHITE]), .004))
        piece(sw, t0 + .3, (0, 0, 2))
    # two throttles on the left console
    for k, y in enumerate((.37, .43)):
        piece([box((.25, y, .25), (.24, .025, .04), DARK, .008), tube([(.22, y, .25), (.28, y, .34), (.31, y, .4)], .016, STEEL),
               ell((.315, y, .415), (.04, .03, .032), DARK), ell((.345, y, .425), (.012, .012, .012), RED, 12)], 1.62 + k * .09, (.4, 1.6, 1.8))
    # instrument panel
    tilt = Matrix.Rotation(-.22, 3, "Y")
    piece([box((.9, 0, .35), (.07, .86, .5), PANEL, .035, tilt), box((.93, 0, .06), (.08, .5, .22), PANEL, .03, tilt)], 1.85, (3, 0, 0))
    layout = [(-.29, .49, .065), (-.14, .5, .065), (.02, .49, .085), (.19, .5, .065), (.33, .48, .055),
              (-.31, .35, .055), (-.17, .35, .065), (.02, .31, .075), (.19, .35, .065), (.33, .34, .055),
              (-.27, .22, .05), (-.14, .21, .05), (.17, .21, .05), (.3, .21, .05)]
    for i, (y, z, r) in enumerate(layout):
        piece(gauge((.852 + (z - .35) * .22 - .004, y, z), r), 2.05 + i * .055, (-2.2, y * 2.5, (z - .35) * 5))
    lamps = [box((.88 + .02, -.36 + k * .065, .575), (.02, .048, .026), [AMBER, AMBER, RED, GREEN, AMBER, GREEN][k % 6], .004) for k in range(12)]
    piece(lamps, 2.85, (-1, 0, 1.5))
    knobs = []
    for k in range(9):
        p = V((.86, -.2 + k * .05, .1))
        knobs.append(cyl(p, p + V((-.035, 0, .008)), .015, .012, STEEL, 12))
    piece(knobs, 2.95, (-2, 0, -1))
    # glare shield
    rows = [[V((.76 + .22 * j / 4 + .1 * (abs(y) / .45) ** 2 * -1, y, .66 + .03 * math.sin(math.pi * j / 4) - .05 * (abs(y) / .45) ** 2)) for j in range(5)] for y in [-.47 + .94 * i / 16 for i in range(17)]]
    piece([obj("gs", *grid(rows), DARK, solid=.03, bevel=.008), tube([(.66, -.47, .6), (.75, -.25, .655), (.76, 0, .665), (.75, .25, .655), (.66, .47, .6)], .022, DARK)], 3.0, (0, 0, 3))
    # wiring and hydraulic lines
    for k, (y, m) in enumerate([(-.56, COPPER), (-.6, DARK), (.56, BRASS), (.6, DARK)]):
        pts = [(-.6, y, -.1 + k % 2 * .05), (-.15, y * 1.03, -.18), (.3, y, -.08), (.75, y * .97, .02), (1.05, y * .7, .1)]
        piece([tube(pts, .014, m)] + [lathe([(-.012, .02), (.012, .02)], TI2, (1, 0, 0), p, 12) for p in pts[1:4]], 1.35 + k * .13, (-3, y * 2, 0))
    # structure: bulkheads, longerons, outer skin
    for i, (x, w) in enumerate([(-.62, .72), (.2, .69), (1.12, .6), (1.75, .5)]):
        bulkhead(x, w, -.55, .5, 1.5 + i * .17, (x * 1.6, 0, -3.5))
    for k, (y, z) in enumerate([(-.69, .13), (.69, .13), (-.52, -.38), (.52, -.38), (0, -.56)]):
        piece(tube([(-1.0, y * 1.03, z), (.2, y, z), (1.12, y * .87, z), (2.1, y * .55, z * .7)], .028, TI), 2.25 + k * .1, (-6, y * .6, z))
    for i, (x0, x1, w0, w1) in enumerate([(-.9, -.22, .74, .73), (-.22, .45, .73, .68), (.45, 1.12, .68, .62), (1.12, 1.8, .62, .5)]):
        for s in (-1, 1):
            rows = []
            for a in range(5):
                x = x0 + (x1 - x0) * a / 4
                w = w0 + (w1 - w0) * a / 4
                rows.append([V((x, s * w * 1.04 * math.cos(b), .12 + .7 * math.sin(b))) for b in [math.radians(-88 + 100 * j / 10) for j in range(11)]])
            sk = obj("sk", *grid(rows), SKIN, solid=.018)
            rv = [ell(rows[a][10] * 1.0 + V((0, s * .012, 0)), (.009, .009, .009), TI2, 8) for a in range(5)]
            # near side (+y) stays open so the inside remains visible
            if s < 0:
                piece([sk] + rv, 3.05 + i * .11, (0, -4, 0), (-.8, 0, 0))
            else:
                for o in [sk] + rv:
                    bpy.data.objects.remove(o)
    # windscreen frame
    for s in (-1, 1):
        piece([tube([(1.25, s * .5, .22), (.98, s * .38, .8), (.72, s * .16, 1.16), (.68, 0, 1.2)], .028, TI2)], 3.3, (1.5, s * 2, 2))
    piece(tube([(1.25, -.5, .22), (1.4, 0, .34), (1.25, .5, .22)], .028, TI2), 3.38, (3, 0, 0))
    rows = [[V((1.25, -.5, .22)).lerp(V((.68, 0, 1.2)), j / 8).lerp(V((1.25, .5, .22)).lerp(V((.68, 0, 1.2)), j / 8), i / 8) + V((.1 * math.sin(math.pi * i / 8) * (1 - j / 8), 0, 0)) for j in range(9)] for i in range(9)]
    piece(obj("glass", *grid(rows), GLASS), 3.5, (0, 0, 2.5))


# =====================================================================
# SHOT 1: J58 (axis x, air flows toward -x)
# =====================================================================
def blades(x, r0, r1, n, chord, twist, m, thick=.006):
    v, f = [], []
    for k in range(n):
        R = Matrix.Rotation(2 * math.pi * k / n, 3, "X")
        rows = []
        for i in range(6):
            u = i / 5
            r = r0 + (r1 - r0) * u
            a = twist * (.45 + .75 * u)
            c = chord * (1 - .2 * u)
            rows.append([R @ V((x + math.cos(a) * c * (j / 4 - .5), math.sin(a) * c * (j / 4 - .5) + .012 * math.sin(math.pi * j / 4), r)) for j in range(5)])
        vv, ff = grid(rows)
        base = len(v)
        v += vv
        f += [tuple(base + i for i in q) for q in ff]
    return obj("bl", v, f, m, solid=thick)


def ring(x, r0, r1, w, m, seg=72):
    return lathe([(-w / 2, r0), (-w / 2, r1), (w / 2, r1), (w / 2, r0)], m, (1, 0, 0), (x, 0, 0), seg, True)


def bolts(x, r, n, m=STEEL, size=.016, dx=.02):
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        p = V((x, r * math.cos(a), r * math.sin(a)))
        out.append(cyl(p, p + V((dx, 0, 0)), size, size * .8, m, 8, .002))
    return out


def build_engine():
    CUR["shot"] = 1
    # shaft: on stage at the cut
    o = join([cyl((2.35, 0, 0), (-1.5, 0, 0), .085, .085, STEEL, 32), ring(.9, .08, .13, .08, TI2), ring(-.6, .08, .14, .1, TI2)])
    PIECES.append([o, -9, V((0, 0, 0)), V((0, 0, 0)), 1])
    # 9 compressor stages: disc + rotor, then stator ring
    for i in range(9):
        x = 2.15 - i * .2
        tip = .66 - i * .018
        hub = .25 + i * .019
        t = 4.12 + i * .105
        piece([ring(x, .08, hub, .085, TI2, 48), ring(x, hub - .03, hub, .12, TI), blades(x, hub - .005, tip, 30 + i * 3, .14 - i * .007, .75, STEEL if i % 3 else TI)]
              + bolts(x + .045, hub * .72, 10), t, (3.2, 0, 0), (9.0, 0, 0))
        # stator: far half only, so the rotor stays visible
        sv = blades(x - .1, hub + .03, tip + .015, 40 + i * 2, .07, -.6, TI2, .004)
        bm = bmesh.new()
        bm.from_mesh(sv.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -.06], context="VERTS")
        bm.to_mesh(sv.data)
        bm.free()
        arc = [math.radians(-88 + 176 * j / 36) for j in range(37)]
        rows = [[V((x - .1 + dx, r * math.cos(a), r * math.sin(a))) for a in arc] for dx, r in ((-.025, tip + .012), (-.025, tip + .04), (.025, tip + .04), (.025, tip + .012))]
        piece([obj("sr", *grid(rows), TI2, smooth=False, bevel=.004), sv], t + .16, (0, 0, 2.6))
    # inlet case struts + spinner (engine nose)
    piece([ring(2.36, .68, .73, .16, TI), ring(2.36, .1, .2, .14, TI2)] + [tube([(2.36, .18 * math.cos(a), .18 * math.sin(a)), (2.36, .7 * math.cos(a), .7 * math.sin(a))], .028, TI, 2) for a in [k * math.pi / 4 for k in range(8)]] + bolts(2.45, .705, 36), 5.35, (2.5, 0, 0), (2, 0, 0))
    piece(lathe([(0, .19), (.18, .15), (.34, .07), (.4, 0)], STEEL, (1, 0, 0), (2.43, 0, 0), 48), 5.5, (2.0, 0, 0), (4, 0, 0))
    # diffuser + 8 combustion chambers
    piece([lathe([(0, .45), (-.16, .4), (-.24, .3)], NICKEL, (1, 0, 0), (.3, 0, 0), 64)] + bolts(.3, .42, 24), 5.2, (0, 0, -3))
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        c = V((0, .42 * math.cos(a), .42 * math.sin(a)))
        prof = [(0, .05), (.05, .11), (.18, .148), (.72, .148), (.86, .115), (.92, .09)]
        parts = [lathe(prof, HOT, (-1, 0, 0), c + V((.05, 0, 0)), 32)]
        for j in range(6):
            parts.append(lathe([(0, .15), (.006, .16), (.02, .16), (.026, .15)], NICKEL, (-1, 0, 0), c + V((-.16 - j * .09, 0, 0)), 32))
        for j in range(4):
            for q in range(8):
                b = q * math.pi / 4 + j * .4
                nrm = V((0, math.cos(b), math.sin(b)))
                p = c + V((-.2 - j * .13, 0, 0)) + nrm * .146
                parts.append(cyl(p, p + nrm * .012, .017, .017, DARK, 10, .002))
        parts.append(cyl(c + V((.1, 0, 0)), c + V((.02, 0, 0)), .045, .05, STEEL))
        parts.append(tube([c + V((.09, 0, 0)), c * 1.35 + V((.14, 0, 0)), c * 1.5 + V((-.05, 0, 0))], .016, BRASS))
        piece(parts, 5.4 + k * .07, (-.4, c.y * 7, c.z * 7), (0, 0, 0))
    # 2 turbine stages
    for i in range(2):
        x = -1.02 - i * .22
        piece([ring(x, .08, .4, .1, HOT, 64), ring(x, .36, .4, .15, NICKEL), blades(x, .395, .61 + i * .02, 54, .105, -.85, NICKEL), ring(x, .615 + i * .02, .645 + i * .02, .1, HOT)]
              + bolts(x + .05, .27, 16), 6.0 + i * .14, (-3.2, 0, 0), (-7, 0, 0))
    # compressor casing, upper-back half only: cutaway
    half = []
    rows = [[V((x, r * math.cos(b), r * math.sin(b))) for b in [math.radians(-10 + 110 * j / 30) for j in range(31)]] for x, r in [(2.28, .73), (1.5, .71), (.6, .66), (.28, .64)]]
    half.append(obj("case", *grid(rows), TI, solid=.022, bevel=.004))
    for x, r in [(2.28, .745), (1.75, .73), (1.15, .705), (.6, .68), (.28, .655)]:
        half.append(tube([(x, r * math.cos(b), r * math.sin(b)) for b in [math.radians(-10 + 110 * j / 10) for j in range(11)]], .02, TI2))
        for j in range(12):
            b = math.radians(-6 + 102 * j / 11)
            half.append(ell((x + .03, r * 1.015 * math.cos(b), r * 1.015 * math.sin(b)), (.014, .014, .014), STEEL, 8))
    piece(half, 6.15, (0, 2, 3), (.9, 0, 0))
    # 6 bypass tubes, from after the 4th stage to the afterburner
    for k in range(6):
        a = math.radians(30 + 60 * k)
        P = lambda x, r: (x, r * math.cos(a), r * math.sin(a))
        pts = [P(1.38, .66), P(1.16, .85), P(.5, .84), P(-.7, .82), P(-1.35, .82), P(-1.75, .68)]
        parts = [tube(pts, .078, STEEL, 16)]
        for x, r in [(1.22, .835), (.4, .838), (-.5, .823), (-1.3, .82)]:
            parts.append(lathe([(-.025, .092), (.025, .092)], TI2, (1, 0, 0), P(x, r), 20))
        piece(parts, 6.3 + k * .1, (0, 3.5 * math.cos(a), 3.5 * math.sin(a)), (0, 0, 0))
    # fuel manifold, accessory drive, plumbing
    mani = [ring(.12, .585, .615, .035, BRASS), ring(-.02, .6, .62, .025, COPPER)]
    for k in range(16):
        a = k * math.pi / 8
        mani.append(tube([(.12, .6 * math.cos(a), .6 * math.sin(a)), (.02, .55 * math.cos(a), .55 * math.sin(a)), (.08, .46 * math.cos(a), .46 * math.sin(a))], .01, BRASS))
    piece(mani, 6.75, (2.5, 0, 0), (3, 0, 0))
    gear = [box((1.25, 0, -.86), (.62, .42, .2), TI2, .05), box((1.65, -.08, -.86), (.2, .24, .22), NICKEL, .04), cyl((.95, -.12, -.9), (.62, -.12, -.9), .11, .09, STEEL), cyl((1.0, .15, -.92), (.7, .15, -.92), .08, .08, DARK),
            tube([(1.25, 0, -.76), (1.32, 0, -.6)], .06, STEEL)]
    for k, m in enumerate([COPPER, BRASS, STEEL, DARK, COPPER]):
        y = -.28 + k * .14
        gear.append(tube([(1.9 - k * .05, y * .6, -.76), (1.4, y * 1.5, -.9 - .02 * k), (.5, y * 1.3, -.8), (-.1, y, -.68), (-.6, y * .7, -.66)], .018 + .004 * (k % 2), m))
    piece(gear, 6.9, (0, 0, -3))
    # afterburner: flame holders, liner (cutaway), outer duct, nozzle
    holders = []
    for r in (.24, .45):
        holders.append(lathe([(0, r), (-.09, r + .045), (-.09, r - .045)], NICKEL, (1, 0, 0), (-1.68, 0, 0), 72, True))
    for k in range(8):
        a = k * math.pi / 4
        holders.append(tube([(-1.72, .12 * math.cos(a), .12 * math.sin(a)), (-1.72, .66 * math.cos(a), .66 * math.sin(a))], .016, HOT, 2))
    piece(holders, 7.0, (-3, 0, 0), (5, 0, 0))

    def halfduct(x0, x1, r0, r1, a0, a1, m, ribs, rm):
        rows = [[V((x0 + (x1 - x0) * i / 6, (r0 + (r1 - r0) * i / 6) * math.cos(b), (r0 + (r1 - r0) * i / 6) * math.sin(b))) for b in [math.radians(a0 + (a1 - a0) * j / 36) for j in range(37)]] for i in range(7)]
        out = [obj("d", *grid(rows), m, solid=.018)]
        for i in range(ribs):
            u = (i + .5) / ribs
            r = r0 + (r1 - r0) * u
            out.append(tube([(x0 + (x1 - x0) * u, r * 1.012 * math.cos(b), r * 1.012 * math.sin(b)) for b in [math.radians(a0 + (a1 - a0) * j / 12) for j in range(13)]], .016, rm))
        return out

    piece(halfduct(-1.55, -3.6, .68, .7, -20, 200, HOT, 11, BLUED), 7.12, (0, 2.5, -1.5), (.6, 0, 0))
    piece(halfduct(-1.38, -3.65, .745, .77, 30, 180, TI2, 5, TI), 7.28, (0, 2.5, 2.5), (-.6, 0, 0))
    for k in range(20):
        a0, a1 = 2 * math.pi * k / 20, 2 * math.pi * (k + .92) / 20
        rows = [[V((x, r * math.cos(a0 + (a1 - a0) * j / 3), r * math.sin(a0 + (a1 - a0) * j / 3))) for j in range(4)] for x, r in [(-3.66, .77), (-3.9, .74), (-4.18, .62)]]
        am = (a0 + a1) / 2
        piece(obj("pt", *grid(rows), NICKEL if k % 2 else BLUED, solid=.024, bevel=.005), 7.4 + k * .016, (-1.2, 2.2 * math.cos(am), 2.2 * math.sin(am)), (0, 0, 0))


build_cockpit()
build_engine()

# ---------------- animation (keyframed, so motion blur works) ----------------
FLY = .34


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


bpy.context.view_layer.update()
for o, land, d, spin, shot in PIECES:
    me = o.data
    c = sum((v.co for v in me.vertices), V()) / len(me.vertices)
    me.transform(Matrix.Translation(-c))
    o.location = c
    first, last = (0, int(CUT * FPS)) if shot == 0 else (int(CUT * FPS), N)
    o.rotation_mode = "XYZ"
    start = land - FLY
    vis_prev = None
    for fr in range(-1, N + 1):
        t = fr / FPS
        vis = (first <= fr < last or (fr == -1 and shot == 0)) and t >= start
        if vis != vis_prev:
            o.hide_render = not vis
            o.keyframe_insert("hide_render", frame=fr)
            vis_prev = vis
        if land > -1 and start - .1 <= t <= land + .3 and first - 2 <= fr < last + 1:
            if t < land:
                u = max(0, (t - start) / FLY)
                q = 1 - u ** 1.8  # accelerates into the seat
            else:  # damped kick after contact
                s = t - land
                q = -.022 * math.sin(s * 38) * math.exp(-s * 14)
            o.location = c + d * q
            o.rotation_euler = spin * max(0, q) * .35 if spin.x else spin * q
            o.keyframe_insert("location", frame=fr)
            o.keyframe_insert("rotation_euler", frame=fr)


# ---------------- sea and clouds far below ----------------
def earth():
    m = bpy.data.materials.new("earth")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N_, L = nt.nodes.new, nt.links.new
    geo = N_("ShaderNodeNewGeometry")
    mp = N_("ShaderNodeMapping")
    L(geo.outputs["Position"], mp.inputs["Vector"])

    def noise(scale, shift):
        a = N_("ShaderNodeVectorMath")
        a.inputs[1].default_value = (shift, shift * .7, 0)
        L(mp.outputs[0], a.inputs[0])
        n = N_("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = 11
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

    land = ramp(noise(.0011, 3), [(.40, (.004, .025, .075)), (.52, (.01, .07, .14)), (.56, (.04, .22, .23)), (.575, (.3, .3, .2)), (.6, (.05, .085, .04))])
    x = N_("ShaderNodeMix")
    x.data_type = "RGBA"
    L(ramp(noise(.0026, 41), [(.5, (0, 0, 0)), (.72, (.85, .85, .85))]), x.inputs[0])
    L(land, x.inputs[6])
    x.inputs[7].default_value = (.62, .68, .76, 1)
    cd = N_("ShaderNodeCameraData")
    mr = N_("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 2500, 16000
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = .1, .97
    L(cd.outputs["View Distance"], mr.inputs["Value"])
    hz = N_("ShaderNodeMix")
    hz.data_type = "RGBA"
    L(mr.outputs[0], hz.inputs[0])
    L(x.outputs[2], hz.inputs[6])
    hz.inputs[7].default_value = (.36, .5, .72, 1)
    em = N_("ShaderNodeEmission")
    L(hz.outputs[2], em.inputs["Color"])
    L(em.outputs[0], N_("ShaderNodeOutputMaterial").inputs["Surface"])
    p = obj("earth", [(-40000, -40000, -1700), (40000, -40000, -1700), (40000, 40000, -1700), (-40000, 40000, -1700)], [(0, 1, 2, 3)], m, smooth=False)
    p.visible_shadow = False
    p.visible_glossy = False
    return mp


MAP = earth()
for fr in (0, N):
    MAP.inputs["Location"].default_value = (fr * 7, fr * .9, 0)
    MAP.inputs["Location"].keyframe_insert("default_value", frame=fr)

# ---------------- camera ----------------
cam = bpy.data.cameras.new("c")
cam.clip_end = 200000
cam.dof.use_dof = True
co = bpy.data.objects.new("c", cam)
sc.collection.objects.link(co)
sc.camera = co
# t, azimuth, elevation, distance, target(x,y,z), lens
KEYS0 = [(0.0, 38, 14, 2.6, (.05, 0, .68), 60), (0.9, 68, 20, 3.5, (.08, 0, .45), 55), (1.7, 112, 38, 3.4, (.28, -.15, .22), 55),
         (2.9, 152, 30, 2.9, (.75, 0, .34), 50), (4.0, 118, 24, 6.4, (.35, 0, .22), 55)]
KEYS1 = [(4.0, -40, 12, 4.4, (1.9, 0, 0), 55), (5.0, -58, 20, 5.6, (1.3, 0, 0), 55), (5.9, -82, 22, 5.4, (.0, 0, 0), 55),
         (6.9, -104, 18, 9.0, (-.6, 0, 0), 55), (8.0, -34, 24, 19.5, (-.8, 0, -.05), 60)]


def camera(t, keys):
    for a, b in zip(keys, keys[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0])
            u = u * .35 + ease(u) * .65
            break
    else:
        a = b = keys[-1]
        u = 0
    az, el, d, ln = [a[i] + (b[i] - a[i]) * u for i in (1, 2, 3, 5)]
    tg = V(a[4]).lerp(V(b[4]), u)
    az, el = math.radians(az), math.radians(el)
    loc = tg + V((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))) * d
    return loc, (tg - loc).to_track_quat("-Z", "Y").to_euler(), ln, d


prev = None
for fr in range(-1, N + 1):
    t = fr / FPS
    loc, rot, ln, dist = camera(max(0, t) if fr < CUT * FPS else t, KEYS0 if fr < CUT * FPS else KEYS1)
    if prev is not None and fr != CUT * FPS:
        rot.make_compatible(prev)
    prev = rot
    co.location, co.rotation_euler, cam.lens = loc, rot, ln
    cam.dof.focus_distance, cam.dof.aperture_fstop = dist, 1.3
    for obj_, path in ((co, "location"), (co, "rotation_euler"), (cam, "lens"), (cam, "dof.focus_distance")):
        obj_.keyframe_insert(path, frame=fr)
        if fr == int(CUT * FPS) - 1:
            obj_.keyframe_insert(path, frame=fr + .5)


def sun(e, rx, ry, col, ang):
    l = bpy.data.lights.new("s", "SUN")
    l.energy, l.color, l.angle = e, col, math.radians(ang)
    o = bpy.data.objects.new("s", l)
    o.rotation_euler = (math.radians(rx), math.radians(ry), 0)
    sc.collection.objects.link(o)


sun(3.8, -48, -28, (1, .93, .84), 3)
KEY = [o for o in sc.collection.objects if o.type == "LIGHT"][-1]
for f_, rx_ in ((0, -48), (95, -48), (95.5, -48), (96, 48), (N, 48)):
    KEY.rotation_euler.x = math.radians(rx_)
    KEY.keyframe_insert("rotation_euler", frame=f_)
sun(1.6, -55, 40, (.55, .72, 1), 20)
sun(2.6, -75, -75, (1, .98, .95), 10)
wo = bpy.data.worlds.new("w")
sc.world = wo
wo.use_nodes = True
nt = wo.node_tree
tc = nt.nodes.new("ShaderNodeTexCoord")
sp = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(tc.outputs["Generated"], sp.inputs[0])
rp = nt.nodes.new("ShaderNodeValToRGB")
e = rp.color_ramp.elements
e.new(.5), e.new(.75)
mr = nt.nodes.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -1, 1
nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
for el, (p, c) in zip(e, [(0, (.05, .09, .16)), (.5, (.5, .62, .78)), (.72, (.16, .3, .6)), (1, (1.1, 1.15, 1.25))]):
    el.position, el.color = p, (*c, 1)
nt.links.new(mr.outputs[0], rp.inputs[0])
nt.links.new(rp.outputs[0], nt.nodes["Background"].inputs[0])

outdir, width, samples = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
sc.render.engine = "CYCLES"
sc.cycles.samples = samples
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 5
sc.render.resolution_x, sc.render.resolution_y = width, width * 16 // 9
sc.render.use_persistent_data = True
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = .5
sc.render.fps = FPS
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = .25

frames = []
for a in sys.argv[4:]:
    if ":" in a:
        p, q = map(int, a.split(":"))
        frames += range(p, q)
    else:
        frames.append(int(a))
for fr in frames:
    sc.frame_set(fr)
    sc.render.filepath = f"{outdir}/f{fr:04d}.png"
    bpy.ops.render.render(write_still=True)
print("pieces", len(PIECES), "done", len(frames))
