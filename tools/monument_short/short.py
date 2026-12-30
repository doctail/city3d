"""Short verticale di 8 s "il monumento si costruisce", in loop, per un monumento di cities/<citta>/story.json.
Uso (dalla radice del repo):
  python tools/monument_short/short.py --list [citta]
  python tools/monument_short/short.py valencia "Torres de Serrans" --test        # 4 fotogrammi + foglio
  python tools/monument_short/short.py valencia "Torres de Serrans"               # video completo (riprende se interrotto)
Vedi README.md."""
import argparse, ast, glob, json, math, os, random, re, shutil, subprocess, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
FPS, NO, CO, STORY_END = 24, 192, 18, 360          # fotogrammi video, fine apertura, durata interna della storia
B0, B1 = 20, 235                                   # tratto interno in cui si costruisce


def slug(s): return re.sub(r'[^a-z0-9]+', '_', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()).strip('_')


def stories(city=None):
    for f in sorted(glob.glob(os.path.join(ROOT, 'cities', city or '*', 'story.json'))):
        yield os.path.basename(os.path.dirname(f)), json.load(open(f))


ap = argparse.ArgumentParser()
ap.add_argument('city', nargs='?'); ap.add_argument('monument', nargs='?')
ap.add_argument('--list', action='store_true')
ap.add_argument('--test', action='store_true', help='solo 4 fotogrammi e un foglio')
ap.add_argument('--context', choices=['citta', 'basamento', 'fiume'], default='citta')
ap.add_argument('--flip', action='store_true', help='riprende il lato opposto')
ap.add_argument('--azimut', type=float, help='direzione della facciata in gradi (0 = est, 90 = nord)')
ap.add_argument('--out', help='cartella di consegna del video')
ap.add_argument('--samples', type=int, default=12)
ap.add_argument('--gia', help='monumenti gia\' in piedi dal primo fotogramma (contesto vero, uniti con +)')
ap.add_argument('--zoom', type=float, default=1.0, help='>1 allontana la camera')
ap.add_argument('--piazza', type=float, default=0.0, help='metri in piu di spazio libero prima delle case')
ap.add_argument('--reale', help='riporta a misura vera un monumento ingrandito nel Long: "David=0.3"')
A = ap.parse_args()

if A.list:
    for c, s in stories(A.city):
        for l in s.get('landmarks', []):
            mod = 'modello' if (l.get('params') or {}).get('file') else 'generico'
            yy = [str(p.get('y')) for p in l.get('phases', [])]
            print(f"{c:12} {mod:8} {l['name']}  [{', '.join(yy)}]")
    sys.exit()
if not (A.city and A.monument): ap.error('servono citta e monumento (vedi --list)')
# Regola 30/12/2026 (proprietario): Short SEMPRE nella scena vera della citta' del Long, mai case inventate, plastico o sfondo nero.
# Questo script resta solo per rifare gli Short delle citta' gia' chiuse. Citta' nuove: vedi README (firenze_scene.py + firenze_pod.sh).
CHIUSE = {'copenhagen', 'genova', 'lyon', 'madrid', 'marseille', 'nyc', 'palermo', 'parigi', 'pittsburgh', 'roma', 'rotterdam', 'sevilla', 'venezia'}
if A.city not in CHIUSE: sys.exit(f"ERRORE: short.py e' vietato per '{A.city}': lo Short va reso dentro la scena del Long (tools/monument_short/README.md).")

# ---------------------------------------------------------------- geometria e anni dal kit
from kit import geo, landmarks_kit as LK
from shapely.geometry import Polygon, Point, box as SBox
from shapely.ops import unary_union

story = next((s for _, s in stories(A.city)), None)
if not story: sys.exit(f'ERRORE: citta sconosciuta: {A.city}')
L = story['landmarks']
def find(q):
    f = [l for l in L if slug(l['name']) == slug(q)] or [l for l in L if slug(q) in slug(l['name'])]
    if len(f) != 1: sys.exit(f"ERRORE: '{q}' trova {len(f)} monumenti: {[l['name'] for l in f]}")
    return f[0]


LMS = [find(q) for q in A.monument.split('+')]      # "Giralda+Belfry of the Giralda": il titolo e' il primo
NAME = LMS[0]['name']
CITY = story['city'].get('name') or A.city.title()
P = geo.Proj.of(story) if story['city'].get('lat0') is not None else None
def build(lm_): return LK.build_landmark(lm_, P, LK.Footprints(os.path.join(ROOT, 'out', '_nessun_dato')), story['city'].get('style_preset'), L, story['city'].get('start_year'))[0]


parts = []
for lm_ in LMS:
    got = build(lm_)
    for p_ in got: p_['_lm'] = lm_['name']
    parts += got
GIA = [find(q) for q in A.gia.split('+')] if A.gia else []
REALE = dict((find(k)['name'], float(v)) for k, v in (x.split('=') for x in A.reale.split('+'))) if A.reale else {}
def shrink(x, y, name): X, Y = P.L(*find(name)['at']); k = REALE[name]; return X + (x - X) * k, Y + (y - Y) * k
for p_ in parts:
    if p_['_lm'] in REALE:
        k = REALE[p_['_lm']]; nm = p_['_lm']
        if 'r' in p_: p_['r'] = [shrink(a, b, nm) for a, b in p_['r']]
        if 'cx' in p_: p_['cx'], p_['cy'] = shrink(p_['cx'], p_['cy'], nm)
        for key_ in ('z0', 'z1', 'za', 'zb', 'rh', 'hz', 'rad', 'r0', 'r1'):
            if key_ in p_: p_[key_] *= k
old_parts = [p_ for lm_ in GIA for p_ in build(lm_) if not p_.get('d')]
# aspetto approvato della citta' (opt-in: solo se city_<slug>.json ha 'grade'): stessa resa colore del Long e stessi colori di case e tetti
_cf = os.path.join(ROOT, f'city_{A.city}.json')
CJ = json.load(open(_cf)) if os.path.exists(_cf) else {}
CJ = CJ if CJ.get('grade') else {}
if not parts: sys.exit('ERRORE: il kit non produce parti per questo monumento')
MODEL = all((l.get('params') or {}).get('file') for l in LMS)
own = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modelli', slug(NAME) + '.py')
env_ = {}
own_c = os.path.join(os.path.dirname(own), A.city + '_' + os.path.basename(own))
if os.path.exists(own_c): own = own_c                      # <citta>_<monumento>.py: per nomi ripetuti in piu' citta'
if os.path.exists(own):                                     # modello fatto apposta per lo Short (anni dalla story)
    exec(compile(open(own).read(), own, 'exec'), env_)
    ph_ = [q for l in LMS for q in l['phases']]
    parts = env_['parts'](min(q['y'] for q in ph_), max(q.get('y1', q['y']) for q in ph_)); MODEL = True
# opzioni facoltative del modello (VIEW); senza VIEW tutto resta come prima
V = dict(fill=.47, z0=.16, z1=.31, night_sun=.35, night_sky=1.0, lamps=(), scaffold=True)
V.update(env_.get('VIEW', {}))


def pts_of(p):
    if 'r' in p: return p['r']
    if 'p0' in p: return [p['p0'][:2], p['p1'][:2]]
    r = p.get('rad', max(p.get('r0', 1), p.get('r1', 1)))
    return [(p['cx'] + dx * r, p['cy'] + dy * r) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]


def zrange(p):
    if 'p0' in p: return min(p['p0'][2], p['p1'][2]), max(p['p0'][2], p['p1'][2])
    if p['t'] == 'wedge': return p['z0'], max(p['za'], p['zb'])
    if p['t'] == 'hip': return p['z0'], p['z0'] + p['rh']
    if p['t'] == 'dome': return p['z0'], p['z0'] + p['hz']
    return p['z0'], p['z1']


allpts = [q for p in parts for q in pts_of(p)]
allpts += [q for p in old_parts for q in pts_of(p)]   # --gia: anche il contesto vero sta intero nell'inquadratura
cx = (min(a for a, b in allpts) + max(a for a, b in allpts)) / 2; cy = (min(b for a, b in allpts) + max(b for a, b in allpts)) / 2
R = max(math.hypot(a - cx, b - cy) for a, b in allpts); H = max(zrange(p)[1] for p in parts)
RG = A.piazza + max([R] + [math.hypot(a - cx, b - cy) for p in old_parts for a, b in pts_of(p)])   # raggio libero da case (monumento + contesto vero)
random.seed(3)


def dark(c):
    return c.startswith('#') and sum(int(c[i:i + 2], 16) for i in (1, 3, 5)) < 200


# ---------------------------------------------------------------- aperture a gradini -> archi; prismi -> conci
def arches_and_blocks(parts):
    dk = [p for p in parts if p['t'] == 'prism' and dark(p['c'])]
    rest = [p for p in parts if not (p['t'] == 'prism' and dark(p['c']))]
    def info(p): r = p['r']; return sum(x for x, y in r) / len(r), sum(y for x, y in r) / len(r)
    groups = []
    for p in sorted(dk, key=lambda p: p['z0']):
        x, y = info(p)
        for g in groups:
            lx, ly = info(g[-1])
            if math.hypot(x - lx, y - ly) < 1.2 and abs(p['z0'] - g[-1]['z1']) < .4: g.append(p); break
        else: groups.append([p])
    arches = []
    for g in groups:
        if len(g) < 3: arches += g; continue
        r = g[0]['r']; mx, my = info(g[0]); z0, z1 = g[0]['z0'], g[-1]['z1']
        sxx = sum((x - mx) ** 2 for x, y in r); syy = sum((y - my) ** 2 for x, y in r); sxy = sum((x - mx) * (y - my) for x, y in r)
        t = .5 * math.atan2(2 * sxy, sxx - syy); u = (math.cos(t), math.sin(t)); v = (-u[1], u[0])
        hw = max(abs((x - mx) * u[0] + (y - my) * u[1]) for x, y in r); dp = max(abs((x - mx) * v[0] + (y - my) * v[1]) for x, y in r) + .03
        zs = z0 + (z1 - z0) * .55
        right = [(hw * (1 - (k / 10) ** 1.7), zs + (z1 - zs) * math.sin(k / 10 * math.pi / 2)) for k in range(1, 11)]
        prof = [(-hw, z0), (hw, z0), (hw, zs)] + right + [(-a, z) for a, z in reversed(right[:-1])] + [(-hw, zs)]
        arches.append(dict(g[-1], t='arch', prof=prof, u=u, v=v, m=(mx, my), dp=dp, z0=z0, z1=z1, r=r))
    course = max(1.5, H / 24); cell = max(3.2, R / 12)
    out = []
    for p in rest:
        if p['t'] != 'prism': out.append(p); continue
        n = max(1, math.ceil((p['z1'] - p['z0']) / course)); g = Polygon(p['r']).buffer(0)
        for i in range(n):
            za = p['z0'] + (p['z1'] - p['z0']) * i / n; zb = p['z0'] + (p['z1'] - p['z0']) * (i + 1) / n
            if g.area < 14: rings = [p['r']]
            else:
                rings = []; x0, y0, x1, y1 = g.bounds; x = x0 - random.uniform(0, cell)
                while x < x1:
                    y = y0
                    while y < y1:
                        c = g.intersection(SBox(x, y, x + cell, y + cell))
                        for h in getattr(c, 'geoms', [c]):
                            if h.geom_type == 'Polygon' and h.area > .05: rings.append(list(h.exterior.coords)[:-1])
                        y += cell
                    x += cell
            for rg in rings:
                q = dict(p, r=rg, z0=za, z1=zb)
                if i < n - 1: q.pop('top', None)
                out.append(q)
    return out + arches


pieces = arches_and_blocks(parts)

# ---------------------------------------------------------------- tempo: gli anni senza lavori si saltano
years = sorted({p['y'] for p in pieces} | {p['d'] for p in pieces if p.get('d')})
phases = []
for y in years:                                   # fasi = gruppi di anni vicini (salto > 40 anni = nuova fase)
    if phases and y - phases[-1][1] <= 40: phases[-1][1] = y
    else: phases.append([y, y])
weight = [max(.18, sum(1 for p in pieces if a <= p['y'] <= b) / len(pieces)) for a, b in phases]
starts = [sum(weight[:i]) / sum(weight) for i in range(len(phases))]; spans = [w / sum(weight) for w in weight]
for i, (a, b) in enumerate(phases):
    inside = sorted([p for p in pieces if a <= p['y'] <= b], key=lambda p: (round(p['y'], 1), zrange(p)[0], random.random()))
    for k, p in enumerate(inside):
        u = starts[i] + spans[i] * .92 * k / max(1, len(inside) - 1)
        p['_land'] = B0 + 14 + (B1 - B0 - 14) * u + random.random() * 5
for p in pieces:
    if p.get('d'):
        later = [q['_land'] for q in pieces if q['y'] >= p['d']]
        p['_gone'] = max(p['_land'] + 8, min(later) - 6) if later else B1 + 10

# ---------------------------------------------------------------- scena
import bpy, bmesh
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
N = STORY_END


def lin(h): return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (1, 3, 5)) + (1,)


mats = {}


def mat(h, emit=0, kind=None):
    if CJ: emit = 0
    k = (h, emit, kind)
    if k in mats: return mats[k]
    m = bpy.data.materials.new(h); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; Ln = nt.links.new
    def nd(t, **kw):
        n = nt.nodes.new(t)
        for a, v in kw.items(): setattr(n, a, v)
        return n
    def mth(op, x, y=None):
        n = nd('ShaderNodeMath', operation=op)
        for i, v in enumerate([x, y]):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: Ln(v, n.inputs[i])
        return n.outputs[0]
    bs.inputs['Base Color'].default_value = lin(h); bs.inputs['Roughness'].default_value = .88
    if emit:
        bs.inputs['Emission Color'].default_value = (1, .55, .22, 1); e = bs.inputs['Emission Strength']
        for f, v in ((1, 0), (225, 0), (285, emit), (N, emit)): e.default_value = v; e.keyframe_insert('default_value', frame=f)
    else:
        geom = nd('ShaderNodeNewGeometry'); Ps = nd('ShaderNodeSeparateXYZ'); Ns = nd('ShaderNodeSeparateXYZ')
        Ln(geom.outputs['Position'], Ps.inputs[0]); Ln(geom.outputs['Normal'], Ns.inputs[0])
        u = mth('SUBTRACT', mth('MULTIPLY', Ps.outputs['Y'], Ns.outputs['X']), mth('MULTIPLY', Ps.outputs['X'], Ns.outputs['Y']))
        cb = nd('ShaderNodeCombineXYZ'); Ln(u, cb.inputs['X']); Ln(Ps.outputs['Z'], cb.inputs['Y'])
        big = nd('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = .18; big.inputs['Detail'].default_value = 9; Ln(geom.outputs['Position'], big.inputs['Vector'])
        fine = nd('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = 3.5; fine.inputs['Detail'].default_value = 6; Ln(geom.outputs['Position'], fine.inputs['Vector'])
        var = nd('ShaderNodeMapRange'); Ln(big.outputs['Fac'], var.inputs['Value'])
        for key_, v in (('From Min', .3), ('From Max', .7), ('To Min', .72), ('To Max', 1.12)): var.inputs[key_].default_value = v
        hv = nd('ShaderNodeHueSaturation'); Ln(var.outputs[0], hv.inputs['Value']); hv.inputs['Color'].default_value = lin(h)
        height = fine.outputs['Fac']
        if kind in ('stone', 'tile', 'pave'):
            br = nd('ShaderNodeTexBrick'); Ln(cb.outputs[0] if kind == 'stone' else geom.outputs['Position'], br.inputs['Vector'])
            c = lin(h); br.inputs['Color1'].default_value = tuple(v * 1.12 for v in c[:3]) + (1,); br.inputs['Color2'].default_value = tuple(v * .72 for v in c[:3]) + (1,)
            br.inputs['Mortar'].default_value = tuple(v * .45 for v in c[:3]) + (1,); br.inputs['Scale'].default_value = 1
            w, hh, mo = {'stone': (1.3, .5, .025), 'tile': (.45, .6, .05), 'pave': (.9, .6, .03)}[kind]
            br.inputs['Brick Width'].default_value = w; br.inputs['Row Height'].default_value = hh; br.inputs['Mortar Size'].default_value = mo
            Ln(br.outputs['Color'], hv.inputs['Color'])
            height = mth('ADD', mth('MULTIPLY', br.outputs['Fac'], -1.6), mth('MULTIPLY', fine.outputs['Fac'], .7))
        Ln(hv.outputs['Color'], bs.inputs['Base Color'])
        bv = nd('ShaderNodeBevel'); bv.samples = 4; bv.inputs['Radius'].default_value = .1
        bu = nd('ShaderNodeBump'); bu.inputs['Strength'].default_value = .8; bu.inputs['Distance'].default_value = .08
        Ln(height, bu.inputs['Height']); Ln(bv.outputs['Normal'], bu.inputs['Normal']); Ln(bu.outputs['Normal'], bs.inputs['Normal'])
    mats[k] = m; return m


def link(o): sc.collection.objects.link(o); return o


def mesh(name, verts, faces, m):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.materials.append(m)
    return link(bpy.data.objects.new(name, me))


def prism(ring, z0, z1, m):                        # anello in coordinate del kit
    bm = bmesh.new(); vs = [bm.verts.new((a - cx, b - cy, z0)) for a, b in ring]
    try: f = bm.faces.new(vs)
    except ValueError: bm.free(); return None
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, 0, z1 - z0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); me.materials.append(m)
    return link(bpy.data.objects.new('p', me))


def key(o, path, f, v):
    setattr(o, path, v); o.keyframe_insert(path, frame=f)


# le forme (tetti, cupole, travi...) sono quelle di build_render.py: si riusa la sua funzione, senza copiarla
def _hex(rgb): return '#%02x%02x%02x' % tuple(max(0, min(255, round(v * 255))) for v in rgb)


def _obj(name, bm, *_):
    lay = bm.loops.layers.color.get('col'); slots = []; idx = []
    bm.faces.ensure_lookup_table()
    for f in bm.faces:
        h = _hex(tuple(f.loops[0][lay])[:3])
        if h not in slots: slots.append(h)
        idx.append(slots.index(h))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for h in slots:
        rv, g_, b_ = (int(h[i:i + 2], 16) for i in (1, 3, 5))
        me.materials.append(mat(h, 0, None if dark(h) else 'tile' if rv > g_ * 1.25 and rv > b_ * 1.4 else 'stone'))
    me.polygons.foreach_set('material_index', idx)
    return link(bpy.data.objects.new(name, me))


_src = open(os.path.join(ROOT, 'build_render.py')).read()
_fn = next(n for n in ast.parse(_src).body if isinstance(n, ast.FunctionDef) and n.name == '_lmesh')
_env = dict(bmesh=bmesh, math=math, Polygon=Polygon, PARTS=[], CM=None, LMCOL=None, obj=_obj,
            srgb=lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))
exec(compile(ast.Module(body=[_fn], type_ignores=[]), 'build_render._lmesh', 'exec'), _env)


def make(p):
    if p['t'] == 'arch':
        prof, u, v, (mx, my), dp = p['prof'], p['u'], p['v'], p['m'], p['dp']; n = len(prof)
        vs = [(mx - cx + u[0] * a + v[0] * d * dp, my - cy + u[1] * a + v[1] * d * dp, z) for d in (-1, 1) for a, z in prof]
        fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
        return mesh('arch', vs, fs, mat(p.get('fill', '#1b1714'), p.get('lit', 0), 'flat' if p.get('fill') and not p.get('lit') else None)), Vector((0, 0, 0))
    q = dict(p, name='m', zbase=0.0)
    for k in ('r',):
        if k in q: q[k] = [(a - cx, b - cy) for a, b in q[k]]
    if 'cx' in q: q['cx'] -= cx; q['cy'] -= cy
    if 'p0' in q: q['p0'] = [q['p0'][0] - cx, q['p0'][1] - cy, q['p0'][2]]; q['p1'] = [q['p1'][0] - cx, q['p1'][1] - cy, q['p1'][2]]
    o, _ = _env['_lmesh'](q)
    o.scale = (1, 1, 1)
    if p.get('flat'):                                # superfici senza conci (erba, linee, tetti)
        o.data.materials.clear(); o.data.materials.append(mat(p['c'], 0, 'flat'))
        for f_ in o.data.polygons: f_.material_index = 0
    return o, o.location.copy()


n_ok = 0
for p in pieces:
    try: o, base = make(p)
    except Exception as e: print('parte saltata:', p['t'], e); continue
    n_ok += 1
    land = int(p['_land']); o.hide_render = True; o.keyframe_insert('hide_render', frame=1)
    if p['t'] == 'arch':
        key(o, 'hide_render', land, False)
    else:
        key(o, 'hide_render', max(2, land - 12), False)
        key(o, 'location', max(2, land - 12), base + Vector((random.uniform(-1.5, 1.5), random.uniform(-1.5, 1.5), random.uniform(3, 6))))
        key(o, 'location', land, base)
    if p.get('_gone'): key(o, 'hide_render', int(p['_gone']), True)
if n_ok < len(pieces) * .97: sys.exit(f'ERRORE: troppe parti non costruite ({len(pieces) - n_ok})')
for p in old_parts: make(p)


def scans():                                        # statue scansionate (cities/<citta>/models/real), come nel Long
    d_ = os.path.join(ROOT, 'cities', A.city, 'models', 'real'); f_ = os.path.join(d_, 'real_models.json')
    if not os.path.exists(f_): return
    import numpy as np
    for r_ in json.load(open(f_)):
        names = [n for n in r_['replace'] if any(l['name'] == n for l in LMS + GIA)]
        if not names or r_.get('hide', True): continue
        z = np.load(os.path.join(d_, r_['file'])); v, fc, col = z['v'].astype(float), z['f'], z['c'] / 255.0
        me = bpy.data.meshes.new(r_['file']); me.from_pydata([(x - cx, y - cy, zz) for x, y, zz in v.tolist()], [], fc.tolist())
        for n_ in names:
            if n_ in REALE:
                X, Y = P.L(*find(n_)['at']); q = (v - [X, Y, 0]) * REALE[n_] + [X, Y, 0]
                me.clear_geometry(); me.from_pydata([(x - cx, y - cy, zz) for x, y, zz in q.tolist()], [], fc.tolist())
        lin_ = np.where(col > .04045, ((col + .055) / 1.055) ** 2.4, col / 12.92)
        mm = bpy.data.materials.new(r_['file']); mm.use_nodes = True; bs = mm.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value = (*lin_.mean(0).tolist(), 1); bs.inputs['Roughness'].default_value = .7; me.materials.append(mm)
        o = link(bpy.data.objects.new(r_['file'], me))
        lands = [p['_land'] for p in pieces if p.get('_lm') in names]
        if lands: o.hide_render = True; o.keyframe_insert('hide_render', frame=1); key(o, 'hide_render', int(max(lands)), False)


scans()


def dm(c, kind=None, emit=0): return mat(c, emit, kind)


def circle(r, z0, z1, m, n=64): return prism([(cx + r * math.cos(t / n * 6.2832), cy + r * math.sin(t / n * 6.2832)) for t in range(n)], z0, z1, m)


def box(c, u, v, w, z0, z1, m):                    # centro (scena), semiassi u,v
    x, y = c; co_, si = math.cos(w), math.sin(w)
    q = [(x + a * co_ - b * si, y + a * si + b * co_) for a, b in ((-u, -v), (u, -v), (u, v), (-u, v))]
    return prism([(cx + a, cy + b) for a, b in q], z0, z1, m)


def timed(o, on, off):
    o.hide_render = True; o.keyframe_insert('hide_render', frame=1); key(o, 'hide_render', on, False); key(o, 'hide_render', off, True)


# impalcature: seguono la pianta del monumento a ogni quota
wood = dm('#7c5f42'); solid = [p for p in parts if p['t'] == 'prism' and not dark(p['c'])]
step = max(2.6, H / 16); z = step; level = 0
ground_land = sorted((zrange(p)[0], p['_land']) for p in pieces)
while z < H * .92 and solid and V['scaffold']:
    cut = [Polygon(p['r']).buffer(0) for p in solid if p['z0'] <= z < p['z1']]
    if cut:
        u_ = unary_union(cut).buffer(1.7, join_style=2)
        lands = [l for zz, l in ground_land if zz >= z - step]
        on = max(2, int(min(lands)) - 24) if lands else B1
        for poly in getattr(u_, 'geoms', [u_]):
            if poly.area < 12: continue
            ring = list(poly.exterior.simplify(1.0).coords)
            for (x0, y0), (x1, y1) in zip(ring, ring[1:]):
                ang = math.atan2(y1 - y0, x1 - x0); ln = math.hypot(x1 - x0, y1 - y0); n = max(1, int(ln / 3))
                mid = ((x0 + x1) / 2 - cx, (y0 + y1) / 2 - cy)
                for o in (box(mid, ln / 2, .55, ang, z, z + .12, wood), box(mid, ln / 2, .05, ang, z + 1.1, z + 1.18, wood)):
                    if o: timed(o, on, 248 + max(0, 16 - level) * 2)
                for k in range(n):
                    o = box((x0 + (x1 - x0) * k / n - cx, y0 + (y1 - y0) * k / n - cy), .09, .09, ang, z - step, z + 1.2, wood)
                    if o: timed(o, on, 248 + max(0, 16 - level) * 2)
    z += step; level += 1


def house(x, y, w):
    u, v, h = random.uniform(4, 8), random.uniform(3.2, 5), random.uniform(5, 9.5)
    wall = random.choice(CJ.get('style', {}).get('wall_old') or ['#c2b49c', '#b3a089', '#cabfac', '#a98f78', '#bdb7aa'])
    box((x, y), u, v, w, 0, h, dm(wall))
    cw, sw = math.cos(w), math.sin(w)
    def g(a, b, z): return (x + a * cw - b * sw, y + a * sw + b * cw, z)
    rh = v * .55; e = .45
    mesh('r', [g(-u - e, -v - e, h), g(u + e, -v - e, h), g(u + e, v + e, h), g(-u - e, v + e, h), g(-u, 0, h + rh), g(u, 0, h + rh)],
         [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)], dm(random.choice(CJ.get('style', {}).get('roof_old') or ['#99654c', '#8a5b47', '#a5745a']), 'tile'))
    box(g(u * .5, v * .3, 0)[:2], .4, .4, w, h, h + rh + .8, dm(wall))
    for side in (-1, 1):
        for z in [1.4 + 3 * i for i in range(int((h - 1) // 3))]:
            a = -u + 1.3
            while a < u - .8:
                lit = random.random() < .3
                for dz, sz, c, em in ((0, 1.6, '#2a2622', 3.5 if lit else 0), (-.15, .14, '#d5ccba', 0)):
                    box(g(a, side * (v + .04), 0)[:2], .45 if not dz else .6, .07 if not dz else .14, w, z + dz, z + dz + sz, dm(c, None, em))
                box(g(a - .68, side * (v + .08), 0)[:2], .2, .05, w, z, z + 1.6, dm(random.choice(['#4d5a4a', '#5b4636', '#6a6458'])))
                a += 2.4


def protos_():
    out = []
    for k in range(10):
        before = set(sc.collection.objects); house(0, 0, 0); col = bpy.data.collections.new('h%d' % k)
        for o in set(sc.collection.objects) - before: sc.collection.objects.unlink(o); col.objects.link(o)
        out.append(col)
    return out


def inst(x, y, rot, sz=1.0, z=0.0):
    e = bpy.data.objects.new('i', None); e.instance_type = 'COLLECTION'; e.instance_collection = random.choice(protos)
    e.location = (x, y, z); e.rotation_euler = (0, 0, rot); e.scale = (sz, sz, sz * random.uniform(.85, 1.1)); link(e)


def walkers(spots, z0=0.0):                          # persone: spots = [(x, y), ...]
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.17); hm = bpy.data.meshes.new('head'); bm.to_mesh(hm); bm.free(); hm.materials.append(dm('#a98168'))
    for x, y in spots:
        tc = random.choice(['#5a3f36', '#3c4654', '#6b6550', '#7a7266', '#2f2b2a', '#7b4a3a']); mv = (random.uniform(-9, 9), random.uniform(-9, 9), 0)
        body = [box((x - .13, y), .09, .12, 0, z0, z0 + .8, dm('#2f2b2a')), box((x + .13, y), .09, .12, 0, z0, z0 + .8, dm('#2f2b2a')), box((x, y), .28, .17, 0, z0 + .8, z0 + 1.55, dm(tc))]
        head = link(bpy.data.objects.new('h', hm)); head.location = (x, y, z0 + 1.74)
        for o in body: key(o, 'location', 1, (0, 0, 0)); key(o, 'location', N, mv)
        key(head, 'location', 1, (x, y, z0 + 1.74)); key(head, 'location', N, (x + mv[0], y + mv[1], z0 + 1.74))


_ax = [(a - cx, b - cy) for a, b in allpts]
_mx = sum(a for a, b in _ax) / len(_ax); _my = sum(b for a, b in _ax) / len(_ax)
AXIS = .5 * math.atan2(2 * sum((a - _mx) * (b - _my) for a, b in _ax), sum((a - _mx) ** 2 for a, b in _ax) - sum((b - _my) ** 2 for a, b in _ax))
LAMPS = [((R + 3) * math.cos(i / 14 * 6.2832), (R + 3) * math.sin(i / 14 * 6.2832), 2.5) for i in range(14)]

if A.context == 'fiume':                              # ponte: fiume di traverso, muri d'argine (lungarni), case sulle due rive
    BZ = 7.0                                          # quota delle rive sopra l'acqua
    U = (math.cos(AXIS), math.sin(AXIS)); V_ = (-U[1], U[0])        # U = asse del ponte, V_ = corrente
    half = max(abs(a * U[0] + b * U[1]) for a, b in _ax) - 2.5
    def W(s, t): return (s * U[0] + t * V_[0], s * U[1] + t * V_[1])
    def slab(s0, s1, t0, t1, z0, z1, m): return prism([(cx + x, cy + y) for x, y in (W(s0, t0), W(s1, t0), W(s1, t1), W(s0, t1))], z0, z1, m)
    water = bpy.data.materials.new('water'); water.use_nodes = True; wb = water.node_tree.nodes['Principled BSDF']
    wb.inputs['Base Color'].default_value = lin(CJ.get('style', {}).get('water') or '#3d5250'); wb.inputs['Roughness'].default_value = .12
    nz = water.node_tree.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .25
    gm = water.node_tree.nodes.new('ShaderNodeNewGeometry'); water.node_tree.links.new(gm.outputs['Position'], nz.inputs['Vector'])
    bu = water.node_tree.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .25; bu.inputs['Distance'].default_value = .6
    water.node_tree.links.new(nz.outputs['Fac'], bu.inputs['Height']); water.node_tree.links.new(bu.outputs['Normal'], wb.inputs['Normal'])
    slab(-half, half, -2500, 2500, -4, 0, water)
    for sg in (-1, 1):
        slab(*sorted((sg * half, sg * 520)), -600, 600, -4, BZ - .1, dm('#6f685e', 'pave'))
        slab(*sorted((sg * half, sg * (half + 14))), -600, 600, BZ - .1, BZ, dm('#958b7b', 'pave'))   # lungarno
        for t0 in (-600, 14):
            slab(*sorted((sg * half, sg * (half + 1.2))), t0, t0 + 586, -1, BZ + 1.1, dm('#a89c86', 'stone'))   # muro d'argine e spalletta
    protos = protos_(); rot = AXIS
    for sg in (-1, 1):
        s_ = half + 22.0
        while s_ < half + 330:
            t = -450.0 + random.uniform(0, 8)
            while t < 450:
                first = s_ < half + 23
                if not (abs(t) < 17 and s_ < half + 110) and (first or random.random() > .1):   # libera la via che sale sul ponte
                    x, y = W(sg * (s_ + random.uniform(-1.5, 1.5)), t)
                    inst(x, y, rot + math.pi / 2 + random.uniform(-.1, .1), 1.15 if first else 1.0, BZ)
                t += random.uniform(14, 18)
            s_ += 15.0
    walkers([W(random.choice((-1, 1)) * (half + 2 + random.random() * 10), random.uniform(-150, 150)) for _ in range(220)], BZ)
    for i in range(60):                                                     # colline
        a = i / 60 * 6.2832; d = 560 + random.uniform(-20, 25); x, y = d * math.cos(a), d * math.sin(a); rr = random.uniform(80, 130); hh = random.uniform(14, 34)
        if abs(x * U[0] + y * U[1]) < half + rr + 5: continue          # la valle dell'Arno resta aperta
        mesh('hill', [(x + rr * math.cos(t / 10 * 6.2832), y + rr * math.sin(t / 10 * 6.2832), BZ - 1) for t in range(10)] + [(x, y, hh)], [(t, (t + 1) % 10, 10) for t in range(10)], dm('#59604a'))
    LAMPS = [(*W(sg * (half + 3), t), BZ + 2.5) for sg in (-1, 1) for t in range(-90, 91, 30)]
elif A.context == 'citta':
    circle(450 + RG, -2, -.1, dm('#5f5a52', 'pave')); circle(RG + 13, -.1, .03, dm('#8f8575', 'pave'))
    protos = protos_()
    r = RG + 31
    while r < RG + 397:
        n = int(6.2832 * r / 17); off = random.random()
        for i in range(n):
            if random.random() < .1: continue
            a = (i + off) / n * 6.2832; d = r + random.uniform(-2, 2); inst(d * math.cos(a), d * math.sin(a), a + math.pi / 2 + random.uniform(-.12, .12), .9 if r < RG + 60 else 1.0)
        r += 14 if r < RG + 167 else 17
    for i in range(70):                                                     # colline
        a = i / 70 * 6.2832; d = RG + 437 + random.uniform(-20, 25); x, y = d * math.cos(a), d * math.sin(a); rr = random.uniform(70, 120); hh = random.uniform(6, 15)
        mesh('hill', [(x + rr * math.cos(t / 10 * 6.2832), y + rr * math.sin(t / 10 * 6.2832), -1) for t in range(10)] + [(x, y, hh)], [(t, (t + 1) % 10, 10) for t in range(10)], dm('#6d6a63'))
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.45); lm_ = bpy.data.meshes.new('leaf'); bm.to_mesh(lm_); bm.free(); lm_.materials.append(dm('#4f5d38'))
    for i in range(26):                                                     # alberi
        a = i / 26 * 6.2832 + random.uniform(-.08, .08); d = RG + 16 + random.uniform(0, 3); x, y = d * math.cos(a), d * math.sin(a)
        box((x, y), .22, .22, 0, 0, 2.6, dm('#4a3a2c'))
        for k in range(110):
            while True:
                q = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)))
                if q.length <= 1: break
            o = link(bpy.data.objects.new('lf', lm_)); o.location = (x + q.x * 2.2, y + q.y * 2.2, 4 + q.z * 2)
            o.scale = (random.uniform(.6, 1.2),) * 2 + (random.uniform(.3, .8),); o.rotation_euler = (random.random(), random.random(), random.random() * 6)
    walkers([((RG + 2 + d_) * math.cos(a_), (RG + 2 + d_) * math.sin(a_)) for a_, d_ in [(random.random() * 6.2832, random.random() * 24) for _ in range(340)]])
else:                                                                        # plastico: solo il monumento
    circle(600 + R, -5, -2.2, dm('#3f3b36'), 96); circle(R + 10, -2.2, -.5, dm('#7a7064', 'stone'), 96); circle(R + 8, -.5, .03, dm('#8f8575', 'pave'), 96)

for loc_ in LAMPS:                                                           # luci calde alla base
    l = bpy.data.lights.new('l', 'POINT'); l.color = (1, .62, .3); l.shadow_soft_size = .5
    o = link(bpy.data.objects.new('l', l)); o.location = loc_
    k_ = max(1.0, (R / 33) ** 2)
    for f, e in ((1, 0), (220, 0), (290, 0 if CJ else 900 * k_), (N, 0 if CJ else 1100 * k_)): l.energy = e; l.keyframe_insert('energy', frame=f)

sun = bpy.data.lights.new('s', 'SUN'); sun.angle = .03; so = link(bpy.data.objects.new('s', sun))
mx = sum(a - cx for a, b in allpts) / len(allpts); my = sum(b - cy for a, b in allpts) / len(allpts)
sxx = sum((a - cx - mx) ** 2 for a, b in allpts); syy = sum((b - cy - my) ** 2 for a, b in allpts); sxy = sum((a - cx - mx) * (b - cy - my) for a, b in allpts)
face = .5 * math.atan2(2 * sxy, sxx - syy) + math.pi / 2
if A.azimut is not None: face = math.radians(A.azimut)
if A.flip: face += math.pi
sun_az = math.degrees(face) + 35                    # il sole illumina il lato ripreso
SUN = ((1, 24, 4.8, (1, .84, .62), .8), (190, 17, 4.6, (1, .75, .5), .7), (265, 6, 3.0, (1, .55, .32), .55), (N, 35, V['night_sun'], (.5, .62, 1), V['night_sky']))
SKY = ((1, (.92, .72, .5), (.16, .34, .66)), (190, (.95, .62, .36), (.15, .27, .55)), (265, (.85, .34, .14), (.09, .1, .28)), (N, (.045, .06, .13), (.004, .008, .028)))
if CJ:                                              # giorno fino alla fine: luce quasi neutra, come il Long
    SUN = ((1, 34, 4.6, (1, .86, .7), .9), (190, 28, 4.6, (1, .84, .66), .85), (N, 30, 4.6, (1, .85, .68), .9))
    SKY = ((1, (.72, .8, .9), (.2, .38, .7)), (N, (.72, .8, .9), (.2, .38, .7)))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
for f, el, e, c, k in SUN:
    so.rotation_euler = (math.radians(90 - el), 0, math.radians(sun_az + 90 if CJ else sun_az + 70 + f * .2)); so.keyframe_insert('rotation_euler', frame=f)
    sun.energy = e; sun.color = c; sun.keyframe_insert('energy', frame=f); sun.keyframe_insert('color', frame=f)
    bg.inputs[1].default_value = k; bg.inputs[1].keyframe_insert('default_value', frame=f)
nt = w.node_tree; Ln = nt.links.new


def nd(t, **kw):
    n = nt.nodes.new(t)
    for k_, v in kw.items(): setattr(n, k_, v)
    return n


tc = nd('ShaderNodeTexCoord'); sx = nd('ShaderNodeSeparateXYZ'); Ln(tc.outputs['Generated'], sx.inputs[0])
mr = nd('ShaderNodeMapRange', clamp=True); Ln(sx.outputs['Z'], mr.inputs['Value']); mr.inputs['From Max'].default_value = .45


def mix(f, a, b):
    n = nd('ShaderNodeMix', data_type='RGBA')
    for i, v in ((0, f), (6, a), (7, b)):
        if hasattr(v, 'node'): Ln(v, n.inputs[i])
        else: n.inputs[i].default_value = v
    return n


horiz = mix(0, (1, 1, 1, 1), (1, 1, 1, 1)); zen = mix(0, (1, 1, 1, 1), (1, 1, 1, 1))
for f, h_, z_ in SKY:
    for n_, v in ((horiz, h_), (zen, z_)):
        for i in (6, 7): n_.inputs[i].default_value = (*v, 1); n_.inputs[i].keyframe_insert('default_value', frame=f)
sky = mix(mr.outputs[0], horiz.outputs[2], zen.outputs[2])
mp = nd('ShaderNodeVectorMath', operation='MULTIPLY'); Ln(tc.outputs['Generated'], mp.inputs[0]); mp.inputs[1].default_value = (1, 1, 3.5)
no = nd('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.2; no.inputs['Detail'].default_value = 10; no.inputs['Roughness'].default_value = .65; Ln(mp.outputs[0], no.inputs['Vector'])
cr = nd('ShaderNodeMapRange', clamp=True); Ln(no.outputs['Fac'], cr.inputs['Value'])
for k_, v in (('From Min', .5), ('From Max', .75), ('To Max', .7)): cr.inputs[k_].default_value = v
cl = nd('ShaderNodeVectorMath', operation='SCALE'); Ln(horiz.outputs[2], cl.inputs[0]); cl.inputs['Scale'].default_value = 1.35
final = mix(cr.outputs[0], sky.outputs[2], cl.outputs[0])
st = nd('ShaderNodeTexVoronoi'); st.inputs['Scale'].default_value = 170; Ln(tc.outputs['Generated'], st.inputs['Vector'])
sm = nd('ShaderNodeMath', operation='LESS_THAN'); Ln(st.outputs['Distance'], sm.inputs[0]); sm.inputs[1].default_value = .07
amt = nd('ShaderNodeMath', operation='MULTIPLY'); Ln(sm.outputs[0], amt.inputs[0])
for f, v in ((1, 0), (270, 0), (N, 0 if CJ else .8)): amt.inputs[1].default_value = v; amt.inputs[1].keyframe_insert('default_value', frame=f)
Ln(mix(amt.outputs[0], final.outputs[2], (1, 1, 1, 1)).outputs[2], bg.inputs[0])

for x_, y_, z_, watt, colr in V['lamps']:                                   # luci proprie del modello, accese la sera
    l = bpy.data.lights.new('vl', 'POINT'); l.color = colr; l.shadow_soft_size = 1.0
    o = link(bpy.data.objects.new('vl', l)); o.location = (x_ - cx, y_ - cy, z_)
    for f, e in ((1, 0), (220, 0), (290, watt), (N, watt)): l.energy = e; l.keyframe_insert('energy', frame=f)

# ---------------------------------------------------------------- camera
cam = bpy.data.cameras.new('c'); cam.lens = 36; cam.clip_end = 5000; co = link(bpy.data.objects.new('c', cam)); sc.camera = co
tg = link(bpy.data.objects.new('t', None))
tr = co.constraints.new('TRACK_TO'); tr.target = tg; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'


def dist(a):                                        # il monumento sta nel formato 9:16 sia in larghezza sia in altezza
    q = [-(p - cx) * math.sin(a) + (q_ - cy) * math.cos(a) for p, q_ in allpts]
    return A.zoom * max((max(q) - min(q)) / V['fill'], H / .50, 55.0)


def lerp(a, b, t): return a + (b - a) * t


def story_t(o):
    if o <= CO: return float(N)
    t = (o - CO - 1) / (NO - CO - 1)
    k = [(0, 1), (.62, 252), (.80, 290), (1, N)]
    for (t0, f0), (t1, f1) in zip(k, k[1:]):
        if t <= t1: return lerp(f0, f1, (t - t0) / (t1 - t0))
    return float(N)


def place(o):
    if o <= CO:                                     # parte esattamente dall'ultima inquadratura: il video gira in loop
        t = (o - 1) / (CO - 1); a = face + .10 * t; d = dist(face) * (1 - .12 * t); z = (V['z0'] - .014 * t) * dist(face) * (1.0 + .5 * bool(CJ)); tz = .55 * H
    else:
        t = (o - CO - 1) / (NO - CO - 1); s = 1 - (1 - t) ** 1.7
        a = face - math.radians(330) * (1 - s); d = lerp(dist(a), dist(face), s ** 3) * (1 + .06 * math.sin(t * math.pi))
        z = dist(face) * (V['z1'] - (V['z1'] - V['z0'] * (1.0 + .5 * bool(CJ))) * s ** 3 + .04 * math.sin(t * math.pi)); tz = lerp(.27, .55, min(1, t * 1.4)) * H
    co.location = (d * math.cos(a), d * math.sin(a), z); tg.location = (0, 0, tz)


sc.frame_start, sc.frame_end = 1, N
sc.render.engine = 'CYCLES'; sc.cycles.samples = A.samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .45
if CJ:                                              # resa colore del Long (bilanciamento "colore C"): niente giallo
    sc.view_settings.view_transform = CJ.get('view_transform', 'AgX'); sc.view_settings.look = CJ.get('look', 'None')
    sc.view_settings.use_curve_mapping = True; cm_ = sc.view_settings.curve_mapping
    cm_.white_level = tuple(1.0 / float(g) for g in CJ['grade']['gain']); cm_.update()
    sc.view_settings.gamma = float(CJ['grade'].get('gamma', 1.0))
    sc.view_settings.exposure = float(os.environ.get('SHORT_EXP', -.35))
device = 'CPU'
prefs = bpy.context.preferences.addons['cycles'].preferences
for kind_ in ('OPTIX', 'CUDA'):
    try:
        prefs.compute_device_type = kind_; prefs.get_devices()
        gpus = [d for d in prefs.devices if d.type == kind_]
        if gpus:
            for d in prefs.devices: d.use = d.type == kind_
            sc.cycles.device = 'GPU'; device = kind_; break
    except Exception: pass
print(f'MONUMENTO {NAME} | {CITY} | {"modello" if MODEL else "GENERICO (controllare la forma)"} | pezzi {n_ok} | H {H:.0f} m R {R:.0f} m | anni {[(round(a), round(b)) for a, b in phases]} | {device}', flush=True)

work = os.path.join(ROOT, 'out', 'short', f'{A.city}_{"+".join(slug(l["name"]) for l in LMS)}_{A.context}' + ('_flip' if A.flip else '') + (f'_az{A.azimut:.0f}' if A.azimut is not None else ''))
os.makedirs(work + '/frames', exist_ok=True); os.makedirs(work + '/out', exist_ok=True)


def year_at(o):
    f = story_t(o)
    done = [p['y'] for p in pieces if p['_land'] <= f]
    if f >= B1: done = [p['y'] for p in pieces]
    return int(max(done)) if done else int(phases[0][0])


from PIL import Image, ImageDraw, ImageFont
FONT = subprocess.check_output(['fc-match', '-f', '%{file}', 'DejaVu Sans:bold']).decode()


def font(txt, size):
    f = ImageFont.truetype(FONT, size)
    while f.getlength(txt) > 980 and size > 24: size -= 2; f = ImageFont.truetype(FONT, size)
    return f


def overlay(o, src, dst):
    im = Image.open(src).convert('RGB').resize((1080, 1920), Image.LANCZOS); d = ImageDraw.Draw(im)
    def put(y, txt, size, w): d.text((540, y), txt, font=font(txt, size), fill=(255, 250, 240), anchor='mm', stroke_width=w, stroke_fill=(20, 14, 10))
    put(250, str(year_at(o)), 190, 7); put(390, CITY.upper(), 52, 4)
    if o > 145 or o <= CO: put(1500, NAME.upper(), 52, 4)
    im.save(dst)


def render(o, path):
    f = story_t(o); sc.frame_set(int(f), subframe=f - int(f)); place(o); sc.render.filepath = path; bpy.ops.render.render(write_still=True)


if A.test:
    test = []
    for o in [int(v) for v in os.environ.get('SHORT_TEST', f'1,70,120,{NO}').split(',')]:   # 4 fotogrammi
        src = f'{work}/test_{o}.png'; render(o, src); overlay(o, src, src); test.append(src)
    cmd = ['ffmpeg', '-loglevel', 'error', '-y'] + sum([['-i', t] for t in test], []) + ['-filter_complex', 'hstack=4,scale=1800:-1', f'{work}/foglio.png']
    subprocess.run(cmd, check=True); print('FOGLIO', f'{work}/foglio.png'); sys.exit()

for o in range(1, NO + 1):
    src = f'{work}/frames/f_{o:04d}.png'
    if not os.path.exists(src):
        render(o, src + '.tmp.png'); os.replace(src + '.tmp.png', src)
        print(f'[fotogramma] {o}/{NO}', flush=True)
    overlay(o, src, f'{work}/out/f_{o:04d}.png')
mp4 = f'{work}/{slug(NAME)}_short.mp4'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(FPS), '-i', f'{work}/out/f_%04d.png', '-vf', 'eq=saturation=0.92:contrast=1.02,format=yuv420p',
                '-c:v', 'libx264', '-crf', '19', '-movflags', '+faststart', mp4], check=True)
if A.out:
    os.makedirs(A.out, exist_ok=True); mp4 = shutil.copy(mp4, A.out)
print('VIDEO', mp4)
