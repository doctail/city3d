"""QA apertura Rotterdam (primi ~120 s): anni/s, edifici vivi IN QUADRO (frustum 35 mm, 16:9), anno monotono, tempo morto, camera ferma, schede/camera.
Uso (radice): PYTHONPATH=. python3 cities/rotterdam/orbit/qa_apertura.py [schedule] [T=120]"""
import json, math, bisect, sys, numpy as np
sc = json.load(open(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].isdigit() else 'cities/rotterdam/orbit/long/schedule_long.json'))
T = float(sys.argv[-1]) if sys.argv[-1].isdigit() else 120.0
cam = sc['cam']; ts = [c[0] for c in cam]; Y = sc['years']; yt = [a for a, _ in Y]
def yat(t):
    i = bisect.bisect_right(yt, t) - 1
    if i < 0: return Y[0][1]
    if i >= len(Y) - 1: return Y[-1][1]
    (a, ya), (b, yb) = Y[i], Y[i + 1]; return ya + (yb - ya) * (t - a) / max(b - a, 1e-9)
def camat(t):
    i = bisect.bisect_right(ts, t) - 1; i = min(max(i, 0), len(cam) - 2); a, b = cam[i], cam[i + 1]; u = (t - a[0]) / max(b[0] - a[0], 1e-9); u = min(max(u, 0), 1)
    return [np.array(a[1]) * (1 - u) + np.array(b[1]) * u, np.array(a[2]) * (1 - u) + np.array(b[2]) * u]
h = json.load(open('data_rotterdam/hist.json')) + json.load(open('data_rotterdam/buildings.json'))
C = np.array([np.mean(b['r'], axis=0) for b in h]); Y0 = np.array([b['y'] for b in h]); D = np.array([b.get('d', 9999) for b in h])
TH = math.tan(math.atan(18 / 35.0)); TV = TH * 9 / 16
def inview(t):
    P, L = camat(t); y = yat(t); m = (Y0 <= y) & (D > y); pts = C[m]
    if not len(pts): return 0
    f = L - P; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    v = np.c_[pts, np.zeros(len(pts))] - P; z = v @ f; ok = z > 1
    return int((ok & (np.abs(v @ r) < TH * np.maximum(z, 1)) & (np.abs(v @ u) < TV * np.maximum(z, 1))).sum())
mono = all(b[1] >= a[1] - 1e-6 for a, b in zip(Y, Y[1:]) if 9.6 <= b[0] <= T + 30)
print('anno monotono (10-%d s, dopo il rewind):' % (T + 30), mono)
r = [max(0, yat(t + 1) - yat(t)) for t in range(int(T))]
t1500 = next((t / 10 for t in range(0, 10000) if yat(t / 10) >= 1500), None)
print('1500 raggiunto a t=', t1500, ' | anni/s medi 10-%s s: %.2f' % (int(t1500 or T), float(np.mean([yat(t + 1) - yat(t) for t in range(10, int(t1500 or T))]))))
print('t:anno/anni-s/edifici-in-quadro (ogni 2 s)')
live = [(t, inview(t)) for t in range(0, int(T) + 1, 2)]
print(' '.join(f"{t}:{yat(t):.0f}/{yat(t+1)-yat(t):.0f}/{n}" for t, n in live))
print('minimo in quadro dopo 12 s:', min(n for t, n in live if t >= 12), ' campioni <60:', [(t, n) for t, n in live if t >= 12 and n < 60])
ev = sorted([(c['t_in'], c['t_out'], c['title']) for c in sc['cards']] + [(s[0], s[1], s[4]) for s in sc['soste']])
gaps = []; cur = sc.get('title_t', 0) + 3
for a, b, _ in ev:
    if a < T and a - cur > 8: gaps.append((round(cur, 1), round(a, 1)))
    cur = max(cur, b)
print('intervalli senza scheda/evento >8 s (primi %d s):' % T, gaps)
print('schede nei primi %d s:' % T, [(round(a, 1), round(b - a, 1), n) for a, b, n in ev if a < T])
# camera ferma: finestre di 8 s con bersaglio e posizione quasi fermi mentre l'anno avanza >10
fl = []
for t in range(0, int(T) - 8):
    a, b = camat(t), camat(t + 8)
    if np.linalg.norm(a[1] - b[1]) < 150 and np.linalg.norm(a[0] - b[0]) < 300 and yat(t + 8) - yat(t) > 10: fl.append(t)
print('camera ferma (pos<300m, sguardo<150m in 8 s) con anno +10:', len(fl), fl[:10])
# sguardo: spostamento del bersaglio fra t e t+8, mediana nei primi 60 s
print('sguardo mosso in 8 s (m), mediana 12-60 s: %.0f' % float(np.median([np.linalg.norm(camat(t)[1] - camat(t + 8)[1]) for t in range(12, 52)])))
