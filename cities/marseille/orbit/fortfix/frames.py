"""Quali fotogrammi del Long cambiano con la base rocciosa del Fort Saint-Jean.
Cambia un fotogramma se (a) l'anno della citta' e' >= 1659 (da li' la roccia e il forte esistono) e (b) la regione forte+roccia (+margine) cade in quadro.
Camera come build_render: chiavi dello schedule, posizione/bersaglio interpolati, obiettivo con smoothstep, sensore 36 mm (fit orizzontale), 16:9.
Uso: python3 frames.py [--write]  -> piano_fortfix.json in ../long/ (render = piano_step6 dentro gli intervalli + 12 di margine, estremi inclusi)"""
import json, math, os, sys
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..')); sys.path.insert(0, R)
from kit.geo import Proj
FPS = 24; MARGIN_F = 12; Y_ROCK = 1659.0
S = json.load(open(R + '/cities/marseille/orbit/long/schedule_long.json'))
story = json.load(open(R + '/cities/marseille/story.json')); P = Proj.of(story)
LM = json.load(open(R + '/data_marseille/landmarks.json'))
foot = lambda p: Polygon(p['r']).buffer(0) if p.get('r') else Point(p['cx'], p['cy']).buffer(p['rad'], 8)
fort = unary_union([foot(p) for p in LM['parts'] if p['name'] == 'Fort Saint-Jean'])
rock = unary_union([Polygon(P.ring(w['ring'])).buffer(0) for w in story['history']['water'] if w.get('name', '').endswith(' rock base')])
reg = rock.buffer(6)   # cambia solo la lastra di roccia (il forte e' identico): niente fotogrammi in cui si vede solo il forte su terra
pts = []
for g in getattr(reg, 'geoms', [reg]):
    x0, y0, x1, y1 = g.bounds
    for x in np.arange(x0, x1 + 1, 12.0):
        for y in np.arange(y0, y1 + 1, 12.0):
            if g.contains(Point(x, y)): pts.append((x, y))
    pts += [(x, y) for x, y in g.exterior.coords]
PTS = np.array([(x, y, z) for x, y in pts for z in (0.0, 3.0)])   # livello del mare/lastra e +3 m (ombre)
n = int(round(S['duration'] * FPS))
CK = [(int(round(k[0] * FPS)) + 1, np.array(k[1], float), np.array(k[2], float), float(k[3]) if len(k) > 3 else float(S['lens'])) for k in S['cam']]
def lerp1(v, pts_):
    if v <= pts_[0][0]: return pts_[0][1]
    for (a, ya), (b, yb) in zip(pts_, pts_[1:]):
        if v <= b: return ya + (yb - ya) * (v - a) / (b - a)
    return pts_[-1][1]
def cam_at(f):
    if f <= CK[0][0]: return CK[0][1], CK[0][2], CK[0][3]
    for (fa, pa, ta, la), (fb, pb, tb, lb) in zip(CK, CK[1:]):
        if f <= fb:
            u = (f - fa) / max(1, fb - fa); us = u * u * (3 - 2 * u)
            return pa + (pb - pa) * u, ta + (tb - ta) * u, la + (lb - la) * us
    return CK[-1][1], CK[-1][2], CK[-1][3]
def in_frame(f, m):
    p, t, lens = cam_at(f); fw = t - p; fw /= np.linalg.norm(fw)
    rt = np.cross(fw, [0, 0, 1.0]); rt /= np.linalg.norm(rt); up = np.cross(rt, fw)
    d = PTS - p; z = d @ fw
    ok = z > 1.0
    if not ok.any(): return False
    sx = (d @ rt) / np.where(ok, z, 1) / (18.0 / lens); sy = (d @ up) / np.where(ok, z, 1) / (18.0 / lens * 9 / 16)
    return bool((ok & (abs(sx) <= 1 + m) & (abs(sy) <= 1 + m)).any())
yrs = {f: lerp1((f - 1) / FPS, S['years']) for f in range(1, n + 1)}
MARG = 0.08   # 8% oltre il bordo (alone, ombre, differenze tra interpolazione mia e quella di Blender)
exact = [f for f in range(1, n + 1) if yrs[f] >= Y_ROCK and in_frame(f, MARG)]
def runs(fr, gap=1):
    out = []; 
    for f in fr:
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out
ex_runs = runs(exact)
iv = runs([f for a, b in ex_runs for f in range(max(1, a - MARGIN_F), min(n, b + MARGIN_F) + 1)])   # intervalli con margine (si fondono se si toccano)
step6 = set(json.load(open(R + '/cities/marseille/orbit/long/piano_step6.json'))['render'])
render = set()
for a, b in iv:
    render |= {f for f in step6 if a <= f <= b} | {a, b}
render = sorted(render)
if __name__ == '__main__':
    print(f'fotogrammi cambiati (esatti): {len(exact)} su {n} ({100*len(exact)/n:.1f}%), tratti: {len(ex_runs)}')
    for a, b in ex_runs: print(f'  {a}-{b}  t {(a-1)/FPS:.1f}-{(b-1)/FPS:.1f} s  anno {yrs[a]:.0f}-{yrs[b]:.0f}')
    print(f'intervalli con margine {MARGIN_F}: {len(iv)}, fotogrammi totali {sum(b-a+1 for a,b in iv)}, da renderizzare (griglia passo 6 + zoom completi): {len(render)}')
    for a, b in iv: print('  ', a, b, 'render', len([f for f in render if a <= f <= b]))
    if '--write' in sys.argv:
        P_ = {'f0': 1, 'n': n, 'step': 6, 'nw': 5, 'render': render, 'intervals': iv, 'changed_exact': ex_runs, 'margin_frames': MARGIN_F,
              'note': 'Fort Saint-Jean rock base: solo questi fotogrammi cambiano. render = fotogrammi veri da renderizzare; negli intervalli gli altri si ricostruiscono (tools/fortfix_merge.py).'}
        json.dump(P_, open(R + '/cities/marseille/orbit/long/piano_fortfix.json', 'w')); print('scritto piano_fortfix.json')
