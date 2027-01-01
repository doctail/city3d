# Costruisce la città in Blender e renderizza i fotogrammi. Crescita per anno di costruzione via Geometry Nodes.
# Uso: python build_render.py -- DATA_DIR OUT_DIR [--frames A B] [--res W H] [--samples N] [--gpu] [--fps F] [--years Y0 Y1]
import bpy, bmesh, math, json, sys, os, time, random
from mathutils import Vector
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union

a = sys.argv[sys.argv.index('--') + 1:]
DATA, OUT = a[0], a[1]
import json as _j, os as _o
# configurazione citta' (default: New York, come prima). Vedi city_nyc.json / city_madrid.json
CITY = {'name': 'nyc', 'lat0': 40.758, 'lon0': -73.985, 'grid_deg': 29, 'hist': 'hist_nyc', 'core_box': [-9000, -9500, 9000, 16000],
        'forest_box': [-7500, -9500, 5500, 9000], 'parks': [[-900, 900, 1700, 5300, 1858]], 'roads': [],
        'outer': {'centers': [[40.737, -74.030], [40.714, -74.034]], 'curve': [[0, 1835], [1.5, 1860], [3, 1885], [5, 1905], [8, 1925], [12, 1950], [20, 1965]], 'max': 1970}}
if '--city' in a: CITY.update(_j.load(open(a[a.index('--city') + 1])))
# look alternativo (Parigi 29 ott: "look semplificato" per il costo): LOOK=lite applica le chiavi di CITY['look_lite']
# (i dizionari, es. vegetation, si fondono chiave per chiave)
if not _o.environ.get('LOOK') and CITY.get('look_default'): _o.environ['LOOK'] = CITY['look_default']   # Parigi: lite deciso da Fabio (30 ott)
if _o.environ.get('LOOK') and CITY.get('look_' + _o.environ['LOOK']):
    for _k, _v in CITY['look_' + _o.environ['LOOK']].items():
        if isinstance(_v, dict) and isinstance(CITY.get(_k), dict): CITY[_k] = dict(CITY[_k], **_v)
        else: CITY[_k] = _v
    print('[build] look', _o.environ['LOOK'], sorted(CITY['look_' + _o.environ['LOOK']]), flush=True)
def opt(name, n=1, default=None):
    if name in a: i = a.index(name); return a[i + 1:i + 1 + n] if n > 1 else a[i + 1]
    return default
F0, F1 = map(int, opt('--frames', 2, ['1', '240'])); RW, RH = map(int, opt('--res', 2, ['1920', '1080']))
SAMPLES = int(opt('--samples', 1, '32')); FPS = int(opt('--fps', 1, '24')); GPU = '--gpu' in a
# 12 nov 2026: su due pod RTX 5080 (driver 580) cuInit falliva ("Unknown error") se la GPU veniva aperta solo DOPO la costruzione
# della scena (~90 s di lavoro CPU), mentre gputest.py (processo fresco) passava. La GPU ora si apre subito, all'avvio.
_DEV0 = opt('--device', 1, 'OPTIX' if GPU else 'CPU')
if _DEV0 in ('OPTIX', 'CUDA'):
    _pr0 = bpy.context.preferences.addons['cycles'].preferences; _pr0.compute_device_type = _DEV0; _pr0.get_devices()
    for _d0 in _pr0.devices: _d0.use = _d0.type == _DEV0
    print('[build] GPU aperta all\'avvio:', _DEV0, [d.name for d in _pr0.devices if d.use], flush=True)
if CITY.get('samples') and '--year' not in a: SAMPLES = min(SAMPLES, int(CITY['samples']))   # look lite: 6 campioni (le copertine con --year restano piene)
Y0, Y1 = map(float, opt('--years', 2, ['1700', '2026']))
LIGHT = opt('--light', 1, 'night' if '--night' in a else 'day')   # day | sunset | twilight | night: passate di luce separate, fuse al montaggio
if LIGHT in ('night', 'twilight') and '--night' not in a: a.append('--night')
NIGHT = '--night' in a   # passata notturna separata (materiali fissi: niente risincronizzazione), dissolvenza al montaggio
os.makedirs(OUT, exist_ok=True); t0 = time.time()
def _rss():
    try: return int(open('/proc/self/status').read().split('VmRSS:')[1].split()[0]) // 1024
    except Exception: return -1
def log(*x): print('[build]', *x, f'({time.time()-t0:.0f}s, {_rss()} MB)', flush=True)

def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)

bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = F0; sc.frame_end = F1

def mat(name, col=None, rough=0.9, attr=None, haze=True):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    if attr:
        n = m.node_tree.nodes.new('ShaderNodeAttribute'); n.attribute_name = attr; m.node_tree.links.new(n.outputs['Color'], b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (*col, 1)
    return hazeify(m) if haze else m
ST = CITY.get('style', {})   # colori per citta' (Copenaghen: stile leggibile); senza chiave = come prima
HAZE = tuple(ST.get('haze', (0.70, 0.77, 0.86))); HAZE_K = float(opt('--haze', 1, str(CITY.get('haze_k', 32000))))   # piu' alto = meno foschia
def hazeify(m):
    nt = m.node_tree; N = nt.nodes; L = nt.links.new; outn = N['Material Output']; sh = outn.inputs['Surface'].links[0].from_socket
    cd = N.new('ShaderNodeCameraData'); e1 = N.new('ShaderNodeMath'); e1.operation = 'DIVIDE'; e1.inputs[1].default_value = -HAZE_K
    if CITY.get('haze_start'):   # foschia solo oltre una distanza (Siviglia: 4 km): la citta' vicina resta nitida
        hs_ = N.new('ShaderNodeMath'); hs_.operation = 'SUBTRACT'; hs_.inputs[1].default_value = float(CITY['haze_start']); L(cd.outputs['View Distance'], hs_.inputs[0])
        hm_ = N.new('ShaderNodeMath'); hm_.operation = 'MAXIMUM'; hm_.inputs[1].default_value = 0.0; L(hs_.outputs[0], hm_.inputs[0]); L(hm_.outputs[0], e1.inputs[0])
    else: L(cd.outputs['View Distance'], e1.inputs[0])
    ex = N.new('ShaderNodeMath'); ex.operation = 'EXPONENT'; L(e1.outputs[0], ex.inputs[0])
    f = N.new('ShaderNodeMath'); f.operation = 'SUBTRACT'; f.inputs[0].default_value = 1.0; L(ex.outputs[0], f.inputs[1])
    fs_ = f.outputs[0]
    if CITY.get('haze_far'):   # opt-in (Firenze) [d0, d1]: fra d0 e d1 metri il suolo lontanissimo sfuma del tutto nel cielo (niente fascia tipo mare)
        d0_, d1_ = CITY['haze_far']
        mr_ = N.new('ShaderNodeMapRange'); mr_.interpolation_type = 'SMOOTHSTEP'; L(cd.outputs['View Distance'], mr_.inputs['Value']); mr_.inputs['From Min'].default_value = d0_; mr_.inputs['From Max'].default_value = d1_
        mf_ = N.new('ShaderNodeMath'); mf_.operation = 'MAXIMUM'; L(f.outputs[0], mf_.inputs[0]); L(mr_.outputs[0], mf_.inputs[1]); fs_ = mf_.outputs[0]
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*(srgb(ST.get('night_haze', '#0d1626')) if NIGHT else HAZE), 1); em.inputs['Strength'].default_value = 1.0
    mx = N.new('ShaderNodeMixShader'); L(fs_, mx.inputs[0]); L(sh, mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], outn.inputs['Surface'])
    return m
def city_mat():
    m = bpy.data.materials.new('city'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    def M(op, x=None, y=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        if x is not None: n.inputs[1].default_value = x
        return n
    def mm(op, a, x=None, b_=None):
        n = M(op, x); L(a, n.inputs[0])
        if b_ is not None: L(b_, n.inputs[1])
        return n.outputs[0]
    ca = N.new('ShaderNodeVertexColor'); ca.layer_name = 'col'
    geo = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'], sp.inputs[0])
    sn = N.new('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sn.inputs[0])
    anx = mm('ABSOLUTE', sn.outputs['X']); any_ = mm('ABSOLUTE', sn.outputs['Y']); anz = mm('ABSOLUTE', sn.outputs['Z'])
    wall = mm('LESS_THAN', anz, 0.5)
    u = mm('ADD', mm('MULTIPLY', sp.outputs['X'], None, any_), None, mm('MULTIPLY', sp.outputs['Y'], None, anx))
    if CITY.get('window_uv') == 'tangent':   # opt-in (Venezia): u lungo il muro (X*ny - Y*nx); con |ny|,|nx| i muri diagonali avevano finestre a nastro
        u = mm('SUBTRACT', mm('MULTIPLY', sp.outputs['X'], None, sn.outputs['Y']), None, mm('MULTIPLY', sp.outputs['Y'], None, sn.outputs['X']))
    fu = mm('FRACT', mm('DIVIDE', u, 3.1)); fz = mm('FRACT', mm('DIVIDE', sp.outputs['Z'], 3.6))
    mu = mm('MULTIPLY', mm('GREATER_THAN', fu, 0.24), None, mm('LESS_THAN', fu, 0.76))
    mz = mm('MULTIPLY', mm('GREATER_THAN', fz, 0.30), None, mm('LESS_THAN', fz, 0.80))
    # facciata art deco (alpha 0.8, kit A_DECO): colonne di finestre strette e continue tra pilastri larghi, marcapiani sottili (Empire State)
    _al0 = ca.outputs['Alpha']; deco = mm('MULTIPLY', mm('GREATER_THAN', _al0, 0.77), None, mm('LESS_THAN', _al0, 0.83))
    ndeco = M('SUBTRACT'); ndeco.inputs[0].default_value = 1.0; L(deco, ndeco.inputs[1])
    muD = mm('MULTIPLY', mm('GREATER_THAN', fu, 0.31), None, mm('LESS_THAN', fu, 0.67)); mzD = mm('MULTIPLY', mm('GREATER_THAN', fz, 0.02), None, mm('LESS_THAN', fz, 0.95))
    _hi = mm('GREATER_THAN', sp.outputs['Z'], float(ST.get('deco_arch_z', 330.0)))   # lanterna: finestre ad arco (ellisse sopra un rettangolo)
    _ex = mm('DIVIDE', mm('SUBTRACT', fu, 0.49), 0.19); _ey = mm('DIVIDE', mm('SUBTRACT', fz, 0.55), 0.40)
    _ell = mm('LESS_THAN', mm('ADD', mm('MULTIPLY', _ex, None, _ex), None, mm('MULTIPLY', _ey, None, _ey)), 1.0)
    _low = mm('MULTIPLY', muD, None, mm('MULTIPLY', mm('GREATER_THAN', fz, 0.02), None, mm('LESS_THAN', fz, 0.55)))
    _arch = mm('MAXIMUM', _ell, None, _low); nhi = M('SUBTRACT'); nhi.inputs[0].default_value = 1.0; L(_hi, nhi.inputs[1])
    muD = mm('ADD', mm('MULTIPLY', muD, None, nhi.outputs[0]), None, mm('MULTIPLY', _arch, None, _hi)); mzD = mm('ADD', mm('MULTIPLY', mzD, None, nhi.outputs[0]), None, _hi)
    mu = mm('ADD', mm('MULTIPLY', mu, None, ndeco.outputs[0]), None, mm('MULTIPLY', muD, None, deco)); mz = mm('ADD', mm('MULTIPLY', mz, None, ndeco.outputs[0]), None, mm('MULTIPLY', mzD, None, deco))
    up = mm('GREATER_THAN', sp.outputs['Z'], 3.2)
    win = mm('MULTIPLY', mm('MULTIPLY', mu, None, mz), None, mm('MULTIPLY', wall, None, up))
    al = ca.outputs['Alpha']; glass = mm('MULTIPLY', mm('GREATER_THAN', al, 0.25), None, mm('LESS_THAN', al, 0.75))
    band = mm('MULTIPLY', mm('LESS_THAN', fz, 0.18), None, wall)  # marcapiano sui grattacieli
    one_minus_g = M('SUBTRACT'); one_minus_g.inputs[0].default_value = 1.0; L(glass, one_minus_g.inputs[1])
    wmask = mm('MULTIPLY', mm('MULTIPLY', win, None, one_minus_g.outputs[0]), None, mm('GREATER_THAN', al, 0.1))
    c1 = N.new('ShaderNodeMix'); c1.data_type = 'RGBA'; L(wmask, c1.inputs['Factor']); L(ca.outputs['Color'], c1.inputs[6]); c1.inputs[7].default_value = (*srgb(ST.get('window', '#121418')), 1)
    # rilievo finto sui pilastri (ombra accanto alle finestre) e marcapiano chiaro sotto ogni piano, solo sulla facciata deco
    _sh = mm('MULTIPLY', mm('ADD', mm('MULTIPLY', mm('GREATER_THAN', fu, 0.19), None, mm('LESS_THAN', fu, 0.31)), None, mm('MULTIPLY', mm('GREATER_THAN', fu, 0.67), None, mm('LESS_THAN', fu, 0.79))), None, mm('MULTIPLY', deco, None, wall))
    cs = N.new('ShaderNodeMix'); cs.data_type = 'RGBA'; L(mm('MULTIPLY', _sh, 0.22), cs.inputs['Factor']); L(c1.outputs[2], cs.inputs[6]); cs.inputs[7].default_value = (0.10, 0.09, 0.08, 1)
    _sp = mm('MULTIPLY', mm('ADD', mm('LESS_THAN', fz, 0.02), None, mm('GREATER_THAN', fz, 0.95)), None, mm('MULTIPLY', deco, None, wall))
    cp = N.new('ShaderNodeMix'); cp.data_type = 'RGBA'; L(mm('MULTIPLY', _sp, 0.35), cp.inputs['Factor']); L(cs.outputs[2], cp.inputs[6]); cp.inputs[7].default_value = (0.66, 0.67, 0.66, 1)
    def SS(v, a_, b_):   # smoothstep 0..1 tra a_ e b_
        r_ = N.new('ShaderNodeMapRange'); r_.interpolation_type = 'SMOOTHSTEP'; r_.clamp = True
        L(v, r_.inputs['Value']); r_.inputs['From Min'].default_value = a_; r_.inputs['From Max'].default_value = b_; r_.inputs['To Min'].default_value = 0.0; r_.inputs['To Max'].default_value = 1.0; return r_.outputs[0]
    _du = mm('ABSOLUTE', mm('SUBTRACT', fu, 0.49))
    _inu = M('SUBTRACT'); _inu.inputs[0].default_value = 1.0; L(SS(_du, 0.15, 0.22), _inu.inputs[1])
    _zt = M('SUBTRACT'); _zt.inputs[0].default_value = 1.0; L(SS(fz, 0.90, 0.97), _zt.inputs[1])
    _recess = mm('MULTIPLY', mm('MULTIPLY', _inu.outputs[0], None, mm('MULTIPLY', SS(fz, 0.0, 0.06), None, _zt.outputs[0])), None, mm('MULTIPLY', deco, None, wall))
    _hgt = mm('MULTIPLY', _recess, -1.0)
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 1.0; bump.inputs['Distance'].default_value = float(ST.get('deco_relief_m', 0.45)); L(_hgt, bump.inputs['Height']); L(bump.outputs['Normal'], b.inputs['Normal'])
    c2 = N.new('ShaderNodeMix'); c2.data_type = 'RGBA'; L(mm('MULTIPLY', band, None, glass), c2.inputs['Factor']); L(cp.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (0.55, 0.57, 0.58, 1)
    L(c2.outputs[2], b.inputs['Base Color'])
    if NIGHT:   # finestre accese a caso (una per cella finestra), toni caldi; vetrate dei grattacieli piu' rade
        cu = mm('FLOOR', mm('DIVIDE', u, 3.1)); cz = mm('FLOOR', mm('DIVIDE', sp.outputs['Z'], 3.6))
        # caso per finestra: fract(sin(a*12.99 + b*78.23 + c*37.72) * 43758.55) (il White Noise di Blender con coordinate intere
        # dava quasi sempre valori alti: tutte le finestre accese)
        def H_(a_, b_, c_=None):   # caso deterministico da 2-3 numeri interi
            v_ = mm('ADD', mm('MULTIPLY', a_, 12.9898), None, mm('MULTIPLY', b_, 78.233))
            if c_ is not None: v_ = mm('ADD', v_, None, mm('MULTIPLY', c_, 37.719))
            return mm('FRACT', mm('MULTIPLY', mm('SINE', mm('MODULO', v_, 6283.1853)), 43758.5453))
        # luci raggruppate come nella realta': palazzo (cella di 30 m) acceso o quasi spento, poi il piano, poi la finestra
        bx_ = mm('FLOOR', mm('DIVIDE', sp.outputs['X'], 30.0)); by_ = mm('FLOOR', mm('DIVIDE', sp.outputs['Y'], 30.0))
        hb = H_(bx_, by_); hf = H_(bx_, by_, cz); hv = H_(cu, cz, bx_)
        on_b = mm('GREATER_THAN', hb, ST.get('night_bld_off', 0.35))           # 35% dei palazzi spenti
        on_f = mm('GREATER_THAN', hf, ST.get('night_floor_off', 0.45))         # piani accesi a blocchi
        on_w = mm('GREATER_THAN', hv, ST.get('night_win_off', 0.22))           # nel piano acceso quasi tutte le finestre
        lit = mm('MULTIPLY', mm('MULTIPLY', on_b, None, on_f), None, on_w)
        gl_lit = mm('MULTIPLY', mm('MULTIPLY', glass, None, mm('MULTIPLY', on_f, None, on_b)), None, mm('MULTIPLY', mz, None, mu))
        em_k = mm('ADD', mm('MULTIPLY', wmask, None, lit), None, gl_lit)
        wc_ = N.new('ShaderNodeMix'); wc_.data_type = 'RGBA'; L(hf, wc_.inputs['Factor'])
        wc_.inputs[6].default_value = (1.0, 0.42, 0.12, 1); wc_.inputs[7].default_value = (1.0, 0.70, 0.35, 1)
        L(wc_.outputs[2], b.inputs['Emission Color']); L(mm('MULTIPLY', em_k, ST.get('night_win', 6.0)), b.inputs['Emission Strength'])
    rg = N.new('ShaderNodeMapRange'); L(mm('MAXIMUM', wmask, None, glass), rg.inputs['Value']); rg.inputs['To Min'].default_value = 0.85; rg.inputs['To Max'].default_value = (0.95 if NIGHT else 0.12)   # di notte niente riflessi: le finestre spente restano scure
    L(rg.outputs[0], b.inputs['Roughness'])
    mt = N.new('ShaderNodeMapRange'); L(glass, mt.inputs['Value']); mt.inputs['To Min'].default_value = 0.0; mt.inputs['To Max'].default_value = (0.0 if NIGHT else 0.35); L(mt.outputs[0], b.inputs['Metallic'])
    return hazeify(m)
FAR_IMG = None; FAR_BOX = None   # sfondo lontano vero (DATA/far.png da tools/far_prep.py): copertura del suolo e anno del costruito
def far_land(N, L, tc, near_col, urban_col, yv, bsdf):
    """Oltre far_r0 il suolo prende colore dalla copertura vera (ESA WorldCover) e il costruito compare dall'anno GHSL:
    l'orizzonte di ogni citta' e' quello suo (boschi, banlieue, fiumi), non la stessa pianura verde per tutti."""
    FS = CITY.get('far', {}); FCOL = FS.get('colors', {})
    def col(h): return (*srgb(h), 1)
    x0_, y0_, x1_, y1_ = FAR_BOX
    mp_ = N.new('ShaderNodeMapping'); mp_.inputs['Location'].default_value = (-x0_ / (x1_ - x0_), -y0_ / (y1_ - y0_), 0); mp_.inputs['Scale'].default_value = (1 / (x1_ - x0_), 1 / (y1_ - y0_), 1)
    L(tc.outputs['Object'], mp_.inputs['Vector'])
    it_ = N.new('ShaderNodeTexImage'); it_.image = FAR_IMG; it_.interpolation = 'Closest'; it_.extension = 'EXTEND'; L(mp_.outputs[0], it_.inputs['Vector'])
    sp_ = N.new('ShaderNodeSeparateColor'); L(it_.outputs['Color'], sp_.inputs[0])
    def near(v, c_, tol=0.025):
        d_ = N.new('ShaderNodeMath'); d_.operation = 'COMPARE'; L(v, d_.inputs[0]); d_.inputs[1].default_value = c_; d_.inputs[2].default_value = tol; return d_.outputs[0]
    def mix(fac, a_, b_):
        m_ = N.new('ShaderNodeMix'); m_.data_type = 'RGBA'
        if isinstance(fac, float): m_.inputs['Factor'].default_value = fac
        else: L(fac, m_.inputs['Factor'])
        for slot, v_ in ((6, a_), (7, b_)):
            if isinstance(v_, tuple): m_.inputs[slot].default_value = v_
            else: L(v_, m_.inputs[slot])
        return m_.outputs[2]
    def math_(op, a_, b_):
        m_ = N.new('ShaderNodeMath'); m_.operation = op
        for i_, v_ in enumerate((a_, b_)):
            if isinstance(v_, float): m_.inputs[i_].default_value = v_
            else: L(v_, m_.inputs[i_])
        return m_.outputs[0]
    nz_ = N.new('ShaderNodeTexNoise'); nz_.inputs['Scale'].default_value = 0.004; nz_.inputs['Detail'].default_value = 4; L(tc.outputs['Object'], nz_.inputs['Vector'])
    R_ = sp_.outputs[0]; G_ = sp_.outputs[1]
    c_ = near_col
    for k_, key, dflt in ((1, 'tree', ['#2f4226', '#3c5230']), (2, 'shrub', ['#56603a', '#666b44']), (3, 'grass', ['#6f8248', '#7f8c52']),
                          (6, 'bare', ['#a49a82', '#b3a98f']), (7, 'water', ['#3b4a52', '#3b4a52']), (8, 'wetland', ['#4e5f47', '#5d6b4c'])):
        cc_ = FCOL.get(key, dflt); tone = mix(nz_.outputs['Fac'], col(cc_[0]), col(cc_[1]))
        c_ = mix(near(R_, k_ * 16 / 255.0), c_, tone)
    # costruito: dall'anno in G (1600 + G*430/254); prima resta campagna
    yr_ = math_('ADD', math_('MULTIPLY', G_, 255.0 * 430.0 / 254.0), 1600.0)
    on_ = math_('MULTIPLY', near(R_, 80 / 255.0), math_('MULTIPLY', math_('LESS_THAN', G_, 0.999), math_('GREATER_THAN', yv.outputs[0], yr_)))
    c_ = mix(on_, c_, urban_col)
    # peso: 0 dentro il modello (gli edifici veri), 1 oltre far_r0 + far_blend
    ln_ = N.new('ShaderNodeVectorMath'); ln_.operation = 'LENGTH'; L(tc.outputs['Object'], ln_.inputs[0])
    w_ = N.new('ShaderNodeMapRange'); w_.interpolation_type = 'SMOOTHSTEP'; L(ln_.outputs['Value'], w_.inputs['Value'])
    w_.inputs['From Min'].default_value = FS.get('r0', 9000.0); w_.inputs['From Max'].default_value = FS.get('r0', 9000.0) + FS.get('blend', 2500.0)
    if NIGHT:   # di notte la banlieue accesa all'orizzonte (luce di sodio), solo dove il costruito c'e' gia'
        ln2_ = N.new('ShaderNodeTexVoronoi'); ln2_.inputs['Scale'].default_value = 0.02; L(tc.outputs['Object'], ln2_.inputs['Vector'])
        pt_ = math_('LESS_THAN', ln2_.outputs['Distance'], 0.22)
        em_ = math_('MULTIPLY', math_('MULTIPLY', on_, w_.outputs[0]), math_('ADD', math_('MULTIPLY', pt_, FS.get('night_peak', 3.0)), FS.get('night_base', 0.35)))
        bsdf.inputs['Emission Color'].default_value = (1.0, 0.62, 0.32, 1); L(em_, bsdf.inputs['Emission Strength'])
    if os.environ.get('FARDEBUG'): return c_   # prova: solo lo sfondo vero ovunque
    return mix(w_.outputs[0], near_col, c_)
ZONE_IMG = None   # immagine delle distanze (R: dal fiume del 1248, G: dalle mura), creata dopo il caricamento della terra
def natural_land(N, L, tc, vo):
    """Paesaggio per zone (Siviglia, 23 ott): verde solo nella vega vicino al fiume e negli orti attorno alle mura; la
    campina in ocra e dorato a chiazze (grano e stoppie); uliveti grigio-verdi sui rilievi (Aljarafe, Alcores, dal DEM);
    marismas a sud. Rumore a tre scale per rompere le campiture; appezzamenti solo come lieve variazione di tono."""
    G = ST.get('nat', {})
    def col(h): return (*srgb(h), 1)
    def noise(sc_, det=3):
        n_ = N.new('ShaderNodeTexNoise'); n_.inputs['Scale'].default_value = sc_; n_.inputs['Detail'].default_value = det; L(tc.outputs['Object'], n_.inputs['Vector']); return n_
    def mix(fac, a_, b_):
        m_ = N.new('ShaderNodeMix'); m_.data_type = 'RGBA'; L(fac, m_.inputs['Factor'])
        if isinstance(a_, tuple): m_.inputs[6].default_value = a_
        else: L(a_, m_.inputs[6])
        if isinstance(b_, tuple): m_.inputs[7].default_value = b_
        else: L(b_, m_.inputs[7])
        return m_.outputs[2]
    def rng(src, a0, a1, b0=0.0, b1=1.0):
        r_ = N.new('ShaderNodeMapRange'); r_.interpolation_type = 'SMOOTHSTEP'; L(src, r_.inputs['Value']); r_.inputs['From Min'].default_value = a0; r_.inputs['From Max'].default_value = a1
        r_.inputs['To Min'].default_value = b0; r_.inputs['To Max'].default_value = b1; return r_.outputs[0]
    def add(a_, b_):
        m_ = N.new('ShaderNodeMath'); m_.operation = 'ADD'; L(a_, m_.inputs[0]); L(b_, m_.inputs[1]); return m_.outputs[0]
    def mx(a_, b_):
        m_ = N.new('ShaderNodeMath'); m_.operation = 'MAXIMUM'; L(a_, m_.inputs[0]); L(b_, m_.inputs[1]); return m_.outputs[0]
    n1, n2, n3 = noise(0.0007, 4), noise(0.0035, 4), noise(0.03, 3)
    pos = N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], pos.inputs[0])
    # campina: grano maturo, stoppie, terra arata a chiazze (due scale di rumore)
    cr_ = N.new('ShaderNodeValToRGB'); L(add(n2.outputs['Fac'], rng(n1.outputs['Fac'], 0.3, 0.7, -0.15, 0.15)), cr_.inputs[0]); ramp = cr_.color_ramp
    GC = G.get('campina', ['#a88f57', '#bea366', '#c9b07a', '#b49b68', '#8f7a52'])
    ramp.elements[0].position = 0.3; ramp.elements[0].color = col(GC[0]); ramp.elements[1].position = 0.75; ramp.elements[1].color = col(GC[-1])
    for i_, c_ in enumerate(GC[1:-1]): e_ = ramp.elements.new(0.3 + 0.45 * (i_ + 1) / (len(GC) - 1)); e_.color = col(c_)
    land = cr_.outputs[0]
    # vega verde vicino al fiume del 1248 e orti attorno alle mura (immagine delle distanze), bordo mosso dal rumore
    vega = mix(rng(n2.outputs['Fac'], 0.35, 0.65), col(G.get('vega1', '#5f7038')), col(G.get('vega2', '#76803f')))
    if ZONE_IMG is not None:
        x0_, y0_, x1_, y1_ = ZONE_BOX
        vm_ = N.new('ShaderNodeMapping'); vm_.inputs['Location'].default_value = (-x0_ / (x1_ - x0_), -y0_ / (y1_ - y0_), 0); vm_.inputs['Scale'].default_value = (1 / (x1_ - x0_), 1 / (y1_ - y0_), 1)
        L(tc.outputs['Object'], vm_.inputs['Vector'])
        it_ = N.new('ShaderNodeTexImage'); it_.image = ZONE_IMG; it_.interpolation = 'Linear'; it_.extension = 'EXTEND'; L(vm_.outputs[0], it_.inputs['Vector'])
        sp_ = N.new('ShaderNodeSeparateColor'); L(it_.outputs['Color'], sp_.inputs[0])
        wob = rng(n2.outputs['Fac'], 0.2, 0.8, -0.12, 0.12)
        gv = rng(add(sp_.outputs[0], wob), G.get('vega_d0', 0.12), G.get('vega_d1', 0.42), 1.0, 0.0)     # 0..3 km: verde fino a ~400 m, sfuma a ~1,3 km
        go = rng(add(sp_.outputs[1], wob), 0.06, 0.28, 1.0, 0.0)                                          # orti: verdi fino a ~200-800 m dalle mura
        land = mix(mx(gv, go), land, vega)
    # uliveti grigio-verdi sui rilievi
    ov = N.new('ShaderNodeTexVoronoi'); ov.inputs['Scale'].default_value = 0.13; ov.inputs['Randomness'].default_value = 0.45; L(tc.outputs['Object'], ov.inputs['Vector'])
    olive = mix(rng(ov.outputs['Distance'], 0.28, 0.42), col(G.get('olive', '#6a7157')), col(G.get('olive_soil', '#a89472')))
    hn = N.new('ShaderNodeMath'); hn.operation = 'MULTIPLY'; L(rng(pos.outputs['Z'], 6.0, 26.0), hn.inputs[0]); L(rng(n2.outputs['Fac'], 0.25, 0.5, 0.6, 1.0), hn.inputs[1])
    land = mix(hn.outputs[0], land, olive)
    # marismas a sud
    marsh = mix(rng(n2.outputs['Fac'], 0.45, 0.6), col(G.get('marsh1', '#76806a')), col(G.get('marsh2', '#59665a')))
    land = mix(rng(pos.outputs['Y'], G.get('marsh_y0', -6500.0), G.get('marsh_y1', -9500.0)), land, marsh)
    # traccia degli appezzamenti (+-6%) e grana fine
    sv_ = N.new('ShaderNodeSeparateColor'); L(vo.outputs['Color'], sv_.inputs[0])
    pm = N.new('ShaderNodeMath'); pm.operation = 'MULTIPLY_ADD'; L(sv_.outputs[0], pm.inputs[0]); pm.inputs[1].default_value = 0.12; pm.inputs[2].default_value = 0.94
    gm = N.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; L(pm.outputs[0], gm.inputs[0]); L(rng(n3.outputs['Fac'], 0.3, 0.7, 0.9, 1.07), gm.inputs[1])
    mm = N.new('ShaderNodeMix'); mm.data_type = 'RGBA'; mm.blend_type = 'MULTIPLY'; mm.inputs['Factor'].default_value = 1.0
    L(land, mm.inputs[6]); L(gm.outputs[0], mm.inputs[7])
    return mm.outputs[2]

def marsh_mat():
    """laguna d'acqua bassa (Alameda 1248-1574): fango e acqua torbida opachi con chiazze di canneto, niente riflessi"""
    m = bpy.data.materials.new('laguna'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links.new; b = N['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.7
    tc = N.new('ShaderNodeTexCoord'); n_ = N.new('ShaderNodeTexNoise'); n_.inputs['Scale'].default_value = 0.035; n_.inputs['Detail'].default_value = 4; L(tc.outputs['Object'], n_.inputs['Vector'])
    r_ = N.new('ShaderNodeValToRGB'); L(n_.outputs['Fac'], r_.inputs[0]); cr = r_.color_ramp
    cr.elements[0].position = 0.45; cr.elements[0].color = (*srgb(ST.get('lagoon_water', '#46524a')), 1)
    cr.elements[1].position = 0.6; cr.elements[1].color = (*srgb(ST.get('lagoon_reed', '#77764a')), 1)
    L(r_.outputs[0], b.inputs['Base Color'])
    return hazeify(m)

WOODS_F = f'{DATA}/woods.npz'; _WOOD_IMG = []
def woods_tint(N, L, tc, col_):
    """Opt-in DATA/woods.npz (Firenze): suolo verde scuro puntinato di chiome dove c'e' copertura arborea vera; pendii piu' scuri."""
    import numpy as _wn
    if not _WOOD_IMG:
        z_ = _wn.load(WOODS_F); m_ = z_['mask'].astype(_wn.float32) / 255.0; bx_ = z_['box']
        im_ = bpy.data.images.new('woodmask', m_.shape[1], m_.shape[0], float_buffer=True); im_.colorspace_settings.name = 'Non-Color'
        px_ = _wn.ones((m_.shape[0], m_.shape[1], 4), _wn.float32); px_[..., 0] = m_; px_[..., 1] = m_; px_[..., 2] = m_
        im_.pixels.foreach_set(px_.ravel()); im_.pack(); _WOOD_IMG.append((im_, [float(v_) for v_ in bx_]))
    im_, (x0_, y0_, x1_, y1_) = _WOOD_IMG[0]
    mp_ = N.new('ShaderNodeVectorMath'); mp_.operation = 'SUBTRACT'; L(tc.outputs['Object'], mp_.inputs[0]); mp_.inputs[1].default_value = (x0_, y0_, 0)
    dv_ = N.new('ShaderNodeVectorMath'); dv_.operation = 'DIVIDE'; L(mp_.outputs[0], dv_.inputs[0]); dv_.inputs[1].default_value = (x1_ - x0_, y1_ - y0_, 1)
    tx_ = N.new('ShaderNodeTexImage'); tx_.image = im_; tx_.extension = 'CLIP'; L(dv_.outputs[0], tx_.inputs['Vector'])
    vo_ = N.new('ShaderNodeTexVoronoi'); vo_.inputs['Scale'].default_value = 0.07; L(tc.outputs['Object'], vo_.inputs['Vector'])
    dt_ = N.new('ShaderNodeMix'); dt_.data_type = 'RGBA'; L(vo_.outputs['Distance'], dt_.inputs['Factor'])
    dt_.inputs[6].default_value = (*srgb(ST.get('wood_dark', '#42523a')), 1); dt_.inputs[7].default_value = (*srgb(ST.get('wood_light', '#6d7a4e')), 1)
    mx_ = N.new('ShaderNodeMix'); mx_.data_type = 'RGBA'; L(tx_.outputs['Color'], mx_.inputs['Factor']); L(col_, mx_.inputs[6]); L(dt_.outputs[2], mx_.inputs[7])
    ge_ = N.new('ShaderNodeNewGeometry'); sz_ = N.new('ShaderNodeSeparateXYZ'); L(ge_.outputs['True Normal'], sz_.inputs[0])
    sr_ = N.new('ShaderNodeMapRange'); L(sz_.outputs['Z'], sr_.inputs['Value'])
    sr_.inputs['From Min'].default_value = 0.88; sr_.inputs['From Max'].default_value = 1.0; sr_.inputs['To Min'].default_value = float(ST.get('slope_dark', 0.6)); sr_.inputs['To Max'].default_value = 1.0
    ml_ = N.new('ShaderNodeMix'); ml_.data_type = 'RGBA'; ml_.blend_type = 'MULTIPLY'; ml_.inputs['Factor'].default_value = 1.0; L(mx_.outputs[2], ml_.inputs[6]); L(sr_.outputs[0], ml_.inputs[7])
    return ml_.outputs[2]
def land_mat(mode='fields'):
    m = bpy.data.materials.new('land_' + mode); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.95
    yv = N.new('ShaderNodeValue'); LAND_YEAR.append(yv)
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'uy'; at.attribute_type = 'GEOMETRY'
    d = N.new('ShaderNodeMath'); d.operation = 'SUBTRACT'; L(yv.outputs[0], d.inputs[0]); L(at.outputs['Fac'], d.inputs[1])
    k = N.new('ShaderNodeMapRange'); L(d.outputs[0], k.inputs['Value']); k.inputs['From Min'].default_value = -5; k.inputs['From Max'].default_value = 5
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.004; nz.inputs['Detail'].default_value = 3
    tc = N.new('ShaderNodeTexCoord'); L(tc.outputs['Object'], nz.inputs['Vector'])
    vo = N.new('ShaderNodeTexVoronoi'); vo.distance = 'CHEBYCHEV'; vo.inputs['Scale'].default_value = 0.006; L(tc.outputs['Object'], vo.inputs['Vector'])
    if CITY.get('fields_style') == 'parcels':   # appezzamenti irregolari (Siviglia): niente toppe quadrate "Minecraft"
        vo.distance = 'EUCLIDEAN'; vo.inputs['Scale'].default_value = CITY.get('parcel_scale', 0.0045)
        dn_ = N.new('ShaderNodeTexNoise'); dn_.inputs['Scale'].default_value = 0.0025; dn_.inputs['Detail'].default_value = 2; L(tc.outputs['Object'], dn_.inputs['Vector'])
        sc_ = N.new('ShaderNodeVectorMath'); sc_.operation = 'SCALE'; sc_.inputs['Scale'].default_value = CITY.get('parcel_warp', 90.0); L(dn_.outputs['Color'], sc_.inputs[0])
        ad_ = N.new('ShaderNodeVectorMath'); ad_.operation = 'ADD'; L(tc.outputs['Object'], ad_.inputs[0]); L(sc_.outputs['Vector'], ad_.inputs[1])
        L(ad_.outputs['Vector'], vo.inputs['Vector'])
    fields = N.new('ShaderNodeValToRGB'); L(vo.outputs['Color'] if 'Color' in vo.outputs else vo.outputs[1], fields.inputs[0])
    cr = fields.color_ramp; cr.interpolation = 'CONSTANT'
    FC = CITY.get('field_colors', ['#6a7f45', '#7c8a4f', '#5f7840', '#9a9465', '#8f8f5c'])   # 5 toni dei campi (config citta')
    cr.elements[0].color = (*srgb(FC[0]), 1); cr.elements[1].position = 0.8; cr.elements[1].color = (*srgb(FC[4]), 1)
    for pos_, colh in [(0.2, FC[1]), (0.4, FC[2]), (0.6, FC[3])]:
        e_ = cr.elements.new(pos_); e_.color = (*srgb(colh), 1)
    fcol_ = fields.outputs[0]
    if CITY.get('fields_style') == 'parcels':
        # dettaglio dentro gli appezzamenti (visti dall'aereo): file di coltura con orientamento casuale per appezzamento,
        # variazione di tono, una parte a uliveto (puntinato). Una tinta piatta per campo = effetto "Minecraft".
        sp_ = N.new('ShaderNodeSeparateColor'); L(vo.outputs['Color'], sp_.inputs[0])
        an_ = N.new('ShaderNodeMath'); an_.operation = 'MULTIPLY'; an_.inputs[1].default_value = math.pi; L(sp_.outputs[0], an_.inputs[0])
        vr_ = N.new('ShaderNodeVectorRotate'); vr_.rotation_type = 'Z_AXIS'; L(tc.outputs['Object'], vr_.inputs['Vector']); L(an_.outputs[0], vr_.inputs['Angle'])
        wv_ = N.new('ShaderNodeTexWave'); wv_.wave_type = 'BANDS'; wv_.bands_direction = 'X'; wv_.inputs['Scale'].default_value = CITY.get('row_scale', 0.03)
        L(vr_.outputs['Vector'], wv_.inputs['Vector'])
        rw_ = N.new('ShaderNodeMapRange'); L(wv_.outputs['Fac'], rw_.inputs['Value']); rw_.inputs['To Min'].default_value = 0.94; rw_.inputs['To Max'].default_value = 1.04
        tn_ = N.new('ShaderNodeTexNoise'); tn_.inputs['Scale'].default_value = 0.012; tn_.inputs['Detail'].default_value = 3; L(tc.outputs['Object'], tn_.inputs['Vector'])
        tr_ = N.new('ShaderNodeMapRange'); L(tn_.outputs['Fac'], tr_.inputs['Value']); tr_.inputs['From Min'].default_value = 0.3; tr_.inputs['From Max'].default_value = 0.7; tr_.inputs['To Min'].default_value = 0.93; tr_.inputs['To Max'].default_value = 1.06
        m1_ = N.new('ShaderNodeMath'); m1_.operation = 'MULTIPLY'; L(rw_.outputs[0], m1_.inputs[0]); L(tr_.outputs[0], m1_.inputs[1])
        cm_ = N.new('ShaderNodeMix'); cm_.data_type = 'RGBA'; cm_.blend_type = 'MULTIPLY'; cm_.inputs['Factor'].default_value = 1.0
        L(fields.outputs[0], cm_.inputs[6]); L(m1_.outputs[0], cm_.inputs[7])
        # uliveto: terra chiara con chiome scure a griglia irregolare (~7 m), sul 20% degli appezzamenti
        ov_ = N.new('ShaderNodeTexVoronoi'); ov_.inputs['Scale'].default_value = 0.14; ov_.inputs['Randomness'].default_value = 0.35; L(vr_.outputs['Vector'], ov_.inputs['Vector'])
        od_ = N.new('ShaderNodeMapRange'); L(ov_.outputs['Distance'], od_.inputs['Value']); od_.inputs['From Min'].default_value = CITY.get('olive_r0', 0.36); od_.inputs['From Max'].default_value = CITY.get('olive_r1', 0.44)
        oc_ = N.new('ShaderNodeMix'); oc_.data_type = 'RGBA'; L(od_.outputs[0], oc_.inputs['Factor'])
        oc_.inputs[6].default_value = (*srgb(ST.get('olive_tree', '#56602f')), 1); oc_.inputs[7].default_value = (*srgb(ST.get('olive_soil', '#b8a272')), 1)
        os_ = N.new('ShaderNodeMath'); os_.operation = 'LESS_THAN'; os_.inputs[1].default_value = CITY.get('olive_share', 0.2); L(sp_.outputs[1], os_.inputs[0])
        om_ = N.new('ShaderNodeMix'); om_.data_type = 'RGBA'; L(os_.outputs[0], om_.inputs['Factor']); L(cm_.outputs[2], om_.inputs[6]); L(oc_.outputs[2], om_.inputs[7])
        fcol_ = om_.outputs[2]
    if CITY.get('fields_style') == 'natural' and mode == 'fields':
        fcol_ = natural_land(N, L, tc, vo)
    fm_ = N.new('ShaderNodeMix'); fm_.data_type = 'RGBA'
    fk = N.new('ShaderNodeMapRange'); L(nz.outputs['Fac'], fk.inputs['Value']); fk.inputs['From Min'].default_value = 0.70; fk.inputs['From Max'].default_value = 0.74
    L(fk.outputs[0], fm_.inputs['Factor']); L(fcol_, fm_.inputs[6]); fm_.inputs[7].default_value = (*srgb(ST.get('hedge', '#33492a')), 1)
    fields = type('o', (), {'outputs': [fm_.outputs[2]]})()
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L(k.outputs[0], mx.inputs['Factor']); L(fields.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*srgb('#3e3d3c'), 1)
    # tessuto urbano visto dall'alto: tetti a celle piccole (toni spenti), strade dritte parallele alla griglia di Manhattan,
    # un po' di verde nei cortili, quartieri con tinte diverse. Basso contrasto: e' sfondo, non deve sembrare un pavimento.
    vr = N.new('ShaderNodeVectorRotate'); vr.rotation_type = 'Z_AXIS'; vr.inputs['Angle'].default_value = math.radians(CITY['grid_deg']); L(tc.outputs['Object'], vr.inputs['Vector'])
    rv = N.new('ShaderNodeTexVoronoi'); rv.inputs['Scale'].default_value = 0.045; rv.inputs['Randomness'].default_value = 0.85; L(vr.outputs[0], rv.inputs['Vector'])
    rr = N.new('ShaderNodeValToRGB'); L(rv.outputs['Color'], rr.inputs[0]); rcr = rr.color_ramp; rcr.interpolation = 'CONSTANT'
    UC = ST.get('urban', ['#6e655c', '#7d7064', '#5d5853', '#857565', '#77706a', '#6b5148'])
    rcr.elements[0].color = (*srgb(UC[0]), 1); rcr.elements[1].position = 0.84; rcr.elements[1].color = (*srgb(UC[5]), 1)
    for p_, c_ in zip([0.17, 0.34, 0.5, 0.67], UC[1:5]):
        e_ = rcr.elements.new(p_); e_.color = (*srgb(c_), 1)
    bk = N.new('ShaderNodeTexBrick'); L(vr.outputs[0], bk.inputs['Vector']); bk.inputs['Scale'].default_value = 0.0105; bk.offset = 0.0
    bk.inputs['Color1'].default_value = (1, 1, 1, 1); bk.inputs['Color2'].default_value = (1, 1, 1, 1); bk.inputs['Mortar'].default_value = (0.42, 0.42, 0.42, 1)
    if CITY.get('urban_grid', True) is False: bk.inputs['Mortar'].default_value = (1, 1, 1, 1)   # niente finta griglia di strade (sembrava un pavimento a piastrelle)
    bk.inputs['Mortar Size'].default_value = 0.03; bk.inputs['Mortar Smooth'].default_value = 0.3; bk.inputs['Brick Width'].default_value = 0.85; bk.inputs['Row Height'].default_value = 2.4
    sm = N.new('ShaderNodeMix'); sm.data_type = 'RGBA'; sm.blend_type = 'MULTIPLY'; sm.inputs['Factor'].default_value = 1.0; L(rr.outputs[0], sm.inputs[6]); L(bk.outputs['Color'], sm.inputs[7])
    gn = N.new('ShaderNodeTexNoise'); gn.inputs['Scale'].default_value = 0.03; gn.inputs['Detail'].default_value = 3; L(tc.outputs['Object'], gn.inputs['Vector'])
    gk = N.new('ShaderNodeMapRange'); L(gn.outputs['Fac'], gk.inputs['Value']); gk.inputs['From Min'].default_value = 0.6; gk.inputs['From Max'].default_value = 0.66; gk.inputs['To Max'].default_value = 0.7
    gm = N.new('ShaderNodeMix'); gm.data_type = 'RGBA'; L(gk.outputs[0], gm.inputs['Factor']); L(sm.outputs[2], gm.inputs[6]); gm.inputs[7].default_value = (*srgb(ST.get('urban_green', '#4d5b3c')), 1)
    dn = N.new('ShaderNodeTexNoise'); dn.inputs['Scale'].default_value = 0.0025; dn.inputs['Detail'].default_value = 4; L(tc.outputs['Object'], dn.inputs['Vector'])
    dr = N.new('ShaderNodeValToRGB'); L(dn.outputs['Fac'], dr.inputs[0]); dr.color_ramp.elements[0].position = 0.3; dr.color_ramp.elements[0].color = (*srgb(ST.get('urban_dark', '#a8a49c')), 1)
    dr.color_ramp.elements[1].position = 0.7; dr.color_ramp.elements[1].color = (*srgb('#ece0d2'), 1)
    um = N.new('ShaderNodeMix'); um.data_type = 'RGBA'; um.blend_type = 'MULTIPLY'; um.inputs['Factor'].default_value = 1.0
    L(gm.outputs[2], um.inputs[6]); L(dr.outputs[0], um.inputs[7])
    L(um.outputs[2], mx.inputs[7])
    fout_ = fields.outputs[0]
    if mode == 'fields' and CITY.get('far_flat'):   # campi lontani: i poligoni sfumano verso un tono medio (non sembrano cartone)
        f0_, f1_, fk_ = CITY['far_flat']; cdf_ = N.new('ShaderNodeCameraData')
        ffr_ = N.new('ShaderNodeMapRange'); L(cdf_.outputs['View Distance'], ffr_.inputs['Value'])
        ffr_.inputs['From Min'].default_value = f0_; ffr_.inputs['From Max'].default_value = f1_; ffr_.inputs['To Max'].default_value = fk_
        _fl = [srgb(c_) for c_ in FC]; _mean = tuple(sum(c_[i] for c_ in _fl) / len(_fl) for i in range(3))
        ffm_ = N.new('ShaderNodeMix'); ffm_.data_type = 'RGBA'; L(ffr_.outputs[0], ffm_.inputs['Factor']); L(fout_, ffm_.inputs[6]); ffm_.inputs[7].default_value = (*_mean, 1)
        fout_ = ffm_.outputs[2]
    if mode == 'fields' and CITY.get('ground_tint'):   # city.look.ground_tint: tinta a bassa frequenza (Sentinel-2 sfocato) moltiplicata sul colore dei campi
        _gt = CITY['ground_tint']; _gi = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), _gt['png'])); _gi.colorspace_settings.name = 'Non-Color'
        _gx0, _gy0, _gx1, _gy1 = _gt['box']
        _gm = N.new('ShaderNodeMapping'); _gm.inputs['Location'].default_value = (-_gx0 / (_gx1 - _gx0), -_gy0 / (_gy1 - _gy0), 0); _gm.inputs['Scale'].default_value = (1 / (_gx1 - _gx0), 1 / (_gy1 - _gy0), 1)
        L(tc.outputs['Object'], _gm.inputs['Vector'])
        _gn = N.new('ShaderNodeTexImage'); _gn.image = _gi; _gn.interpolation = 'Linear'; _gn.extension = 'EXTEND'; L(_gm.outputs[0], _gn.inputs['Vector'])
        _gs = N.new('ShaderNodeVectorMath'); _gs.operation = 'SCALE'; _gs.inputs['Scale'].default_value = 2.0; L(_gn.outputs['Color'], _gs.inputs[0])
        _gx = N.new('ShaderNodeMix'); _gx.data_type = 'RGBA'; _gx.blend_type = 'MULTIPLY'; _gx.inputs['Factor'].default_value = 1.0; L(fout_, _gx.inputs[6]); L(_gs.outputs['Vector'], _gx.inputs[7])
        fout_ = _gx.outputs[2]
    # sfondo vero DOPO far_flat: far_flat appiattiva verso un tono medio proprio i colori lontani (boschi, banlieue) che servono
    if mode == 'fields' and FAR_IMG is not None: fout_ = far_land(N, L, tc, fout_, um.outputs[2], yv, b)
    if mode == 'fields' and os.path.exists(WOODS_F): fout_ = woods_tint(N, L, tc, fout_)   # Firenze: boschi/oliveti e pendii
    if mode == 'fields' and ST.get('hill'):   # opt-in (Palermo): macchia sui versanti, roccia calcarea dove e' ripido o in alto (dal DEM)
        _H = ST['hill']
        _gp = N.new('ShaderNodeNewGeometry'); _sz = N.new('ShaderNodeSeparateXYZ'); L(_gp.outputs['Position'], _sz.inputs[0])
        _sn = N.new('ShaderNodeSeparateXYZ'); L(_gp.outputs['True Normal'], _sn.inputs[0])
        _hn = N.new('ShaderNodeTexNoise'); _hn.inputs['Scale'].default_value = 0.006; _hn.inputs['Detail'].default_value = 6; L(tc.outputs['Object'], _hn.inputs['Vector'])
        def _rg(src, a0, a1, b0=0.0, b1=1.0):
            r_ = N.new('ShaderNodeMapRange'); L(src, r_.inputs['Value']); r_.inputs['From Min'].default_value = a0; r_.inputs['From Max'].default_value = a1
            r_.inputs['To Min'].default_value = b0; r_.inputs['To Max'].default_value = b1; return r_.outputs[0]
        def _mul(a_, b_, op='MULTIPLY'):
            m_ = N.new('ShaderNodeMath'); m_.operation = op; L(a_, m_.inputs[0]); L(b_, m_.inputs[1]); return m_.outputs[0]
        def _mx(f_, a_, rgb_):
            m_ = N.new('ShaderNodeMix'); m_.data_type = 'RGBA'; L(f_, m_.inputs['Factor']); L(a_, m_.inputs[6]); m_.inputs[7].default_value = (*srgb(rgb_), 1); return m_.outputs[2]
        _z0, _z1 = _H['z0'], _H['z1']
        _maq = _mul(_rg(_sz.outputs['Z'], _z0, _z0 + 120.0), _rg(_hn.outputs['Fac'], 0.38, 0.55))
        fout_ = _mx(_maq, fout_, _H.get('maquis', '#4d5a37'))
        _steep = _mul(_rg(_sn.outputs['Z'], _H.get('n1', 0.9), _H.get('n0', 0.72), 0.0, 1.0), _rg(_sz.outputs['Z'], _z0, _z0 + 80.0))
        _high = _mul(_rg(_sz.outputs['Z'], _z1, _z1 + 250.0), _rg(_hn.outputs['Fac'], 0.4, 0.62))
        _rock = _mul(_steep, _high, 'MAXIMUM')
        fout_ = _mx(_rock, fout_, _H.get('rock', '#a39a8c'))
    L(fout_ if mode == 'fields' else um.outputs[2], b.inputs['Base Color'])
    return hazeify(m)
LAND_YEAR = []
def obj(name, bm, m, coll=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); (coll or sc.collection).objects.link(o); me.materials.append(m); return o

# ---------- edifici ----------
blds = json.load(open(f'{DATA}/buildings.json')); log('edifici', len(blds))
hist = json.load(open(f'{DATA}/hist.json')) if os.path.exists(f'{DATA}/hist.json') else []
for hb in hist: hb['old'] = True
log('predecessori storici', len(hist)); blds = blds + hist
# rilievo (DATA/dem.npz: D = spostamento verticale in metri su griglia x0, y0, cell), caricato prima degli edifici
dem_at = None
if os.path.exists(f'{DATA}/dem.npz'):
    import numpy as _np
    _dz = _np.load(f'{DATA}/dem.npz'); _D = _dz['D'].astype(_np.float64); _gx0, _gy0, _gc = float(_dz['x0']), float(_dz['y0']), float(_dz['cell'])
    def dem_at(xa, ya):
        fx = _np.clip((_np.asarray(xa) - _gx0) / _gc, 0, _D.shape[1] - 1.001); fy = _np.clip((_np.asarray(ya) - _gy0) / _gc, 0, _D.shape[0] - 1.001)
        ix = fx.astype(int); iy = fy.astype(int); tx = fx - ix; ty = fy - iy
        return (_D[iy, ix] * (1 - tx) * (1 - ty) + _D[iy, ix + 1] * tx * (1 - ty) + _D[iy + 1, ix] * (1 - tx) * ty + _D[iy + 1, ix + 1] * tx * ty)
    # ogni edificio sale RIGIDO del minimo del rilievo sotto i suoi vertici (tetto piano resta piano, mai sospeso a monte).
    # Crescita = scala in z dell'oggetto: la scala deve partire dalla base, quindi gli edifici sono raggruppati anche per
    # fascia di quota (3 m) e l'oggetto sta alla quota della fascia (errore durante la crescita < 3 m * (1 - g)).
    DEM_BAND = float(CITY.get('dem_band', 3.0))   # Parigi 29 ott: 30 m (con 3 m e 182 m di rilievo: 61.000 blocchi, 7 h di soli cambi sul pod)
    for b_ in blds:
        b_['_z'] = float(min(dem_at([p_[0] for p_ in b_['r']], [p_[1] for p_ in b_['r']])))
        b_['_band'] = DEM_BAND * math.floor(b_['_z'] / DEM_BAND)
    log('rilievo sotto gli edifici: max %.0f m' % max([b_['_z'] for b_ in blds] or [0]))
LM = json.load(open(f'{DATA}/landmarks.json')) if os.path.exists(f'{DATA}/landmarks.json') else None
if LM:   # monumenti modellati: gli edifici (veri e storici) dentro le loro impronte spariscono
    from shapely.prepared import prep as _prep
    _clr = _prep(unary_union([Polygon(r_).buffer(0) for r_ in LM['clear'] if not isinstance(r_, dict)]))
    # opt-in (Firenze, 29/12): voci di clear con 'hr' = impronte del render gia' fatto. La sequenza casuale dei colori resta quella
    # di allora (un montaggio a pezzi non sfarfalla): gli edifici '_ghost' consumano solo i colori; quelli gia' tolti allora restano tolti.
    _ref = None
    if any(isinstance(c_, dict) and 'hr' in c_ for c_ in LM['clear']):
        _ctr = [Point(sum(p_[0] for p_ in b_['r']) / len(b_['r']), sum(p_[1] for p_ in b_['r']) / len(b_['r'])) for b_ in blds]
        _od = [b_.get('d', 99999) for b_ in blds]; _ok = [not _clr.contains(q_) for q_ in _ctr]
        for c_ in [c_ for c_ in LM['clear'] if isinstance(c_, dict)]:
            for _r in c_.get('hr', [c_['r']]):
                _cp = _prep(Polygon(_r).buffer(0))
                for i_, q_ in enumerate(_ctr):
                    if _ok[i_] and _cp.contains(q_): _od[i_] = min(_od[i_], c_['y'])
            _ok = [k_ and _od[i_] > blds[i_]['y'] for i_, k_ in enumerate(_ok)]
        _ref = [(b_, _ok[i_], _od[i_]) for i_, b_ in enumerate(blds)]
    _n0 = len(blds)
    blds = [b_ for b_ in blds if not _clr.contains(Point(sum(p_[0] for p_ in b_['r']) / len(b_['r']), sum(p_[1] for p_ in b_['r']) / len(b_['r'])))]
    # clear a tempo {"r", "y"} (kit, 12 nov): gli edifici dentro restano fino all'anno del monumento (d = min(d, y)), poi via
    for c_ in [c_ for c_ in LM['clear'] if isinstance(c_, dict)]:
        _cp = _prep(Polygon(c_['r']).buffer(0))
        for b_ in blds:
            if b_['y'] < c_.get('until', 99999) and _cp.contains(Point(sum(p_[0] for p_ in b_['r']) / len(b_['r']), sum(p_[1] for p_ in b_['r']) / len(b_['r']))):
                if 'until' in c_ and c_['y'] < b_.get('d', 99999): b_['_fine'] = True   # demolito proprio a y, non col blocco di dbin anni (vuoto prima del monumento)
                b_['d'] = min(b_.get('d', 99999), c_['y'])
                b_['dfine'] = b_.get('dfine') or c_.get('fine', 0)
        if 'until' in c_:
            for b_ in blds:
                if b_.get('kit') == 'clear' and c_['y'] - 1.0 <= b_.get('d', 99999) <= c_['y']: b_['_fine'] = True
        blds = [b_ for b_ in blds if b_.get('d', 99999) > b_['y']]
    for x_, y_, a_, b_, yr_ in CITY.get('bld_clear', []):   # opt-in (Bordeaux, stadio): via dall'anno yr gli edifici che TOCCANO l'ellisse (x, y, a, b); il clear normale guarda solo il baricentro
        from shapely import affinity as _af
        el_ = _prep(_af.scale(Point(x_, y_).buffer(1.0, 64), a_, b_, origin=(x_, y_)))
        for b__ in blds:
            if el_.intersects(Polygon(b__['r'])): b__['d'] = min(b__.get('d', 99999), yr_)
        blds = [b__ for b__ in blds if b__.get('d', 99999) > b__['y']]
    log('monumenti:', len(LM['parts']), 'parti; tolti', _n0 - len(blds), 'edifici nelle impronte')
    if _ref:
        _kept = {id(b_) for b_ in blds}; blds = []; _ng = 0
        for b_, ok_, od_ in _ref:
            if not ok_: continue   # gia' tolto nel render di riferimento: resta tolto, non consuma colori
            b_['_od'] = od_
            if id(b_) not in _kept: b_['_ghost'] = True; _ng += 1
            blds.append(b_)
        log('colori di riferimento: fantasmi', _ng)
if '--crop' in a:   # prove locali con poca memoria: solo gli edifici dentro un rettangolo (metri)
    cx0, cy0, cx1, cy1 = map(float, opt('--crop', 4)); blds = [b_ for b_ in blds if cx0 < b_['r'][0][0] < cx1 and cy0 < b_['r'][0][1] < cy1]
    hist = [h_ for h_ in hist if cx0 < h_['r'][0][0] < cx1 and cy0 < h_['r'][0][1] < cy1]; log('ritaglio', len(blds))
OLDROOF = ST.get('old_roof', ['#7a4a35', '#6b4a3a', '#8a5a40', '#5e4636', '#94664a'])
rnd = random.Random(3)
LOW = ST.get('low') or ['#9a3f2e', '#8c4632', '#a8553b', '#7d3b2c', '#b5654a', '#6b4434', '#c79f74', '#d8c7a4', '#a04a38', '#8a5236']
MID = ST.get('mid') or ['#d6c3a0', '#c9a77e', '#b5876a', '#e0d2b5', '#a9604a', '#bfae8c', '#cdb48c']
GLASS = ST.get('glass') or ['#4f7fa8', '#5c89b0', '#3f6d93', '#6f98b8', '#4a7798', '#7fa6c2']
ROOF = ST.get('roof') or ['#6b6862', '#8a8478', '#5a5752', '#9c968a', '#6f7a5e', '#b3aca0', '#7d6f62']
BIN = float(opt('--bin', 1, str(CITY.get('bin', 4))))   # Roma: 10 (2.800 anni: con 4 troppi blocchi)
FINE_D = float(CITY.get('dbin_fine', 0.02))   # anni: larghezza del blocco di demolizione per gli oggetti 'dfine'
DBIN = float(CITY.get('dbin', BIN))   # demolizioni a gruppi di DBIN anni (Parigi: 8): meno oggetti che cambiano
CHUNKS = []; polys = []; polys_y = []
def add_bld(bm, col, vyear, vdie, b):
    ring = [tuple(p) for p in b['r']]
    try: poly = Polygon(ring)
    except Exception: return
    if not poly.is_valid or poly.area < 6: return
    if not poly.exterior.is_ccw: ring = ring[::-1]
    old = b.get('old', False)
    if not old: polys.append(poly); polys_y.append(b['y'])
    h = max(3.0, b['h']); y = b['y']; dd = b.get('d', 99999)
    TC = CITY.get('tall_core')   # opt-in (Genova 23/12): case alte nel centro storico solo dall'anno TC['from'] (mai nell'antichita'); altezza deterministica
    if TC and y >= TC['from'] and not b.get('lm') and h < TC['h'][0] and math.hypot(ring[0][0] - TC['x'], ring[0][1] - TC['y']) < TC['r']:
        h = TC['h'][0] + (TC['h'][1] - TC['h'][0]) * ((abs(ring[0][0]) * 7.31 + abs(ring[0][1]) * 3.17) % 1.0)
    ys = b.get('y_orig', y)   # ys: anno d'origine per lo stile (NYC: water_fix ritarda/ritira edifici in acqua senza cambiare il loro colore)
    gl = h > ST.get('glass_h', 90) and ys > 1955 and poly.area > ST.get('glass_min_area', 0)   # ciminiere e antenne: niente vetro
    pal = GLASS if gl else MID if h > 35 else LOW
    rpal = ROOF
    if ST.get('era_split'):   # stile leggibile: prima dell'anno di taglio muri caldi e tetti in coppi, dopo muri chiari e tetti grigi
        es = ST['era_split']; old_ = ys < es
        if b.get('lm'): pal, rpal = [b['wall']], [b['roof']]
        elif gl: rpal = ST.get('roof_new', ROOF)
        elif old_: pal, rpal = ST['wall_old'], ST['roof_old']
        else: pal, rpal = (ST.get('wall_anc', ST['wall_new']) if b.get('k') == 'anc' else ST['wall_new']), ST['roof_new']
        if ST.get('wall_eras') and not old_ and not gl and not b.get('lm'):   # city.look.building_palette: muri per epoca [[anno_max, tavolozza], ...]
            for _ym, _pl in ST['wall_eras']:
                if ys < _ym: pal = _pl; break
        if ST.get('wall_tall') and h > ST.get('tall_h', 35) and not gl and not b.get('lm'): pal, rpal = ST['wall_tall'], ST.get('roof_tall', rpal)   # torri del centro: grigio/vetro
    if ST.get('roof_rf') and not gl and not b.get('lm') and not old:
        # Parigi (prova mansarde 29 ott): coppi rossi dove la BDNB dice zinco/ardesia. Colore del tetto dal materiale vero
        # (rf: z zinco/ardesia, t tegole, b terrazza); senza dato: zinco nel centro (raggio roof_rf_core), tavolozza normale fuori
        _rf = b.get('rf') or ('z' if (ring[0][0] ** 2 + ring[0][1] ** 2) < ST.get('roof_rf_core', 4500) ** 2 else None)
        if _rf in ST['roof_rf']: rpal = ST['roof_rf'][_rf]
    if b.get('ind') and ST.get('roof_ind') and not gl and not b.get('lm'): pal, rpal = ST.get('wall_ind', pal), ST['roof_ind']   # capannoni/magazzini (hist_kit water_clip.industrial): tetti in lamiera/ardesia, muri mattone-tan
    if ST.get('roof_anc') and not gl and not b.get('lm') and ys < ST.get('anc_until', 600): rpal = ST['roof_anc']   # opt-in (Genova): coppi nell'antichita', poi la tavolozza normale
    wc = srgb(rnd.choice(pal)); rc = srgb(rnd.choice(rpal)); wa = 0.5 if gl else 1.0
    # tetti misti (opt-in style.roof_mix, Siviglia 23/12): terrazze piane (azoteas) fra le tegole, quota diversa per isolato, cortili. Caso deterministico
    # sulla posizione (non usa rnd): senza la chiave nulla cambia.
    RMX = ST.get('roof_mix'); patio_ = None; flat_ = False
    long_ = bool(RMX) and poly.length > 500 and poly.area / poly.length < 6   # nastro lungo e sottile = tratto di mura nel Catasto: color pietra, non casa
    if long_: wc = srgb(RMX.get('wall_long', '#c9a06c')); rc = wc; wa = 0.05   # niente finestre sulle mura
    if RMX and not long_ and not gl and not b.get('lm') and not b.get('ind'):
        cx_, cy_ = ring[0]; cell_ = float(RMX.get('cell', 90))
        cr_ = random.Random(int(cx_ // cell_) * 73856093 ^ int(cy_ // cell_) * 19349663)   # isolato
        br_ = random.Random(int(round(cx_ * 10)) * 83492791 ^ int(round(cy_ * 10)) * 2654435761)   # edificio
        share_ = RMX.get('flat_old', 0.4) if ys < ST.get('era_split', 1900) else RMX.get('flat_new', 0.8)
        share_ = min(0.97, max(0.0, share_ + cr_.uniform(-1, 1) * RMX.get('spread', 0.3)))
        flat_ = br_.random() < share_
        if flat_: rc = srgb(br_.choice(RMX['flat']))
        k_ = 1.0 + cr_.uniform(-1, 1) * RMX.get('shade', 0.1) + br_.uniform(-1, 1) * RMX.get('shade', 0.1) * 0.5
        rc = tuple(min(1.0, c_ * k_) for c_ in rc)
        if poly.area > RMX.get('patio_min', 110) and br_.random() < RMX.get('patio', 0.0):   # cortile (patio) come rientro scuro/verde sul tetto
            q_ = poly.representative_point(); f_ = RMX.get('patio_size', 0.32); h_ = math.sqrt(poly.area) * f_ / 2
            sq_ = Polygon([(q_.x - h_, q_.y - h_), (q_.x + h_, q_.y - h_), (q_.x + h_, q_.y + h_), (q_.x - h_, q_.y + h_)])
            if poly.contains(sq_): patio_ = (list(sq_.exterior.coords)[:4], srgb(br_.choice(RMX['patio_col'])))
    if ys < ST.get('no_windows_before', -99999): wa = 0.05   # Roma: case antiche e medievali senza finestre (stile Latos)
    z0_ = b.get('_z', 0.0) - b.get('_band', 0.0)   # quota del suolo rispetto alla fascia dell'oggetto (rilievo)
    vb = [bm.verts.new((x, yy, z0_ - (1.0 if dem_at else 0.0))) for x, yy in ring]   # con rilievo: muri 1 m sotto il suolo (pendii)
    pitched = (old and ys < 1840) or (ST.get('pitched_until') and ys < ST['pitched_until'] and poly.area < ST.get('pitched_max_area', 600) and not b.get('lm'))
    if flat_ or long_: pitched = False
    # mansarda (Parigi, style.mansard): tetto in zinco/ardesia (rf='z' dalla BDNB): muri fino a h - mh, poi falda ripida rientrata
    if ST.get('mansard') and (b.get('rf') == 'z' or (ST.get('roof_rf') and not b.get('rf') and ys < 1930 and (ring[0][0] ** 2 + ring[0][1] ** 2) < ST.get('roof_rf_core', 4500) ** 2)) and not pitched and not gl and h > 11 and poly.area > 40 and len(ring) <= 40:
        mh = min(5.5, 0.32 * h); ins = min(2.2, math.sqrt(poly.area) * 0.12); n_ = len(ring); inner = []
        for i in range(n_):
            (xa, ya_), (xb, yb), (xc, yc) = ring[i - 1], ring[i], ring[(i + 1) % n_]
            e1 = (xb - xa, yb - ya_); e2 = (xc - xb, yc - yb); l1 = math.hypot(*e1) or 1e-6; l2 = math.hypot(*e2) or 1e-6
            n1 = (-e1[1] / l1, e1[0] / l1); n2 = (-e2[1] / l2, e2[0] / l2)   # normali interne (anello antiorario)
            bx_, by_ = n1[0] + n2[0], n1[1] + n2[1]; bl = math.hypot(bx_, by_)
            if bl < 1e-3: bx_, by_, bl = n1[0], n1[1], 1.0
            k_ = ins / max(0.35, (bx_ * n1[0] + by_ * n1[1]) / bl)
            inner.append((xb + bx_ / bl * min(k_, 3 * ins), yb + by_ / bl * min(k_, 3 * ins)))
        ip = Polygon(inner)
        if ip.is_valid and ip.area > 0.25 * poly.area:
            vm = [bm.verts.new((x, yy, z0_ + h - mh)) for x, yy in ring]
            vt = [bm.verts.new((x, yy, z0_ + h)) for x, yy in inner]; h = h + z0_
            vyear += [y] * (3 * n_); vdie += [dd] * (3 * n_)
            rcm = srgb(rnd.choice(ST.get('mansard_roof', ['#7d848d', '#8a9099', '#6f767f', '#959ba2'])))
            try:
                f = bm.faces.new(vt)
                for l in f.loops: l[col] = (*rcm, 0.0)
            except ValueError: pass
            for i in range(n_):
                j = (i + 1) % n_
                for quad, cc_ in (((vb[i], vb[j], vm[j], vm[i]), (*wc, wa)), ((vm[i], vm[j], vt[j], vt[i]), (*rcm, 0.0))):
                    try:
                        f = bm.faces.new(quad)
                        for l in f.loops: l[col] = cc_
                    except ValueError: pass
            return
    vt = [bm.verts.new((x, yy, z0_ + h)) for x, yy in ring]; h = h + z0_
    vyear += [y] * (2 * len(ring)); vdie += [dd] * (2 * len(ring))
    if patio_ and not pitched:
        pv_ = [bm.verts.new((x, yy, h + 0.15)) for x, yy in patio_[0]]; vyear += [y] * 4; vdie += [dd] * 4
        f = bm.faces.new(pv_)
        for l in f.loops: l[col] = (*patio_[1], 0.0)
    if pitched:   # case antiche: tetto a falde (piramide sul centroide)
        rc2 = srgb(rnd.choice(ST['roof_anc'] if (ST.get('roof_anc') and ys < ST.get('anc_until', 600)) else ST['roof_old'] if ST.get('era_split') else OLDROOF)); cx, cy = poly.centroid.x, poly.centroid.y
        ap = bm.verts.new((cx, cy, h + min(6.0, math.sqrt(poly.area) * 0.45))); vyear.append(y); vdie.append(dd)
        for i in range(len(ring)):
            try:
                f = bm.faces.new((vt[i], vt[(i + 1) % len(ring)], ap))
                for l in f.loops: l[col] = (*rc2, 0.0)
            except ValueError: pass
    else:
        try:
            f = bm.faces.new(vt)
            for l in f.loops: l[col] = (*rc, 0.0)
        except ValueError: pass
    for i in range(len(ring)):
        j = (i + 1) % len(ring)
        try:
            f = bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
            for l in f.loops: l[col] = (*wc, wa)
        except ValueError: pass
CM = city_mat(); ZBASE = {}
def ckey(b_, orig=False):
    # 'y1': cantiere lungo (es. Plaza de Espana 1914-1929): blocco a parte, cresce da y a y1 invece che nella durata standard
    # orig=True: chiave dell'edificio PRIMA di water_fix (NYC): serve solo a tenere l'ordine di costruzione (e quindi la sequenza di rnd) identico
    dd_ = b_.get('d', 99999); y1_ = b_.get('y1', 0); y_ = b_['y']
    if orig and '_od' in b_: dd_ = b_['_od']
    if orig and b_.get('yb_water'):
        y_ = b_['y_orig']
        if 'd_orig' in b_: dd_ = b_['d_orig'] if b_['d_orig'] is not None else 99999
    w_ = FINE_D if b_.get('dfine') or (b_.get('_fine') and not orig) else DBIN   # dfine (kit, fuochi 'destroy'): demolizione in blocchi stretti, il blocco scala da d0 (con dbin 50 spariva dal 1900)
    return (int(y_) if y1_ else int(y_ // BIN), (dd_ // w_) * w_ if dd_ < 9000 else 99999, int(round(b_.get('_band', 0.0))), int(y1_), w_)
blds.sort(key=lambda b_: ckey(b_, True))
cur = None; nv = 0; MODC = {}   # MODC: edifici spostati da water_fix, in blocchi propri col loro anno vero; gli altri blocchi restano come prima
def flush(cur):
    k_, bm_, col_, vy_, vd_ = cur
    if not len(bm_.faces): bm_.free(); return 0
    o_ = obj(f'city_{k_[0]}_{k_[1]}_{k_[2]}_{k_[3]}', bm_, CM); m_ = o_.data; m_.color_attributes.active_color_name = 'col'
    o_.location.z = float(k_[2]); ZBASE[o_.name] = float(k_[2])   # fascia di quota: la scala in z parte da qui
    m_.attributes.new('yb', 'FLOAT', 'POINT').data.foreach_set('value', vy_); m_.attributes.new('yd', 'FLOAT', 'POINT').data.foreach_set('value', vd_)
    CHUNKS.append({'obj': o_, 'b0': k_[0] if k_[3] else k_[0] * BIN, 'b1': (k_[0] + 1) * BIN, 'span': (k_[3] - k_[0]) if k_[3] else None, 'd0': (k_[1] if k_[1] != 99999 else None), 'd1': ((k_[1] + k_[4]) if k_[1] != 99999 else None)})
    return len(m_.vertices)
_trash = bmesh.new(); _tcol = _trash.loops.layers.color.new('col')
for b in blds:
    if b.get('_ghost'):   # tolto oggi, c'era nel render di riferimento: consuma i colori e basta
        _np0 = len(polys); add_bld(_trash, _tcol, [], [], b); del polys[_np0:]; del polys_y[_np0:]; continue
    k_ = ckey(b)
    if b.get('yb_water') or b.get('_fine') or ('_od' in b and b['_od'] != b.get('d', 99999)):
        if k_ not in MODC: _bm = bmesh.new(); MODC[k_] = (k_, _bm, _bm.loops.layers.color.new('col'), [], [])
        add_bld(MODC[k_][1], MODC[k_][2], MODC[k_][3], MODC[k_][4], b); continue
    if cur is None or cur[0] != k_:
        if cur: nv += flush(cur)
        bm_ = bmesh.new(); cur = (k_, bm_, bm_.loops.layers.color.new('col'), [], [])
    add_bld(cur[1], cur[2], cur[3], cur[4], b)
if cur: nv += flush(cur)
for _c in MODC.values(): nv += flush(_c)
_trash.free(); blds = [b_ for b_ in blds if not b_.get('_ghost')]
log('città in', len(CHUNKS), 'blocchi per anno,', nv, 'vertici')

# ---------- crescita: Geometry Nodes ----------
ng = bpy.data.node_groups.new('grow', 'GeometryNodeTree')
ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
N = ng.nodes; L = ng.links.new
gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
yr = N.new('ShaderNodeValue'); yr.name = 'YEAR'
na = N.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = 'yb'
def M(op, x=None, yv=None):
    n = N.new('ShaderNodeMath'); n.operation = op
    if x is not None: n.inputs[1].default_value = x
    if yv is not None: n.inputs[2].default_value = yv
    return n
sub = M('SUBTRACT'); L(yr.outputs[0], sub.inputs[0]); L(na.outputs['Attribute'], sub.inputs[1])
DUR = N.new('ShaderNodeValue'); DUR.name = 'DUR'; DUR.outputs[0].default_value = 8.0
div = M('DIVIDE'); L(sub.outputs[0], div.inputs[0]); L(DUR.outputs[0], div.inputs[1])
cl = N.new('ShaderNodeClamp'); L(div.outputs[0], cl.inputs['Value'])
# g + 0.18*sin(pi*g): piccolo rimbalzo sopra l'altezza finale a metà crescita
mpi = M('MULTIPLY', math.pi); L(cl.outputs[0], mpi.inputs[0]); sn = M('SINE'); L(mpi.outputs[0], sn.inputs[0])
k = M('MULTIPLY', 0.18); L(sn.outputs[0], k.inputs[0]); g = M('ADD'); L(cl.outputs[0], g.inputs[0]); L(k.outputs[0], g.inputs[1])
nd = N.new('GeometryNodeInputNamedAttribute'); nd.data_type = 'FLOAT'; nd.inputs['Name'].default_value = 'yd'
sd = M('SUBTRACT'); L(yr.outputs[0], sd.inputs[0]); L(nd.outputs['Attribute'], sd.inputs[1])
dv = M('DIVIDE'); L(sd.outputs[0], dv.inputs[0]); L(DUR.outputs[0], dv.inputs[1]); dc = N.new('ShaderNodeClamp'); L(dv.outputs[0], dc.inputs['Value'])
keep = M('SUBTRACT'); keep.inputs[0].default_value = 1.0; L(dc.outputs[0], keep.inputs[1])
g2 = M('MULTIPLY'); L(g.outputs[0], g2.inputs[0]); L(keep.outputs[0], g2.inputs[1]); g = g2
alive = M('MULTIPLY'); L(cl.outputs[0], alive.inputs[0]); L(keep.outputs[0], alive.inputs[1])
pos = N.new('GeometryNodeInputPosition'); sep = N.new('ShaderNodeSeparateXYZ'); L(pos.outputs[0], sep.inputs[0])
mz = M('MULTIPLY'); L(sep.outputs['Z'], mz.inputs[0]); L(g.outputs[0], mz.inputs[1])
cmb = N.new('ShaderNodeCombineXYZ'); L(sep.outputs['X'], cmb.inputs['X']); L(sep.outputs['Y'], cmb.inputs['Y']); L(mz.outputs[0], cmb.inputs['Z'])
sp = N.new('GeometryNodeSetPosition'); L(gi.outputs[0], sp.inputs['Geometry']); L(cmb.outputs[0], sp.inputs['Position'])
lt = M('LESS_THAN', 0.002); L(alive.outputs[0], lt.inputs[0])
dg = N.new('GeometryNodeDeleteGeometry'); dg.domain = 'POINT'; L(sp.outputs[0], dg.inputs['Geometry']); L(lt.outputs[0], dg.inputs['Selection'])
L(dg.outputs[0], go.inputs[0])
# crescita: ogni blocco (stesso anno di nascita e di demolizione) sale scalando l'oggetto in altezza: Cycles riusa la geometria

# anno per fotogramma: lento all'inizio, veloce nel Novecento (curva morbida)
SCHED = json.load(open(opt('--schedule'))) if opt('--schedule') else None
def _lerp(v, pts):
    if v <= pts[0][0]: return pts[0][1]
    for (a_, ya), (b_, yb_) in zip(pts, pts[1:]):
        if v <= b_: return ya + (yb_ - ya) * (v - a_) / (b_ - a_)
    return pts[-1][1]
def year_at(f):
    if SCHED: return _lerp((f - 1) / FPS, SCHED['years'])
    t = (f - F0) / max(1, F1 - F0); return Y0 + (Y1 - Y0) * (t ** 0.8)
if '--year' in a:   # copertine: anno fisso per tutti i fotogrammi (con --cam e --only)
    _YFIX = float(opt('--year')); year_at = lambda f: _YFIX
YEAR_NODES = []
def key_years():
    return
    for nd_ in YEAR_NODES:
        if nd_.outputs[0].is_property_set('default_value') and getattr(nd_, '_keyed', False): continue
        for f in list(range(F0, F1 + 1, 4)) + [F1]:
            nd_.outputs[0].default_value = year_at(f); nd_.outputs[0].keyframe_insert('default_value', frame=f)
key_years()
# durata della crescita in anni = ~0.6 s di video al ritmo corrente (lento negli anni lenti, veloce nei rapidi)
json.dump({str(f): year_at(f) for f in range(F0, F1 + 1)}, open(f'{OUT}/years.json', 'w'))


# oggetti statici divisi per anno: compaiono ('appear') o spariscono ('vanish') con hide_render a chiave (niente ricalcolo per fotogramma)
VIS = []
def chunked(name, items, z, m, kind, binw=3.0):
    groups = {}
    for ring, yv in items: groups.setdefault(int(yv // binw) if yv < 9000 else 99999, []).append(ring)
    objs = []
    # opt-in SCHED['road_jitter'] (Short Valencia, 23 dic): i nastri delle strade si sovrappongono alla stessa quota e Cycles li rende
    # a spicchi neri; una quota leggermente diversa per nastro (max 8 cm, binari sopra, sotto le lastre a 0,19 m) li toglie. Senza il flag nulla cambia.
    jit_ = bool((SCHED or {}).get('road_jitter') or CITY.get('road_jitter')) and name.split('_')[0] in ('streets', 'rails')
    n_ = 0
    for k_, rings in sorted(groups.items()):
        bm_ = bmesh.new()
        for r_ in rings:
            n_ += 1; zz = z + ((0.065 + (n_ % 10) * 0.001) if name.startswith('rails') else (n_ % 31) * 0.002) if jit_ else z
            try: bm_.faces.new([bm_.verts.new((x, y, zz)) for x, y in r_])
            except ValueError: pass
        if not len(bm_.faces): bm_.free(); continue
        bmesh.ops.triangulate(bm_, faces=bm_.faces)
        bm_.normal_update(); _down = [f_ for f_ in bm_.faces if f_.normal.z < 0]   # anelli in senso orario: normale verso il basso = macchia nera
        if _down: bmesh.ops.reverse_faces(bm_, faces=_down)
        o_ = obj(f'{name}_{k_}', bm_, m); objs.append(o_)
        VIS.append((o_, kind, k_ * binw if k_ != 99999 else 99999))
    return objs
if os.path.exists(f'{DATA}/far.png') and CITY.get('far'):
    FAR_IMG = bpy.data.images.load(f'{DATA}/far.png'); FAR_IMG.colorspace_settings.name = 'Non-Color'
    FAR_BOX = json.load(open(f'{DATA}/far.json'))['box']; log('sfondo lontano vero', FAR_IMG.size[:], FAR_BOX)
# ---------- terra e acqua ----------
land = json.load(open(f'{DATA}/land.json')) if os.path.exists(f'{DATA}/land.json') else []
if land: lgeom = unary_union([(Polygon(r['ext'], r.get('holes', [])) if isinstance(r, dict) else Polygon(r)).buffer(0) for r in land if len(r) >= 1]).buffer(CITY.get('land_close', 45), join_style=2).buffer(-CITY.get('land_close', 45), join_style=2)   # chiude le fessure tra contee (Copenaghen: 1 m, i canali sono stretti)
else: lgeom = unary_union([p.buffer(75, join_style=2) for p in polys]).buffer(-62, join_style=2)
RECLAIM = json.load(open(f'{DATA}/reclaim.json')) if os.path.exists(f'{DATA}/reclaim.json') else []
_rec_items = []
for rc_ in RECLAIM:
    q_ = lgeom.intersection(Polygon(rc_['r']).buffer(0))
    if q_.is_empty: continue
    lgeom = lgeom.difference(Polygon(rc_['r']).buffer(0))
    for g_ in (q_.geoms if hasattr(q_, 'geoms') else [q_]):
        if isinstance(g_, Polygon) and g_.area > 50: _rec_items.append((list(g_.simplify(2).exterior.coords)[:-1], rc_['y']))
# terra a fasi (DATA/landphases.json [{"r", "from", "to", "c": field|urban|park}]): lastra di terra visibile solo negli anni
# [from, to); fuori dalla finestra si vede l'acqua sotto. Serve dove l'acqua va e viene (Siviglia: Tablada 1926, Chapina 1950-92)
_PH = json.load(open(f'{DATA}/landphases.json')) if os.path.exists(f'{DATA}/landphases.json') else []
_PH = _PH + list((SCHED or {}).get('landphases_extra', []))   # opt-in (Short Valencia): toppe di terreno solo per questa regia (specchi d'acqua che all'anno mostrato non esistono ancora)
_ph_items = {}; _ph_cut = []
for ph_ in _PH:
    q_ = Polygon(ph_['r']).buffer(0)
    if q_.is_empty: continue
    _ph_cut.append(q_)
    for g_ in (q_.geoms if hasattr(q_, 'geoms') else [q_]):
        if isinstance(g_, Polygon) and g_.area > 50:
            _ph_items.setdefault((ph_['from'], ph_['to'], ph_.get('c', 'field')), []).append(list(g_.buffer(1.5, join_style=2).exterior.coords)[:-1])   # 1,5 m oltre il buco nella terra: niente crepe da cui si vede l'acqua sotto
if _ph_cut:   # un solo taglio (Parigi: centinaia di zone a fasi, i tagli in serie rendevano la terra invalida)
    from shapely.validation import make_valid as _mv
    cut_ = unary_union(_ph_cut)
    if CITY.get('phase_seam'):   # opt-in (San Francisco): niente fili di terra fra un lotto e l'altro della colmata (sembravano vie fantasma nella baia)
        s_ = float(CITY['phase_seam']); cut_ = cut_.buffer(s_, join_style=2).buffer(-s_ + 0.5, join_style=2)
    lgeom = _mv(lgeom.difference(cut_))
    if CITY.get('phase_seam'): lgeom = unary_union([g_ for g_ in getattr(lgeom, 'geoms', [lgeom]) if g_.geom_type == 'Polygon' and g_.area > 3000 or g_.geom_type == 'MultiPolygon'])
    lgeom = unary_union([g_ for g_ in getattr(lgeom, 'geoms', [lgeom]) if g_.geom_type in ('Polygon', 'MultiPolygon')])
# opt-in (Venezia): DATA/emerge.json {"area": [{"ext", "holes"}], "tiles": [[ring, from, to, c]]}: isole che emergono dalla laguna
EM = json.load(open(f'{DATA}/emerge.json')) if os.path.exists(f'{DATA}/emerge.json') else None
EM_AREA = None
if EM:
    EM_AREA = unary_union([Polygon(r_['ext'], r_['holes']).buffer(0) for r_ in EM['area']])
    lgeom = lgeom.difference(EM_AREA).buffer(0)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    urban_year = __import__(CITY['hist']).urban_year
except Exception as e_: urban_year = None; print('[build] storia non disponibile:', e_, flush=True)
# immagine delle distanze per il paesaggio (fields_style natural): R = distanza dal fiume del 1248, G = dalle mura (0-3 km)
if CITY.get('fields_style') == 'natural':
    import numpy as _zn
    from scipy import ndimage as _znd
    from shapely import contains_xy as _zcxy
    ZONE_BOX = tuple(CITY['core_box']); _zc = 40.0
    _zx = _zn.arange(ZONE_BOX[0], ZONE_BOX[2], _zc); _zy = _zn.arange(ZONE_BOX[1], ZONE_BOX[3], _zc); _gx, _gy = _zn.meshgrid(_zx, _zy)
    _zl48 = unary_union([lgeom] + [Polygon(ph_['r']).buffer(0) for ph_ in _PH if ph_['from'] <= 1248 < ph_['to']]) if _PH else lgeom
    _zwet = ~_zcxy(_zl48, _gx, _gy)
    _zr = _znd.distance_transform_edt(~_zwet) * _zc
    try: _zwp = __import__(CITY['hist']).WALL_P; _zg = _znd.distance_transform_edt(~_zcxy(_zwp, _gx, _gy)) * _zc
    except Exception: _zg = _zn.full(_gx.shape, 3000.0)
    _zpx = _zn.zeros((_gx.shape[0], _gx.shape[1], 4), dtype=_zn.float32); _zpx[..., 0] = _zn.clip(_zr / 3000, 0, 1); _zpx[..., 1] = _zn.clip(_zg / 3000, 0, 1); _zpx[..., 3] = 1
    ZONE_IMG = bpy.data.images.new('zones', _gx.shape[1], _gx.shape[0], float_buffer=True); ZONE_IMG.colorspace_settings.name = 'Non-Color'
    ZONE_IMG.pixels.foreach_set(_zpx.ravel()); ZONE_IMG.pack()
    log('zone del paesaggio:', _gx.shape[1], 'x', _gx.shape[0], 'celle da 40 m')
from shapely.prepared import prep
# terra a celle di 120 m: ogni cella sa da che anno e' citta' (prima e' campagna verde, poi asfalto)
BOR = None
if os.path.exists(f'{DATA}/boroughs.json'):
    _bj = json.load(open(f'{DATA}/boroughs.json')); BOR = prep(unary_union([Polygon(r).buffer(0) for v in _bj.values() for r in v]).buffer(30))
def nj_year(x, y):
    # fuori dai confini della citta' (per NYC: New Jersey): urbanizzazione per distanza dai centri di 'outer' nella config
    o_ = CITY['outer']; la = CITY['lat0'] + y / 110540; lo = CITY['lon0'] + x / (math.cos(math.radians(CITY['lat0'])) * 111320)
    d = min(math.hypot((la - c_[0]) * 111.0, (lo - c_[1]) * 111.32 * math.cos(math.radians(c_[0]))) for c_ in o_['centers'])
    pts = o_['curve']
    for (a_, ya), (b_, yb) in zip(pts, pts[1:]):
        if d <= b_: return ya + (yb - ya) * (d - a_) / (b_ - a_)
    return o_['max']
pl = prep(lgeom); bm = bmesh.new(); uyl = []
bmm = bmesh.new(); muy = []
try:
    _shore = lgeom.boundary.buffer(170) if CITY.get('marsh', True) else None; _shp = prep(_shore) if _shore is not None else None   # marsh=false: niente fascia di palude sulle rive (Rotterdam: sembrava lastricato)
except Exception: _shore = None
from shapely.geometry import box as sbox
core = sbox(*CITY['core_box'])          # zona citta': celle fini; fuori celle grandi (campagna lontana)
def cells(bounds, CELL, skip_core):
    x0, y0, x1, y1 = bounds; yy = y0
    while yy < y1:
        xx = x0
        while xx < x1:
            c = sbox(xx, yy, xx + CELL, yy + CELL)
            if skip_core and c.intersects(core): c = c.difference(core)   # niente sovrapposizioni con le celle fini (era una riga scura)
            if not skip_core: c = c.intersection(core)   # l'ultima fila di celle fini sbordava oltre core_box (lato non multiplo di 120 m): riga scura (Siviglia, y 8000-8080)
            if not c.is_empty and c.area > 1 and pl.intersects(c):
                q = c if pl.contains(c) else lgeom.intersection(c)
                uy = urban_year(xx + CELL / 2, yy + CELL / 2) if (urban_year and hist) else 0
                if CELLMIN is not None and CELL < 500:   # terreno urbano dal primo edificio vero della cella (niente quadretti vuoti)
                    uy = CELLMIN.get((int((xx - core.bounds[0]) // CELL), int((yy - core.bounds[1]) // CELL)), 9999)
                if BOR and not BOR.intersects(c): uy = nj_year(xx + CELL / 2, yy + CELL / 2)
                for g_ in (q.geoms if hasattr(q, 'geoms') else [q]):
                    if isinstance(g_, Polygon) and g_.area > 1:
                        try: bm.faces.new([bm.verts.new((x, y, 0)) for x, y in list(g_.exterior.coords)[:-1]]); uyl.append(uy)
                        except ValueError: pass
                if CELL < 500 and _shore is not None and _shp.intersects(c) and uy < 9000:
                    mq = q.intersection(_shore)
                    for g_ in (mq.geoms if hasattr(mq, 'geoms') else [mq]):
                        if isinstance(g_, Polygon) and g_.area > 50:
                            try:
                                vs_ = [bmm.verts.new((x, y, 0.08)) for x, y in list(g_.exterior.coords)[:-1]]; bmm.faces.new(vs_); muy.extend([uy] * len(vs_))
                            except ValueError: pass
            xx += CELL
        yy += CELL
CELLMIN = None
if CITY.get('land_from_buildings'):
    CELLMIN = {}
    for b_ in blds:
        x_ = sum(p_[0] for p_ in b_['r']) / len(b_['r']); y_ = sum(p_[1] for p_ in b_['r']) / len(b_['r'])
        k_ = (int((x_ - core.bounds[0]) // 120.0), int((y_ - core.bounds[1]) // 120.0))
        if b_['y'] < CELLMIN.get(k_, 99999): CELLMIN[k_] = b_['y'] - 2
cells(core.bounds, 120.0, False)
cells(lgeom.bounds, 1500.0, True)
UG_FOOT = CITY.get('urban_ground') == 'footprints'
_uyl_forest = list(uyl)   # Roma: i boschi spariscono dove arriva la citta' anche con il suolo dalle impronte
if UG_FOOT: uyl = [99999] * len(uyl)   # le celle restano sempre campi: il suolo urbano lo fanno le impronte (sotto)
MARSH = None
if len(bmm.faces):
    mm_ = bpy.data.materials.new('marsh'); mm_.use_nodes = True; mn = mm_.node_tree.nodes; ml = mm_.node_tree.links.new; mb = mn['Principled BSDF']
    mtc = mn.new('ShaderNodeTexCoord'); mv = mn.new('ShaderNodeTexVoronoi'); mv.feature = 'DISTANCE_TO_EDGE'; mv.inputs['Scale'].default_value = 0.03; ml(mtc.outputs['Object'], mv.inputs['Vector'])
    mr = mn.new('ShaderNodeMapRange'); ml(mv.outputs['Distance'], mr.inputs['Value']); mr.inputs['From Min'].default_value = 0.02; mr.inputs['From Max'].default_value = 0.06
    mmx = mn.new('ShaderNodeMix'); mmx.data_type = 'RGBA'; ml(mr.outputs[0], mmx.inputs['Factor']); mmx.inputs[6].default_value = (*srgb('#2a3a3c'), 1); mmx.inputs[7].default_value = (*srgb('#7d8452'), 1)
    ml(mmx.outputs[2], mb.inputs['Base Color']); mb.inputs['Roughness'].default_value = 0.6
    _mt = obj('marsh_tmp', bmm, hazeify(mm_)); _mv = _mt.data.vertices
    _mit = []; _vi = 0
    for p_ in _mt.data.polygons: _mit.append(([tuple(_mv[i].co[:2]) for i in p_.vertices], muy[p_.vertices[0]]))
    MARSH = chunked('marsh', _mit, 0.08, _mt.data.materials[0], 'vanish'); bpy.data.objects.remove(_mt, do_unlink=True)
else: bmm.free()
lo_ = obj('land_tmp', bm, land_mat())
_lit = [([tuple(lo_.data.vertices[i].co[:2]) for i in p_.vertices], u_) for p_, u_ in zip(lo_.data.polygons, uyl)]
LAND_F = chunked('land_f', _lit, 0.0, land_mat('fields'), 'vanish')
# con il suolo dalle impronte le celle non diventano mai citta': la copia urbana sarebbe sempre nascosta (memoria doppia)
LAND_U = [] if UG_FOOT else chunked('land_u', _lit, 0.0, land_mat('urban'), 'appear')
log('terra in', len(LAND_F) + len(LAND_U), 'blocchi')
if UG_FOOT:
    # suolo urbano che segue la forma vera della citta': fascia di ~20 m attorno agli edifici, unita per decennio
    # (al posto dei quadrati da 120 m che comparivano interi: effetto "Minecraft"). Triangolazione vincolata: cortili e buchi restano.
    import shapely as _sh
    from collections import defaultdict as _dd
    _UGR, _UGC = CITY.get('urban_buffer', 18.0), CITY.get('urban_close', 22.0)
    _grp = _dd(list)
    for b_ in blds:
        if CITY.get('urban_ground_skip_hist') and b_.get('old'): continue   # Roma: la citta' antica sparisce, il suo suolo restava come macchie nei campi
        try: q_ = Polygon(b_['r'])
        except Exception: continue
        if q_.area < 8: continue
        # Parigi 29 ott: le case sparse dei villaggi prima del 1800 con 18 m di alone facevano chiazze grigie nei campi
        _r_ = CITY.get('urban_buffer_old', _UGR) if b_['y'] < CITY.get('urban_old_until', 0) else _UGR
        _grp[int(b_['y'] // 10 * 10)].append(q_.buffer(_r_, quad_segs=2))
    _land_all = unary_union([lgeom] + [Polygon(ph_['r']).buffer(0) for ph_ in _PH]) if _PH else lgeom
    if EM: _land_all = unary_union([_land_all, EM_AREA])
    _cum = Polygon(); _ugi = 0; _ug_items = []
    _TL = float(CITY.get('urban_tile', 0))   # opt-in (Chicago): l'unione cumulativa su >100K edifici e' quadratica; a riquadri di urban_tile metri e' lineare
    if _TL:
        _m = _UGR + _UGC + 2; _tiles = _dd(lambda: _dd(list))
        for k_, ps_ in _grp.items():
            for p_ in ps_:
                x0_, y0_, x1_, y1_ = p_.bounds
                for i_ in range(int((x0_ - _m) // _TL), int((x1_ + _m) // _TL) + 1):
                    for j_ in range(int((y0_ - _m) // _TL), int((y1_ + _m) // _TL) + 1): _tiles[(i_, j_)][k_].append(p_)
        _work = [(_sh.box(i_ * _TL, j_ * _TL, (i_ + 1) * _TL, (j_ + 1) * _TL), g_) for (i_, j_), g_ in sorted(_tiles.items())]
    else:
        _work = [(None, _grp)]
    # opt-in (Boston): il suolo urbano sta solo sulla terra che esiste in quel decennio; la parte ancora in acqua aspetta il riempimento
    _TIMED = bool(CITY.get('urban_ground_timed') and _PH); _lk = {}
    def _land_at(y_):
        key_ = tuple(sorted({(p_['from'], p_['to']) for p_ in _PH if p_['from'] <= y_ < p_['to']}))
        if key_ not in _lk:
            on_ = set(key_)
            _lk[key_] = unary_union([lgeom] + [Polygon(p_['r']).buffer(0) for p_ in _PH if (p_['from'], p_['to']) in on_])
        return _lk[key_]
    for _box, _g in _work:
        _cum = Polygon(); _land = _land_all; _wait = Polygon()
        if _box is not None:
            _land = _land_all.intersection(_box)
            if _land.is_empty: continue
        for k_ in sorted(_g):
            u_ = unary_union(_g[k_]).buffer(_UGC, quad_segs=2).buffer(-_UGC, quad_segs=2)
            if _TIMED:
                _todo = unary_union([u_, _wait]).difference(_cum)
                new_ = _todo.intersection(_land_at(k_))
                if _box is not None: new_ = new_.intersection(_box)
                _wait = _todo.difference(new_); _cum = _cum.union(new_); new_ = new_.simplify(1.5)
            else:
                new_ = u_.difference(_cum).intersection(_land).simplify(1.5); _cum = _cum.union(u_)
            if new_.is_empty: continue
            for t_ in _sh.constrained_delaunay_triangles(new_).geoms:
                if t_.geom_type == 'Polygon' and t_.area > 0.5: _ug_items.append((list(t_.exterior.coords)[:-1], float(k_))); _ugi += 1
    # quota 0,05: libera (0 terreno, 0,01-0,03 fasi/riporti, 0,08 palude, 0,10 strade, 0,12 isolati, 0,25 parchi).
    # A 0,12 era complanare con gli isolati: i raggi d'ombra colpivano l'altra superficie = macchie nere.
    UG = chunked('urban_g', _ug_items, 0.05, mat('ugdbg', srgb('#ff00ff'), 0.9) if os.environ.get('UGDEBUG') else land_mat('urban'), 'appear', binw=10.0)
    for o_ in UG: o_.visible_shadow = False   # suolo piatto: non fa ombra a niente
    log('suolo urbano dalle impronte:', _ugi, 'triangoli in', len(UG), 'decenni')
if _ph_items:
    # stessi materiali della terra di base (campi a toppe, tessuto urbano): una tinta piatta si vedeva come striscia dritta
    _phm = {'field': land_mat('fields'), 'urban': (mat('ph_urban', srgb(ST['urban_phase']), 0.95) if ST.get('urban_phase') else land_mat('urban')),   # Siviglia: tinta unita (il mosaico a celle era per NYC)
            'site': mat('ph_site', srgb(ST.get('site_ground', '#a5774a')), 1.0),   # cantiere: terra nuda ocra
            'drybed': mat('ph_drybed', srgb(ST.get('drybed_ground', '#9c8a66')), 1.0),   # alveo abbandonato (Valencia 1970-85): ghiaia chiara
            'dig': mat('ph_dig', srgb(ST.get('dig_ground', '#4a2f1d')), 1.0),   # scavo aperto (Valencia Plan Sur): terra scura
            'park': mat('ph_park', srgb(ST.get('park_ground', '#5f8a3e')), 1.0), 'marsh': marsh_mat(),
            'rock': mat('ph_rock', srgb(ST.get('rock_ground', '#a89c86')), 1.0)}   # roccia calcarea (Marsiglia, basi dei forti, 16 dic): grigio-beige, piu' scuro delle mura
    for i_, ((f_, t_, c_), rings_) in enumerate(sorted(_ph_items.items())):
        bm_ = bmesh.new()
        _u = unary_union([Polygon(r2_).buffer(0) for r2_ in rings_])   # slab of the same window that overlap each other are coplanar = black shadow ovals (NYC Pearl/Water St 1709): one union per window
        rings_ = [list(g2_.exterior.coords)[:-1] for g2_ in getattr(_u, 'geoms', [_u]) if isinstance(g2_, Polygon) and g2_.area > 1]   # exterior only, as before
        for r_ in rings_:
            try: bm_.faces.new([bm_.verts.new((x, y, 0.02 + 0.0008 * i_)) for x, y in r_])   # 2 cm + 0,8 mm per finestra (indice UNICO, non i_%8: con 60 finestre i_ e i_+8 erano complanari e sovrapposti = ovali neri d'ombra a Pearl/Water St 1709, 4 fix 19/11 + 20/11): sopra la terra solo nella fascia di 1,5 m
            except ValueError: pass
        if not len(bm_.faces): bm_.free(); continue
        bmesh.ops.triangulate(bm_, faces=bm_.faces); bm_.normal_update()
        _down = [f2 for f2 in bm_.faces if f2.normal.z < 0]
        if _down: bmesh.ops.reverse_faces(bm_, faces=_down)
        o_ = obj(f'phase_{i_}', bm_, _phm.get(c_, _phm['field'])); VIS.append((o_, 'window', (f_, t_)))
    log('terra a fasi', sum(len(v) for v in _ph_items.values()), 'poligoni in', len(_ph_items), 'finestre')
if EM:
    _emm = {'campo': mat('em_campo', srgb(ST.get('emerge_ground', '#a89c82')), 1.0), 'mud': mat('em_mud', srgb(ST.get('emerge_mud', '#857a5c')), 1.0),
            'field': mat('em_field', srgb(ST.get('emerge_field', '#8a8f62')), 1.0)}
    _emg = {}
    for r_, f_, t_, c_ in EM['tiles']: _emg.setdefault((f_, t_, c_), []).append(r_)
    for i_, ((f_, t_, c_), rings_) in enumerate(sorted(_emg.items())):
        bm_ = bmesh.new()
        for r_ in rings_:
            try: bm_.faces.new([bm_.verts.new((x, y, 0.015)) for x, y in r_])
            except ValueError: pass
        bm_.normal_update(); _down = [f2 for f2 in bm_.faces if f2.normal.z < 0]
        if _down: bmesh.ops.reverse_faces(bm_, faces=_down)
        o_ = obj(f'emerge_{i_}', bm_, _emm[c_]); o_.visible_shadow = False; VIS.append((o_, 'window', (f_, t_)))
    log('isole emergenti', len(EM['tiles']), 'triangoli in', len(_emg), 'finestre')
if _rec_items: REC = chunked('reclaim', _rec_items, 0.01, mat('reclaim', srgb(ST.get('reclaim', '#b9b09c')), 0.95), 'appear', binw=1.0); log('terra di riporto', len(_rec_items))
# strade (DATA/roads.json [{"r", "y"}]): nastri chiari sul suolo, sotto gli isolati
if os.path.exists(f'{DATA}/roads.json'):
    _rd = json.load(open(f'{DATA}/roads.json'))
    if '--crop' in a: _rd = [r_ for r_ in _rd if cx0 < r_['r'][0][0] < cx1 and cy0 < r_['r'][0][1] < cy1]
    _sm = mat('street', srgb(ST.get('street', '#e3dac6')), 0.95)
    if NIGHT:
        _sb = _sm.node_tree.nodes['Principled BSDF']; _sb.inputs['Emission Color'].default_value = (1.0, 0.62, 0.32, 1); _sb.inputs['Emission Strength'].default_value = ST.get('night_street', 0.25)
    _ou = ST.get('street_old_until')
    if _ou:   # Parigi: le vie prima del lastricato sono terra battuta (strisce bianche nei campi del 1600, prova 29 ott);
        # la stessa via si ricopre di pavimentazione chiara tra _ou e _ou+60 (GRADUALE per via, [Guessing] di stile)
        _old = [r_ for r_ in _rd if not r_.get('rail') and r_['y'] < _ou]
        chunked('streets_earth', [(r_['r'], r_['y']) for r_ in _old], 0.10, mat('street_earth', srgb(ST.get('street_earth', '#a3966f')), 0.97), 'appear')
        chunked('streets', [(r_['r'], r_['y']) for r_ in _rd if not r_.get('rail') and r_['y'] >= _ou]
                + [(r_['r'], _ou + 60 * random.Random(int(r_['r'][0][0] // 400) * 7919 + int(r_['r'][0][1] // 400)).random()) for r_ in _old], 0.12, _sm, 'appear')   # per quartiere di 400 m
    else:
        chunked('streets', [(r_['r'], r_['y']) for r_ in _rd if not r_.get('rail') and not (r_.get('terr') and ST.get('road_terr'))], 0.10, _sm, 'appear')
        if ST.get('road_terr') and any(r_.get('terr') for r_ in _rd):   # opt-in: viali aggiunti (parco, rampe) in ghiaia/asfalto scuro
            chunked('streets_terr', [(r_['r'], r_['y']) for r_ in _rd if r_.get('terr')], 0.11, mat('street_terr', srgb(ST['road_terr']), 0.97), 'appear')
    chunked('rails', [(r_['r'], r_['y']) for r_ in _rd if r_.get('rail')], 0.14 if ST.get('rail_fix') else 0.10, mat('rail', srgb(ST.get('rail', '#8a8378')), 0.9), 'appear')
    log('strade', len(_rd))
if CITY.get('flat_noshadow'):   # opt-in (Venezia): strati piatti sovrapposti (strade, parchi) senza ombra propria = niente spicchi neri
    for o_, _k, _v in VIS:
        if o_.name.startswith(('streets', 'rails', 'urban_g', 'land_', 'phase_')): o_.visible_shadow = False
# ponti (DATA/bridges.json [{"r", "y"}]): impalcato rialzato sull'acqua, fianchi scuri
def slabs(name, items, z0, z1, m_top, m_side, binw=2.0):
    if ST.get('bridge_fix'):   # Pittsburgh (story style.bridge_fix): i ponti del kit e di OSM si sovrappongono (stessa quota): facce coincidenti = impalcato nero. Per anno si unisce tutto in un solo poligono e si toglie cio' che e' gia' coperto dagli anni precedenti.
        _byy = {}
        for ring_, yv in items:
            try: _byy.setdefault(round(float(yv), 3), []).append(Polygon(ring_).buffer(0))
            except Exception: pass
        _seen = None; _it2 = []
        for yv in sorted(_byy):
            u_ = unary_union(_byy[yv]).buffer(0.3, join_style=2).buffer(-0.3, join_style=2)
            q_ = u_ if _seen is None else u_.difference(_seen); _seen = u_ if _seen is None else _seen.union(u_)
            for g_ in (q_.geoms if hasattr(q_, 'geoms') else [q_]):
                if isinstance(g_, Polygon) and g_.area >= 5: _it2.append((list(g_.exterior.coords)[:-1], yv))
        items = _it2
    groups = {}
    for ring, yv in items: groups.setdefault(int(yv // binw), []).append(ring)
    for k_, rings in sorted(groups.items()):
        bm_ = bmesh.new()
        for r_ in rings:
            try:
                pg = Polygon(r_)
                if not pg.is_valid or pg.area < 5: continue
                rr = list(pg.exterior.coords)[:-1]
                if not pg.exterior.is_ccw: rr = rr[::-1]
                vb = [bm_.verts.new((x, y, z0)) for x, y in rr]; vt = [bm_.verts.new((x, y, z1)) for x, y in rr]
                f_ = bm_.faces.new(vt); f_.material_index = 0
                for i in range(len(rr)):
                    j = (i + 1) % len(rr); f_ = bm_.faces.new((vb[i], vb[j], vt[j], vt[i])); f_.material_index = 1
            except (ValueError, Exception): pass
        if not len(bm_.faces): bm_.free(); continue
        o_ = obj(f'{name}_{k_}', bm_, m_top); o_.data.materials.append(m_side)
        VIS.append((o_, 'appear', k_ * binw))
if os.path.exists(f'{DATA}/bridges.json'):
    _br = json.load(open(f'{DATA}/bridges.json'))
    if '--crop' in a: _br = [r_ for r_ in _br if cx0 < r_['r'][0][0] < cx1 and cy0 < r_['r'][0][1] < cy1]
    slabs('bridge', [(r_['r'], r_['y']) for r_ in _br], 1.6, 3.4, mat('bdeck', srgb(ST.get('bridge_deck', '#d9d4c8')), 0.9), mat('bside', srgb(ST.get('bridge_side', '#5d5850')), 0.9))
    log('ponti', len(_br))
FIRE_LM = {}
# incendi (DATA/fires.json): bagliore a terra, fiamme, fumo; ognuno visibile solo nella sua finestra di anni
if os.path.exists(f'{DATA}/fires.json') or (LM and LM.get('fires')):
    _fr = json.load(open(f'{DATA}/fires.json')) if os.path.exists(f'{DATA}/fires.json') else []; frnd = random.Random(7)
    _fr += (LM or {}).get('fires', [])
    for fi_ in _fr: fi_['smoke'] = min(int(fi_.get('smoke', 9)), 9)   # poche colonne: con 16-26 sembravano palline sparse
    def emat(name, col, k):
        m_ = bpy.data.materials.new(name); m_.use_nodes = True; nt_ = m_.node_tree; N_ = nt_.nodes
        for n_ in list(N_):
            if n_.type != 'OUTPUT_MATERIAL': N_.remove(n_)
        e_ = N_.new('ShaderNodeEmission'); e_.inputs['Color'].default_value = (*col, 1); e_.inputs['Strength'].default_value = k
        nt_.links.new(e_.outputs[0], N_['Material Output'].inputs['Surface']); return m_
    m_glow_big = emat('fire_glow_big', (1.0, 0.32, 0.06), 2.6); _ntg = m_glow_big.node_tree; _mx = _ntg.nodes.new('ShaderNodeMixShader'); _tr = _ntg.nodes.new('ShaderNodeBsdfTransparent')
    _mx.inputs['Fac'].default_value = 0.35; _ntg.links.new(_ntg.nodes['Emission'].outputs[0], _mx.inputs[2]); _ntg.links.new(_tr.outputs[0], _mx.inputs[1]); _ntg.links.new(_mx.outputs[0], _ntg.nodes['Material Output'].inputs['Surface'])
    m_glow = emat('fire_glow', (1.0, 0.32, 0.06), 4.0); m_flame = emat('fire_flame', (1.0, 0.55, 0.12), 12.0)
    m_smoke = mat('smoke', srgb(ST.get('smoke', '#5f5954')), 1.0); _pb = m_smoke.node_tree.nodes['Principled BSDF']; _pb.inputs['Alpha'].default_value = ST.get('smoke_alpha', 0.7)
    try: m_smoke.surface_render_method = 'BLENDED'
    except Exception: pass
    for fi_ in _fr:
        pg = Polygon(fi_['poly']); y0_, y1_ = fi_['y'], fi_['y1']; _nv0 = len(VIS)
        if CITY.get('fire_ash'):   # opt-in (San Francisco): fronte che avanza (edifici in fiamme), fumo sfilacciato e sfumato, rovine con muri e camini fino alla ricostruzione
            _M = __import__('mathutils'); _nz = _M.noise
            if 'fa_fl' not in globals():
                fa_fl = [emat('fa_red', (0.40, 0.05, 0.01), 3.5), emat('fa_ember', (0.70, 0.22, 0.04), 4.0)]
                fa_ru = [mat('fa_ash', srgb('#383330'), 1.0), mat('fa_wall', srgb('#a89686'), 1.0), mat('fa_brick', srgb('#7d4a38'), 1.0), mat('fa_char', srgb('#231e1b'), 1.0)]
                fa_burn = emat('fa_burning', (0.36, 0.065, 0.016), 2.0)
                def smoke_mat_(name_, hexc_, alpha_):   # bordo sfumato (alpha -> 0 sulla sagoma) e opacita' a chiazze (rumore)
                    m_ = bpy.data.materials.new(name_); m_.use_nodes = True; nt_ = m_.node_tree; nt_.nodes.clear()
                    N_ = nt_.nodes.new; K_ = nt_.links.new
                    out_ = N_('ShaderNodeOutputMaterial'); mix_ = N_('ShaderNodeMixShader'); tr_ = N_('ShaderNodeBsdfTransparent'); em_ = N_('ShaderNodeEmission')
                    em_.inputs['Color'].default_value = (*srgb(hexc_)[:3], 1.0); em_.inputs['Strength'].default_value = 5.0   # exposure -1.95
                    lw_ = N_('ShaderNodeLayerWeight'); lw_.inputs['Blend'].default_value = 0.5
                    inv_ = N_('ShaderNodeMath'); inv_.operation = 'SUBTRACT'; inv_.inputs[0].default_value = 1.0; K_(lw_.outputs['Facing'], inv_.inputs[1])
                    pw_ = N_('ShaderNodeMath'); pw_.operation = 'POWER'; K_(inv_.outputs[0], pw_.inputs[0]); pw_.inputs[1].default_value = 1.5
                    ge_ = N_('ShaderNodeNewGeometry'); no_ = N_('ShaderNodeTexNoise'); no_.inputs['Scale'].default_value = 0.035; no_.inputs['Detail'].default_value = 3.0; K_(ge_.outputs['Position'], no_.inputs['Vector'])
                    mr_ = N_('ShaderNodeMapRange'); mr_.inputs['From Min'].default_value = 0.32; mr_.inputs['From Max'].default_value = 0.66; K_(no_.outputs['Fac'], mr_.inputs['Value'])
                    a1_ = N_('ShaderNodeMath'); a1_.operation = 'MULTIPLY'; K_(pw_.outputs[0], a1_.inputs[0]); K_(mr_.outputs['Result'], a1_.inputs[1])
                    a2_ = N_('ShaderNodeMath'); a2_.operation = 'MULTIPLY'; K_(a1_.outputs[0], a2_.inputs[0]); a2_.inputs[1].default_value = alpha_
                    K_(a2_.outputs[0], mix_.inputs['Fac']); K_(tr_.outputs[0], mix_.inputs[1]); K_(em_.outputs[0], mix_.inputs[2]); K_(mix_.outputs[0], out_.inputs['Surface'])
                    return m_
                fa_sm = [smoke_mat_('fa_smoke0', '#4f453f', 1.0), smoke_mat_('fa_smoke1', '#827b75', 0.75), smoke_mat_('fa_smoke2', '#bab6af', 0.45)]
            dead_ = []
            for b_ in blds:
                d_ = b_.get('d', 99999)
                if not (b_.get('dfine') and y0_ - 0.003 <= d_ <= y1_ + 0.003): continue
                q_ = Polygon(b_['r']).buffer(0)
                if not q_.is_empty and q_.geom_type == 'Polygon' and pg.contains(q_.centroid): dead_.append((d_, q_, b_.get('h', 8.0)))
            burns_ = not dead_   # incendio senza demolizioni (Marina 1989): solo fiamme e fumo sugli edifici in piedi
            if burns_:
                for b_ in blds:
                    q_ = Polygon(b_['r']).buffer(0)
                    if b_['y'] <= y0_ and b_.get('d', 99999) > y1_ and q_.geom_type == 'Polygon' and not q_.is_empty and pg.contains(q_.centroid): dead_.append((y0_ + frnd.random() * (y1_ - y0_) * 0.5, q_, b_.get('h', 8.0)))
            k_sz = 1.0 if pg.area > 500000 else 0.45
            if dead_:
                NB_ = 30 if pg.area > 500000 else 4; span_ = max(1e-4, y1_ - y0_); end_ = y1_ + float(fi_.get('rebuild', 2.0))
                # anno di ricostruzione: l'edificio di oggi che prende il posto (le rovine spariscono quando compare)
                newy_ = {}
                for b_ in blds:
                    if 'y_kit0' in b_: newy_[(round(b_['r'][0][0]), round(b_['r'][0][1]))] = b_['y']
                bins_ = [[] for _ in range(NB_)]
                for it_ in dead_: bins_[max(0, min(NB_ - 1, int((it_[0] - y0_) / span_ * NB_)))].append(it_)
                def prism_(bm_, q_, z0_, z1_):
                    r_ = list(q_.exterior.coords)[:-1]
                    if not q_.exterior.is_ccw: r_ = r_[::-1]
                    try:
                        vb_ = [bm_.verts.new((x, y, z0_)) for x, y in r_]; vt_ = [bm_.verts.new((x, y, z1_)) for x, y in r_]
                        bm_.faces.new(vt_)
                        for i_ in range(len(r_)): bm_.faces.new((vb_[i_], vb_[(i_ + 1) % len(r_)], vt_[(i_ + 1) % len(r_)], vt_[i_]))
                    except ValueError: pass
                def wall_(bm_, a_, b2_, h_, th_=1.1):
                    dx_, dy_ = b2_[0] - a_[0], b2_[1] - a_[1]; L_ = math.hypot(dx_, dy_)
                    if L_ < 1.5: return
                    ox_, oy_ = -dy_ / L_ * th_ / 2, dx_ / L_ * th_ / 2
                    lo_ = [(a_[0] - ox_, a_[1] - oy_), (b2_[0] - ox_, b2_[1] - oy_), (b2_[0] + ox_, b2_[1] + oy_), (a_[0] + ox_, a_[1] + oy_)]
                    vb_ = [bm_.verts.new((x, y, 0.0)) for x, y in lo_]; ha_, hb_ = h_, h_ * frnd.uniform(0.35, 1.0)   # cresta rotta
                    vt_ = [bm_.verts.new((x, y, z)) for (x, y), z in zip(lo_, (ha_, hb_, hb_, ha_))]
                    bm_.faces.new(vt_)
                    for i_ in range(4): bm_.faces.new((vb_[i_], vb_[(i_ + 1) % 4], vt_[(i_ + 1) % 4], vt_[i_]))
                for k_, bl_ in enumerate(bins_):
                    if not bl_: continue
                    t0_ = y0_ + span_ * k_ / NB_
                    step_ = span_ / NB_
                    groups_ = {}
                    for d_, q_, h0_ in bl_:
                        key_ = (round(q_.exterior.coords[0][0]), round(q_.exterior.coords[0][1]))
                        groups_.setdefault(min(end_ + 2.0, max(y1_ + 0.5, newy_.get(key_, end_))), []).append((d_, q_, h0_))
                    for gi_, (te_, gl_) in enumerate(sorted(groups_.items())):
                        if burns_: break
                        rub_ = [bmesh.new() for _ in range(4)]
                        for d_, q_, h0_ in gl_:
                            sq_ = q_.simplify(1.5)
                            if sq_.geom_type != 'Polygon' or sq_.is_empty: continue
                            gq_ = q_.buffer(3.5, join_style=2).simplify(2.0)
                            prism_(rub_[0 if frnd.random() < 0.72 else 3], gq_ if gq_.geom_type == 'Polygon' else sq_, 0.0, 0.3 + 0.2 * frnd.random())
                            r_ = list(sq_.exterior.coords)
                            edges_ = [(r_[i_], r_[i_ + 1]) for i_ in range(len(r_) - 1)]
                            for a_, b2_ in frnd.sample(edges_, min(len(edges_), frnd.choice((1, 2, 2, 3)))):
                                f0_ = frnd.uniform(0, 0.35); f1_ = frnd.uniform(0.6, 1.0)
                                p0_ = (a_[0] + (b2_[0] - a_[0]) * f0_, a_[1] + (b2_[1] - a_[1]) * f0_); p1_ = (a_[0] + (b2_[0] - a_[0]) * f1_, a_[1] + (b2_[1] - a_[1]) * f1_)
                                wall_(rub_[1 if frnd.random() < 0.6 else 2], p0_, p1_, max(1.6, min(h0_, 14.0) * frnd.uniform(0.2, 0.75)))
                            if frnd.random() < 0.3:   # camini rimasti in piedi
                                c_ = sq_.representative_point(); ch_ = frnd.uniform(6, 12)
                                bmesh.ops.create_cube(rub_[2], size=1.0, matrix=_M.Matrix.Translation((c_.x, c_.y, ch_ / 2)) @ _M.Matrix.Diagonal((1.3, 1.3, ch_, 1.0)))
                        for j_, bm_ in enumerate(rub_): o_ = obj(f'fa_ruin_{k_}_{gi_}_{j_}', bm_, fa_ru[j_]); VIS.append((o_, 'window', (t0_ + step_ * 1.5, te_)))
                    # fronte: i palazzi che stanno bruciando (sagoma intera, brace scura) e lingue di fiamma
                    bm_ = bmesh.new()
                    for d_, q_, h0_ in bl_:
                        if frnd.random() < 0.55:
                            sq_ = q_.buffer(0.2).simplify(1.0)
                            if sq_.geom_type == 'Polygon' and not sq_.is_empty: prism_(bm_, sq_, 0.0, max(2.0, h0_ * frnd.uniform(0.35, 1.0)))
                    o_ = obj(f'fa_burn_{k_}', bm_, fa_burn); o_.visible_shadow = False; VIS.append((o_, 'window', (t0_, t0_ + step_ * 1.5)))
                    for j_, share_ in enumerate((0.5, 0.3)):
                        bm_ = bmesh.new()
                        for d_, q_, h0_ in bl_:
                            if frnd.random() > share_: continue
                            c_ = q_.centroid
                            for _ in range(frnd.randrange(1, 4)):
                                h_ = frnd.uniform(16, 40) * (1.0 if j_ == 0 else 0.6); rb_ = frnd.uniform(4.0, 10.0)
                                if y0_ < 1870: h_ *= 0.3; rb_ *= 0.42
                                M_ = _M.Matrix.Translation((c_.x + frnd.uniform(-8, 8) + h_ * 0.25, c_.y + frnd.uniform(-8, 8), h0_ * 0.6 + h_ / 2)) @ _M.Matrix.Rotation(frnd.uniform(0.2, 0.55), 4, 'Y') @ _M.Matrix.Rotation(frnd.uniform(0, 6.3), 4, 'Z')
                                bmesh.ops.create_cone(bm_, cap_ends=False, segments=4, radius1=rb_, radius2=0.0, depth=h_, matrix=M_)
                        o_ = obj(f'fa_flame_{k_}_{j_}', bm_, fa_fl[j_]); o_.visible_shadow = False; VIS.append((o_, 'window', (t0_, t0_ + step_ * (2.5 if j_ == 0 else 3.5))))
                    # fumo: pennacchi di sbuffi deformi e inclinati dal vento, piu' chiari e larghi in alto
                    sm_ = [bmesh.new() for _ in range(3)]
                    for _ in range(3 if y0_ < 1870 else max(1, min(5, len(bl_) // 170)) if not burns_ else 1):
                        c_ = frnd.choice(bl_)[1].centroid; lean_ = frnd.uniform(1.0, 2.2); drift_ = frnd.uniform(-0.55, 0.35); tall_ = frnd.uniform(0.6, 1.25)
                        for k2 in range(16):
                            u_ = k2 / 15.0; z_ = (18 + 330 * u_ * tall_) * (k_sz ** 0.5) + frnd.uniform(-8, 8); rr_ = (14 + 62 * u_) * frnd.uniform(0.6, 1.35) * k_sz
                            px_ = c_.x + lean_ * z_ + frnd.uniform(-0.5, 0.5) * rr_; py_ = c_.y + drift_ * z_ + frnd.uniform(-0.6, 0.6) * rr_
                            tmp_ = bmesh.new(); bmesh.ops.create_icosphere(tmp_, subdivisions=3, radius=rr_)
                            sd_ = _M.Vector((frnd.uniform(0, 99), frnd.uniform(0, 99), frnd.uniform(0, 99)))
                            for v_ in tmp_.verts:
                                v_.co *= 1.0 + 0.55 * _nz.noise(v_.co / rr_ * 1.7 + sd_) + 0.25 * _nz.noise(v_.co / rr_ * 4.0 + sd_)
                                v_.co.x *= 1.35; v_.co.z *= 0.8; v_.co += _M.Vector((px_, py_, z_))
                            me_ = bpy.data.meshes.new('fa_tmp'); tmp_.to_mesh(me_); tmp_.free(); sm_[min(2, int(u_ * 3))].from_mesh(me_); bpy.data.meshes.remove(me_)
                    for j_, bm_ in enumerate(sm_):
                        for f_ in bm_.faces: f_.smooth = True
                        o_ = obj(f'fa_smoke_{k_}_{j_}', bm_, fa_sm[j_]); o_.visible_shadow = False; VIS.append((o_, 'window', (t0_ + 0.0001, t0_ + step_ * 4.5)))
                log('incendio cenere', fi_.get('name'), len(dead_), 'edifici')
            continue
        if fi_.get('style') == 'blaze':   # incendio v2 (opt-in per citta', story.history.fires[].style): segue gli edifici bruciati, ondata di fiamme, braci, terreno carbonizzato, colonne di fumo
            _M = __import__('mathutils'); from shapely.ops import unary_union as _uu
            if 'bz_char' not in globals():
                bz_char = mat('bz_char', (0.018, 0.014, 0.012), 1.0, haze=False)
                bz_ember = emat('bz_ember', (1.0, 0.16, 0.025), 2.2); bz_fl = emat('bz_flame', (1.0, 0.3, 0.04), 6.0); bz_core = emat('bz_core', (1.0, 0.65, 0.2), 11.0)
                bz_smokes = []
                for _c, _al in (('#4a4540', 0.62), ('#7a736b', 0.5), ('#a8a29a', 0.38)):   # basso scuro, in alto chiaro e piu' trasparente
                    _m = mat('bz_smoke', srgb(_c), 1.0); _m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = _al; bz_smokes.append(_m)
            soft_ = bool(fi_.get('soft_flames'))   # opt-in (Chicago): lingue basse e irregolari, fumo a velo invece di coni e palloni
            if soft_:
                bz_ember = emat('bz_ember_s', (0.20, 0.028, 0.008), 0.9); bz_fl = emat('bz_flame_s', (0.30, 0.060, 0.016), 1.9); bz_core = emat('bz_core_s', (0.55, 0.28, 0.13), 3.6)
                _nt = bz_fl.node_tree; _mx = _nt.nodes.new('ShaderNodeMixShader'); _mx.inputs[0].default_value = 0.45; _tr = _nt.nodes.new('ShaderNodeBsdfTransparent'); _out = _nt.nodes['Material Output']; _em = _out.inputs['Surface'].links[0].from_socket; _nt.links.new(_tr.outputs[0], _mx.inputs[1]); _nt.links.new(_em, _mx.inputs[2]); _nt.links.new(_mx.outputs[0], _out.inputs['Surface'])   # involucro trasparente: si vede il nucleo
                bz_smokes = []
                for _c, _al in (('#57514b', 0.30), ('#77716a', 0.21), ('#9c978f', 0.13)):
                    _m = mat('bz_smoke_s', srgb(_c), 1.0); _m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = _al; bz_smokes.append(_m)
            dead_ = []
            for b_ in blds:
                d_ = b_.get('d', 99999)
                if not (b_.get('dfine') and y0_ - 0.003 <= d_ <= y1_ + 0.003): continue
                try: pb_ = Polygon(b_['r']).buffer(0)
                except Exception: continue
                if not pb_.is_empty and pg.contains(pb_.centroid): dead_.append((d_, pb_))
            NB_ = 6; ymax_ = max([d_ for d_, _ in dead_] + [y0_]); span_ = max(1e-4, ymax_ - y0_); rb_ = float(fi_.get('rebuild', 2.0)) + 1.0
            bins_ = [[] for _ in range(NB_)]
            for d_, pb_ in dead_: bins_[min(NB_ - 1, int((d_ - y0_) / span_ * NB_))].append((d_, pb_))
            def zat(x_, y_): return float(dem_at([x_], [y_])[0]) if dem_at else 0.0
            for k_, bl_ in enumerate(bins_):
                if not bl_: continue
                t0_ = min(d_ for d_, _ in bl_) - 0.0004
                uni_ = _uu([q_.buffer(5, join_style=2) for _, q_ in bl_])
                bm_ = bmesh.new()
                for g_ in (list(uni_.geoms) if hasattr(uni_, 'geoms') else [uni_]):
                    try: bm_.faces.new([bm_.verts.new((x, y, zat(x, y) + 0.7)) for x, y in list(g_.exterior.coords)[:-1]])
                    except ValueError: pass
                bmesh.ops.triangulate(bm_, faces=bm_.faces); o_ = obj(f'bz_char_{k_}', bm_, bz_char); VIS.append((o_, 'window', (t0_, y1_ + rb_)))
                bm_ = bmesh.new()
                for d_, q_ in bl_:
                    if frnd.random() < (0.12 if soft_ else 0.6):
                        qs_ = q_.buffer(-1.2)
                        if qs_.is_empty or qs_.geom_type != 'Polygon': continue
                        try: bm_.faces.new([bm_.verts.new((x, y, zat(x, y) + 0.95)) for x, y in list(qs_.exterior.coords)[:-1]])
                        except ValueError: pass
                bmesh.ops.triangulate(bm_, faces=bm_.faces); o_ = obj(f'bz_ember_{k_}', bm_, bz_ember); VIS.append((o_, 'window', (t0_, y1_ + 0.08)))
                bmo_ = bmesh.new(); bmc_ = bmesh.new()
                for d_, q_ in bl_:
                    if frnd.random() > (0.22 if soft_ else 0.55): continue
                    if soft_:
                        c_ = q_.centroid
                        for _i in range(frnd.randint(2, 4)):
                            r_ = frnd.uniform(5.0, 9.0); h_ = frnd.uniform(14, 42); ox_, oy_ = frnd.uniform(-7, 7), frnd.uniform(-7, 7); z_ = zat(c_.x, c_.y) + 1.5
                            for bm_f, rk_, hk_ in ((bmo_, 1.0, 1.0), (bmc_, 0.55, 0.5)):
                                gv_ = bmesh.ops.create_cone(bm_f, cap_ends=True, segments=7, radius1=r_ * rk_, radius2=0.1, depth=h_ * hk_, matrix=_M.Matrix.Translation((c_.x + ox_, c_.y + oy_, z_ + h_ * hk_ / 2)))['verts']
                                for v_ in gv_:
                                    u_ = max(0.0, v_.co.z - z_); v_.co.x += u_ * 0.45 + frnd.uniform(-0.8, 0.8); v_.co.y += frnd.uniform(-0.8, 0.8)
                        continue
                    c_ = q_.centroid; r_ = frnd.uniform(5, 11) * min(1.6, max(0.7, (q_.area / 90) ** 0.3)); h_ = frnd.uniform(16, 52); z_ = zat(c_.x, c_.y) + 1.5
                    bmesh.ops.create_cone(bmo_, cap_ends=True, segments=5, radius1=r_, radius2=0.3, depth=h_, matrix=_M.Matrix.Translation((c_.x + frnd.uniform(-3, 3), c_.y + frnd.uniform(-3, 3), z_ + h_ / 2)))
                    bmesh.ops.create_cone(bmc_, cap_ends=True, segments=5, radius1=r_ * 0.38, radius2=0.2, depth=h_ * 0.5, matrix=_M.Matrix.Translation((c_.x, c_.y, z_ + h_ * 0.3)))
                o_ = obj(f'bz_flames_{k_}', bmo_, bz_fl); VIS.append((o_, 'window', (t0_, t0_ + 0.045 + span_ / NB_)))
                o_ = obj(f'bz_core_{k_}', bmc_, bz_core); VIS.append((o_, 'window', (t0_, t0_ + 0.045 + span_ / NB_)))
                sm_ = [bmesh.new() for _ in range(3)]; nc_ = max(1, int(fi_.get('smoke', 8)) // 3 + 1)
                for _ in range(nc_ * 3 if soft_ else 0):
                    c_ = frnd.choice(bl_)[1].centroid
                    for k2 in range(12):
                        z_ = 45 + k2 * 16
                        for _j in range(2):
                            M_ = _M.Matrix.Translation((c_.x + 2.6 * z_ + frnd.uniform(-60, 60), c_.y - 0.6 * z_ + frnd.uniform(-60, 60), zat(c_.x, c_.y) + z_ + frnd.uniform(-9, 9))) @ _M.Matrix.Diagonal((2.2, 1.5, 0.45, 1.0))
                            bmesh.ops.create_icosphere(sm_[min(2, k2 // 4)], subdivisions=2, radius=(12 + 3.2 * k2) * frnd.uniform(0.6, 1.1), matrix=M_)
                for _ in range(0 if soft_ else nc_):
                    c_ = frnd.choice(bl_)[1].centroid; dx, dy = frnd.uniform(0.35, 0.6), frnd.uniform(-0.2, 0.15)
                    for k2 in range(9):
                        z_ = 25 + k2 * 34; rr_ = frnd.uniform(10, 15) * (1 + 0.42 * k2)
                        for _j in range(3):
                            M_ = _M.Matrix.Translation((c_.x + dx * z_ + frnd.uniform(-16, 16), c_.y + dy * z_ + frnd.uniform(-16, 16), zat(c_.x, c_.y) + z_)) @ _M.Matrix.Diagonal((1.0, 1.0, 1.7, 1.0))   # puffs allungati in verticale
                            bmesh.ops.create_icosphere(sm_[min(2, k2 // 3)], subdivisions=2, radius=rr_ * frnd.uniform(0.55, 0.95), matrix=M_)
                for j_, bmm_ in enumerate(sm_):
                    for f_ in bmm_.faces: f_.smooth = True
                    o_ = obj(f'bz_smoke_{k_}_{j_}', bmm_, bz_smokes[j_]); VIS.append((o_, 'window', (t0_ + 0.002, y1_ + 0.3)))
            log('incendio v2', fi_.get('name'), len(dead_), 'edifici bruciati'); continue
        if fi_.get('name') in (CITY.get('fire_soft') or []):   # opt-in (Madrid): fiamme piccole in tre colori, terra annerita, fumo a sbuffi
            _M = __import__('mathutils')
            char_ = mat('fs_char', (0.045, 0.032, 0.025), 1.0, haze=False)
            cols_ = [emat('fs_red', (0.75, 0.09, 0.01), 2.0), emat('fs_or', (1.0, 0.32, 0.03), 2.6), emat('fs_ye', (1.0, 0.68, 0.12), 3.0)]
            bm_ = bmesh.new()
            bm_.faces.new([bm_.verts.new((x, y, 0.9)) for x, y in list(pg.buffer(-22).exterior.coords)[:-1]])
            fsc_ = float((CITY.get('fire_scale') or {}).get(fi_.get('name'), 1.0))   # opt-in (Genova): fiamme e fumo piu' grandi
            if fi_.get('name') in (CITY.get('fire_no_ground') or []): bm_.free()   # opt-in: niente chiazza scura a spigoli
            else: o_ = obj(f'fs_ground_{int(y0_)}', bm_, char_); VIS.append((o_, 'window', (y0_ - 0.0004, y1_ + 0.15)))
            x0_, yy0_, x1_, yy1_ = pg.bounds; mx_, my_ = (x1_ - x0_) * 0.22, (yy1_ - yy0_) * 0.22
            spots_ = [(frnd.uniform(x0_ + mx_, x1_ - mx_), frnd.uniform(yy0_ + my_, yy1_ - my_)) for _ in range(int((CITY.get('fire_spots') or {}).get(fi_.get('name'), 46)))]
            for j_, (nk_, r0_, h0_, h1_) in enumerate(((3, 5.2, 16, 40), (3, 3.6, 14, 32), (2, 2.1, 10, 22))):
                bm_ = bmesh.new()
                for px, py in spots_:
                    for _ in range(nk_):
                        h_ = frnd.uniform(h0_, h1_) * fsc_; r_ = r0_ * frnd.uniform(0.6, 1.3) * fsc_; lean_ = frnd.uniform(-0.25, 0.25)
                        M_ = _M.Matrix.Translation((px + frnd.uniform(-6, 6), py + frnd.uniform(-6, 6), 6 + j_ * 1.5 + h_ / 2)) @ _M.Matrix.Rotation(lean_, 4, 'Y')
                        bmesh.ops.create_cone(bm_, cap_ends=True, segments=5, radius1=r_, radius2=0.1, depth=h_, matrix=M_)
                o_ = obj(f'fs_flames{j_}_{int(y0_)}', bm_, cols_[j_]); VIS.append((o_, 'window', (y0_, y1_ + 0.125)))
            for j_, (col_, al_, z0_) in enumerate((('#4b4541', 0.55, 30), ('#8d857d', 0.45, 75), ('#bdb6ad', 0.3, 125))):
                sm_ = mat(f'fs_smoke{j_}', srgb(col_), 1.0); sm_.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = al_
                try: sm_.surface_render_method = 'BLENDED'
                except Exception: pass
                bm_ = bmesh.new()
                for _ in range(34):
                    z_ = (z0_ + frnd.uniform(0, 45)) * fsc_; px, py = frnd.choice(spots_)
                    M_ = _M.Matrix.Translation((px + z_ * 0.42 + frnd.uniform(-10, 10), py + frnd.uniform(-12, 12), z_))
                    bmesh.ops.create_icosphere(bm_, subdivisions=2, radius=(frnd.uniform(4, 7) + j_ * 2.5) * fsc_, matrix=M_)
                for f_ in bm_.faces: f_.smooth = True
                o_ = obj(f'fs_smoke{j_}_{int(y0_)}', bm_, sm_); VIS.append((o_, 'window', (y0_ + 0.004, y1_ + 0.25)))
            _fl = (CITY.get('fire_follow_lm') or {}).get(fi_.get('name'))
            if _fl: FIRE_LM.update({v_[0].name: _fl for v_ in VIS[_nv0:]})
            continue
        bm_ = bmesh.new()
        try: bm_.faces.new([bm_.verts.new((x, y, 0.6)) for x, y in list(pg.exterior.coords)[:-1]])
        except ValueError: pass
        bmesh.ops.triangulate(bm_, faces=bm_.faces); o_ = obj(f'glow_{int(y0_)}', bm_, m_glow_big if pg.area > 150000 else m_glow); VIS.append((o_, 'window', (y0_ - 0.0004, y1_ + 0.15)))
        x0_, yy0_, x1_, yy1_ = pg.bounds
        def rpts(n):
            out_ = []
            while len(out_) < n:
                pt = (frnd.uniform(x0_, x1_), frnd.uniform(yy0_, yy1_))
                if pg.contains(Point(*pt)): out_.append(pt)
            return out_
        bm_ = bmesh.new()
        for (px, py) in rpts(int(fi_.get('flames', 70))):
            r_ = frnd.uniform(5, 11); h_ = frnd.uniform(14, 34)
            bmesh.ops.create_cone(bm_, cap_ends=True, segments=6, radius1=r_, radius2=0.5, depth=h_, matrix=__import__('mathutils').Matrix.Translation((px, py, 8 + h_ / 2)))
        o_ = obj(f'flames_{int(y0_)}', bm_, m_flame); VIS.append((o_, 'window', (y0_, y1_ + 0.125)))
        bm_ = bmesh.new()
        for (px, py) in rpts(int(fi_.get('smoke', 26))):
            dx, dy = frnd.uniform(0.3, 0.6), frnd.uniform(-0.2, 0.2)   # il vento spinge il fumo
            for k2 in range(4):
                z_ = 55 + k2 * 38; rr_ = frnd.uniform(6, 11) * (1 + 0.45 * k2)   # meta' di prima: coprivano mezza inquadratura
                bmesh.ops.create_icosphere(bm_, subdivisions=2, radius=rr_, matrix=__import__('mathutils').Matrix.Translation((px + dx * z_, py + dy * z_, z_)))
        for f_ in bm_.faces: f_.smooth = True
        o_ = obj(f'smoke_{int(y0_)}', bm_, m_smoke); VIS.append((o_, 'window', (y0_ + 0.004, y1_ + 0.25)))
        _fl = (CITY.get('fire_follow_lm') or {}).get(fi_.get('name'))   # opt-in: l'incendio segue l'anno proprio del monumento (brucia e lascia la rovina durante la sosta)
        if _fl: FIRE_LM.update({v_[0].name: _fl for v_ in VIS[_nv0:]})
    log('incendi', len(_fr))
# bacini portuali scavati dopo l'inizio del video (DATA/harbours.json [{"r", "y"}]): terra verde fino all'anno di scavo, poi acqua
if os.path.exists(f'{DATA}/harbours.json') or (LM and LM.get('harbours')):
    _hb = (json.load(open(f'{DATA}/harbours.json')) if os.path.exists(f'{DATA}/harbours.json') else []) + ((LM or {}).get('harbours') or [])
    _hit = []
    for h_ in _hb:
        try: q_ = Polygon(h_['r']).buffer(0)
        except Exception: continue
        bh_ = bmesh.new()
        try: bh_.faces.new([bh_.verts.new((x, y, 0)) for x, y in list(q_.exterior.coords)[:-1]])
        except ValueError: bh_.free(); continue
        bmesh.ops.triangulate(bh_, faces=bh_.faces); _ht = bpy.data.meshes.new('htmp'); bh_.to_mesh(_ht); bh_.free()
        for p_ in _ht.polygons: _hit.append(([tuple(_ht.vertices[i].co[:2]) for i in p_.vertices], h_['y']))
        bpy.data.meshes.remove(_ht)
    # z 0,03: dove la terra chiusa (buffer 45 m) copre i bacini stretti, due piani coincidenti davano macchie nere
    HARB = chunked('harbour', _hit, 0.03, mat('hfield', srgb(CITY.get('field_colors', ['#6a7f45'])[0]), 1.0), 'vanish')
    log('bacini portuali', len(_hb), 'in', len(HARB), 'blocchi')
# copia delle celle vicine (zona citta') come base dei boschi: attributo per vertice = anno di urbanizzazione
# base dei boschi SOLO nella zona inquadrata (celle fini): fuori, decine di km di campagna = milioni di alberi inutili
FB = list(map(float, opt('--forest-box', 4, [str(v) for v in CITY['forest_box']])))
_fit = []
for p_, u_ in zip(lo_.data.polygons, _uyl_forest if CITY.get('forest_from_cells') else uyl):
    cx_, cy_ = p_.center.x, p_.center.y
    if not (FB[0] < cx_ < FB[2] and FB[1] < cy_ < FB[3]) or p_.area > 20000: continue
    _fit.append(([tuple(lo_.data.vertices[i].co[:2]) for i in p_.vertices], u_))
FOREST = chunked('forest', _fit, 0.0, mat('fbase', srgb(ST.get('forest_base', '#4f7136')), 1.0), 'vanish')
log('boschi', len(_fit), 'celle in', len(FOREST), 'blocchi')
bpy.data.objects.remove(lo_, do_unlink=True)
ROADS_LL = CITY['roads']   # strade disegnate a mano (lat, lon); spente di default
_LAT0, _LON0 = CITY['lat0'], CITY['lon0']; _KX = math.cos(math.radians(_LAT0)) * 111320; _KY = 110540
from shapely.geometry import LineString
_rg = unary_union([LineString([((lo - _LON0) * _KX, (la - _LAT0) * _KY) for la, lo in r]).buffer(5, cap_style=1) for r in ROADS_LL])
if not lgeom.is_empty: _rg = _rg.buffer(0).intersection(lgeom.buffer(0))
bm = bmesh.new()
for g_ in (_rg.geoms if hasattr(_rg, 'geoms') else [_rg]):
    if isinstance(g_, Polygon) and not g_.is_empty:
        try: bm.faces.new([bm.verts.new((x, y, 0.18)) for x, y in list(g_.exterior.coords)[:-1]])
        except ValueError: pass
bmesh.ops.triangulate(bm, faces=bm.faces)
if '--roads' in a: obj('roads', bm, mat('road', srgb('#c2b38f'), 0.95))   # strade disegnate a mano: spente di default (sembravano righe dritte finte)
else: bm.free()
# isolati: impronte degli edifici allargate di qualche metro, piu' chiare (marciapiedi, cortili)
def rings_of(g): return [list(p.exterior.coords)[:-1] for p in (g.geoms if hasattr(g, 'geoms') else [g]) if not p.is_empty]
blocks = []
CH = 600
cells = {}
_bit = []
if CITY.get('blocks_by_decade'):
    # Parigi (prova 1780, 29 ott): l'isolato unito per celle di 600 m compariva col suo edificio piu' vecchio e diventava una
    # lastra grigia con poche case sopra. Qui: unione per cella e per decennio dell'edificio, meno cio' che c'era gia'.
    for p, y_ in zip(polys, polys_y):
        c0 = p.centroid; cells.setdefault((int(c0.x // CH), int(c0.y // CH)), {}).setdefault(int(y_ // 10) * 10, []).append((p.buffer(5, join_style=2), y_))
    for k, byd in cells.items():
        done_ = Polygon()
        for d_ in sorted(byd):
            u_ = unary_union([g_ for g_, _ in byd[d_]]).simplify(1.0).difference(done_); done_ = done_.union(u_); y0_ = min(v_ for _, v_ in byd[d_])
            for q_ in getattr(u_.buffer(0), 'geoms', [u_.buffer(0)]):
                if q_.geom_type != 'Polygon' or q_.area < 4: continue
                pcs = [q_] if not q_.interiors else [t_ for t_ in __import__('shapely').constrained_delaunay_triangles(q_).geoms]   # niente buchi: triangoli
                for t_ in pcs:
                    r = list(t_.exterior.coords)[:-1]; _bit.append((r, y0_)); blocks.append(r)
else:
  for p in polys:
    c0 = p.centroid; cells.setdefault((int(c0.x // CH), int(c0.y // CH)), []).append(p.buffer(5, join_style=2))
  for k, ps in cells.items(): blocks += rings_of(unary_union(ps).simplify(1.0))
from shapely.strtree import STRtree as _STR
_ptree = _STR(polys)
for r in ([] if CITY.get('blocks_by_decade') else blocks):
    by = urban_year(*Polygon(r).centroid.coords[0]) if (urban_year and hist) else 0
    if CITY.get('blocks_by_building'):   # l'isolato compare col suo edificio vero piu' vecchio (non con la zona: lastre grigie nel medioevo)
        _ii = _ptree.query(Polygon(r))
        if len(_ii): by = max(by, min(polys_y[i_] for i_ in _ii))
    _bit.append((r, by))
if CITY.get('urban_ground_timed') and _PH:   # opt-in (Boston): nessun isolato prima che il terreno sotto sia riempito
    _wg = [Polygon(p_['r']).buffer(0) for p_ in _PH if p_['from'] > -9000]; _wf = [p_['from'] for p_ in _PH if p_['from'] > -9000]
    _wt = _STR(_wg)
    def _wy(r_):
        q_ = Polygon(r_).buffer(0); cov_ = {}
        for i_ in _wt.query(q_, predicate='intersects'): cov_[_wf[i_]] = cov_.get(_wf[i_], 0) + q_.intersection(_wg[i_]).area
        return max([f_ for f_, a_ in cov_.items() if a_ > 0.2 * q_.area] or [-9999])
    _bit = [(r_, max(y_, _wy(r_))) for r_, y_ in _bit]
if CITY.get('no_blocks'): _bit = []   # opt-in (Venezia): le lastre per cella coprivano corti vuote e, sovrapposte, davano strisce nere
BO = chunked('blocks', _bit, 0.12, mat('blocks', srgb(ST.get('blocks', '#b4ab9c')), 0.9), 'appear')
def night_glow(m_, base, peak, scale=0.035):
    """di notte il suolo urbano e gli isolati fanno la luce dei lampioni: bagliore arancio (sodio) di fondo + punti piu' forti
    ogni ~1/scale m (Siviglia, Fabio 23 ott: "mancano tutte le luci stradali")"""
    N_ = m_.node_tree.nodes; L_ = m_.node_tree.links.new; b_ = [n for n in N_ if n.bl_idname == 'ShaderNodeBsdfPrincipled'][0]
    tc_ = N_.new('ShaderNodeTexCoord'); vo_ = N_.new('ShaderNodeTexVoronoi'); vo_.inputs['Scale'].default_value = scale; L_(tc_.outputs['Object'], vo_.inputs['Vector'])
    mr_ = N_.new('ShaderNodeMapRange'); L_(vo_.outputs['Distance'], mr_.inputs['Value']); mr_.inputs['From Min'].default_value = 0.0; mr_.inputs['From Max'].default_value = 0.16
    mr_.inputs['To Min'].default_value = peak; mr_.inputs['To Max'].default_value = base
    b_.inputs['Emission Color'].default_value = (*srgb(ST.get('night_lamp', '#ffa955')), 1); L_(mr_.outputs[0], b_.inputs['Emission Strength'])
if NIGHT and ST.get('night_ground'):
    night_glow(BO[0].active_material, _ng_b := ST['night_ground'][2], _ng_b * 4) if BO else None
    _ng = ST['night_ground']
    for _o in UG if UG_FOOT else []:
        if _o.active_material and not _o.active_material.get('_glow'): night_glow(_o.active_material, _ng[0], _ng[1]); _o.active_material['_glow'] = 1
# isolati non ancora urbanizzati: spostati sotto terra (indici stabili, cosi' gli alberi non saltano)
hg = bpy.data.node_groups.new('hide', 'GeometryNodeTree')
hg.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); hg.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
HN = hg.nodes; HL = hg.links.new; hi = HN.new('NodeGroupInput'); ho = HN.new('NodeGroupOutput')
hy = HN.new('ShaderNodeValue'); YEAR_NODES.append(hy); YEAR_NODES.extend(LAND_YEAR)
ha = HN.new('GeometryNodeInputNamedAttribute'); ha.data_type = 'FLOAT'; ha.inputs['Name'].default_value = 'yb'
hc = HN.new('ShaderNodeMath'); hc.operation = 'LESS_THAN'; HL(hy.outputs[0], hc.inputs[0]); HL(ha.outputs['Attribute'], hc.inputs[1])
hm = HN.new('ShaderNodeMath'); hm.operation = 'MULTIPLY'; hm.inputs[1].default_value = -1000; HL(hc.outputs[0], hm.inputs[0])
hx = HN.new('ShaderNodeCombineXYZ'); HL(hm.outputs[0], hx.inputs['Z'])
hs = HN.new('GeometryNodeSetPosition'); HL(hi.outputs[0], hs.inputs['Geometry']); HL(hx.outputs[0], hs.inputs['Offset']); HL(hs.outputs[0], ho.inputs[0])
fg = hg.copy(); fg.name = 'hide_after'
_a = [n for n in fg.nodes if n.bl_idname == 'GeometryNodeInputNamedAttribute'][0]; _a.inputs['Name'].default_value = 'fy'
_c = [n for n in fg.nodes if n.bl_idname == 'ShaderNodeMath' and n.operation == 'LESS_THAN'][0]; _c.operation = 'GREATER_THAN'
YEAR_NODES.append([n for n in fg.nodes if n.bl_idname == 'ShaderNodeValue'][0])
key_years()
log('isolati', len(blocks))
# parchi con alberi (data/parks.json opzionale: lista di anelli)
parks = json.load(open(f'{DATA}/parks.json')) if os.path.exists(f'{DATA}/parks.json') else []
if '--crop' in a: parks = [r for r in parks if cx0 < r[0][0] < cx1 and cy0 < r[0][1] < cy1]
if parks:
    _pit = []
    for r in parks:
        c_ = Polygon(r).centroid; py_ = urban_year(c_.x, c_.y) if (urban_year and hist) else 0
        for x0_, y0_, x1_, y1_, yr_ in CITY['parks']:   # parchi storici con anno noto (NYC: Central Park 1858)
            if x0_ < c_.x < x1_ and y0_ < c_.y < y1_: py_ = max(py_, yr_)
        for x0_, y0_, x1_, y1_, yr_ in CITY.get('parks_fixed', []):   # anno certo del parco, anche prima del quartiere (San Francisco: Golden Gate Park 1871)
            if x0_ < c_.x < x1_ and y0_ < c_.y < y1_: py_ = yr_
        if EM and EM_AREA.contains(c_): py_ = max(py_, EM['open_year'])   # niente giardini che galleggiano sulla laguna
        _pit.append(([tuple(v) for v in r], py_))
    PO = chunked('parks', _pit, 0.25, mat('grass', srgb(ST.get('grass', '#5d7a3a')), 1.0), 'appear')
    tm = mat('tree', srgb(ST.get('tree', '#3d5c2a')), 0.9)
    if CITY.get('tree_mesh') == 'octa':   # memoria: 6 vertici e 8 facce invece di 12 e 20 (Siviglia: 260.000 alberi nei parchi)
        _tm = bpy.data.meshes.new('tree'); _tm.from_pydata([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], [],
            [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])
        _tm.shade_smooth(); tree = bpy.data.objects.new('tree', _tm); sc.collection.objects.link(tree); tree.data.materials.append(tm)
    else:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); tree = bpy.context.object; tree.name = 'tree'; tree.data.materials.append(tm)
    tree.scale = (1, 1, 1.2); tree.hide_render = True; tree.hide_viewport = True
    tg_ = bpy.data.node_groups.new('trees', 'GeometryNodeTree')
    tg_.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); tg_.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    TN = tg_.nodes; TL = tg_.links.new; i_ = TN.new('NodeGroupInput'); o_ = TN.new('NodeGroupOutput')
    dp = TN.new('GeometryNodeDistributePointsOnFaces'); dp.inputs['Density'].default_value = float(opt('--parkdens', 1, str(CITY.get('park_trees', 0.012)))); TL(i_.outputs[0], dp.inputs['Mesh'])
    oi = TN.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = tree
    rv = TN.new('FunctionNodeRandomValue'); rv.data_type = 'FLOAT'
    fl = [x for x in rv.inputs if x.type == 'VALUE' and x.name in ('Min', 'Max')]; fl[0].default_value = CITY.get('tree_scale', [3.5, 6.5])[0]; fl[1].default_value = CITY.get('tree_scale', [3.5, 6.5])[1]
    rvo = [x for x in rv.outputs if x.type == 'VALUE'][0]
    pts_ = dp.outputs['Points']
    for x_, y_, r_ in CITY.get('tree_clear', []):   # opt-in (Bordeaux, stadio): niente alberi entro r m da (x, y); assente = invariato
        ps_ = TN.new('GeometryNodeInputPosition'); ds_ = TN.new('ShaderNodeVectorMath'); ds_.operation = 'DISTANCE'
        mz_ = TN.new('ShaderNodeVectorMath'); mz_.operation = 'MULTIPLY'; mz_.inputs[1].default_value = (1, 1, 0); TL(ps_.outputs[0], mz_.inputs[0])
        TL(mz_.outputs[0], ds_.inputs[0]); ds_.inputs[1].default_value = (x_, y_, 0)
        lt_ = TN.new('ShaderNodeMath'); lt_.operation = 'LESS_THAN'; lt_.inputs[1].default_value = r_; TL(ds_.outputs['Value'], lt_.inputs[0])
        dg_ = TN.new('GeometryNodeDeleteGeometry'); TL(pts_, dg_.inputs['Geometry']); TL(lt_.outputs[0], dg_.inputs['Selection']); pts_ = dg_.outputs['Geometry']
    ip = TN.new('GeometryNodeInstanceOnPoints'); TL(pts_, ip.inputs['Points']); TL(oi.outputs['Geometry'], ip.inputs['Instance']); TL(rvo, ip.inputs['Scale'])
    tr_ = TN.new('GeometryNodeTranslateInstances'); tr_.inputs['Translation'].default_value = (0, 0, CITY.get('tree_lift', 4)); TL(ip.outputs[0], tr_.inputs['Instances'])
    if os.path.exists(f'{DATA}/veg_excl.json'):   # opt-in (San Francisco): niente alberi in questi rettangoli; tolti dopo la distribuzione, il resto resta identico
        _pts = dp.outputs['Points']
        for r_ in json.load(open(f'{DATA}/veg_excl.json')):
            ps_ = TN.new('GeometryNodeInputPosition'); xy_ = TN.new('ShaderNodeSeparateXYZ'); TL(ps_.outputs[0], xy_.inputs[0]); in_ = None
            for ax_, op_, v_ in ((0, 'GREATER_THAN', min(q[0] for q in r_)), (0, 'LESS_THAN', max(q[0] for q in r_)), (1, 'GREATER_THAN', min(q[1] for q in r_)), (1, 'LESS_THAN', max(q[1] for q in r_))):
                m_ = TN.new('ShaderNodeMath'); m_.operation = op_; m_.inputs[1].default_value = v_; TL(xy_.outputs[ax_], m_.inputs[0])
                if in_ is None: in_ = m_.outputs[0]
                else:
                    k_ = TN.new('ShaderNodeMath'); k_.operation = 'MULTIPLY'; TL(in_, k_.inputs[0]); TL(m_.outputs[0], k_.inputs[1]); in_ = k_.outputs[0]
            dg_ = TN.new('GeometryNodeDeleteGeometry'); dg_.domain = 'POINT'; TL(_pts, dg_.inputs['Geometry']); TL(in_, dg_.inputs['Selection']); _pts = dg_.outputs['Geometry']
        TL(_pts, ip.inputs['Points'])
    jg = TN.new('GeometryNodeJoinGeometry'); TL(tr_.outputs[0], jg.inputs[0]); TL(i_.outputs[0], jg.inputs[0])
    rz_ = TN.new('GeometryNodeRealizeInstances'); TL(jg.outputs[0], rz_.inputs[0]); TL(rz_.outputs[0], o_.inputs[0])
    for o_ in PO: o_.modifiers.new('trees', 'NODES').node_group = tg_
    log('parchi', len(parks))
TREES = tg_ if parks else None
# opt-in (Firenze): DATA/green.json [{"r", "y"}] parchi storici con anno (Cascine) e DATA/woods.npz alberi veri (x, y, s, yr)
if os.path.exists(f'{DATA}/green.json'):
    _gj = json.load(open(f'{DATA}/green.json'))
    for k_, col_ in (('lawn', ST.get('park_lawn', '#6f8a45')), ('wood', ST.get('park_wood', '#33492a'))):
        _it = [([tuple(v_) for v_ in g_['r']], g_['y']) for g_ in _gj if g_.get('k', 'lawn') == k_]
        if _it: chunked('green_' + k_, _it, 0.07, mat(k_ + '_park', srgb(col_), 1.0), 'appear', binw=10.0)
if os.path.exists(f'{DATA}/woods.npz'):
    import numpy as _wt
    _z = _wt.load(f'{DATA}/woods.npz'); _tm = bpy.data.meshes.new('wtree')
    _tm.from_pydata([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1.3), (0, 0, -1)], [], [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])
    _wm = [mat('wtree%d' % i_, srgb(c_), 0.95) for i_, c_ in enumerate(ST.get('wood_tones', ['#3d5232', '#4b5e38', '#66744c']))]
    _protos = []
    for i_, m_ in enumerate(_wm):
        me_ = _tm.copy(); me_.materials.append(m_); o_ = bpy.data.objects.new('wtree_proto%d' % i_, me_); sc.collection.objects.link(o_); o_.hide_render = True; o_.hide_viewport = True; _protos.append(o_)
    def _wgroup(proto):
        g_ = bpy.data.node_groups.new('wtrees', 'GeometryNodeTree')
        g_.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g_.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
        N_ = g_.nodes; i__ = N_.new('NodeGroupInput'); o__ = N_.new('NodeGroupOutput')
        at_ = N_.new('GeometryNodeInputNamedAttribute'); at_.data_type = 'FLOAT'; at_.inputs['Name'].default_value = 'ts'
        oi_ = N_.new('GeometryNodeObjectInfo'); oi_.inputs['Object'].default_value = proto
        ip_ = N_.new('GeometryNodeInstanceOnPoints'); g_.links.new(i__.outputs[0], ip_.inputs['Points']); g_.links.new(oi_.outputs['Geometry'], ip_.inputs['Instance'])
        g_.links.new(at_.outputs['Attribute'], ip_.inputs['Scale']); g_.links.new(ip_.outputs[0], o__.inputs[0]); return g_
    _grp = [_wgroup(p_) for p_ in _protos]
    _x, _y, _s, _yr = _z['x'].astype(float), _z['y'].astype(float), _z['s'].astype(float), _z['yr'].astype(float)
    _tone = _wt.random.default_rng(5).choice(3, len(_x), p=[0.45, 0.35, 0.2])
    _zz = _s * 0.8 + (dem_at(_x, _y) if dem_at else 0.0)
    if ST.get('casc_tones'):   # parco storico (yr > 0): chiome piu' scure dei boschi di collina
        for i_, c_ in enumerate(ST['casc_tones']):
            m_ = mat('ctree%d' % i_, srgb(c_), 0.95); me_ = _tm.copy(); me_.materials.clear(); me_.materials.append(m_)
            o_ = bpy.data.objects.new('wtree_cproto%d' % i_, me_); sc.collection.objects.link(o_); o_.hide_render = True; o_.hide_viewport = True; _grp.append(_wgroup(o_))
    for yr_ in _wt.unique(_yr):
        for t_ in range(3):
            k_ = (_yr == yr_) & (_tone == t_)
            if not k_.any(): continue
            me_ = bpy.data.meshes.new('water_free_woods_%d_%d' % (int(yr_), t_)); me_.from_pydata(_wt.c_[_x[k_], _y[k_], _zz[k_]].tolist(), [], [])
            at_ = me_.attributes.new('ts', 'FLOAT', 'POINT'); at_.data.foreach_set('value', _s[k_].astype(_wt.float32))
            o_ = bpy.data.objects.new('water_woods_%d_%d' % (int(yr_), t_), me_); sc.collection.objects.link(o_)   # nome 'water*': il blocco rilievo non lo solleva di nuovo
            o_.modifiers.new('t', 'NODES').node_group = _grp[t_ + (3 if yr_ > 0 and len(_grp) > 3 else 0)]
            if yr_ > 0: VIS.append((o_, 'appear', float(yr_)))
    log('alberi veri (boschi, Cascine):', len(_x))
if TREES and FOREST:
    t3 = TREES.copy(); d3 = [n for n in t3.nodes if n.bl_idname == 'GeometryNodeDistributePointsOnFaces'][0]; d3.inputs['Density'].default_value = float(opt('--forest', 1, '0.0015'))
    # radure e campi: selezione con rumore (circa meta' boschi, meta' campi)
    N3 = t3.nodes; L3 = t3.links.new; nz3 = N3.new('ShaderNodeTexNoise'); nz3.inputs['Scale'].default_value = 0.0009
    ps3 = N3.new('GeometryNodeInputPosition'); L3(ps3.outputs[0], nz3.inputs['Vector'])
    gt3 = N3.new('ShaderNodeMath'); gt3.operation = 'GREATER_THAN'; gt3.inputs[1].default_value = 0.5; L3(nz3.outputs['Fac'], gt3.inputs[0])
    L3(gt3.outputs[0], d3.inputs['Selection'])
    jg3 = [n for n in N3 if n.bl_idname == 'GeometryNodeJoinGeometry'][0]
    for l_ in list(t3.links):
        if l_.to_node == jg3 and l_.from_node.bl_idname == 'NodeGroupInput': t3.links.remove(l_)
    for o_ in FOREST: o_.modifiers.new('trees', 'NODES').node_group = t3
if TREES:
    t2 = TREES.copy(); [n for n in t2.nodes if n.bl_idname == 'GeometryNodeDistributePointsOnFaces'][0].inputs['Density'].default_value = float(CITY.get('block_trees', 0.0018))
    for o_ in BO: o_.modifiers.new('trees', 'NODES').node_group = t2
# ---------- vegetazione ISTANZIATA (Siviglia, 23 ott): boschi di riva lungo il fiume del 1248, alberi sparsi nella vega,
# orti attorno alle mura. Istanze Geometry Nodes NON realizzate: Cycles tiene una sola copia dell'albero (memoria quasi zero).
# Ogni albero sparisce quando la sua cella da 120 m si urbanizza (CELLMIN) o quando il suo terreno diventa acqua (canali).
# Oggetti divisi per anno di sparizione (passo 4 anni): ognuno si sposta una volta sola nella vita del video.
if CITY.get('vegetation'):
    import numpy as _vn
    from shapely import contains_xy as _cxy
    _VC = CITY['vegetation']; _rng = _vn.random.default_rng(7)
    _VD = float(os.environ.get('VEGDENS', _VC.get('density', 1.0))); _VS = float(os.environ.get('VEGSCALE', _VC.get('scale_mul', 1.0))); _VQ = _VD ** -0.5   # density: frazione di alberi (griglia: passo / sqrt(density)); scale_mul: chioma piu' grande a compensazione
    _land48 = unary_union([lgeom] + [Polygon(ph_['r']).buffer(0) for ph_ in _PH if ph_['from'] <= 1248 < ph_['to']]) if _PH else lgeom
    _box = sbox(*_VC.get('box', CITY['core_box']))
    _l48 = _land48.intersection(_box)
    def _smooth_noise(xs, ys, cell, seed):
        g_ = _vn.random.default_rng(seed); x0_, y0_, x1_, y1_ = _box.bounds
        nx_, ny_ = int((x1_ - x0_) / cell) + 2, int((y1_ - y0_) / cell) + 2; F_ = g_.random((ny_, nx_))
        fx = (xs - x0_) / cell; fy = (ys - y0_) / cell; ix = _vn.clip(fx.astype(int), 0, nx_ - 2); iy = _vn.clip(fy.astype(int), 0, ny_ - 2); tx = fx - ix; ty = fy - iy
        tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty)
        return F_[iy, ix] * (1 - tx) * (1 - ty) + F_[iy, ix + 1] * tx * (1 - ty) + F_[iy + 1, ix] * (1 - tx) * ty + F_[iy + 1, ix + 1] * tx * ty
    def _grid(geom, step, keep=1.0):
        x0_, y0_, x1_, y1_ = geom.bounds
        xs, ys = _vn.meshgrid(_vn.arange(x0_, x1_, step), _vn.arange(y0_, y1_, step)); xs = xs.ravel() + _rng.uniform(-step * .45, step * .45, xs.size); ys = ys.ravel() + _rng.uniform(-step * .45, step * .45, ys.size)
        m_ = _cxy(geom, xs, ys) & (_rng.random(xs.size) < keep); return xs[m_], ys[m_]
    _pts = []   # (x, y, scala, tipo)
    # 1) boschi di riva: fascia 8-70 m dalla riva del fiume del 1248
    _bnd = _l48.boundary
    _band = _l48.intersection(_bnd.buffer(_VC.get('river_w', 70))).difference(_bnd.buffer(8))
    xs, ys = _grid(_band, _VC.get('river_step', 10) * _VQ, 0.8); _pts.append((xs, ys, _rng.uniform(3.5, 6.5, xs.size), 0))
    # 2) vega: alberi a gruppi (siepi, boschetti) e qualche albero isolato, entro un raggio dal centro
    _vr = sbox(-_VC.get('vega_r', 9000), -_VC.get('vega_r', 9000), _VC.get('vega_r', 9000), _VC.get('vega_r', 9000)).intersection(_l48)
    xs, ys = _grid(_vr, _VC.get('vega_step', 24) * _VQ)
    nz_ = _smooth_noise(xs, ys, 180.0, 11); m_ = (nz_ > _VC.get('vega_clump', 0.66)) | (_rng.random(xs.size) < 0.015)
    xs, ys = xs[m_], ys[m_]; _pts.append((xs, ys, _rng.uniform(3.0, 5.5, xs.size), 1))
    # 3) orti attorno alle mura del 1248: anello fino a 700 m, a chiazze, filari fitti
    try: _WP = __import__(CITY['hist']).WALL_P
    except Exception: _WP = None
    if _WP is not None:
        _ring = _WP.buffer(_VC.get('orchard_r', 700)).difference(_WP.buffer(25)).intersection(_l48)
        xs, ys = _grid(_ring, _VC.get('orchard_step', 8) * _VQ)
        nz_ = _smooth_noise(xs, ys, 120.0, 23); m_ = nz_ > 0.5; xs, ys = xs[m_], ys[m_]; _pts.append((xs, ys, _rng.uniform(2.2, 3.4, xs.size), 2))
    X = _vn.concatenate([p_[0] for p_ in _pts]); Y = _vn.concatenate([p_[1] for p_ in _pts]); SC = _vn.concatenate([p_[2] for p_ in _pts]) * _VS; K = _vn.concatenate([_vn.full(p_[0].size, p_[3]) for p_ in _pts])
    # anno di sparizione: cella urbanizzata (CELLMIN, 120 m) o terreno che diventa acqua (finestre di terra che finiscono)
    VY = _vn.full(X.size, 99999.0)
    if CELLMIN is not None:
        kx = ((X - core.bounds[0]) // 120.0).astype(int); ky = ((Y - core.bounds[1]) // 120.0).astype(int)
        VY = _vn.array([CELLMIN.get((int(a_), int(b_)), 99999) for a_, b_ in zip(kx, ky)], dtype=float)
    for ph_ in _PH:
        if ph_['from'] <= 1248 < ph_['to'] < 9000:
            mm_ = _cxy(Polygon(ph_['r']).buffer(0), X, Y); VY[mm_] = _vn.minimum(VY[mm_], ph_['to'])
    for bx_, yv_ in CITY.get('veg_clear', []):   # cantieri senza edifici nelle celle (Expo 92: tutta l'isola sgombrata dal 1989)
        mm_ = (X > bx_[0]) & (X < bx_[2]) & (Y > bx_[1]) & (Y < bx_[3]); VY[mm_] = _vn.minimum(VY[mm_], yv_)
    if _VC.get('skip_water'):   # opt-in (Genova): niente alberi dove la terra nasce dopo il 1248 (mare prima dei riempimenti)
        for ph_ in _PH:
            if ph_['from'] > 1248: VY[_cxy(Polygon(ph_['r']).buffer(10), X, Y)] = 0
    for cx_, cy_, cr_ in _VC.get('skip_circles', []):   # opt-in (Genova): radure (la punta della Lanterna e' roccia)
        VY[_vn.hypot(X - cx_, Y - cy_) < cr_] = 0
    keep_ = VY > 1250; X, Y, SC, K, VY = X[keep_], Y[keep_], SC[keep_], K[keep_], VY[keep_]
    # tre forme di albero (tonda, pioppo stretto e alto, ombrello basso tipo pino/olivo), base della chioma a terra;
    # scala, rotazione e tono casuali per albero; la forma si sceglie per zona (rive: piu' pioppi; vega: piu' ombrelli)
    _vm = bpy.data.materials.new('veg'); _vm.use_nodes = True; _VN = _vm.node_tree.nodes; _VL = _vm.node_tree.links.new; _vb = _VN['Principled BSDF']; _vb.inputs['Roughness'].default_value = 0.9
    _oi = _VN.new('ShaderNodeObjectInfo'); _vr_ = _VN.new('ShaderNodeValToRGB'); _VL(_oi.outputs['Random'], _vr_.inputs[0])
    _VCOL = _VC.get('colors', ['#34431f', '#465530', '#5a6334', '#3d4a28'])
    _vr_.color_ramp.elements[0].color = (*srgb(_VCOL[0]), 1); _vr_.color_ramp.elements[1].color = (*srgb(_VCOL[-1]), 1)
    for i_, c_ in enumerate(_VCOL[1:-1]): _e = _vr_.color_ramp.elements.new((i_ + 1) / (len(_VCOL) - 1)); _e.color = (*srgb(c_), 1)
    _VL(_vr_.outputs[0], _vb.inputs['Base Color']); _vm = hazeify(_vm)
    _protos = []
    for nm_, (sx_, sy_, sz_), sub_ in (('round', (1.0, 1.0, 0.85), 2), ('poplar', (0.55, 0.55, 1.9), 2), ('umbrella', (1.35, 1.35, 0.5), 2)):
        _pm = bpy.data.meshes.new('veg_' + nm_); _bmp = bmesh.new(); bmesh.ops.create_icosphere(_bmp, subdivisions=sub_, radius=1.0)
        for v_ in _bmp.verts: v_.co.x *= sx_; v_.co.y *= sy_; v_.co.z = v_.co.z * sz_ + sz_ * 0.95 + (0.9 if nm_ == 'umbrella' else 0.3)   # chioma sopra il suolo (ombrello: tronco piu' alto)
        _bmp.to_mesh(_pm); _bmp.free(); _pm.shade_smooth(); _pm.materials.append(_vm)
        _po = bpy.data.objects.new('vegproto_' + nm_, _pm); sc.collection.objects.link(_po); _po.hide_render = True; _po.hide_viewport = True; _protos.append(_po)
    _PK = {0: [0.40, 0.48, 0.12], 1: [0.55, 0.12, 0.33], 2: [0.85, 0.0, 0.15]}   # probabilita' delle forme per tipo (riva, vega, orti)
    KD = _vn.zeros(K.size)
    for k_, p_ in _PK.items():
        m_ = K == k_; KD[m_] = _rng.choice(3, size=int(m_.sum()), p=p_)
    vg_ = bpy.data.node_groups.new('veg', 'GeometryNodeTree')
    vg_.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); vg_.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    GN_ = vg_.nodes; GL_ = vg_.links.new; gi_ = GN_.new('NodeGroupInput'); go_ = GN_.new('NodeGroupOutput')
    m2p = GN_.new('GeometryNodeMeshToPoints'); GL_(gi_.outputs[0], m2p.inputs['Mesh'])
    g2i = GN_.new('GeometryNodeGeometryToInstance')
    for po_ in _protos:
        ob_ = GN_.new('GeometryNodeObjectInfo'); ob_.inputs['Object'].default_value = po_; GL_(ob_.outputs['Geometry'], g2i.inputs[0])
    na_ = GN_.new('GeometryNodeInputNamedAttribute'); na_.data_type = 'FLOAT'; na_.inputs['Name'].default_value = 'sc'
    nk_ = GN_.new('GeometryNodeInputNamedAttribute'); nk_.data_type = 'INT'; nk_.inputs['Name'].default_value = 'kd'
    rs_ = GN_.new('FunctionNodeRandomValue'); rs_.data_type = 'FLOAT_VECTOR'; rs_.inputs['Min'].default_value = (0.85, 0.85, 0.8); rs_.inputs['Max'].default_value = (1.15, 1.15, 1.2); rs_.inputs['Seed'].default_value = 5
    sv_ = GN_.new('ShaderNodeVectorMath'); sv_.operation = 'SCALE'; GL_(rs_.outputs['Value'], sv_.inputs[0]); GL_(na_.outputs['Attribute'], sv_.inputs['Scale'])
    rr_ = GN_.new('FunctionNodeRandomValue'); rr_.data_type = 'FLOAT_VECTOR'; rr_.inputs['Max'].default_value = (0.08, 0.08, 6.283); rr_.inputs['Seed'].default_value = 9
    ip_ = GN_.new('GeometryNodeInstanceOnPoints'); GL_(m2p.outputs[0], ip_.inputs['Points']); GL_(g2i.outputs[0], ip_.inputs['Instance'])
    ip_.inputs['Pick Instance'].default_value = True; GL_(nk_.outputs['Attribute'], ip_.inputs['Instance Index'])
    GL_(sv_.outputs['Vector'], ip_.inputs['Scale']); GL_(rr_.outputs['Value'], ip_.inputs['Rotation']); GL_(ip_.outputs[0], go_.inputs[0])
    _bins = {}
    for i_ in range(X.size): _bins.setdefault(int(VY[i_] // 4) if VY[i_] < 9000 else 99999, []).append(i_)
    for k_, idx_ in _bins.items():
        me_ = bpy.data.meshes.new(f'veg_{k_}'); ii_ = _vn.array(idx_)
        me_.vertices.add(len(ii_)); co_ = _vn.zeros((len(ii_), 3)); co_[:, 0] = X[ii_]; co_[:, 1] = Y[ii_]; me_.vertices.foreach_set('co', co_.ravel())
        me_.attributes.new('sc', 'FLOAT', 'POINT').data.foreach_set('value', SC[ii_])
        me_.attributes.new('kd', 'INT', 'POINT').data.foreach_set('value', KD[ii_].astype(int)); me_.update()
        o_ = bpy.data.objects.new(f'veg_{k_}', me_); sc.collection.objects.link(o_); o_.modifiers.new('veg', 'NODES').node_group = vg_
        VIS.append((o_, 'vanish', k_ * 4 if k_ != 99999 else 99999))
    log('vegetazione istanziata:', X.size, 'alberi (riva', int((K == 0).sum()), ', vega', int((K == 1).sum()), ', orti', int((K == 2).sum()), ') in', len(_bins), 'oggetti')
# acqua: piccole onde in rilievo, riflessi
bm = bmesh.new(); s = 400000
WZ = float(CITY.get('water_z', -2))   # canali stretti: l'acqua riflette il sotto della terra (macchie nere) se e' troppo bassa
bm.faces.new([bm.verts.new(v) for v in [(-s, -s, WZ), (s, -s, WZ), (s, s, WZ), (-s, s, WZ)]])
wm = mat('water', srgb(ST.get('water', '#24363c')), ST.get('water_rough', 0.08), haze=False); nt = wm.node_tree
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = ST.get('wave_scale', 0.08); nz.inputs['Detail'].default_value = 6
bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = ST.get('wave_strength', 0.08); nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], nz.inputs['Vector'])
nt.links.new(bp.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])
if ST.get('water_coat'):   # city.look.water_coat: riflesso del cielo in piu' sull'acqua (strato coat liscio); senza chiave nulla cambia
    _pb = nt.nodes['Principled BSDF']; _pb.inputs['Coat Weight'].default_value = float(ST['water_coat']); _pb.inputs['Coat Roughness'].default_value = 0.03
if ST.get('water_glint'):   # city.look.water_glint: rugosita' minima (base e coat) -> il sole speculare sull'acqua si allarga e perde il picco (niente macchia bianca); il riflesso del cielo resta; senza chiave nulla cambia
    _pb = nt.nodes['Principled BSDF']; _pb.inputs['Roughness'].default_value = max(float(ST['water_glint']), _pb.inputs['Roughness'].default_value)
    if ST.get('water_coat'): _pb.inputs['Coat Roughness'].default_value = max(float(ST['water_glint']), _pb.inputs['Coat Roughness'].default_value)
if 'water_spec' in ST:   # city.style.water_spec: riflesso speculare dell'acqua (0.5 = Blender); basso = niente striscia bianca di sole sul fiume; senza chiave nulla cambia
    nt.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = float(ST['water_spec'])
if 'water_ior' in ST:   # opt-in (Firenze): IOR basso = niente chiazza bianca del cielo sul fiume anche di taglio
    nt.nodes['Principled BSDF'].inputs['IOR'].default_value = float(ST['water_ior'])
if ST.get('water2'):   # due toni d'acqua a chiazze grandi (correnti, fondali): l'acqua non e' piu' una tinta piatta
    _wn = nt.nodes.new('ShaderNodeTexNoise'); _wn.inputs['Scale'].default_value = 0.0012; _wn.inputs['Detail'].default_value = 3; nt.links.new(tc.outputs['Object'], _wn.inputs['Vector'])
    _wr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(_wn.outputs['Fac'], _wr.inputs[0])
    _wr.color_ramp.elements[0].position = 0.35; _wr.color_ramp.elements[0].color = (*srgb(ST['water']), 1)
    _wr.color_ramp.elements[1].position = 0.7; _wr.color_ramp.elements[1].color = (*srgb(ST['water2']), 1)
    nt.links.new(_wr.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
obj('water', bm, hazeify(wm))
# piene (DATA/floods.json [{"r": ring, "y", "y1", "depth", "name"}], come fires.json): superficie d'acqua appoggiata sul DEM
# (quota rilievo + depth) sopra il ring, visibile solo in [y, y1 + 0.02]; compare e sparisce di colpo (niente salita graduale).
# Materiale = copia dell'acqua, color fango se esiste la chiave di stile 'flood_water'. Gli edifici restano e stanno nell'acqua.
# Il nome inizia per 'water' cosi' il blocco rilievo qui sotto non la solleva una seconda volta (la quota DEM e' gia' nei vertici).
if os.path.exists(f'{DATA}/floods.json'):
    _fl = json.load(open(f'{DATA}/floods.json')); _fm = wm.copy(); _fp = _fm.node_tree.nodes['Principled BSDF']
    if ST.get('flood_water'):
        for l_ in list(_fp.inputs['Base Color'].links): _fm.node_tree.links.remove(l_)
        _fp.inputs['Base Color'].default_value = (*srgb(ST['flood_water']), 1); _fp.inputs['Roughness'].default_value = ST.get('flood_rough', 0.25)
    for fl_ in _fl:
        pg_ = Polygon(fl_['r']).buffer(0); gx0_, gy0_, gx1_, gy1_ = pg_.bounds; cs_ = float(fl_.get('cs', 30.0)); nx_ = int((gx1_ - gx0_) / cs_) + 2; ny_ = int((gy1_ - gy0_) / cs_) + 2
        def zf_(i, j):
            x_, y_ = gx0_ + i * cs_, gy0_ + j * cs_
            return float(dem_at(x_, y_)) + fl_['depth'] if dem_at else fl_['depth']
        bf_ = bmesh.new(); vs_ = {}
        def vf_(i, j):
            if (i, j) not in vs_: vs_[(i, j)] = bf_.verts.new((gx0_ + i * cs_, gy0_ + j * cs_, zf_(i, j)))
            return vs_[(i, j)]
        for i in range(nx_):
            for j in range(ny_):
                if pg_.contains(Point(gx0_ + (i + .5) * cs_, gy0_ + (j + .5) * cs_)): bf_.faces.new([vf_(i, j), vf_(i + 1, j), vf_(i + 1, j + 1), vf_(i, j + 1)])
        if bf_.faces:
            o_ = obj('water_flood_' + str(int(fl_['y'])), bf_, hazeify(_fm)); VIS.append((o_, 'window', (fl_['y'] - 0.0004, fl_['y1'] + 0.02)))
    log('piene', len(_fl))
log('terra', len(land), 'poligoni')

# ---------- monumenti: parti che crescono dalla loro base, ognuna col suo anno ----------
PARTS = []
def _lmesh(pt):
    bm_ = bmesh.new(); col_ = bm_.loops.layers.color.new('col'); t_ = pt['t']
    zb = pt.get('zbase', pt.get('z0', 0.0))
    cc = (*srgb(pt['c']), pt.get('a', 1.0)); ct = (*srgb(pt.get('top', pt['c'])), 0.0)
    def face(vs, c_):
        try:
            f_ = bm_.faces.new(vs)
            for l_ in f_.loops: l_[col_] = c_
        except ValueError: pass
    def V(x, y, z): return bm_.verts.new((x, y, z - zb))
    def ring_ccw(r_):
        pg = Polygon(r_); rr = list(pg.exterior.coords)[:-1]
        return rr if pg.exterior.is_ccw else rr[::-1]
    def tube(rings_):   # anelli successivi (stesso numero di punti) uniti da quadrilateri
        for ra, rb in zip(rings_, rings_[1:]):
            n_ = len(ra)
            for i in range(n_): face((ra[i], ra[(i + 1) % n_], rb[(i + 1) % n_], rb[i]), cc)
    if t_ == 'prism':
        rr = ring_ccw(pt['r']); vb = [V(x, y, pt['z0']) for x, y in rr]; vt = [V(x, y, pt['z1']) for x, y in rr]
        face(vt, ct if 'top' in pt else (*cc[:3], 0.0)); tube([vb, vt])
    elif t_ == 'wedge':
        rr = ring_ccw(pt['r']); ax_, ay_ = pt['ax']; n_ = math.hypot(ax_, ay_); ax_, ay_ = ax_ / n_, ay_ / n_
        ss = [x * ax_ + y * ay_ for x, y in rr]; s0, s1 = min(ss), max(ss)
        vb = [V(x, y, pt['z0']) for x, y in rr]
        vt = [V(x, y, pt['za'] + (pt['zb'] - pt['za']) * (sv - s0) / (s1 - s0)) for (x, y), sv in zip(rr, ss)]
        face(vt, ct); tube([vb, vt])
    elif t_ == 'hip':
        mrr = Polygon(pt['r']).minimum_rotated_rectangle; c4 = list(mrr.exterior.coords)[:4]
        e1 = (c4[1][0] - c4[0][0], c4[1][1] - c4[0][1]); e2 = (c4[2][0] - c4[1][0], c4[2][1] - c4[1][1])
        if math.hypot(*e1) < math.hypot(*e2): c4 = c4[1:] + c4[:1]; e1, e2 = e2, e1
        Lw = math.hypot(*e1); Ww = math.hypot(*e2); u_ = (e1[0] / Lw, e1[1] / Lw); inset = min(Ww / 2, Lw / 2 - 0.1)
        cx_ = sum(p_[0] for p_ in c4) / 4; cy_ = sum(p_[1] for p_ in c4) / 4; z0_ = pt['z0']; zr = z0_ + pt['rh']
        r1 = V(cx_ - u_[0] * (Lw / 2 - inset), cy_ - u_[1] * (Lw / 2 - inset), zr); r2 = V(cx_ + u_[0] * (Lw / 2 - inset), cy_ + u_[1] * (Lw / 2 - inset), zr)
        if not Polygon(c4).exterior.is_ccw: c4 = c4[::-1]
        vc = [V(x, y, z0_) for x, y in c4]
        # assegna ogni lato al vertice del colmo piu' vicino: due trapezi e due triangoli
        def near(v_): return r1 if (v_.co.x - r1.co.x) ** 2 + (v_.co.y - r1.co.y) ** 2 < (v_.co.x - r2.co.x) ** 2 + (v_.co.y - r2.co.y) ** 2 else r2
        for i in range(4):
            a_, b_ = vc[i], vc[(i + 1) % 4]; na, nb = near(a_), near(b_)
            face((a_, b_, nb) if na is nb else (a_, b_, nb, na), cc)
    elif t_ in ('cyl', 'cone'):
        seg = int(pt.get('seg', 12)); r0 = pt.get('rad', pt.get('r0')); r1 = pt.get('rad', pt.get('r1'))
        ph = pt.get('phase', 0.0)   # rotazione del poligono (rad): ottagoni allineati all'edificio (Firenze)
        ra = [V(pt['cx'] + r0 * math.cos(ph + 2 * math.pi * i / seg), pt['cy'] + r0 * math.sin(ph + 2 * math.pi * i / seg), pt['z0']) for i in range(seg)]
        rb = [V(pt['cx'] + r1 * math.cos(ph + 2 * math.pi * i / seg), pt['cy'] + r1 * math.sin(ph + 2 * math.pi * i / seg), pt['z1']) for i in range(seg)]
        tube([ra, rb]); face(rb, (*cc[:3], 0.0))
    elif t_ == 'dome':
        seg = 20; rings_ = []
        for k in range(7):
            th = (math.pi / 2) * k / 6; rr_ = pt['rad'] * math.cos(th) + 1e-3; zz = pt['z0'] + pt['hz'] * math.sin(th)
            rings_.append([V(pt['cx'] + rr_ * math.cos(2 * math.pi * i / seg), pt['cy'] + rr_ * math.sin(2 * math.pi * i / seg), zz) for i in range(seg)])
        tube(rings_)
    elif t_ == 'beam':   # trave a sezione rettangolare tra due punti 3D (archi a segmenti, stralli, piloni inclinati); w orizzontale, h verticale
        p0 = pt['p0']; p1 = pt['p1']; dx_, dy_, dz_ = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx_ * dx_ + dy_ * dy_ + dz_ * dz_) or 1e-6; d_ = (dx_ / ln, dy_ / ln, dz_ / ln)
        hx, hy = -d_[1], d_[0]; hn = math.hypot(hx, hy)
        u_ = (hx / hn, hy / hn, 0.0) if hn > 1e-6 else (1.0, 0.0, 0.0)          # orizzontale, perpendicolare alla trave
        v_ = (d_[1] * u_[2] - d_[2] * u_[1], d_[2] * u_[0] - d_[0] * u_[2], d_[0] * u_[1] - d_[1] * u_[0])   # d x u
        if v_[2] < 0: v_ = (-v_[0], -v_[1], -v_[2])
        w2, h2 = pt['w'] / 2, pt['h'] / 2
        def rect(p_): return [V(p_[0] + su * w2 * u_[0] + sv * h2 * v_[0], p_[1] + su * w2 * u_[1] + sv * h2 * v_[1], p_[2] + su * w2 * u_[2] + sv * h2 * v_[2])
                              for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        ra, rb = rect(p0), rect(p1); tube([ra, rb]); face(ra[::-1], cc); face(rb, cc)
    elif t_ == 'helix':
        n_s = int(pt.get('n_strands', 1)); steps = 90; w2 = pt['w'] / 2
        for sd in range(n_s):
            rings_ = []
            for k in range(steps + 1):
                u_ = k / steps; ang = 2 * math.pi * pt['turns'] * u_ + 2 * math.pi * sd / n_s
                rr_ = pt['r0'] + (pt['r1'] - pt['r0']) * u_; zz = pt['z0'] + (pt['z1'] - pt['z0']) * u_
                cxk, cyk = pt['cx'] + rr_ * math.cos(ang), pt['cy'] + rr_ * math.sin(ang)
                rx, ry = math.cos(ang), math.sin(ang); tx_, ty_ = -ry, rx
                rings_.append([V(cxk - rx * w2, cyk - ry * w2, zz - w2), V(cxk + rx * w2, cyk + ry * w2, zz - w2),
                               V(cxk + rx * w2, cyk + ry * w2, zz + w2), V(cxk - rx * w2, cyk - ry * w2, zz + w2)])
            tube(rings_)
    bm_.normal_update()
    o_ = obj(f"lm_{pt['name']}_{len(PARTS)}", bm_, CM, LMCOL); o_.data.color_attributes.active_color_name = 'col'
    o_.location.z = zb; o_.scale.z = 0.0
    return o_, zb
# parti dei monumenti in una collezione a parte: dopo l'unione si stacca la collezione intera in un colpo (29 ott: rimuovere
# 16.874 oggetti uno per uno, anche con batch_remove, costava 13 minuti sul pod)
LMCOL = bpy.data.collections.new('lm_parts'); sc.collection.children.link(LMCOL)
if LM:
    _lp = LM['parts']
    if '--crop' in a: _lp = [p_ for p_ in _lp if cx0 < (p_['r'][0][0] if 'r' in p_ else p_['cx']) < cx1 and cy0 < (p_['r'][0][1] if 'r' in p_ else p_['cy']) < cy1]
    for pt in _lp:
        o_, zb = _lmesh(pt)
        if pt.get('noshadow') or (pt['t'] == 'beam' and pt['w'] < 0.6 and pt['h'] < 0.6): o_.visible_shadow = False   # stralli e tiranti: le ombre lunghe col sole basso disegnavano triangoli neri sui campi
        PARTS.append({'nm': pt.get('name'), 'obj': o_, 'z0': zb, 'zg': zb, 'gz': pt.get('gz'), 'b0': pt['y'], 'b1': pt['y'], 'd0': pt.get('d'), 'd1': pt.get('d')})
    log('monumenti costruiti:', len(PARTS), 'parti')
    if NIGHT and LM.get('lights'):   # lampadine di Tivoli: solo di notte
        _lc = [(1.0, 0.85, 0.55), (1.0, 0.25, 0.20), (0.35, 1.0, 0.45), (0.45, 0.65, 1.0)]
        _lmats = []
        for i_, c_ in enumerate(_lc):
            m_ = bpy.data.materials.new(f'bulb{i_}'); m_.use_nodes = True; N_ = m_.node_tree.nodes
            for n_ in list(N_):
                if n_.type != 'OUTPUT_MATERIAL': N_.remove(n_)
            e_ = N_.new('ShaderNodeEmission'); e_.inputs['Color'].default_value = (*c_, 1); e_.inputs['Strength'].default_value = ST.get('bulb', 18.0)
            m_.node_tree.links.new(e_.outputs[0], N_['Material Output'].inputs['Surface']); _lmats.append(m_)
        for i_ in range(4):
            bm_ = bmesh.new()
            for x_, y_, z_, k_ in LM['lights']:
                if k_ == i_: bmesh.ops.create_cube(bm_, size=ST.get('bulb_size', 0.9), matrix=__import__('mathutils').Matrix.Translation((x_, y_, z_)))
            o_ = obj(f'bulbs{i_}', bm_, _lmats[i_]); VIS.append((o_, 'appear', LM.get('lights_year', 1843)))
    json.dump(LM.get('labels', []), open(f'{OUT}/labels.json', 'w'))
# contesto (DATA/context.json, opt-in: solo se il file esiste; Madrid: cities/madrid/context.py): campi, alberi, casali, cantieri.
# Un oggetto per (colore, anno, fine, monumento seguito); il rilievo sotto li alza vertice per vertice come il resto del suolo.
if os.path.exists(f'{DATA}/context.json'):
    _cg = {}
    for it_ in json.load(open(f'{DATA}/context.json')):
        fol_ = it_.pop()['f'] if isinstance(it_[-1], dict) else None
        _cg.setdefault((it_[1], it_[2] if fol_ else math.floor(it_[2] / 5) * 5, it_[3] if fol_ else math.ceil(it_[3] / 5) * 5, fol_), []).append(it_)
    _bi = bmesh.new(); bmesh.ops.create_icosphere(_bi, subdivisions=1, radius=1.0); _bi.verts.ensure_lookup_table()
    _iv = [tuple(v_.co) for v_ in _bi.verts]; _if = [[v_.index for v_ in f_.verts] for f_ in _bi.faces]; _bi.free()
    _cm = {}
    for n_, ((col_, y_, d_, fol_), its_) in enumerate(sorted(_cg.items(), key=str)):
        V_, F_ = [], []
        def face_(pts_):
            k_ = len(V_); V_.extend(pts_); F_.append(list(range(k_, k_ + len(pts_))))
        for it_ in its_:
            kd_ = it_[0]
            if kd_ == 'q':
                r_ = it_[5]
                if sum((r_[i][0] - r_[i - 1][0]) * (r_[i][1] + r_[i - 1][1]) for i in range(len(r_))) > 0: r_ = r_[::-1]
                face_([(x_, y2_, it_[4]) for x_, y2_ in r_])
            elif kd_ == 'b':
                z0_, z1_, r_ = it_[4], it_[5], it_[6]
                if sum((r_[i][0] - r_[i - 1][0]) * (r_[i][1] + r_[i - 1][1]) for i in range(len(r_))) > 0: r_ = r_[::-1]
                face_([(x_, y2_, z1_) for x_, y2_ in r_])
                for i in range(len(r_)):
                    a_, b_ = r_[i - 1], r_[i]; face_([(*a_, z0_), (*b_, z0_), (*b_, z1_), (*a_, z1_)])
            elif kd_ == 'r':
                z_, h_, (p0, p1, p2, p3) = it_[4], it_[5], it_[6]
                m0 = ((p0[0] + p3[0]) / 2, (p0[1] + p3[1]) / 2, z_ + h_); m1 = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, z_ + h_)
                q0, q1, q2, q3 = [(*p_, z_) for p_ in (p0, p1, p2, p3)]
                face_([q0, q1, m1, m0]); face_([q2, q3, m0, m1]); face_([q1, q2, m1]); face_([q3, q0, m0])
            else:
                x_, y2_, rr_, hh_ = it_[4:8]; k_ = len(V_)
                V_.extend((x_ + vx * rr_, y2_ + vy * rr_, hh_ * 0.55 + vz * hh_ * 0.45) for vx, vy, vz in _iv)
                F_.extend([k_ + i for i in f_] for f_ in _if)
        me_ = bpy.data.meshes.new(f'ctx_{n_}'); me_.from_pydata(V_, [], F_); me_.update()
        if col_ not in _cm: _cm[col_] = mat(f'ctx_{col_}', srgb(col_), 0.95)
        me_.materials.append(_cm[col_]); o_ = bpy.data.objects.new(f'ctx_{n_}', me_); sc.collection.objects.link(o_)
        VIS.append((o_, 'window', (y_, d_)))
        if fol_: FIRE_LM[o_.name] = fol_
    log('contesto:', len(_cg), 'oggetti')
# ---------- rilievo (DATA/dem.npz: D = spostamento verticale in metri, griglia x0, y0, cell) ----------
# Dopo la costruzione: il suolo (terra, strade, parchi...) sale vertice per vertice di D(x, y). L'acqua resta piatta (il DEM
# e' gia' a zero vicino a ogni acqua). Edifici: gia' alzati rigidi alla costruzione (blocco "edifici"). Monumenti: rigidi
# del minimo sotto la parte, spostando la base della scala (crescono dal suolo, non da z = 0).
if dem_at:
    _done_me = set(); _nv = 0
    for pt in PARTS:
        o_ = pt['obj']; me_ = o_.data; _done_me.add(me_.name); n_ = len(me_.vertices)
        if not n_: continue
        co_ = _np.empty(n_ * 3); me_.vertices.foreach_get('co', co_); co_ = co_.reshape(-1, 3)
        dc_ = float(dem_at(*pt['gz'])) if pt.get('gz') else float(dem_at(co_[:, 0], co_[:, 1]).min()); pt['z0'] += dc_   # gz (opt-in, Genova): tutte le parti del monumento alla stessa quota; o_.location.z += dc_
    for o_ in bpy.data.objects:
        # fuori: acqua, edifici (gia' alzati), modelli istanziati (albero: e' un prototipo all'origine, non un oggetto in scena)
        if o_.type != 'MESH' or o_.hide_render or o_.name.startswith('water') or o_.name.startswith('city_') or o_.data.name in _done_me: continue
        me_ = o_.data; _done_me.add(me_.name)
        # suddivisione: le celle di terra sono quadrati da 120 m (1500 m fuori dal core) e le strade strisce lunghe; spostando
        # solo i loro vertici le colline diventavano sfaccettature piane con spigoli netti. Si tagliano a meta' i lati piu'
        # lunghi di DEM_EDGE dove c'e' rilievo, finche' non ce ne sono piu'. Il taglio dipende solo dai due estremi del lato:
        # due facce che condividono un lato lo tagliano uguale (niente fessure).
        for _it in range(8):
            ne_ = len(me_.edges)
            if not ne_: break
            ev_ = _np.empty(ne_ * 2, dtype=_np.int64); me_.edges.foreach_get('vertices', ev_); ev_ = ev_.reshape(-1, 2)
            vc_ = _np.empty(len(me_.vertices) * 3); me_.vertices.foreach_get('co', vc_); vc_ = vc_.reshape(-1, 3)
            pa_, pb_ = vc_[ev_[:, 0], :2], vc_[ev_[:, 1], :2]; ln_ = _np.hypot(*(pb_ - pa_).T)
            cand_ = ln_ > CITY.get('dem_edge_len', 45.0)
            if not cand_.any(): break
            pa_, pb_ = pa_[cand_] + [o_.location.x, o_.location.y], pb_[cand_] + [o_.location.x, o_.location.y]
            # memoria: si taglia solo dove il lato dritto si stacca dal rilievo (errore a 1/4, 1/2, 3/4 > dem_tol), oppure
            # dove c'e' rilievo e il lato e' molto lungo (dem_edge_max: limita l'errore dentro i triangoli grandi).
            # Pendii regolari e piana a quota costante restano con pochi vertici.
            da_, db_ = dem_at(pa_[:, 0], pa_[:, 1]), dem_at(pb_[:, 0], pb_[:, 1]); err_ = _np.zeros(len(da_)); dm_ = _np.maximum(da_, db_)
            for t_ in (0.25, 0.5, 0.75):
                dq_ = dem_at(pa_[:, 0] + (pb_[:, 0] - pa_[:, 0]) * t_, pa_[:, 1] + (pb_[:, 1] - pa_[:, 1]) * t_)
                err_ = _np.maximum(err_, _np.abs(dq_ - (da_ + (db_ - da_) * t_))); dm_ = _np.maximum(dm_, dq_)
            # lontano (sfondo fino a 40 km) l'errore ammesso cresce con la distanza: oltre 10 km cresce: a 20 km 3 m, a 40 km 8 m (memoria)
            dk_ = _np.maximum(1.0, _np.hypot((pa_[:, 0] + pb_[:, 0]) / 2, (pa_[:, 1] + pb_[:, 1]) / 2) / 2000.0 - 4.0)   # dentro 10 km come prima
            need_ = (err_ > CITY.get('dem_tol', 0.5) * dk_) | ((dm_ > 0.2) & (ln_[cand_] > CITY.get('dem_edge_max', 240.0) * dk_))
            sel_ = _np.flatnonzero(cand_)[need_]
            if not len(sel_): break
            bs_ = bmesh.new(); bs_.from_mesh(me_); bs_.edges.ensure_lookup_table()
            bmesh.ops.subdivide_edges(bs_, edges=[bs_.edges[i] for i in sel_], cuts=1, use_grid_fill=True)
            bmesh.ops.triangulate(bs_, faces=bs_.faces); bs_.to_mesh(me_); bs_.free()
        n_ = len(me_.vertices)
        if not n_: continue
        co_ = _np.empty(n_ * 3); me_.vertices.foreach_get('co', co_); co_ = co_.reshape(-1, 3)
        co_[:, 2] += dem_at(co_[:, 0] + o_.location.x, co_[:, 1] + o_.location.y)
        if o_.name.startswith(('streets', 'rails')): co_[:, 2] += float(CITY.get('road_lift', 0.0))   # opt-in (Firenze): sui colli il terreno bucava le strade a chiazze
        me_.vertices.foreach_set('co', co_.ravel()); me_.update(); _nv += n_
    if LM and LM.get('labels'):
        _lb = [dict(l_, z=round(l_['z'] + float(dem_at(l_['x'], l_['y'])), 1)) for l_ in LM['labels']]
        json.dump(_lb, open(f'{OUT}/labels.json', 'w'))
    log('rilievo applicato:', _nv, 'vertici, massimo %.0f m' % _D.max())
# modelli extra gia' alle quote vere (DATA/extra_mesh.json, opt-in; San Francisco: cities/sanfrancisco/tools/fix_long.py)
if os.path.exists(f'{DATA}/extra_mesh.json'):
    _xm = {}
    for n_, it_ in enumerate(json.load(open(f'{DATA}/extra_mesh.json'))):
        me_ = bpy.data.meshes.new(f'xm_{n_}'); me_.from_pydata(it_['v'], [], it_['f']); me_.update()
        if it_['n'] not in _xm: _xm[it_['n']] = mat('xm_' + it_['n'], srgb(it_['c']), 0.7 if it_['n'] == 'water' else 0.35 if it_['n'] in ('pool', 'glass', 'glasshi') else 0.88)
        me_.materials.append(_xm[it_['n']]); o_ = bpy.data.objects.new(f'xm_{n_}', me_); sc.collection.objects.link(o_)
        VIS.append((o_, 'window', (it_['on'] if it_['on'] is not None else -99999, it_['off'] if it_['off'] is not None else 99999)))
    log('modelli extra:', len(_xm), 'materiali')
# parti dei monumenti unite per (anno, fine, quota di base, ombra): sulla GPU ogni oggetto che cambia in un fotogramma costa
# ~12 ms (misurato sulla 5080, 23 ott); Siviglia 2.887 parti -> ~137 oggetti. Lo spostamento del rilievo di ogni parte entra
# nella geometria (relativo alla parte piu' bassa del gruppo), cosi' la base della crescita resta quella del gruppo.
# ---------- modelli veri (opt-in: SCHED['real_models']): sostituiscono le parti parametriche di un monumento ----------
# ogni modello e' tagliato in fasce orizzontali (per quota del baricentro dei poligoni); la crescita mostra le fasce dal basso (come una costruzione).
# 'spire' (opzionale): le facce della guglia (vicino alla punta) compaiono solo negli intervalli 'show' (anni propri del monumento).
RM = []
def _real_models():
    import numpy as _n
    global PARTS
    for r_ in ((SCHED or {}).get('real_models') or []):
        _pf = [x_.lower() for x_ in ([r_['replace']] if isinstance(r_['replace'], str) else r_['replace'])]; rep = [p_ for p_ in PARTS if any((p_['nm'] or '').lower().startswith(x_) for x_ in _pf)]
        if not rep: continue
        zb = min(p_['z0'] for p_ in rep)
        for p_ in rep:
            try: LMCOL.objects.unlink(p_['obj'])
            except Exception: pass
        PARTS = [p_ for p_ in PARTS if p_ not in rep]
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), r_['file']); before = set(bpy.data.objects)
        if path.endswith('.blend'):
            with bpy.data.libraries.load(path, link=False) as (src_, dst_): dst_.objects = list(src_.objects)
            for o_ in dst_.objects:
                if o_ is not None: sc.collection.objects.link(o_)
        else: bpy.ops.import_scene.gltf(filepath=path)
        bpy.context.view_layer.update()
        objs = [o_ for o_ in bpy.data.objects if o_ not in before and o_.type == 'MESH']
        mats = []; big = bmesh.new()
        for o_ in objs:
            t_ = bmesh.new(); t_.from_mesh(o_.data); off = len(mats); mats += [m_ for m_ in o_.data.materials] or [None]
            for f_ in t_.faces: f_.material_index = off + min(f_.material_index, max(0, len(o_.data.materials) - 1))
            bmesh.ops.transform(t_, matrix=o_.matrix_world, verts=t_.verts)
            me_ = bpy.data.meshes.new('rmtmp'); t_.to_mesh(me_); t_.free(); big.from_mesh(me_); bpy.data.meshes.remove(me_)
        for o_ in objs: bpy.data.objects.remove(o_, do_unlink=True)
        if r_.get('color'):
            mats = [mat('rm_' + _pf[0], srgb(r_['color']), r_.get('rough', 0.7))]
            for f_ in big.faces: f_.material_index = 0
            if r_.get('emit'):   # un po' di luce propria: i lati in ombra dei modelli con facce doppie restavano neri
                _b = [n_ for n_ in mats[0].node_tree.nodes if n_.type == 'BSDF_PRINCIPLED'][0]; _b.inputs['Emission Color'].default_value = (*srgb(r_['color']), 1); _b.inputs['Emission Strength'].default_value = float(r_['emit'])
        if r_.get('emit_tex') and not r_.get('color'):   # texture originali + la stessa texture in Emission: le ombre non diventano nere, i colori restano
            for m_ in mats:
                if m_ is None or not m_.use_nodes: continue
                nt_ = m_.node_tree; bs_ = [n_ for n_ in nt_.nodes if n_.type == 'BSDF_PRINCIPLED']
                if not bs_: continue
                b_ = bs_[0]; bc_ = b_.inputs['Base Color']
                if bc_.is_linked:
                    nt_.links.new(bc_.links[0].from_socket, b_.inputs['Emission Color'])
                else:
                    b_.inputs['Emission Color'].default_value = bc_.default_value
                b_.inputs['Emission Strength'].default_value = float(r_['emit_tex'])
                if 'Roughness' in b_.inputs and not b_.inputs['Roughness'].is_linked: b_.inputs['Roughness'].default_value = max(b_.inputs['Roughness'].default_value, float(r_.get('rough', 0.85)))
                if 'Metallic' in b_.inputs and not b_.inputs['Metallic'].is_linked: b_.inputs['Metallic'].default_value = 0.0
        if r_.get('strip'):   # toglie la lastra di piazza sotto al modello e centra sulla sola costruzione
            _zz = [v_.co.z for v_ in big.verts]; _thr = min(_zz) + float(r_['strip']) * (max(_zz) - min(_zz))
            bmesh.ops.delete(big, geom=[f_ for f_ in big.faces if all(v_.co.z < _thr for v_ in f_.verts)], context='FACES')
            bmesh.ops.delete(big, geom=[v_ for v_ in big.verts if not v_.link_faces], context='VERTS')
        zs = [v_.co.z for v_ in big.verts]; z0m, z1m = min(zs), max(zs); H = float(r_['height']); k_ = H / (z1m - z0m)
        xs = [v_.co.x for v_ in big.verts]; ys = [v_.co.y for v_ in big.verts]; cxm, cym = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        from mathutils import Matrix as _M
        rz = math.radians(float(r_.get('rot', 0.0)))
        if r_.get('facade_az') is not None:   # orientamento automatico: l'estremita' con le torri (quota alta) deve guardare verso 'facade_az' (gradi)
            _up = [v_ for v_ in big.verts if v_.co.z > z0m + 0.4 * (z1m - z0m) and v_.co.z < z0m + 0.8 * (z1m - z0m)]
            _tx = sum(v_.co.x for v_ in _up) / len(_up) - cxm; _ty = sum(v_.co.y for v_ in _up) / len(_up) - cym
            rz = math.radians(float(r_['facade_az'])) - math.atan2(_ty, _tx); log('orientamento: torri a', round(math.degrees(math.atan2(_ty, _tx))), 'gradi nel modello -> rotazione', round(math.degrees(rz)))
        bmesh.ops.transform(big, matrix=_M.Translation((float(r_['x']), float(r_['y']), 0)) @ _M.Rotation(rz, 4, 'Z') @ _M.Scale(k_, 4) @ _M.Translation((-cxm, -cym, -z0m)), verts=big.verts)
        if r_.get('fix_normals', True): bmesh.ops.recalc_face_normals(big, faces=big.faces)   # i modelli SketchUp hanno facce rovesciate (nere)
        big.faces.ensure_lookup_table()
        zc = _n.array([f_.calc_center_median().z for f_ in big.faces])
        nb = int(r_.get('bands', 48)); bi = _n.minimum(nb - 1, (zc / H * nb).astype(int)); sp = _n.zeros(len(zc), bool)
        if r_.get('spire'):
            tip = max(big.verts, key=lambda v_: v_.co.z); rr_ = float(r_['spire'].get('r', 0.07)) * H
            for j_, f_ in enumerate(big.faces):
                c_ = f_.calc_center_median()
                if c_.z > float(r_['spire'].get('zmin', 0.45)) * H and (c_.x - tip.co.x) ** 2 + (c_.y - tip.co.y) ** 2 < rr_ * rr_: sp[j_] = True
            log('guglia:', int(sp.sum()), 'facce')
        bands = []
        for flag in ((False, True) if r_.get('spire') else (False,)):
            for i_ in range(nb):
                sel = _n.where((bi == i_) & (sp == flag))[0]
                if not len(sel): continue
                bm2 = big.copy(); bm2.faces.ensure_lookup_table(); keep = set(int(q) for q in sel)
                bmesh.ops.delete(bm2, geom=[f_ for j_, f_ in enumerate(bm2.faces) if j_ not in keep], context='FACES')
                me = bpy.data.meshes.new(f"rm_{_pf[0]}_{i_}{'s' if flag else ''}"); bm2.to_mesh(me); bm2.free()
                for m_ in mats: me.materials.append(m_)
                o_ = bpy.data.objects.new(me.name, me); sc.collection.objects.link(o_); o_.location.z = zb; ZBASE[o_.name] = zb
                bands.append((o_, i_, flag))
        big.free(); log('modello vero', _pf[0], ':', len(bands), 'fasce')
        RM.append({'nm': r_.get('nm') or rep[0]['nm'], 'b0': float(r_['y0']), 'd0': None, 'span': float(r_['span']), 'nb': nb, 'bands': bands, 'show': r_.get('spire', {}).get('show', [[-1e9, 1e9]]), 'zb': zb})
if LM and (SCHED or {}).get('real_models'): _real_models()
# mesh leggere precotte per citta' (cities/<nome>/models/real/real_models.json, es. tools/valencia_real_models.py): da 'year'
# (anno proprio del monumento) sostituiscono le parti parametriche 'replace'; prima restano quelle, con le loro fasi.
# 'hide': false = la mesh si aggiunge (statua sopra il basamento) e le parti restano
RMS = []
def _swap_models():
    import numpy as _n
    d_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cities', str(CITY.get('name', '')).lower(), 'models', 'real')
    if not os.path.exists(os.path.join(d_, 'real_models.json')): return
    for r_ in json.load(open(os.path.join(d_, 'real_models.json'))):
        old_ = [p_ for p_ in PARTS if p_['nm'] in r_['replace']]
        if not old_: continue
        z_ = _n.load(os.path.join(d_, r_['file'])); v_, f_, c_ = z_['v'].astype(float), z_['f'], z_['c'] / 255.0
        zb_ = min(p_['z0'] for p_ in old_)
        if not r_.get('hide', True):   # statua sul basamento: stessa quota di terreno delle parti (gz), oggetto a z = 0
            gz_ = old_[0].get('gz') or (float(v_[:, 0].mean()), float(v_[:, 1].mean())); zb_ = 0.0
            if os.path.exists(f'{DATA}/dem.npz'): v_[:, 2] += float(dem_at(*gz_))
        elif os.path.exists(f'{DATA}/dem.npz'): v_[:, 2] += float(dem_at(v_[:, 0].mean(), v_[:, 1].mean()))   # stesso rilievo delle parti
        bm_ = bmesh.new(); col_ = bm_.loops.layers.color.new('col')
        vs_ = [bm_.verts.new(p_) for p_ in v_.tolist()]
        lin_ = _n.where(c_ > 0.04045, ((c_ + 0.055) / 1.055) ** 2.4, c_ / 12.92).tolist()
        for tri_, k_ in zip(f_.tolist(), lin_):
            try: fc_ = bm_.faces.new([vs_[i_] for i_ in tri_])
            except ValueError: continue
            for l_ in fc_.loops: l_[col_] = (*k_, 0.0)   # alfa 0: niente finestre del materiale citta'
        bm_.normal_update()
        o_ = obj('rm_' + r_['file'].split('.')[0], bm_, CM); o_.data.color_attributes.active_color_name = 'col'
        o_.location.z = -5000.0; ZBASE[o_.name] = zb_
        RMS.append({'obj': o_, 'nm': r_['replace'], 'year': float(r_['year']), 'hide': r_.get('hide', True)})
        log('modello vero', o_.name, len(f_), 'facce dal', r_['year'])
if LM: _swap_models()
# pavimentazioni delle piazze (opt-in: CITY['pavings'] = [{ring, col, y:[da, a], lift}]): griglia di 4 m che segue il rilievo
for i_, pv_ in enumerate(CITY.get('pavings') or []):
    ring_ = pv_['ring']; xs_ = [p_[0] for p_ in ring_]; ys_ = [p_[1] for p_ in ring_]
    def _in(x_, y_):
        c_ = False
        for (ax_, ay_), (bx_, by_) in zip(ring_, ring_[1:] + ring_[:1]):
            if (ay_ > y_) != (by_ > y_) and x_ < (bx_ - ax_) * (y_ - ay_) / (by_ - ay_) + ax_: c_ = not c_
        return c_
    bm_ = bmesh.new(); st_ = 4.0; vs_ = {}
    lift_ = float(CITY.get('road_lift', 0.0)) + 0.5 + float(pv_.get('lift', 0.0)) + 0.01 * (i_ % 7)
    def _v(ix_, iy_):
        if (ix_, iy_) not in vs_:
            x_, y_ = min(xs_) + ix_ * st_, min(ys_) + iy_ * st_
            vs_[ix_, iy_] = bm_.verts.new((x_, y_, (float(dem_at(x_, y_)) if dem_at is not None else 0.0) + lift_))
        return vs_[ix_, iy_]
    for ix_ in range(int((max(xs_) - min(xs_)) / st_) + 1):
        for iy_ in range(int((max(ys_) - min(ys_)) / st_) + 1):
            if _in(min(xs_) + (ix_ + 0.5) * st_, min(ys_) + (iy_ + 0.5) * st_):
                bm_.faces.new([_v(ix_, iy_), _v(ix_ + 1, iy_), _v(ix_ + 1, iy_ + 1), _v(ix_, iy_ + 1)])
    o_ = obj(f'paving_{i_}', bm_, mat(f'paving_{i_}', srgb(pv_['col']), 0.95)); ZBASE[o_.name] = 0.0
    VIS.append((o_, 'window', tuple(pv_['y'])))
# opt-in (Short di Firenze) SCHED['lm_ground']: nei gruppi elencati una parte non nasce prima di cio' che ha sotto (stessa pianta,
# entro 30 anni): nei dati il tetto di Palazzo Vecchio (1299) precedeva i muri (1308-1314) e restava sospeso.
for _gr in ((SCHED or {}).get('lm_ground') or []):
    # quota vera della base: coni, travi e cupole hanno l'origine al suolo (z0) e la quota dentro la geometria
    _base = lambda p_: p_['z0'] + min(v_.co.z for v_ in p_['obj'].data.vertices)
    _ps = sorted([p_ for p_ in PARTS if p_['nm'] in _gr and len(p_['obj'].data.vertices)], key=_base)
    _bb = []; _n = 0
    for p_ in _ps:
        _vs = p_['obj'].data.vertices; _xs = [v_.co.x for v_ in _vs]; _ys = [v_.co.y for v_ in _vs]
        _b = (min(_xs), min(_ys), max(_xs), max(_ys), _base(p_))
        _y = max([q_[5] for q_ in _bb if q_[4] < _b[4] - 1.0 and q_[0] < _b[2] - 0.3 and q_[2] > _b[0] + 0.3 and q_[1] < _b[3] - 0.3 and q_[3] > _b[1] + 0.3 and p_['b0'] < q_[5] <= p_['b0'] + 30], default=None)
        if _y is not None: p_['b0'] = p_['b1'] = _y; _n += 1
        _bb.append(_b + (p_['b0'],))
    log('lm_ground', _gr[0], _n, 'parti rimandate fino al loro appoggio')
# opt-in (Short di Firenze) SCHED['scaffold'] = {'groups': [[nome, ...]], 'windows': [[f0, f1, anno_finito]]}: impalcature di legno che
# seguono la pianta a ogni quota (come tools/monument_short/short.py), solo dove si sta ancora costruendo e solo dentro le finestre.
# Mai sospese: un palo/assito esiste solo se sotto c'e' il suolo del gruppo o un'altra parte (sul ponte: le pile).
_SC = (SCHED or {}).get('scaffold'); _SCAF = []
if _SC:
    from shapely.geometry import MultiPoint, Point
    from shapely.ops import unary_union
    _src = []
    for p_ in PARTS:
        vs_ = p_['obj'].data.vertices
        if len(vs_) and any(p_['nm'] in gr_ for gr_ in _SC['groups']):
            _src.append({'nm': p_['nm'], 'b0': p_['b0'], 'd0': p_['d0'], 'v': [(v_.co.x, v_.co.y, p_['z0'] + v_.co.z) for v_ in vs_]})
    for p_ in _src:
        p_['lo'] = min(v_[2] for v_ in p_['v']); p_['hi'] = max(v_[2] for v_ in p_['v']); p_['all'] = MultiPoint([v_[:2] for v_ in p_['v']]).convex_hull
    _wm = mat('scaffold', srgb('#a07c4e'), 0.9)
    def _box(V_, F_, x0, y0, x1, y1, w_, za, zb_):   # trave orizzontale (o palo se i due estremi coincidono)
        dx, dy = x1 - x0, y1 - y0; ln = math.hypot(dx, dy)
        ux, uy = (dx / ln, dy / ln) if ln > 1e-6 else (1.0, 0.0)
        if ln <= 1e-6: x0, y0, x1, y1 = x0 - w_, y0, x1 + w_, y1
        n_ = len(V_)
        V_ += [(x0 - uy * s_ * w_, y0 + ux * s_ * w_, z_) for z_ in (za, zb_) for s_ in (-1, 1)]
        V_ += [(x1 - uy * s_ * w_, y1 + ux * s_ * w_, z_) for z_ in (za, zb_) for s_ in (-1, 1)]
        F_ += [tuple(n_ + i_ for i_ in q_) for q_ in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    for gr_ in _SC['groups']:
        ps_ = [p_ for p_ in _src if p_['nm'] in gr_]
        if not ps_: continue
        g0_ = min(p_['lo'] for p_ in ps_); top_ = max(p_['hi'] for p_ in ps_)
        step_ = max(4.5, (top_ - g0_) / 14.0); z_ = g0_ + step_; lv_ = 0
        while z_ < top_ + 0.5:
            cut_ = []
            for p_ in ps_:
                if p_['lo'] <= z_ - 0.5 < p_['hi']:
                    q_ = [v_[:2] for v_ in p_['v'] if v_[2] >= z_ - step_]
                    h_ = MultiPoint(q_).convex_hull
                    if h_.area > 0.5: cut_.append(h_)
            if cut_:
                under_ = None
                if lv_:
                    u_ = [p_['all'] for p_ in _src if p_['lo'] <= z_ - step_ + 0.5 and p_['hi'] >= z_ - step_ - 0.5]   # l'appoggio deve arrivare al piede del palo
                    under_ = unary_union(u_).buffer(2.2) if u_ else None
                un_ = unary_union(cut_).buffer(1.6, join_style=2); cells_ = {}   # un oggetto per quota e riquadro di 24 m
                for pg_ in getattr(un_, 'geoms', [un_]):
                    if pg_.geom_type != 'Polygon' or pg_.area < 12: continue
                    ring_ = list(pg_.exterior.simplify(1.0).coords)
                    for (x0, y0), (x1, y1) in zip(ring_, ring_[1:]):
                        n_ = max(1, int(math.hypot(x1 - x0, y1 - y0) / 8.0 + 0.99))
                        for k_ in range(n_):
                            a_ = (x0 + (x1 - x0) * k_ / n_, y0 + (y1 - y0) * k_ / n_); b_ = (x0 + (x1 - x0) * (k_ + 1) / n_, y0 + (y1 - y0) * (k_ + 1) / n_)
                            m_ = Point((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)
                            pts_ = [a_, ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2), b_]
                            if lv_ and (under_ is None or not all(under_.covers(Point(q_)) for q_ in pts_)): continue
                            near_ = [p_ for p_ in ps_ if p_['all'].distance(m_) < 4.5]
                            if not near_: continue
                            V_, F_, near0_ = cells_.setdefault((int(m_.x // 24), int(m_.y // 24)), ([], [], {}))
                            near0_.update((id(p_), p_) for p_ in near_)
                            _box(V_, F_, a_[0], a_[1], b_[0], b_[1], 0.6, z_ - 0.3, z_)                     # assito
                            _box(V_, F_, a_[0], a_[1], b_[0], b_[1], 0.1, z_ + 1.0, z_ + 1.25)              # corrente
                            for q_ in pts_[:2]: _box(V_, F_, q_[0], q_[1], q_[0], q_[1], 0.2, z_ - step_, z_ + 1.25)   # pali
                for V_, F_, near0_ in cells_.values():
                    me_ = bpy.data.meshes.new('scaf'); me_.from_pydata(V_, [], F_); me_.materials.append(_wm)
                    o_ = bpy.data.objects.new(f'scaf_{len(_SCAF)}', me_); sc.collection.objects.link(o_); o_.location.z = -5000.0   # poi la muove setvis
                    _SCAF.append((o_, z_, step_, g0_, list(near0_.values())))
            z_ += step_; lv_ += 1
    log('impalcature:', len(_SCAF), 'pezzi')
if CITY.get('merge_parts') and PARTS:
    from mathutils import Matrix as _Mx
    _grp = {}
    for pt in PARTS: _grp.setdefault((pt['b0'], pt['d0'], round(pt.get('zg', 0.0), 1), pt['obj'].visible_shadow, pt.get('nm')), []).append(pt)
    _newp = []; _rm_o = []; _rm_m = []
    for _k, _ps in _grp.items():
        if len(_ps) == 1: sc.collection.objects.link(_ps[0]['obj']); _newp.append(_ps[0]); continue   # resta in scena anche senza la collezione
        _z = min(p_['z0'] for p_ in _ps); _bm = bmesh.new()
        for p_ in _ps:
            _me = p_['obj'].data; _off = p_['z0'] - _z
            if abs(_off) > 1e-6: _me.transform(_Mx.Translation((0, 0, _off)))
            _bm.from_mesh(_me)
        _o = obj(f"lm_{_ps[0]['obj'].name.split('_')[1]}_g{len(_newp)}", _bm, CM); _o.data.color_attributes.active_color_name = 'col'
        _o.location.z = _z; _o.scale.z = 0.0; _o.visible_shadow = _k[3]
        for p_ in _ps: _rm_o.append(p_['obj']); _rm_m.append(p_['obj'].data)
        _newp.append({'nm': _k[4], 'obj': _o, 'z0': _z, 'b0': _k[0], 'b1': _k[0], 'd0': _k[1], 'd1': _k[1]})
    # 29 ott: 10.009 remove() uno per uno costavano 27 minuti (ogni remove scorre tutto il file): una sola batch_remove
    sc.collection.children.unlink(LMCOL)   # le parti unite escono dalla scena (restano solo in memoria, non vengono rese)
    log('monumenti: parti staccate dalla scena:', len(_rm_o))
    log('monumenti uniti:', len(PARTS), '->', len(_newp), 'oggetti'); PARTS = _newp
    if os.environ.get('STOP_AFTER_MERGE'): log('STOP_AFTER_MERGE: fine prova'); sys.exit(0)
# opt-in (Short di Firenze) SCHED['lm_ground'] = [[nome, ...], ...]: le parti dei monumenti di un gruppo crescono dal suolo del
# gruppo e non dalla propria base (una parte alta, a meta' crescita, resta appoggiata a quella sotto: niente blocchi sospesi).
# A crescita finita la geometria e' identica; senza la chiave (Long) non cambia nulla.
for _gr in ((SCHED or {}).get('lm_ground') or []):
    _ps = [p_ for p_ in PARTS if p_['nm'] in _gr and len(p_['obj'].data.vertices)]
    if not _ps: continue
    _g0 = min(p_['z0'] + min(v_.co.z for v_ in p_['obj'].data.vertices) for p_ in _ps)
    for p_ in _ps:
        p_['obj'].data.transform(__import__('mathutils').Matrix.Translation((0, 0, p_['z0'] - _g0))); p_['z0'] = _g0; p_['obj'].location.z = _g0
    log('lm_ground', _gr[0], len(_ps), 'oggetti dal suolo a %.1f m' % _g0)
# opt-in (Short di Firenze) SCHED['night_glow'] = {'names': [...], 'strength': k, 'exp': e}: nella sola passata notturna i monumenti
# inquadrati hanno le luci calde (come short.py), col colore della pietra; 'exp' schiarisce la notte. Senza chiave nulla cambia.
_NG = (SCHED or {}).get('night_glow') if NIGHT else None
if _NG:
    _gm = CM.copy(); _gm.name = 'city_glow'; _nt = _gm.node_tree; _N = _nt.nodes; _L = _nt.links.new
    def _mn(op, a_, b_):
        n_ = _N.new('ShaderNodeMath'); n_.operation = op
        for i_, v_ in enumerate((a_, b_)):
            if isinstance(v_, (int, float)): n_.inputs[i_].default_value = v_
            else: _L(v_, n_.inputs[i_])
        return n_.outputs[0]
    _ca = _N.new('ShaderNodeVertexColor'); _ca.layer_name = 'col'
    _mul = _N.new('ShaderNodeVectorMath'); _mul.operation = 'MULTIPLY'; _gam = _N.new('ShaderNodeGamma'); _L(_ca.outputs['Color'], _gam.inputs['Color']); _gam.inputs['Gamma'].default_value = 0.55; _L(_gam.outputs[0], _mul.inputs[0]); _mul.inputs[1].default_value = (1.0, 0.68, 0.38)   # gamma: anche la pietra scura si legge
    _ge = _N.new('ShaderNodeNewGeometry'); _sn = _N.new('ShaderNodeSeparateXYZ'); _L(_ge.outputs['True Normal'], _sn.inputs[0])
    _face = _mn('ADD', _mn('ADD', _mn('MULTIPLY', _mn('ABSOLUTE', _sn.outputs['X'], 0), 0.45), _mn('MULTIPLY', _mn('ABSOLUTE', _sn.outputs['Y'], 0), 0.2)), 0.45)
    _k = _mn('MULTIPLY', _mn('MULTIPLY', _face, _mn('SUBTRACT', 1.0, _mn('MULTIPLY', _mn('MAXIMUM', _sn.outputs['Z'], 0.0), 0.55))), float(_NG['strength']))
    _em = _N.new('ShaderNodeEmission'); _L(_mul.outputs[0], _em.inputs['Color']); _L(_k, _em.inputs['Strength'])
    _out = _N['Material Output']; _add = _N.new('ShaderNodeAddShader'); _L(_out.inputs['Surface'].links[0].from_socket, _add.inputs[0]); _L(_em.outputs[0], _add.inputs[1]); _L(_add.outputs[0], _out.inputs['Surface'])
    _n = 0
    for p_ in PARTS:
        if p_['nm'] in _NG['names'] and len(p_['obj'].data.materials):
            _s = (_NG.get('per') or {}).get(p_['nm']); _m = _gm
            if _s:   # opt-in: forza propria (Fenway visto dall'alto: facce orizzontali)
                _m = bpy.data.materials.get('city_glow_' + p_['nm'])
                if _m is None:
                    _m = _gm.copy(); _m.name = 'city_glow_' + p_['nm']
                    for _nd in _m.node_tree.nodes:
                        if _nd.type == 'MATH' and abs(_nd.inputs[1].default_value - float(_NG['strength'])) < 1e-6 and not _nd.inputs[1].is_linked: _nd.inputs[1].default_value = float(_s)
            p_['obj'].data.materials[0] = _m; _n += 1
    for rm_ in RMS:   # modelli veri (David): stesso materiale illuminato, hanno gia' i colori per vertice
        if any(x_ in _NG['names'] for x_ in rm_['nm']): rm_['obj'].data.materials[0] = _gm; _n += 1
    log('night_glow: oggetti illuminati', _n)
# alberi "cotti" in geometria statica (DOPO il rilievo: gli alberi nascono gia' sul suolo spostato, niente 3,5 milioni
# di vertici da spostare, e nessuna copia del depsgraph raddoppiata dalle modifiche al suolo): spostare un oggetto con istanze generate al volo costringe Cycles a rifare tutto
_dg = bpy.context.evaluated_depsgraph_get(); nb = 0
for o_ in list(bpy.data.objects):
    if o_.type == 'MESH' and any(m_.name == 'trees' for m_ in o_.modifiers):
        me_ = bpy.data.meshes.new_from_object(o_.evaluated_get(_dg), preserve_all_data_layers=True, depsgraph=_dg)
        o_.modifiers.clear(); old_me = o_.data; o_.data = me_; bpy.data.meshes.remove(old_me); nb += len(me_.vertices)
log('alberi cotti:', nb, 'vertici')
# ---------- luce, cielo, camera ----------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
sky = w.node_tree.nodes.new('ShaderNodeTexSky')
try: sky.sky_type = 'NISHITA'
except Exception: pass
SUNEL = float(opt('--sun', 1, str(CITY.get('sun_el', 17))))
if LIGHT == 'sunset': SUNEL = ST.get('sunset_el', 3.0)   # sole basso: ombre lunghe, luce arancio
_dummy = 0; sky.sun_elevation = math.radians(SUNEL); sky.sun_rotation = math.radians(float(CITY.get('sun_rot', 230)))   # Parigi 29 ott: luce di lato per il rilievo dei tetti
WN = w.node_tree.nodes; WL = w.node_tree.links.new; bg = WN['Background']
if ST.get('sky_tint') and not NIGHT:   # city.look.sky_tint: moltiplica il colore della luce ambiente (il Nishita al tramonto basso e' caldo); senza chiave nulla cambia
    _stm = WN.new('ShaderNodeMix'); _stm.data_type = 'RGBA'; _stm.blend_type = 'MULTIPLY'; _stm.inputs['Factor'].default_value = 1.0; _stm.inputs[7].default_value = (*ST['sky_tint'], 1)
    WL(sky.outputs['Color'], _stm.inputs[6]); WL(_stm.outputs[2], bg.inputs['Color'])
else: WL(sky.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = ST.get('sky_light', 0.35)
bg2 = WN.new('ShaderNodeBackground'); bg2.inputs['Color'].default_value = (*HAZE, 1); bg2.inputs['Strength'].default_value = 1.0
# cielo visto dalla camera: sfumato (foschia all'orizzonte -> azzurro in alto), alone caldo verso il sole, nuvole sottili
def sky_grad():
    tc_ = WN.new('ShaderNodeTexCoord'); nd = WN.new('ShaderNodeVectorMath'); nd.operation = 'NORMALIZE'; WL(tc_.outputs['Generated'], nd.inputs[0])
    sp = WN.new('ShaderNodeSeparateXYZ'); WL(nd.outputs[0], sp.inputs[0])
    rp = WN.new('ShaderNodeValToRGB'); WL(sp.outputs['Z'], rp.inputs[0]); cr_ = rp.color_ramp; cr_.interpolation = 'EASE'
    _SK = {'sunset': [(1.0, 0.55, 0.28), (0.12, 0.14, 0.32), (1.0, 0.62, 0.38), (0.78, 0.52, 0.55), (0.32, 0.30, 0.52)]}.get(LIGHT,
           [HAZE, (0.08, 0.20, 0.52), tuple(ST.get('sky_horizon', (0.86, 0.78, 0.70))), (0.50, 0.62, 0.84), (0.20, 0.36, 0.70)])   # sky_horizon: city.look (default invariato)
    if ST.get('sky_ramp') and LIGHT not in ('sunset',): _SK = [tuple(c_) for c_ in ST['sky_ramp']]   # city.look.sky_ramp: 5 colori lineari (sotto orizzonte, zenit, orizzonte, 10%, 25%); senza chiave nulla cambia
    if ST.get('sky_gain') and LIGHT not in ('sunset',): _SK = [tuple(v_ * float(ST['sky_gain']) for v_ in c_) for c_ in _SK]
    cr_.elements[0].position = 0.0; cr_.elements[0].color = (*_SK[0], 1)
    cr_.elements[1].position = 0.5; cr_.elements[1].color = (*_SK[1], 1)
    for p_, c_ in [(0.035, _SK[2]), (0.10, _SK[3]), (0.25, _SK[4])]:
        e_ = cr_.elements.new(p_); e_.color = (*c_, 1)
    a_, c2 = math.radians(90 - SUNEL), math.radians(float(CITY.get('sun_rot', 230)))   # kit (11 nov): bagliore del cielo dove sta il sole (prima 230 fisso)
    sv = (math.sin(a_) * math.sin(c2), -math.sin(a_) * math.cos(c2), math.cos(a_))
    dt = WN.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; WL(nd.outputs[0], dt.inputs[0]); dt.inputs[1].default_value = sv
    mx0 = WN.new('ShaderNodeMath'); mx0.operation = 'MAXIMUM'; WL(dt.outputs['Value'], mx0.inputs[0]); mx0.inputs[1].default_value = 0.0
    p1 = WN.new('ShaderNodeMath'); p1.operation = 'POWER'; WL(mx0.outputs[0], p1.inputs[0]); p1.inputs[1].default_value = 6.0
    p2 = WN.new('ShaderNodeMath'); p2.operation = 'POWER'; WL(mx0.outputs[0], p2.inputs[0]); p2.inputs[1].default_value = 80.0
    g1 = WN.new('ShaderNodeMath'); g1.operation = 'MULTIPLY_ADD'; WL(p1.outputs[0], g1.inputs[0]); g1.inputs[1].default_value = 0.9; WL(p2.outputs[0], g1.inputs[2])
    ad = WN.new('ShaderNodeMix'); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; ad.clamp_result = False
    WL(g1.outputs[0], ad.inputs['Factor']); WL(rp.outputs[0], ad.inputs[6]); ad.inputs[7].default_value = (*ST.get('sky_glow_col', (1.0, 0.72, 0.45)), 1)
    # nuvole: rumore proiettato su un piano alto (prospettiva verso l'orizzonte), solo sopra l'orizzonte
    zb = WN.new('ShaderNodeMath'); zb.operation = 'ADD'; WL(sp.outputs['Z'], zb.inputs[0]); zb.inputs[1].default_value = 0.06
    pr = WN.new('ShaderNodeVectorMath'); pr.operation = 'DIVIDE'; WL(nd.outputs[0], pr.inputs[0])
    cz = WN.new('ShaderNodeCombineXYZ'); WL(zb.outputs[0], cz.inputs[0]); WL(zb.outputs[0], cz.inputs[1]); cz.inputs[2].default_value = 1.0; WL(cz.outputs[0], pr.inputs[1])
    stv = WN.new('ShaderNodeVectorMath'); stv.operation = 'MULTIPLY'; WL(pr.outputs[0], stv.inputs[0]); stv.inputs[1].default_value = (1.0, 2.2, 0.0)
    nzc = WN.new('ShaderNodeTexNoise'); nzc.inputs['Scale'].default_value = 0.9; nzc.inputs['Detail'].default_value = 7; nzc.inputs['Roughness'].default_value = 0.6; WL(stv.outputs[0], nzc.inputs['Vector'])
    cm = WN.new('ShaderNodeMapRange'); WL(nzc.outputs['Fac'], cm.inputs['Value']); cm.inputs['From Min'].default_value = 0.50; cm.inputs['From Max'].default_value = 0.66
    hz = WN.new('ShaderNodeMapRange'); WL(sp.outputs['Z'], hz.inputs['Value']); hz.inputs['From Min'].default_value = 0.015; hz.inputs['From Max'].default_value = 0.14
    cmul = WN.new('ShaderNodeMath'); cmul.operation = 'MULTIPLY'; WL(cm.outputs[0], cmul.inputs[0]); WL(hz.outputs[0], cmul.inputs[1])
    cmul2 = WN.new('ShaderNodeMath'); cmul2.operation = 'MULTIPLY'; WL(cmul.outputs[0], cmul2.inputs[0]); cmul2.inputs[1].default_value = 0.9
    cl = WN.new('ShaderNodeMix'); cl.data_type = 'RGBA'; WL(cmul2.outputs[0], cl.inputs['Factor']); WL(ad.outputs[2], cl.inputs[6]); cl.inputs[7].default_value = (*ST.get('cloud_col', (1.25, 1.05, 0.90)), 1)
    WL(cl.outputs[2], bg2.inputs['Color'])
if '--flat-sky' not in a and not NIGHT: sky_grad()
if NIGHT:
    bg.inputs['Strength'].default_value = ST.get('night_sky', 0.02); bg2.inputs['Color'].default_value = (*srgb(ST.get('night_sky_col', '#0b1426')), 1); bg2.inputs['Strength'].default_value = 1.0
    if LIGHT == 'twilight':   # crepuscolo: cielo blu profondo ancora luminoso, luci gia' accese
        bg.inputs['Strength'].default_value = ST.get('twilight_sky', 0.12); bg2.inputs['Color'].default_value = (*srgb(ST.get('twilight_sky_col', '#2c3e6b')), 1)
lp = WN.new('ShaderNodeLightPath'); mxw = WN.new('ShaderNodeMixShader')
if ST.get('sky_in_reflections'):   # l'acqua e i vetri riflettono il cielo sfumato con le nuvole (prima: cielo piatto, acqua spenta)
    _cg = WN.new('ShaderNodeMath'); _cg.operation = 'MAXIMUM'; WL(lp.outputs['Is Camera Ray'], _cg.inputs[0]); WL(lp.outputs['Is Glossy Ray'], _cg.inputs[1]); WL(_cg.outputs[0], mxw.inputs[0])
else: WL(lp.outputs['Is Camera Ray'], mxw.inputs[0])
WL(bg.outputs[0], mxw.inputs[1]); WL(bg2.outputs[0], mxw.inputs[2])
WL(mxw.outputs[0], WN['World Output'].inputs['Surface'])
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = ST.get('sun_energy', 4.4); sun.angle = math.radians(1.0); sun.color = tuple(ST.get('sun_color', (1, 0.84, 0.66)))   # sun_color: city.look.sun_color (default invariato)
if NIGHT: sun.energy = ST.get('moon', 0.35); sun.color = (0.55, 0.65, 1.0)
if LIGHT == 'twilight': sun.energy = ST.get('twilight_sun', 0.6); sun.color = (0.62, 0.62, 0.95)
if LIGHT == 'sunset': sun.energy = ST.get('sunset_sun', 4.2); sun.color = (1.0, 0.52, 0.24)
so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(90 - SUNEL), 0, math.radians(float(CITY.get('sun_rot', 230))))
if ST.get('glint_free'): so.visible_glossy = False   # il sole non compare nei riflessi (ovale bianco duro sull'acqua: bump + sole da 1 grado)
cam = bpy.data.cameras.new('cam'); cam.lens = float(opt('--lens', 1, str(SCHED.get('lens', 30)) if SCHED else '30')); cam.clip_end = 200000
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
tg = bpy.data.objects.new('target', None); sc.collection.objects.link(tg)
c = co.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
# lenta orbita da sud-ovest sopra il porto, puntando sulla parte bassa di Manhattan e poi verso Midtown
LENSK = [(int(round(k_[0] * FPS)) + 1, float(k_[3]) if len(k_) > 3 else cam.lens) for k_ in SCHED['cam']] if SCHED else []
def lens_at(f):   # obiettivo per fotogramma (4o elemento opzionale delle chiavi camera), interpolato dolce
    if not LENSK or '--lens' in a: return cam.lens
    if f <= LENSK[0][0]: return LENSK[0][1]
    for (fa, la), (fb, lb) in zip(LENSK, LENSK[1:]):
        if f <= fb: u = (f - fa) / max(1, fb - fa); u = u * u * (3 - 2 * u); return la + (lb - la) * u
    return LENSK[-1][1]
CAMKEYS = [(int(round(k_[0] * FPS)) + 1, k_[1], k_[2]) for k_ in SCHED['cam']] if SCHED else [(F0, (-5200, -11500, 2300), (-1200, -4800, 0)), (F1, (-6200, -9600, 2900), (-300, -2600, 0))]
for f, p, t in CAMKEYS:
    if '--cam' in a: v = list(map(float, opt('--cam', 6))); p, t = v[:3], v[3:]
    co.location = p; co.keyframe_insert('location', frame=f); tg.location = t; tg.keyframe_insert('location', frame=f)

# ---------- navi (OPZIONALE: solo con --ships TRAFFIC.json; senza il flag non cambia nulla) ----------
SHIPS = None
_SHP = opt('--ships') if '--ships' in a else (None if '--no-ships' in a else CITY.get('ships'))   # opzione di citta' (city_<slug>.json "ships": TRAFFIC.json, NYC); --no-ships la spegne
if _SHP:
    from kit import traffic_kit as _tk, ships_bpy as _sb
    _SHP = _SHP if os.path.isabs(_SHP) else os.path.join(os.path.dirname(os.path.abspath(__file__)), _SHP)
    _cfg = _tk.load_cfg(_SHP); _fo = opt('--ships-sweep', 1, '')
    _SW = [int(v) for v in _fo.split(',') if v] if _fo else None   # solo prove di costo: n. di navi per fotogramma di --only
    _T = _tk.Traffic(_cfg, float(CITY['lat0']), float(CITY['lon0']), _tk.land_fn(DATA), force=max(_SW) if _SW else None, crowd=bool(os.environ.get('SHIPS_CROWD')))
    if SCHED and not _SW:   # niente navi vicino al bersaglio e davanti ad esso durante le soste del drone
        _cp = [(k_[0], k_[1][0], k_[1][1]) for k_ in SCHED['cam']]
        for st_ in (SCHED.get('drone') or {}).get('stays', []):
            c_ = min(_cp, key=lambda q_: abs(q_[0] - (st_[0] + st_[1]) / 2)); _T.keepouts.append((st_[0], st_[1], st_[2], st_[3], c_[1], c_[2], float(_cfg.get('keepout_m', 250))))
    SHIPS = _sb.ShipsBpy(sc, _T, mat, float(CITY.get('water_z', -2)))
    log('navi:', len(_T.ships), 'istanze,', len(_T.report), 'scartate (terra)', _T.report[:5])


# porticciolo (opt-in city 'marina', Palermo La Cala): pontili e barche piccole con albero, sull'acqua; decorazione
if CITY.get('marina'):
    _mr = random.Random(5); _pont = []; _hull = []; _mast = []
    _kx = math.cos(math.radians(float(CITY['lat0']))) * 111320.0
    _xy = lambda q: ((q[1] - float(CITY['lon0'])) * _kx, (q[0] - float(CITY['lat0'])) * 110540.0)
    for _m in CITY['marina']:
        (_ax, _ay), (_bx, _by) = _xy(_m['line'][0]), _xy(_m['line'][1]); _ln = math.hypot(_bx - _ax, _by - _ay)
        _ux, _uy = (_bx - _ax) / _ln, (_by - _ay) / _ln; _vx, _vy = -_uy, _ux
        def _box(s0, s1, t0, t1): return [(_ax + _ux * s_ + _vx * t_, _ay + _uy * s_ + _vy * t_) for s_, t_ in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))]
        _pont.append((_box(0, _ln, -1.5, 1.5), _m['from']))
        _d = 4.0
        while _d < _ln - 4:
            for _sd in (1, -1):
                if _mr.random() < 0.85:
                    _bl = _mr.uniform(9, 17); _yb = _m['from'] + _mr.uniform(0, 12)
                    _hull.append((_box(_d, _d + 3.6, _sd * 2.5, _sd * (2.5 + _bl)), _yb))
                    if _mr.random() < 0.7: _mast.append((_box(_d + 1.4, _d + 2.2, _sd * (2.5 + _bl * 0.5), _sd * (3.3 + _bl * 0.5)), _yb))
            _d += 6.0
    chunked('pontoons', _pont, 0.5, mat('pontoon', srgb('#b9b2a4'), 0.9), 'appear')
    chunked('yachts', _hull, 1.8, mat('yacht', srgb('#e9e6de'), 0.5), 'appear')
    chunked('masts', _mast, 15.0, mat('mast', srgb('#cfd2d4'), 0.4), 'appear')

# ---------- visibilita' per fotogramma: solo cio' che cambia viene ricalcolato ----------
def _dur(f):
    q = max(1, FPS // 4); rate = abs(year_at(f + q) - year_at(max(1, f - q))) / (2 * q / FPS); return max(float(CITY.get('dur_min', 0.4)), min(25.0, rate * 0.6))
YF = {f: year_at(f) for f in range(F0, F1 + 1)}; DF = {f: _dur(f) for f in range(F0, F1 + 1)}
# anno proprio del monumento durante una sosta: SCHED['lm_year'] = [[t0, t1, nome, y0, y1], ...] (secondi); l'anno della citta' resta com'e'
_LMY = sorted([(float(i_[0]), float(i_[1]), i_[2], float(i_[3]), float(i_[4])) for i_ in ((SCHED or {}).get('lm_year') or [])])
def _lm_year(nm, f):
    t_ = (f - 1) / FPS; y_ = YF[f]; last = None; first_ = None
    rc_ = ((SCHED or {}).get('end_plan') or {}).get('recap')
    if rc_ and ((SCHED or {}).get('lm_wait') or (SCHED or {}).get('lm_recap')) and t_ >= rc_[0]: return y_   # opt-in (Madrid): nel recap e dopo, i monumenti rifanno gli anni con la citta' (prima a 860 c'erano gia' Palazzo e Almudena)
    for t0, t1, n_, a_, b_ in _LMY:
        if not nm.startswith(n_): continue
        if t0 <= t_ <= t1: return a_ + (b_ - a_) * (t_ - t0) / max(t1 - t0, 1e-6)
        if t_ < t0 and (SCHED or {}).get('lm_hold_start') and first_ is None: first_ = a_
        if t_ < t0 and last is None and (SCHED or {}).get('lm_wait') and t_ >= float(SCHED.get('title_t', 0.0)): return min(y_, a_)   # nel rewind i monumenti seguono l'anno della citta'   # opt-in (Madrid): cresce con la citta' fino ad a_ e aspetta il suo zoom (prima appariva finito e poi spariva)
        if t_ > t1: last = b_
    if first_ is not None and last is None: return first_
    return max(y_, last) if last is not None else y_
def growth(ch, f):
    y_, d_ = YF[f], DF[f]
    if _LMY and ch.get('nm'): y_ = _lm_year(ch['nm'], f)
    t = (y_ - ch['b0']) / (ch.get('span') or d_)
    if t <= 0: return 0.0
    g = 1.0 if t >= 1 else t + 0.18 * math.sin(math.pi * t)
    if ch['d0'] is not None:
        k = (y_ - ch['d0']) / d_
        if k >= 1: return 0.0
        if k > 0: g *= (1 - k)
    return g
log('blocchi:', len(CHUNKS), 'città,', len(VIS), 'statici')
# memoria: i dati Python della costruzione (edifici, predecessori, geometrie shapely) non servono piu' durante i fotogrammi
import gc
for _n in ('blds', 'hist', 'polys', 'polys_y', 'land', 'lgeom', '_lit', '_ug_items', '_pit', 'parks', 'blocks', 'RECLAIM', '_PH',
           '_ph_items', '_rec_items', 'CELLMIN', 'uyl', 'muy', '_mit', '_grp', '_cum', '_land_all', '_shore', '_shp', 'pl'):
    globals().pop(_n, None)
gc.collect()
try: __import__('ctypes').CDLL('libc.so.6').malloc_trim(0)   # restituisce al sistema la memoria liberata
except Exception: pass
log('dati di costruzione liberati')
sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3
sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 0; sc.cycles.volume_bounces = 0
sc.cycles.transparent_max_bounces = 16 if any(f_.get('soft_flames') for f_ in (globals().get('_fr') or [])) else 2; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
if CITY.get('fire_ash'): sc.cycles.transparent_max_bounces = 64   # fumo sfumato: molti veli sovrapposti
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
DEV = opt('--device', 1, 'OPTIX' if GPU else 'CPU')
if DEV in ('OPTIX', 'CUDA'):
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = DEV
    if not any(d.use and d.type == DEV for d in pr.devices): pr.get_devices()   # gia' aperta all'avvio: non si riapre
    for d in pr.devices: d.use = d.type == DEV
    sc.cycles.device = 'GPU'; log('GPU', DEV, [d.name for d in pr.devices if d.use])
    if not any(d.use and d.type == DEV for d in pr.devices):   # 19 ott 2026: la GPU del pod non rispondeva e Blender ripiegava in silenzio sul processore (8 s/fotogramma)
        print('[build] ERRORE: nessuna GPU ' + DEV + ' disponibile. Mi fermo invece di renderizzare col processore. Termina il pod e aprine un altro.', flush=True); sys.exit(3)
else: log('CPU')
DN = opt('--denoiser', 1, 'auto')   # auto: OptiX su GPU OptiX (si avvia in fretta), altrimenti OIDN; none: niente denoiser
if DN == 'none': sc.cycles.use_denoising = False
else:
    try: sc.cycles.denoiser = 'OPTIX' if (DN == 'optix' or (DN == 'auto' and DEV == 'OPTIX')) else 'OPENIMAGEDENOISE'
    except Exception as e_: log('denoiser', e_)
log('denoiser', sc.cycles.denoiser if sc.cycles.use_denoising else 'nessuno')
sc.render.resolution_x = RW; sc.render.resolution_y = RH
sc.view_settings.view_transform = CITY.get('view_transform', 'AgX'); sc.view_settings.look = CITY.get('look', 'AgX - Punchy'); sc.view_settings.exposure = float(CITY.get('exposure', -0.4))
sc.view_settings.exposure += float(ST.get('exp_' + LIGHT, 0.0))   # compensazione per passata di luce
_EXP0 = sc.view_settings.exposure
# saturazione: si aggiunge al montaggio (ffmpeg eq=saturation), non qui
if CITY.get('grade'):   # opt-in (Firenze) {"gain":[r,g,b] lineari,"gamma":g}: bilanciamento nella colour management della resa; overlay invariato
    sc.view_settings.use_curve_mapping = True; _cm = sc.view_settings.curve_mapping
    _cm.white_level = tuple(1.0 / float(g_) for g_ in CITY['grade']['gain']); _cm.update()
    sc.view_settings.gamma = float(CITY['grade'].get('gamma', 1.0))
EXT = opt('--ext', 1, 'jpg')   # jpg 95: ~0,7 MB a 1080p (png ~3-8 MB: 7839 fotogrammi riempiono il disco)
_is = sc.render.image_settings; _is.file_format = 'JPEG' if EXT == 'jpg' else 'PNG'; _is.color_mode = 'RGB'
if EXT == 'jpg': _is.quality = 95
else: _is.compression = 15
if EXT == 'exr': _is.file_format = 'OPEN_EXR'; _is.color_depth = '16'   # solo prove di colore (lineare, prima della view transform)
sc.render.filepath = os.path.join(OUT, '')
sc.render.use_persistent_data = True
# BVH dinamico: Cycles non 'cuoce' le trasformazioni nelle mesh, quindi spostare/scalare un oggetto grande non ricostruisce la sua geometria
if opt('--bvh', 1, 'dynamic') == 'dynamic': sc.cycles.debug_bvh_type = 'DYNAMIC_BVH'
# la foschia e' un'emissione finta: fuori dal campionamento delle luci, altrimenti ogni oggetto che compare/sparisce ricostruisce l'albero delle luci
for m_ in bpy.data.materials:
    try: m_.cycles.emission_sampling = 'NONE'
    except Exception: pass
sc.render.use_overwrite = False; sc.render.use_placeholder = True   # ripartenza: salta i fotogrammi gia' fatti
sc.frame_step = int(opt('--step', 1, '1'))
log('render', F0, '->', F1, f'{RW}x{RH}', SAMPLES, 'campioni')
tr = time.time()
_tf = [time.time()]
def _post(scene, *_):
    now = time.time(); print(f'[build] fotogramma {scene.frame_current}: {now - _tf[0]:.1f}s', flush=True); _tf[0] = now

for idb in list(bpy.data.materials) + list(bpy.data.worlds) + list(bpy.data.node_groups) + [o for o in bpy.data.objects if o.type == 'MESH']:
    try: idb.animation_data_clear()
    except Exception: pass
    nt_ = getattr(idb, 'node_tree', None)
    if nt_: nt_.animation_data_clear()
VISSET = {}
def setvis(o_, hidden):
    # niente hide_render (cambia la scena per Cycles e la ricostruisce): gli oggetti nascosti scendono sotto terra
    if VISSET.get(o_.name) != hidden:
        o_.location.z = -5000.0 if hidden else ZBASE.get(o_.name, 0.0); VISSET[o_.name] = hidden
STOP_AVG = float(opt('--stop-avg', 1, '0')); STOP_N = int(opt('--stop-every', 1, '500')); _FT = []
NW = 5 if F1 > 9999 else 4   # oltre 9999 fotogrammi: nomi a 5 cifre (con 4 l'ordine alfabetico mescolava i fotogrammi)
done = 0; _DIAG_PREV = {}; _DIAG_N = []
# fotogramma "di stato" (cosa si vede): nel riavvolgimento (anni che scendono) la scena si aggiorna ogni RH fotogrammi e con
# 'grow_step' la crescita ogni GS fotogrammi: sulla GPU ogni oggetto che cambia costa ~12 ms (5080, 23 ott). Camera sempre fluida.
_RH = int(CITY.get('rewind_hold', 1)); _GS = int(CITY.get('grow_step', 1))
def _fv(f):
    if _RH > 1 and f - 1 in YF and YF[f] < YF[f - 1] - 1e-6: q_ = f - ((f - 1) % _RH)
    elif _GS > 1: q_ = f - ((f - 1) % _GS)
    else: q_ = f
    return q_ if q_ in YF else f
_ONLY = [int(v) for v in opt('--only', 1, '').split(',') if v] if '--only' in a else None   # prove: solo questi fotogrammi (es. 133,3241)
_FRAMES = list(_ONLY or range(F0, F1 + 1, sc.frame_step))
def _prune_dead(frames, rm_veg=False, rm_parks=False, only_ab=False):
    # yb/nyc-perf: toglie DAVVERO dalla scena gli oggetti mai visibili nei fotogrammi 'frames' (invece di z=-5000); rm_veg / rm_parks solo per ablazione
    global CHUNKS, PARTS, VIS
    ys_ = [YF[_fv(g)] for g in frames]; n0 = len(sc.objects); nv0 = 0; keep = []; rm = []
    for ch in CHUNKS: (keep if (only_ab or any(growth(ch, _fv(g)) >= 0.002 for g in frames)) else rm).append(ch)
    CHUNKS = keep; rm_o = [c['obj'] for c in rm]; keep = []; rm = []
    for pt in PARTS: (keep if (only_ab or any(growth(pt, _fv(g)) >= 0.002 for g in frames)) else rm).append(pt)
    PARTS = keep; rm_o += [c['obj'] for c in rm]; keepv = []
    for o_, kind, thr in VIS:
        vis = any(((y < thr) if kind == 'appear' else (y >= thr) if kind == 'vanish' else not (thr[0] <= y < thr[1])) is False for y in ys_)
        dead = (not vis) and not only_ab
        if o_.name.startswith('veg_') and rm_veg: dead = True
        if o_.name.startswith('parks_') and rm_parks: dead = True
        if o_.name in FIRE_LM: dead = False   # opt-in: segue l'anno del monumento, non quello della citta'
        if dead: rm_o.append(o_)
        else: keepv.append((o_, kind, thr))
    VIS = keepv
    for o_ in rm_o:
        nv0 += len(o_.data.vertices) if o_.type == 'MESH' else 0; VISSET.pop(o_.name, None); me_ = o_.data; bpy.data.objects.remove(o_, do_unlink=True)
        if me_ and me_.users == 0 and hasattr(bpy.data.meshes, 'remove'):
            try: bpy.data.meshes.remove(me_)
            except Exception: pass
    if os.environ.get('CULL'):   # alberi istanziati fuori dall'inquadratura (+margine) in TUTTI i fotogrammi della finestra: tolti (l'immagine non cambia; margine per ombre e luce indiretta)
        import numpy as _np
        _mg = float(os.environ.get('CULL_MARGIN', '0.6')); _dgc = bpy.context.evaluated_depsgraph_get(); _Ms = []
        for g in list(frames)[::int(os.environ.get('CULL_STEP', '6'))] + [frames[-1]]:
            sc.frame_set(g); _ce = co.evaluated_get(bpy.context.evaluated_depsgraph_get()); _Ms.append((_np.array(_ce.matrix_world.inverted()), lens_at(g) / 18.0))
        _asp = RW / RH; _kept = _tot = 0
        for o_ in list(sc.objects):
            if not o_.name.startswith('veg_') or o_.type != 'MESH': continue
            me_ = o_.data; n_ = len(me_.vertices)
            if not n_: continue
            P = _np.empty(n_ * 3, dtype=_np.float64); me_.vertices.foreach_get('co', P); P = P.reshape(-1, 3); sc_ = _np.empty(n_, dtype=_np.float32); kd_ = _np.empty(n_, dtype=_np.int32)
            me_.attributes['sc'].data.foreach_get('value', sc_); me_.attributes['kd'].data.foreach_get('value', kd_)
            keep_m = _np.zeros(n_, bool)
            for W2C, kl in _Ms:   # quota vera del punto (rilievo gia' applicato) e +40 m (altezza della chioma): basta una delle due
                for zz in (0.0, 40.0):
                    Pc = (W2C[:3, :3] @ _np.c_[P[:, :2], P[:, 2] + zz].T + W2C[:3, 3:4]).T; d_ = -Pc[:, 2]; ok = d_ > 1.0
                    ndx = _np.where(ok, Pc[:, 0] / _np.where(ok, d_, 1) * kl, 0); ndy = _np.where(ok, Pc[:, 1] / _np.where(ok, d_, 1) * kl * _asp, 0)
                    keep_m |= (~ok & (d_ > -300)) | (ok & (_np.abs(ndx) < 1 + _mg) & (_np.abs(ndy) < 1 + _mg))
            _tot += n_; _kept += int(keep_m.sum())
            me_.clear_geometry(); m_ = int(keep_m.sum()); me_.vertices.add(m_); me_.vertices.foreach_set('co', P[keep_m].ravel())
            me_.attributes.new('sc', 'FLOAT', 'POINT').data.foreach_set('value', sc_[keep_m]); me_.attributes.new('kd', 'INT', 'POINT').data.foreach_set('value', kd_[keep_m]); me_.update()
        log('CULL alberi veg:', _tot, '->', _kept, 'margine', _mg)
    log('PRUNE: oggetti', n0, '->', len(sc.objects), 'vertici tolti', nv0, '| alberi veg vivi', sum(len(o.data.vertices) for o in sc.objects if o.name.startswith('veg_')), '| blocchi citta vivi', len(CHUNKS), 'vertici citta vivi', sum(len(c['obj'].data.vertices) for c in CHUNKS))
_ABL = {int(k): v for k, v in (x.split('@')[::-1] for x in os.environ.get('ABL', '').split(',') if x)}   # ablazione: ABL=veg@4,dead@6 -> prima del 4o fotogramma tolgo la vegetazione istanziata, ecc.
if os.environ.get('PRUNE'): _prune_dead(_FRAMES if not os.environ.get('WIN') else list(range(_FRAMES[0], min(F1, _FRAMES[0] + int(os.environ['WIN'])) + 1)))
_VIEWS = json.load(open(os.environ['VIEWS'])) if os.environ.get('VIEWS') else None   # solo prove: [[nome, anno, px,py,pz, tx,ty,tz, mm], ...] (una sola costruzione scena)
if _VIEWS:
    co.animation_data_clear(); tg.animation_data_clear(); _FRAMES = list(range(1, len(_VIEWS) + 1))
for _fi, f in enumerate(_FRAMES):
    if _fi in _ABL:
        _w = _ABL[_fi]; _prune_dead(list(range(_FRAMES[_fi], min(F1, _FRAMES[_fi] + int(os.environ.get('WIN', '600'))) + 1)), rm_veg=(_w == 'veg'), rm_parks=(_w == 'parks'), only_ab=(_w in ('veg','parks')))
    path = os.path.join(OUT, f'{f:0{NW}d}.{EXT}')
    if any(os.path.exists(q_) and os.path.getsize(q_) > 0 for q_ in (os.path.join(OUT, f'{f:0{NW}d}.jpg'), os.path.join(OUT, f'{f:0{NW}d}.png'))): continue
    t_ = time.time(); sc.frame_set(f); fv = _fv(f); y_ = YF[fv]
    if CITY.get('exposure_years'):   # opt-in (Firenze) [[anno, esposizione]]: la citta' moderna, piu' fitta, non diventa scura
        sc.view_settings.exposure = float(_np.interp(y_, *zip(*CITY['exposure_years']))) + float(ST.get('exp_' + LIGHT, 0.0))
        sc.view_settings.exposure += float(((SCHED or {}).get('light_exp') or {}).get(LIGHT, 0.0))   # opt-in (Short): notte e tramonto piu' leggibili
    if (ST.get('zoom_exposure') or ST.get('zoom_street')) and SCHED:   # opt-in (Venezia): solo nelle soste (zoom_t) esposizione piu' bassa e selciato grigio; la vista larga non cambia
        _ts = (f - 1) / FPS; _zw = max([max(0.0, min(1.0, (_ts - z_[0]) / 3.0, (z_[1] - _ts) / 3.0)) for z_ in SCHED.get('zoom_t', [])] or [0.0])
        sc.view_settings.exposure = _EXP0 + _zw * float(ST.get('zoom_exposure', 0.0))
        _ms = bpy.data.materials.get('street')
        if _ms and ST.get('zoom_street'):
            _c0, _c1 = srgb(ST.get('street', '#e3dac6')), srgb(ST['zoom_street'])
            for _nd in _ms.node_tree.nodes:
                if _nd.type == 'BSDF_PRINCIPLED': _nd.inputs['Base Color'].default_value = (*[_c0[i] + _zw * (_c1[i] - _c0[i]) for i in range(3)], 1)
    _l = lens_at(f)
    if _VIEWS:
        _v = _VIEWS[_fi]; path = os.path.join(OUT, f'{_v[0]}.{EXT}'); y_ = YF[fv] = float(_v[1]); co.location = _v[2:5]; tg.location = _v[5:8]; _l = float(_v[8]); DF[fv] = float(CITY.get('dur_min', 0.4))
    if abs(cam.lens - _l) > 1e-3: cam.lens = _l
    for ch in CHUNKS:
        g_ = growth(ch, fv); setvis(ch['obj'], g_ < 0.002)
        if g_ >= 0.002 and abs(ch['obj'].scale.z - g_) > 1e-4: ch['obj'].scale.z = g_
    sw_ = set()
    for rm_ in RMS:
        on_ = all((_lm_year(n_, fv) if _LMY else YF[fv]) >= rm_['year'] for n_ in rm_['nm'])
        setvis(rm_['obj'], not on_)
        if on_ and rm_['hide']: sw_.update(rm_['nm'])
    for pt in PARTS:
        g_ = growth(pt, fv); o_ = pt['obj']; hid = g_ < 0.002 or pt['nm'] in sw_
        if VISSET.get(o_.name) != hid: o_.location.z = -5000.0 if hid else pt['z0']; VISSET[o_.name] = hid
        if not hid and abs(o_.scale.z - g_) > 1e-4: o_.scale.z = g_
    for rm_ in RM:
        g_ = min(1.0, growth(rm_, fv)); yy_ = _lm_year(rm_['nm'], fv) if _LMY else YF[fv]; sh_ = any(a_ <= yy_ < b_ for a_, b_ in rm_['show'])
        if os.environ.get('RM_DIAG'): log('rm', f, 'g', round(g_, 3), 'anno monumento', round(yy_, 2))
        for o_, i_, sp_ in rm_['bands']: setvis(o_, not (g_ >= 0.002 and i_ / rm_['nb'] < g_ and (sh_ or not sp_)))
    for o_, kind, thr in VIS:
        yv_ = _lm_year(FIRE_LM[o_.name], fv) if (FIRE_LM and _LMY and o_.name in FIRE_LM) else y_
        setvis(o_, (yv_ < thr) if kind == 'appear' else (yv_ >= thr) if kind == 'vanish' else not (thr[0] <= yv_ < thr[1]))
    if _SCAF:
        yfin_ = next((w_[2] for w_ in _SC['windows'] if w_[0] <= f <= w_[1]), None); gc_ = {}
        for o_, z_, step_, g0_, near_ in _SCAF:
            on_ = False
            if yfin_ is not None:
                h_ = 0.0; work_ = False
                for p_ in near_:
                    if p_['d0'] is not None and p_['d0'] <= yfin_: continue
                    g_ = gc_.get(id(p_))
                    if g_ is None: g_ = gc_[id(p_)] = growth(p_, fv)
                    if g_ >= 0.002: h_ = max(h_, g0_ + min(g_, 1.0) * (p_['hi'] - g0_))
                    if p_['b0'] <= yfin_ and g_ < 0.995 and p_['hi'] > z_ - step_: work_ = True
                on_ = work_ and h_ > 0 and z_ <= h_ + step_
            setvis(o_, not on_)
    if SHIPS:
        if _SW: SHIPS.set_count(_SW[(_ONLY or [f]).index(f)])
        SHIPS.update(f, FPS, y_)
        if _SW: log('navi: n =', _SW[(_ONLY or [f]).index(f)], 'RSS prima del render')
    if os.environ.get('DIAG'):   # diagnosi: oggetti cambiati (posizione o scala) dal fotogramma precedente, per tipo, con i vertici
        _st = {}
        for _o in sc.objects:
            if _o.type not in ('MESH',): continue
            _k = (round(_o.location.z, 3), round(_o.scale.z, 4))
            if _DIAG_PREV.get(_o.name) != _k:
                _t = _o.name.split('_')[0]; _nv = len(_o.data.vertices); _c = _st.setdefault(_t, [0, 0]); _c[0] += 1; _c[1] += _nv
            _DIAG_PREV[_o.name] = _k
        _DIAG_N.append((f, sum(v[0] for v in _st.values()))); log('DIAG', f, ' '.join(f'{k}:{v[0]}/{v[1] // 1000}k' for k, v in sorted(_st.items(), key=lambda kv: -kv[1][1])[:8]))
    if os.environ.get('PROBE'):   # diagnosi: raggio verticale nei punti "x,y;x,y": quale oggetto si colpisce
        bpy.context.view_layer.update(); _dg = bpy.context.evaluated_depsgraph_get()
        for _p in os.environ['PROBE'].split(';'):
            _x, _y = map(float, _p.split(','))
            _h = sc.ray_cast(_dg, (_x, _y, 600.0), (0.0, 0.0, -1.0))
            log('PROBE', _p, '->', _h[4].name if _h[0] else 'niente', 'z=%.2f' % _h[1].z if _h[0] else '', 'normale', tuple(round(v, 2) for v in _h[2]) if _h[0] else '')
    if os.environ.get('DIAG_ONLY'): done += 1; continue   # diagnosi: solo conteggio, niente render
    if os.environ.get('PERF'):   # profilo (yb/nyc-perf): A = python (visibilita'/crescita), B = render minimo 32x18 1 campione (sync scena + BVH + avvio kernel), C = render a risoluzione piena (scena gia' sincronizzata)
        _tA = time.time() - t_; _rx, _ry, _sm = sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples
        sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples = 32, 18, 1; _t1 = time.time(); bpy.ops.render.render(write_still=False); _tB = time.time() - _t1
        sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples = _rx, _ry, _sm; _t1 = time.time(); bpy.ops.render.render(write_still=False); _tC = time.time() - _t1
        print(f'[build] PERF f{f} anno {y_:.0f}: python {_tA:.2f}s | sync+BVH(32x18,1spp) {_tB:.2f}s | render {RW}x{RH} {SAMPLES}spp {_tC:.2f}s', flush=True)
    sc.render.filepath = path; bpy.ops.render.render(write_still=True); done += 1
    print(f'[build] fotogramma {f}: {time.time() - t_:.1f}s (anno {y_:.0f})', flush=True)
    # regola di stop (Fabio, 23 ott): ogni N fotogrammi, se la media degli ultimi N supera la soglia, ci si ferma
    # 30 ott: il riavvolgimento iniziale (salti da 60-200 s, una volta sola) entrava nella prima media e fermava il render
    # al fotogramma 500. Ora i fotogrammi del riavvolgimento (anni che scendono) e il primo caricamento non contano.
    if f > F0 and not (f - 1 in YF and YF[f] < YF[f - 1] - 1e-6) and (f - 2 not in YF or YF[f - 1] >= YF[f - 2] - 1e-6): _FT.append(time.time() - t_)
    if STOP_AVG and _FT and len(_FT) % STOP_N == 0:
        _m = sum(_FT[-STOP_N:]) / STOP_N; print(f'[build] media ultimi {STOP_N} fotogrammi: {_m:.2f} s', flush=True)
        if _m > STOP_AVG: print(f'[build] STOP: media {_m:.2f} s > {STOP_AVG} s/fotogramma (fotogramma {f}). Render interrotto.', flush=True); sys.exit(3)
if os.environ.get('DIAG'): json.dump(_DIAG_N, open(os.path.join(OUT, 'diag.json'), 'w'))
n = max(1, done); log(f'FATTO {done} fotogrammi, {(time.time()-tr)/n:.2f}s a fotogramma')
