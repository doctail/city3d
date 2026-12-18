"""QA locale Rotterdam: scheda/camera, Zuid, soste dedicate, edifici vivi inquadrati, apertura. Uso (radice): PYTHONPATH=. python3 cities/rotterdam/orbit/qa_corrispondenza.py [schedule]"""
import json, math, bisect, sys, numpy as np
sc = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'cities/rotterdam/orbit/long/schedule_long.json')); st = json.load(open('cities/rotterdam/story.json'))
KX, KY = math.cos(math.radians(51.9221)) * 111320, 110540
xy = lambda la, lo: np.array([(lo - 4.4795) * KX, (la - 51.9221) * KY])
L = {l['name']: l for l in st['landmarks']}
cam = sc['cam']; ts = [c[0] for c in cam]; Y = sc['years']
def yat(t):
    for (a, ya), (b, yb) in zip(Y, Y[1:]):
        if a <= t <= b: return ya + (yb - ya) * (t - a) / max(b - a, 1e-9)
    return Y[-1][1]
def camat(t): return cam[min(bisect.bisect_left(ts, t), len(cam) - 1)]
def target(spec):
    if not spec: return None
    if spec.startswith('area:'): a = json.loads(spec[5:]); return xy(a[0], a[1]), a[2]
    if spec in L: return xy(*L[spec]['at']), 250.0
    return None
h = json.load(open('data_rotterdam/hist.json')) + json.load(open('data_rotterdam/buildings.json'))
C = np.array([np.mean(b['r'], axis=0) for b in h]); Y0 = np.array([b['y'] for b in h]); D = np.array([b.get('d', 9999) for b in h])
n = bad = 0; rows = []
for c in sc['cards']:
    src = next((x for x in st['montaggio']['cards'] if x['title'] == c['title']), None)
    tg = target(src.get('target')) if src else None
    if not tg: continue
    n += 1; tm = (c['t_in'] + c['t_out']) / 2; cc = camat(tm); d = float(np.hypot(*(np.array(cc[2][:2]) - tg[0])))
    if d > max(1.3 * tg[1], 450): bad += 1; rows.append((c['title'], round(tm), round(d), tg[1]))
print('schede con bersaglio', n, 'fuori campo', bad, rows)
def live(t, R=1000.0):
    cc = camat(t); y = yat(t); m = (Y0 <= y) & (D > y); P = C[m]
    return int((np.hypot(*(P - np.array(cc[2][:2])).T) < R).sum()) if len(P) else 0
low = [(t, round(yat(t)), live(t)) for t in range(0, 630, 5) if live(t) < 20 and yat(t) > 1330]
print('istanti con <20 edifici vivi entro 1000 m (anno>1330):', low)
south = [(t, round(yat(t))) for t in range(0, 640, 5) if camat(t)[2][1] < xy(51.9120, 4.48)[1]]
print('camera a sud della Maas (lat<51.912):', len(south), 'campioni da 5 s; primo', south[0] if south else None)
for nm in ('Euromast', 'Erasmus Bridge', 'Cube Houses', 'Maastoren', 'Markthal', 'Stadhuis'):
    z = next((s for s in sc['soste'] if nm in str(s)), None); lm = next((x for x in sc['lm_year'] if x[2] == nm), None)
    print(nm, 'sosta', z[:2] if z else None, 'lm_year', lm)
sp = [abs(yat(t + 1) - yat(t)) for t in range(0, 630)]
print('anni/s mediana', round(float(np.median(sp)), 2), 'max', round(max(sp), 1))
print('APERTURA t anno anni/s edifici(1000m) :')
print(' '.join(f"{t}:{yat(t):.0f}/{yat(t+1)-yat(t):.0f}/{live(t)}" for t in range(0, 91, 3)))
cards = sorted(sc['cards'], key=lambda c: c['t_in']); ev = sorted([(c['t_in'], c['t_out']) for c in cards] + [(s[0], s[1]) for s in sc['soste']])
gaps = []; cur = 0
for a, b in ev:
    if a - cur > 8 and a < 90: gaps.append((round(cur), round(a)))
    cur = max(cur, b)
print('primi 90 s: intervalli senza scheda/sosta >8 s:', gaps)
