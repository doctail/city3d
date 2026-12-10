"""Misure INDIPENDENTI della regia vantage, dallo schedule (non usa il pianificatore): per ogni 0,25 s proietta la camera sul terreno e conta
  - quota di quadro su area costruita (pixel il cui punto a terra e' a meno di 120 m da un edificio vivo dell'anno, raster 30 m, griglia 64x36);
  - quota di edifici vivi che stanno in quadro (proiezione dei centri, margine 2%);
  - mare (fuori dalla terra dell'anno) e campagna (terra non costruita), cielo; secondi consecutivi sotto soglia;
  - inclinazione, distanza, rotta (monotonia, scarto laterale), movimento della camera su finestre di 8 s con anno che avanza, hover (evento in quadro),
    schede con bersaglio in quadro, vuoti senza scheda/hover > 10 s.
Uso: python -m kit.vantage_check <schedule.json> <data_dir> <story.json|slug> [--out DIR] [--no-sea]
"""
import json, math, os, sys
import numpy as np
from scipy.ndimage import binary_dilation

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import vantage_kit as V, drone_kit as DK   # noqa: E402

C30 = V.CELL


class Built:
    """Area costruita per il CONTROLLO: soglia piu' bassa del pianificatore (6 edifici su 180 m) e nessuna chiusura: le case sparse contano, i vuoti fra gli isolati pure."""
    def __init__(self, ddir, half=9600.0):
        self.M = V.CityMask(ddir, half, thr=6.0, close_it=0); self.half = half; self.n = self.M.n

    def at(self, y): return self.M.at(y)[0]


def hits(B, y, P, L, lens, dem, grid=(64, 36)):
    x, yy, ok = V.ray_ground(P, L, lens, dem, *grid)
    ix = np.floor((x + B.half) / C30).astype(int); iy = np.floor((yy + B.half) / C30).astype(int)
    inb = ok & (ix >= 0) & (ix < B.n) & (iy >= 0) & (iy < B.n); h = np.zeros(len(x), bool); h[inb] = B.at(y)[iy[inb], ix[inb]]
    return h, x, yy, ok


def runs_of(mask, ts, minlen):
    out = []; i = 0
    while i < len(mask):
        if mask[i]:
            j = i
            while j + 1 < len(mask) and mask[j + 1]: j += 1
            if ts[j] - ts[i] + (ts[1] - ts[0]) >= minlen: out.append((float(ts[i]), float(ts[j])))
            i = j + 1
        else: i += 1
    return out


def analyze(sc, ddir, story, out=None, sea=True, early_s=None):
    cam = sc['cam']; tk = np.array([k[0] for k in cam]); Pk = np.array([k[1] for k in cam]); Lk = np.array([k[2] for k in cam]); lens = float(sc.get('lens', 32))
    Y = np.array(sc['years'], float); yat = lambda t: float(np.interp(t, Y[:, 0], Y[:, 1]))
    dem = DK.load_dem(ddir); B = Built(ddir); M = B.M
    dt = 0.25; ts = np.arange(0.0, sc['duration'], dt)
    Pt = np.stack([np.interp(ts, tk, Pk[:, i]) for i in range(3)], 1); Lt = np.stack([np.interp(ts, tk, Lk[:, i]) for i in range(3)], 1)
    yv = np.array([yat(t) for t in ts])
    land_fn = None
    if sea:
        import shapely
        from shapely.geometry import Polygon
        from shapely.ops import unary_union
        land = unary_union([Polygon(r['ext'], r.get('holes', [])).buffer(0) for r in json.load(open(os.path.join(ddir, 'land.json')))]); shapely.prepare(land)
        land_fn = lambda x, y: shapely.contains_xy(land, x, y)
    share = np.zeros(len(ts)); sky = np.zeros(len(ts)); seaf = np.zeros(len(ts)); cov = np.zeros(len(ts)); pitch = np.zeros(len(ts)); dist = np.zeros(len(ts))
    for i, t in enumerate(ts):
        h, x, y, ok = hits(B, yv[i], Pt[i], Lt[i], lens, dem)
        share[i] = h.mean(); sky[i] = (~ok).mean()
        if land_fn is not None: seaf[i] = ((~h) & ok & ~land_fn(np.clip(x, -1e5, 1e5), np.clip(y, -1e5, 1e5))).mean()
        d = Lt[i] - Pt[i]; pitch[i] = math.degrees(math.atan2(-d[2], math.hypot(d[0], d[1]))); dist[i] = np.linalg.norm(d)
        if i % 4 == 0:   # edifici vivi in quadro (campione di 4000 centri)
            m = np.nonzero((M.y <= yv[i]) & (M.d > yv[i]))[0]
            if len(m) > 4000: m = m[:: int(math.ceil(len(m) / 4000))]
            z = dem(M.cx[m], M.cy[m]); u, v, zz = V.project(np.c_[M.cx[m], M.cy[m], z], Pt[i], Lt[i], lens)
            cov[i] = float(((abs(u) <= 1.02) & (abs(v) <= 1.02)).mean()) if len(m) else 1.0
        else: cov[i] = cov[i - 1]
    res = dict(ts=ts, year=yv, share=share, sky=sky, sea=seaf, cov=cov, pitch=pitch, dist=dist, P=Pt, L=Lt)
    # ---- soglie
    title_t = float(sc.get('title_t', 9.5)); st = np.array([[s[0], s[1]] for s in sc.get('soste') or []]); early = early_s if early_s is not None else None
    hov_ = np.zeros(len(ts), bool)
    for a_, b_ in [(float(q[0]), float(q[1])) for q in (sc.get('drone') or {}).get('stays', []) if q[4] != 'finale']: hov_ |= (ts >= a_) & (ts <= b_)
    below = share < np.where(hov_, 0.28, 0.35)      # negli hover l'evento sta a volte al margine della citta' (imbocco del porto): soglia 28%
    res['below35'] = runs_of(below, ts, 0.25)
    # primi secondi dei primi anni: esclusi i secondi con anno < y_start + 60 e fino a t=30 (la citta' nasce: pochi edifici)
    ystart = float(Y[:, 1].min()); excl = (yv < ystart + 60.0) | (ts < title_t)
    res['below35_excl'] = runs_of(below & ~excl, ts, 0.25)
    res['below35_s'] = float(below.sum() * dt); res['below35_after_s'] = float((below & ~excl).sum() * dt)
    res['maxrun_below'] = max([b - a + dt for a, b in res['below35_excl']] or [0.0])
    res['sea_gt30'] = runs_of(seaf > 0.30, ts, 0.25); res['sea_max'] = float(seaf.max())
    res['pitch_p95'] = float(np.percentile(pitch, 95)); res['pitch_max'] = float(pitch.max()); res['dist_med'] = float(np.median(dist) * 35.0 / lens)
    # ---- rotta
    wins = [(float(s[0]) - 2.5, float(s[1]) + 2.5) for s in (sc.get('drone') or {}).get('stays', []) if s[4] != 'finale']
    keep = ts >= title_t      # il rewind iniziale (discesa dal 2026 sul nucleo) non fa parte del percorso di allontanamento
    for a_, b_ in wins: keep &= ~((ts >= a_) & (ts <= b_))
    P = Pt[keep]; tsk = ts[keep]; ax = (P[-1, :2] - P[0, :2]); axn = ax / max(np.linalg.norm(ax), 1.0); sp = (P[:, :2] - P[0, :2]) @ axn
    lat = (P[:, :2] - P[0, :2]) @ np.array([-axn[1], axn[0]])
    res['axis_back_m'] = float(max(0.0, (np.maximum.accumulate(sp) - sp).max()))     # arretramento massimo lungo l'asse (inversione)
    res['lateral_max_m'] = float(abs(lat).max())
    # ---- cinematica
    v, a, j = DK.kin(P, dt=float(np.median(np.diff(tk)))) if False else (None, None, None)
    res['kin'] = DK.kin(Pk, float(np.median(np.diff(tk))))
    # ---- movimento su finestre di 8 s con anno che avanza > 10
    mov = []; W = int(8.0 / dt)
    for i in range(0, len(ts) - W, 4):
        if abs(yv[i + W] - yv[i]) > 10.0:
            seg = P[i:i + W + 1]; mv = float(np.linalg.norm(seg[-1] - seg[0])); seg2 = Lt[i:i + W + 1]
            rel = mv / max(float(dist[i]), 1.0); mov.append((float(ts[i]), float(ts[i + W]), rel, float(np.linalg.norm(seg2[-1] - seg2[0])) / max(float(dist[i]), 1.0)))
    res['move'] = mov
    res['still8'] = [(a_, b_, round(r, 3)) for a_, b_, r, _r2 in mov if r < 0.02]
    # ---- hover: evento in quadro
    hv = []
    for (a_, b_, x, y, name) in [tuple(s[:5]) for s in (sc.get('drone') or {}).get('stays', []) if s[4] != 'finale']:
        ii = np.nonzero((ts >= a_ + 0.5) & (ts <= b_ - 0.5))[0]
        if not len(ii): continue
        Ev = np.array([x, y, float(dem(x, y))]); inf = 0; worst = 0
        for i in ii:
            u, vv, _z = V.project(Ev[None, :], Pt[i], Lt[i], lens); w = max(abs(u[0]), abs(vv[0])); worst = max(worst, w); inf += int(w <= 0.9)
        hv.append(dict(name=name, t0=a_, t1=b_, in_frame=inf / len(ii), worst=worst, share_min=float(share[ii].min()), share_mean=float(share[ii].mean())))
    res['hover'] = hv
    # ---- schede: bersaglio in quadro (solo quelle con bersaglio risolvibile) e vuoti senza stimolo
    cov_ = sorted([(float(c['t_in']), float(c['t_out'])) for c in sc.get('cards') or []] + [(float(s[0]), float(s[1])) for s in sc.get('soste') or []])
    gaps = []; cur = title_t
    for a_, b_ in cov_:
        if a_ > cur + 10.0: gaps.append((a_ - cur, cur, a_))
        cur = max(cur, b_)
    if sc['duration'] - 12.0 > cur + 10.0: gaps.append((sc['duration'] - 12.0 - cur, cur, sc['duration'] - 12.0))
    res['gaps10'] = gaps
    res['n_cards'] = len(sc.get('cards') or [])
    if out: res['out'] = out
    return res


def summary(r, sc):
    L = []
    L.append(f"quota quadro su area costruita: media {r['share'].mean():.2f}, mediana {np.median(r['share']):.2f}, p5 {np.percentile(r['share'], 5):.2f}, min {r['share'].min():.2f}")
    L.append(f"sotto 35%: {r['below35_s']:.0f} s totali; esclusi i primi anni (anno < inizio+60 e titolo) {r['below35_after_s']:.0f} s, tratto consecutivo massimo {r['maxrun_below']:.1f} s: " + ', '.join(f'{a:.0f}-{b:.0f}' for a, b in r['below35_excl'][:12]))
    L.append(f"mare: max {r['sea'].max():.2f} del quadro, tratti > 30%: {r['sea_gt30'][:6]}; cielo max {r['sky'].max():.2f}")
    L.append(f"edifici vivi in quadro: media {r['cov'].mean():.2f}, min {r['cov'].min():.2f}")
    L.append(f"inclinazione p95 {r['pitch_p95']:.1f} gradi, max {r['pitch_max']:.1f}; distanza mediana (35 mm) {r['dist_med']:.0f} m")
    L.append(f"rotta: arretramento massimo lungo l'asse {r['axis_back_m']:.0f} m (inversione), scarto laterale max {r['lateral_max_m']:.0f} m")
    v, a, j = r['kin']; L.append(f"cinematica: v max {v.max():.0f} m/s, a max {a.max():.1f} m/s2, jerk max {j.max():.1f} m/s3")
    L.append(f"camera quasi ferma (< 2% della distanza in 8 s) con anno > 10: {len(r['still8'])} finestre: {r['still8'][:6]}")
    L.append(f"vuoti > 10 s senza scheda/sosta: {[(round(g), round(a), round(b)) for g, a, b in r['gaps10']]}")
    for h in r['hover']: L.append(f"  hover {h['t0']:.0f}-{h['t1']:.0f} {h['name'][:34]:34s} evento in quadro {h['in_frame']:.0%} (peggiore {h['worst']:.2f}), quadro-citta' min {h['share_min']:.2f} medio {h['share_mean']:.2f}")
    return '\n'.join(L)


if __name__ == '__main__':
    a = sys.argv[1:]
    sc = json.load(open(a[0])); r = analyze(sc, a[1], None)
    print(summary(r, sc))
