"""QA A/B apertura: schedule base (ba02976) vs nuovo, ogni 1 s fino a T: edifici in quadro, quota del nucleo (bbox 5-95% dei vivi in quadro / quadro), distanza camera, anno, quadri vuoti.
Opzionale PNG schematico (footprint proiettati col frustum 35 mm) per controllare l'inquadratura senza render. Uso: PYTHONPATH=. python3 cities/rotterdam/orbit/qa_apertura_ab.py [T=40] [--png out.png]"""
import json, math, bisect, sys, numpy as np
T = float(next((a for a in sys.argv[1:] if a.replace('.', '').isdigit()), 40)); PNG = sys.argv[sys.argv.index('--png') + 1] if '--png' in sys.argv else None
h = json.load(open('data_rotterdam/hist.json')) + json.load(open('data_rotterdam/buildings.json'))
C = np.array([np.mean(b['r'], axis=0) for b in h]); Y0 = np.array([b['y'] for b in h]); D = np.array([b.get('d', 9999) for b in h])
TH = 18 / 35.0; TV = TH * 9 / 16
class S:
    def __init__(s, fn):
        s.sc = json.load(open(fn)); s.cam = s.sc['cam']; s.ts = [c[0] for c in s.cam]; s.Y = s.sc['years']; s.yt = [a for a, _ in s.Y]
    def y(s, t): return float(np.interp(t, s.yt, [b for _, b in s.Y]))
    def c(s, t):
        i = min(max(bisect.bisect_right(s.ts, t) - 1, 0), len(s.cam) - 2); a, b = s.cam[i], s.cam[i + 1]; u = min(max((t - a[0]) / (b[0] - a[0]), 0), 1)
        return np.array(a[1]) * (1 - u) + np.array(b[1]) * u, np.array(a[2]) * (1 - u) + np.array(b[2]) * u
def proj(P, L, pts):
    f = L - P; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    v = pts - P; z = v @ f; zz = np.maximum(z, 1); return (v @ r) / (TH * zz), (v @ u) / (TV * zz), z
def measure(s, t):
    P, L = s.c(t); y = s.y(t); m = (Y0 <= y) & (D > y) & (abs(C[:, 0] - L[0]) < 1500) & (abs(C[:, 1] - L[1]) < 1500); p = np.c_[C[m], np.zeros(m.sum())]
    if not len(p): return 0, 0.0, float(np.linalg.norm(P - L))
    x, yy, z = proj(P, L, p); ok = (z > 1) & (abs(x) < 1) & (abs(yy) < 1); n = int(ok.sum())
    if n < 5: return n, 0.0, float(np.linalg.norm(P - L))
    bx = np.percentile(x[ok], [5, 95]); by = np.percentile(yy[ok], [5, 95]); return n, float((bx[1] - bx[0]) / 2 * (by[1] - by[0]) / 2), float(np.linalg.norm(P - L))
A = S('cities/rotterdam/orbit/base_ba02976/schedule_long.json'); N = S('cities/rotterdam/orbit/long/schedule_long.json')
print('t  anno | vecchio: n_quadro nucleo% dist | nuovo: n_quadro nucleo% dist')
rows = []
for t in range(6, int(T) + 1):
    a, b = measure(A, t), measure(N, t); rows.append((t, a, b)); print(f"{t:2d} {N.y(t):5.0f} | {a[0]:4d} {a[1]*100:3.0f}% {a[2]:5.0f} | {b[0]:4d} {b[1]*100:3.0f}% {b[2]:5.0f}")
w = [r for r in rows if 10 <= r[0] <= 33]
print('MEDIA 10-33 s: nucleo%% vecchio %.0f nuovo %.0f | dist mediana vecchio %.0f nuovo %.0f | min n_quadro dopo 10 s vecchio %d nuovo %d | quadri con 0 edifici (ogni 0.25 s, 6-%d s) vecchio %d nuovo %d' % (
    100 * np.mean([r[1][1] for r in w]), 100 * np.mean([r[2][1] for r in w]), np.median([r[1][2] for r in w]), np.median([r[2][2] for r in w]), min(r[1][0] for r in w), min(r[2][0] for r in w), T,
    sum(measure(A, t / 4)[0] == 0 for t in range(24, int(T * 4))), sum(measure(N, t / 4)[0] == 0 for t in range(24, int(T * 4)))))
# differenze oltre T e velocita' massima della camera
dm = max(max(np.abs(np.array(a[1]) - np.array(b[1])).max(), np.abs(np.array(a[2]) - np.array(b[2])).max()) for a, b in zip(A.cam, N.cam) if a[0] > T)
print('max differenza cam per t > %g: %g' % (T, dm))
sp = [np.linalg.norm(np.array(b[1]) - np.array(a[1])) / 0.25 for a, b in zip(N.cam, N.cam[1:]) if 9 < a[0] < T]; print('velocita camera 9-%g s: max %.0f m/s, mediana %.0f' % (T, max(sp), np.median(sp)))
# camera a T e T+1: distanza posizione vecchio/nuovo
for tt in (T, T + 1): print('t=%g: distanza posizione vecchio/nuovo %.2f m' % (tt, np.linalg.norm(A.c(tt)[0] - N.c(tt)[0])))
if PNG:
    from PIL import Image, ImageDraw
    ts = [10, 12.5, 15, 17.5, 20, 22.5, 25, 27.5, 30, 32, 34, 36]; W, H = 480, 270; im = Image.new('RGB', (W * 4, H * 6 * 1), (150, 190, 120))
    for k, t in enumerate(ts):
        for row, s in ((0, A), (1, N)):
            P, L = s.c(t); y = s.y(t); sel = np.where((Y0 <= y) & (D > y) & (abs(C[:, 0] - L[0]) < 1500) & (abs(C[:, 1] - L[1]) < 1500))[0]
            d = ImageDraw.Draw(im); ox, oy = (k % 4) * W, (row * 3 + k // 4) * H; d.rectangle([ox, oy, ox + W - 1, oy + H - 1], fill=(150, 190, 120), outline=(0, 0, 0))
            for i in sel:
                r = np.array(h[i]['r'], float); r = np.c_[r, np.zeros(len(r))]; x, yy, z = proj(P, L, r)
                if (z > 30).all(): d.polygon([(ox + (a_ + 1) / 2 * W, oy + (1 - b_) / 2 * H) for a_, b_ in zip(x, yy)], fill=(150, 80, 60))
            d.text((ox + 4, oy + 2), f"{'vecchio' if row == 0 else 'NUOVO'} t={t} anno {y:.0f}", fill=(0, 0, 0))
    im.save(PNG)
