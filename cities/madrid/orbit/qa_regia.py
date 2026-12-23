"""QA di regia Madrid (Long orbit_high): anno monotono, tempo morto, camera ferma, edifici vivi in quadro, scheda/camera (bersaglio proiettato nel quadro).
Uso (radice): PYTHONPATH=. python cities/madrid/orbit/qa_regia.py [schedule]"""
import json, math, bisect, sys, numpy as np
from kit import regia_kit as RK, regia_check as CK
sc = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'cities/madrid/orbit/long/schedule_long.json'))
st = RK.load_story('cities/madrid/story.json'); DD = RK.Data(st, 'data_madrid')
cam = sc['cam']; ts = [c[0] for c in cam]; Y = sc['years']; DUR = sc['duration']
def yat(t): return CK.yat(Y, t)
def camat(t):
    i = min(max(bisect.bisect_right(ts, t) - 1, 0), len(cam) - 2); a, b = cam[i], cam[i + 1]; u = min(max((t - a[0]) / max(b[0] - a[0], 1e-9), 0), 1)
    return [np.array(a[1]) * (1 - u) + np.array(b[1]) * u, np.array(a[2]) * (1 - u) + np.array(b[2]) * u]
h = json.load(open('data_madrid/hist.json')) + json.load(open('data_madrid/buildings.json'))
C = np.array([np.mean(b['r'], axis=0) for b in h]); Y0 = np.array([b['y'] for b in h]); D = np.array([b.get('d', 1e9) or 1e9 for b in h], float)
TH = 18 / 35.0; TV = TH * 9 / 16
def project(t, pts3):
    P, L = camat(t); f = L - P; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    v = pts3 - P; z = np.maximum(v @ f, 1e-6); return (v @ r) / (TH * z), (v @ u) / (TV * z)
def inview(t):
    y = yat(t); m = (Y0 <= y) & (D > y); pts = C[m]
    if not len(pts): return 0
    z0 = camat(t)[1][2]; a, b = project(t, np.c_[pts, np.full(len(pts), z0)]); return int(((np.abs(a) < 1) & (np.abs(b) < 1)).sum())
tt = float(sc.get('title_t', 10))
RC = (sc.get('end_plan') or {}).get('recap') or [DUR + 1, DUR + 1]   # recap finale: l'anno riparte e il punto di vista e' fisso, voluto
in_rc = lambda t: RC[0] - 0.1 <= t <= RC[1] + 0.1
back = [(a, b) for a, b in zip(Y, Y[1:]) if a[0] >= tt and not in_rc(a[0]) and b[1] < a[1] - 1e-6]
print('anno indietro (fuori dal recap):', len(back), back[:4])
ev = sorted([(c['t_in'], c['t_out'], c['title']) for c in sc['cards']] + [(s[0], s[1], s[4]) for s in sc['soste']]
            + [(v[0], v[1], k) for k, v in (sc.get('end_plan') or {}).items() if v])   # CTA e Sources sono schede dell'overlay
gaps = []; cur = tt + 3
for a, b, _ in ev:
    if a - cur > 8: gaps.append((round(cur), round(a)))
    cur = max(cur, b)
if DUR - cur > 8: gaps.append((round(cur), round(DUR)))
print('title_t', tt, '| voci', len(ev), '| intervalli senza scheda/evento >8 s:', gaps, '| ultima voce finisce a', round(cur, 1))
r = CK.check(sc, hover_ok=4.0, path=True); print('regia_check (hover dichiarati):', r)
live = [(t, round(yat(t)), inview(t)) for t in range(0, int(DUR), 2)]
print('campioni (ogni 2 s) con <40 edifici in quadro:', [x for x in live if x[2] < 40])
print('primi 40 s t:anno:edifici', ' '.join(f'{t}:{y}:{n}' for t, y, n in live[:21]))
bad = []
for c in st['montaggio']['cards']:
    s = next((x for x in sc['cards'] if x['title'] == c['title']), None)
    if s is None: bad.append((c['title'], 'ASSENTE')); continue
    tg = DD.target(sc['qa_targets'].get(c['title']))
    if tg is None: bad.append((c['title'], 'senza bersaglio')); continue
    tm = (s['t_in'] + s['t_out']) / 2; z = camat(tm)[1][2]; a, b = project(tm, np.array([[tg['x'], tg['y'], z]]))
    if abs(a[0]) > 0.6 or abs(b[0]) > 0.6: bad.append((c['title'], round(tm), round(float(a[0]), 2), round(float(b[0]), 2)))
print('schede', len(sc['cards']), 'con bersaglio fuori dal centro del quadro (|x|,|y|>0.6):', bad)
print('schede t_in:', ' '.join(f"{c['t_in']:.0f}:{yat(c['t_in']+.1):.0f}" for c in sc['cards']))
print('lm_year', [(round(a), round(b), n[:14]) for a, b, n, _, _ in sc['lm_year']])
Z = [(a, b) for a, b, _ in sc['zoom_t']]
def near(t):   # edifici vivi entro un raggio (0,25 x distanza camera) dal punto guardato
    P, L = camat(t); y = yat(t); m = (Y0 <= y) & (D > y); return int((np.hypot(C[m, 0] - L[0], C[m, 1] - L[1]) < max(250.0, 0.25 * np.linalg.norm(P - L))).sum())
vuoti = [(t, round(yat(t)), near(t)) for t in range(int(tt), int(DUR), 1) if not any(a <= t <= b for a, b in Z) and not in_rc(t) and near(t) < 30]
print('sguardo su terreno vuoto (fuori dagli zoom):', vuoti)
