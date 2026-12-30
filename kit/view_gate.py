"""Gate "citta' in campo" (22/12/2026). Copenaghen, camera drone: 105 s su 11 minuti senza citta' sullo schermo.

Proietta gli edifici vivi in ogni secondo attraverso la camera dello schedule (16:9) e misura quanta parte del
fotogramma occupano. ROSSO se la citta' manca per piu' di MAX_RUN secondi di fila.
Uso: python -m kit.view_gate <schedule.json> <data_dir> [--thr 0.02] [--fix]    (--fix riscrive cam nello schedule)
data_dir puo' contenere .json o .json.gz (buildings, hist, landmarks).
"""
import gzip, json, math, os, sys
import numpy as np

THR = 0.03        # quota minima di celle del fotogramma con edifici (tarata sul video di Copenaghen)
MAX_RUN = 2.0     # secondi consecutivi tollerati
NX, NY = 48, 27
MAX_DIST = 12000.0
PROLOGUE = 8.0    # s iniziali in cui e' ammesso il terreno ancora senza nessun edificio


def _load(ddir, name):
    for p, op in ((os.path.join(ddir, name), open), (os.path.join(ddir, name + '.gz'), gzip.open)):
        if os.path.exists(p):
            with op(p, 'rt') as f: return json.load(f)
    return None


def points(ddir):
    """[x, y, anno_nascita, anno_fine] di edifici, predecessori e pezzi dei monumenti."""
    B = _load(ddir, 'buildings.json')
    if B is None: raise FileNotFoundError(f'{ddir}: buildings.json(.gz) mancante')
    out = []
    for o in B + (_load(ddir, 'hist.json') or []) + ((_load(ddir, 'landmarks.json') or {}).get('parts') or []):
        if o.get('kit') == 'block' or o.get('y') is None: continue
        if 'r' in o: x = sum(q[0] for q in o['r']) / len(o['r']); y = sum(q[1] for q in o['r']) / len(o['r'])
        elif 'cx' in o: x, y = o['cx'], o['cy']
        else: continue
        out.append((x, y, o['y'], o.get('d') or 9999.0))
    return np.array(out, float)


def coverage(P, year, pos, tgt, mm=35.0):
    """Quota delle NX*NY celle del fotogramma che contengono almeno un edificio vivo."""
    q = P[(P[:, 2] <= year) & (P[:, 3] > year)]
    if not len(q): return 0.0
    f = np.subtract(tgt, pos).astype(float); f /= np.linalg.norm(f)
    r = np.cross(f, (0.0, 0.0, 1.0)); r /= max(np.linalg.norm(r), 1e-9); u = np.cross(r, f)
    v = np.column_stack((q[:, 0] - pos[0], q[:, 1] - pos[1], np.full(len(q), tgt[2] - pos[2])))
    z = v @ f; ok = (z > 1.0) & (z < MAX_DIST)
    if not ok.any(): return 0.0
    k = mm / 36.0; sx = (v[ok] @ r) / z[ok] * k + 0.5; sy = (v[ok] @ u) / z[ok] * k * (16 / 9) + 0.5
    vis = (sx >= 0) & (sx < 1) & (sy >= 0) & (sy < 1)
    cells = (sx[vis] * NX).astype(int) * NY + (sy[vis] * NY).astype(int)
    return len(np.unique(cells)) / (NX * NY)


def cluster(q):
    """Centro e raggio del nucleo piu' denso (celle di 300 m): con pochi borghi lontani la mediana cade nel vuoto."""
    k, inv, num = np.unique(np.floor(q[:, :2] / 300.0).astype(np.int64), axis=0, return_inverse=True, return_counts=True)
    c = (k[num.argmax()] + 0.5) * 300.0; near = q[np.hypot(q[:, 0] - c[0], q[:, 1] - c[1]) < 700.0]
    c = np.median(near[:, :2], axis=0)
    return c, max(60.0, float(np.percentile(np.hypot(near[:, 0] - c[0], near[:, 1] - c[1]), 70)))


def _end(sched):
    p = sched.get('end_plan') or {}
    return float((p.get('cta') or p.get('sources') or [sched['duration']])[0])


def _recap(sched, t):
    """lock() non tocca il recap: lo mette fix_recap(). Il gate invece lo giudica come il resto."""
    r = (sched.get('end_plan') or {}).get('recap')
    return bool(r) and r[0] - 0.5 <= t <= r[1] + 0.5


def series(sched, P, step=1.0):
    Y = np.array(sched['years'], float); cam = sched['cam']; ct = np.array([c[0] for c in cam])
    ts = np.arange(0.0, _end(sched), step); cov = []
    for t in ts:
        c = cam[min(int(np.searchsorted(ct, t)), len(cam) - 1)]
        yr = float(np.interp(t, Y[:, 0], Y[:, 1]))
        if t < PROLOGUE and not ((P[:, 2] <= yr) & (P[:, 3] > yr)).any(): cov.append(1.0); continue
        cov.append(coverage(P, yr, c[1], c[2], c[3] if len(c) > 3 else sched.get('lens', 35)))
    return ts, np.array(cov)


def runs(ts, cov, thr=THR, max_run=MAX_RUN, step=1.0):
    out, a = [], None
    for t, v in zip(list(ts) + [None], list(cov) + [1.0]):
        if v < thr:
            if a is None: a = t
            last = t
        elif a is not None:
            if last - a + step > max_run: out.append((float(a), float(last + step)))
            a = None
    return out


def check(sched, ddir, thr=THR):
    ts, cov = series(sched, points(ddir))
    return runs(ts, cov, thr)


def lock(sched, P, thr=THR, step=0.5, rounds=3):
    """Riporta lo sguardo sulla citta' dove sparirebbe: stesso azimut, camera piu' vicina e almeno a 32 gradi,
    con raccordi di 3 s. Modifica sched['cam'] e restituisce i secondi corretti."""
    Y = np.array(sched['years'], float); old = sched['cam']; ct = np.array([c[0] for c in old]); T = float(sched['duration'])
    ts = np.arange(0.0, T + 1e-6, step); n = len(ts)
    P_at = lambda col: np.array([[old[i][col][k] for i in range(len(old))] for k in range(3)])
    op, ot = P_at(1), P_at(2)
    pos = np.column_stack([np.interp(ts, ct, op[k]) for k in range(3)]); tgt = np.column_stack([np.interp(ts, ct, ot[k]) for k in range(3)])
    mm = [old[min(int(np.searchsorted(ct, t)), len(old) - 1)][3] if len(old[0]) > 3 else 35 for t in ts]
    yr = np.interp(ts, Y[:, 0], Y[:, 1])
    w_tot = np.zeros(n); R = int(round(3.0 / step)); ker = np.ones(2 * R + 1) / (2 * R + 1)
    smooth = lambda a: np.convolve(np.pad(a, R, mode='edge'), ker, 'valid')
    for it in range(rounds):
        cov = np.array([coverage(P, yr[i], pos[i], tgt[i], mm[i]) for i in range(n)])
        skip = np.array([_recap(sched, t) or any(a <= t <= b for a, b in sched.get('lock_skip', [])) for t in ts]); cov[skip] = 1.0
        bad = cov < thr * 1.5
        if not (cov < thr).any(): break
        wide = np.array([bad[max(0, i - R):i + R + 1].any() for i in range(n)], float)
        w = smooth(wide); w[bad] = 1.0
        w = w * w * (3 - 2 * w); w[skip] = 0.0
        ctr = np.zeros((n, 2)); rad = np.zeros(n); have = np.zeros(n, bool); prev = None
        for i in range(n):
            q = P[(P[:, 2] <= yr[i]) & (P[:, 3] > yr[i])]
            if len(q):
                prev = cluster(q); have[i] = True
            if prev is not None: ctr[i], rad[i] = prev
        if not have.any(): break
        first = int(np.argmax(have)); ctr[:first], rad[:first] = ctr[first], rad[first]
        ctr = np.column_stack((smooth(ctr[:, 0]), smooth(ctr[:, 1]))); rad = smooth(rad)
        for i in np.nonzero(w > 1e-3)[0]:
            v = pos[i] - tgt[i]; d0 = float(np.linalg.norm(v)); az = math.atan2(v[0], v[1]); el0 = math.asin(v[2] / d0)
            d1 = float(np.clip(rad[i] * (3.2 - 0.9 * it), 180.0, max(d0, 180.0)))   # ogni giro di correzione si avvicina di piu'
            d = d0 * (d1 / d0) ** w[i]; el = el0 + (max(el0, math.radians(32)) - el0) * w[i]
            tg = np.array([tgt[i][0] + (ctr[i][0] - tgt[i][0]) * w[i], tgt[i][1] + (ctr[i][1] - tgt[i][1]) * w[i], tgt[i][2]])
            tgt[i] = tg; pos[i] = tg + d * np.array([math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)])
        w_tot = np.maximum(w_tot, w)
    if w_tot.any():
        sched['cam'] = [[round(float(ts[i]), 3), [round(float(x), 1) for x in pos[i]], [round(float(x), 1) for x in tgt[i]], mm[i]] for i in range(n)]
    return float((w_tot > 0.5).sum() * step)


def fix_recap(sched, P, thr=THR, blend=3.0):
    """Recap davvero da un punto fisso: centrato sul nucleo di partenza, il piu' largo possibile che lo tenga in campo.
    La camera ci arriva nei `blend` s prima del recap e poi non si muove fino alla fine."""
    rec = (sched.get('end_plan') or {}).get('recap')
    if not rec: return
    r0 = float(rec[0]); Y = np.array(sched['years'], float); old = sched['cam']; ct = np.array([c[0] for c in old])
    y0 = float(np.interp(r0 + 0.1, Y[:, 0], Y[:, 1]))
    q = P[(P[:, 2] <= y0) & (P[:, 3] > y0)]
    if not len(q): return
    c, _ = cluster(q)
    last = old[min(int(np.searchsorted(ct, r0 - blend)), len(old) - 1)]
    az = math.atan2(last[1][0] - last[2][0], last[1][1] - last[2][1]); el = math.radians(52); mm = last[3] if len(last) > 3 else 35
    tg = [float(c[0]), float(c[1]), float(last[2][2])]
    at = lambda d: [tg[0] + d * math.cos(el) * math.sin(az), tg[1] + d * math.cos(el) * math.cos(az), tg[2] + d * math.sin(el)]
    cand = [(d, coverage(P, y0, at(d), tg, mm)) for d in np.geomspace(float(sched.get('recap_max_d', 8000.0)), 180.0, 40)]
    d = next((d for d, v in cand if v >= thr * 1.5), max(cand, key=lambda x: x[1])[0])
    pos = [round(float(v), 1) for v in at(d)]; tg = [round(v, 1) for v in tg]
    out = [k for k in old if k[0] < r0 - blend]
    for t in np.arange(max(0.0, r0 - blend), r0, 0.25):
        u = (t - (r0 - blend)) / blend; u = u * u * (3 - 2 * u)
        out.append([round(float(t), 3), [round(a + (b - a) * u, 1) for a, b in zip(last[1], pos)],
                    [round(a + (b - a) * u, 1) for a, b in zip(last[2], tg)], mm])
    out += [[round(float(t), 3), pos, tg, mm] for t in np.arange(r0, float(sched['duration']), 0.5)]
    out.append([float(sched['duration']), pos, tg, mm])
    sched['cam'] = out


def main(argv):
    a = [x for x in argv if not x.startswith('--')]
    thr = THR
    if '--thr' in argv: thr = float(argv[argv.index('--thr') + 1]); a = a[:2]
    if len(a) < 2: print(__doc__); return 2
    sched = json.load(open(a[0])); P = points(a[1])
    if '--fix' in argv:
        print(f'corretti {lock(sched, P, thr):.0f} s')
        json.dump(sched, open(a[0], 'w'))
    ts, cov = series(sched, P); E = runs(ts, cov, thr)
    Y = np.array(sched['years'], float)
    for x, b in E:
        yr = float(np.interp(x, Y[:, 0], Y[:, 1])); n = int(((P[:, 2] <= yr) & (P[:, 3] > yr)).sum())
        if n < 100: print(f'  a {x:.0f} s (anno {yr:.0f}) esistono solo {n} edifici: mancano i predecessori in story.history.zones')
    tot = sum(b - x for x, b in E)
    f = lambda s: f'{int(s) // 60}:{int(s) % 60:02d}'
    print(f"{os.path.basename(a[0])}: {'OK' if not E else f'ROSSO, citta assente {tot:.0f} s: ' + ' '.join(f(x) + '-' + f(b) for x, b in E)}")
    return 1 if E else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
