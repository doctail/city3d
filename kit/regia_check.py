"""QA di regia (regola 26/11/2026): tempo morto e camera ferma con anno che avanza. Uso: python -m kit.regia_check <slug>"""
import json, sys, math
def yat(Y, t):
    for (a, ya), (b, yb) in zip(Y, Y[1:]):
        if a <= t <= b: return ya + (yb - ya) * (t - a) / max(b - a, 1e-9)
    return Y[-1][1] if t > Y[-1][0] else Y[0][1]
def check(sc, dead=10.0, still=8.0, dy=10.0, tgt=150.0, pos=300.0, hover_ok=0.0, path=False):
    # opt-in (default invariato). hover_ok > 0: una finestra che contiene >= hover_ok s di HOVER dichiarato (sosta: camera parcheggiata di proposito, anno fermo) non conta come 'ferma'.
    # path=True: sguardo/posizione misurati come ESCURSIONE MASSIMA nella finestra (ogni 1 s), non solo fra gli estremi (un panning che torna al punto di partenza non e' 'fermo')
    dur = sc['duration']; end0 = (sc.get('end_plan') or {}).get('cta') or [dur - 12, dur]
    T = dur if not end0 else end0[0]
    act = [(c['t_in'], c['t_out']) for c in sc['cards']] + [(s[0], s[1]) for s in sc['soste']]
    act = sorted(act); gaps = []; cur = float(sc.get('title_t', 0)) + 3
    for a, b in act:
        if a - cur > dead: gaps.append((cur, a))
        cur = max(cur, b)
    if T - cur > dead: gaps.append((cur, T))
    cam = sc['cam']; Y = sc['years']; ts = [c[0] for c in cam]
    import bisect
    def at(t): return cam[min(bisect.bisect_left(ts, t), len(cam) - 1)]
    flags = []; t = 0.0
    while t + still <= T:
        a, b = at(t), at(t + still)
        d_t = math.dist(a[2], b[2]); d_p = math.dist(a[1], b[1])
        if path: ws = [at(t + k) for k in range(0, int(still) + 1)]; d_t = max(math.dist(a[2], w[2]) for w in ws); d_p = max(math.dist(a[1], w[1]) for w in ws)
        hv = sum(max(0.0, min(b_, t + still) - max(a_, t)) for a_, b_ in [(x[0], x[1]) for x in sc['soste']]) if hover_ok > 0 else 0.0
        flags.append((t, d_t < tgt and d_p < pos and not (hover_ok > 0 and hv >= hover_ok))); t += 1.0
    m = []; cur = None
    for t, f in flags:   # tratti fermi contigui: l'anno si somma sull'intero tratto (fix 27/11: prima finestra di 8 s, mancava NYC-like)
        if f:
            if cur and t <= cur[1]: cur[1] = t + still
            else: cur = [t, t + still]; m.append(cur)
    m = [(a, b, abs(yat(Y, b) - yat(Y, a))) for a, b in m if b - a > still and abs(yat(Y, b) - yat(Y, a)) > dy]
    return gaps, m


# ---------------------------------------------------------------------------------------------- inquadratura vuota (FIX1 Copenaghen, 7/12/2026)
class Scena:
    """Edifici (veri + predecessori storici), acqua e DEM di una citta': serve a contare cosa vede la camera."""
    def __init__(self, data_dir):
        import numpy as np
        from matplotlib.path import Path
        self.np = np; self.dir = data_dir
        O = json.load(open(f'{data_dir}/buildings.json'))
        try: O += json.load(open(f'{data_dir}/hist.json'))
        except Exception: pass
        self.c = np.array([np.mean(o['r'], axis=0) for o in O]); self.y = np.array([o['y'] for o in O], float); self.d = np.array([o.get('d', 9999) for o in O], float)
        self.land = [(Path(np.array(p['ext'])), [Path(np.array(h)) for h in p.get('holes', [])]) for p in json.load(open(f'{data_dir}/land.json'))]
    def alive(self, Y): return (self.y <= Y) & (self.d > Y)
    def on_land(self, xy):
        np = self.np; r = np.zeros(len(xy), bool)
        for e, hs in self.land:
            m = e.contains_points(xy)
            for h in hs: m &= ~h.contains_points(xy)
            r |= m
        return r
    def extent(self, Y, castle=(735.0, 0.0)):
        """Centro e raggio (85 percentile) della citta' viva all'anno Y (stessa formula di regia_copenhagen.extent)."""
        np = self.np; m = self.alive(Y)
        if m.sum() < 30: return castle, 120.0
        mx, my = np.median(self.c[m, 0]), np.median(self.c[m, 1]); r = np.percentile(np.hypot(self.c[m, 0] - mx, self.c[m, 1] - my), 85)
        if r < 400:
            d_ = math.hypot(mx - castle[0], my - castle[1]); mx, my = (mx + castle[0]) / 2, (my + castle[1]) / 2; r = max(r, d_ / 2 + 60)
        return (float(mx), float(my)), float(max(140.0, r))

def frame_stats(S, P, L, mm, Y, nx=32, ny=18, tree=None):
    """Per una camera (P, L, obiettivo mm su 36 mm): edifici vivi e visibili nel frustum, vivi totali, quota di raggi su acqua o cielo,
    quota di raggi su terreno costruito (un edificio vivo a < 70 m dal punto colpito sul piano z=0)."""
    np = S.np; from scipy.spatial import cKDTree
    P = np.asarray(P, float); L = np.asarray(L, float); f = L - P; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1.0]); r /= max(np.linalg.norm(r), 1e-9); u = np.cross(r, f)
    ax = 18.0 / mm; ay = ax * 9 / 16
    m = S.alive(Y); pts = np.c_[S.c[m], np.zeros(m.sum())] - P
    x, yy, z = pts @ r, pts @ u, pts @ f
    vis = int(((z > 1) & (np.abs(x / np.maximum(z, 1)) < ax) & (np.abs(yy / np.maximum(z, 1)) < ay)).sum())
    gx, gy = np.meshgrid((np.arange(nx) + .5) / nx * 2 - 1, (np.arange(ny) + .5) / ny * 2 - 1)
    dirs = f + gx.ravel()[:, None] * ax * r + gy.ravel()[:, None] * ay * u
    below = dirs[:, 2] < -1e-3; s = -P[2] / np.where(below, dirs[:, 2], -1); hit = P[:2] + dirs[:, :2] * s[:, None]
    sky = (~below) | (s > 40000); gnd = ~sky
    built = np.zeros(len(dirs), bool); lnd = np.zeros(len(dirs), bool)
    if gnd.any():
        if m.sum(): built[gnd] = cKDTree(S.c[m]).query(hit[gnd])[0] < 70.0
        lnd[gnd] = S.on_land(hit[gnd])
    return {'alive': int(m.sum()), 'vis': vis, 'wet': float((sky | (gnd & ~lnd)).mean()), 'built': float(built.mean())}

# soglie tarate sui tratti buoni di Copenaghen (100-125 s: vis 2500-3300, wet <= 0.10, built >= 0.43; 400-440 s: vis >= 1200, wet <= 0.40, built >= 0.34)
VUOTA = {'vis_abs': 150, 'vis_frac': 0.5, 'wet_max': 0.55, 'built_min': 0.10, 'alive_min': 300, 'run_s': 3}
def inquadratura_vuota(sc, S, step=1.0, t0=0.0, t1=None, cfg=VUOTA):
    """Campiona la camera ogni `step` s. Campione cattivo: pochi edifici vivi nel frustum (< min(vis_abs, vis_frac x vivi)), oppure acqua+cielo >= wet_max,
    oppure (vivi >= alive_min) terreno costruito < built_min. Ritorna (campioni, tratti): tratti = intervalli contigui cattivi di almeno run_s secondi."""
    import numpy as np
    Y = np.array(sc['years'], float); cam = sc['cam']; ts = np.array([k[0] for k in cam])
    t1 = sc['duration'] if t1 is None else t1; out = []; t = t0
    while t <= t1 + 1e-9:
        k = cam[min(int(np.searchsorted(ts, t)), len(cam) - 1)]; y = float(np.interp(t, Y[:, 0], Y[:, 1]))
        st = frame_stats(S, k[1], k[2], float(k[3]) if len(k) > 3 else float(sc.get('lens', 35)), y)
        bad = st['vis'] < min(cfg['vis_abs'], cfg['vis_frac'] * st['alive']) or st['wet'] >= cfg['wet_max'] or (st['alive'] >= cfg['alive_min'] and st['built'] < cfg['built_min'])
        out.append((t, y, st, bad)); t += step
    runs = []; cur = None
    for t, y, st, bad in out:
        if bad:
            if cur and t - cur[1] <= step + 1e-6: cur[1] = t
            else: cur = [t, t]; runs.append(cur)
    runs = [(a, b) for a, b in runs if b - a + step >= cfg['run_s'] - 1e-6]
    return out, runs

def controluce(sc, sun_rot=230.0, sun_el=20.0, step=1.0, tol=50.0, run_s=3):
    """Tono: tratti in cui la camera guarda verso il sole (sole a bearing 180 + sun_rot... = (sun_rot+80) mod 360 nel render, vedi build_render sv) entro `tol` gradi."""
    sun = (sun_rot + 80.0) % 360.0   # sv = (sin a sin c, -sin a cos c): bearing = atan2(sin c, -cos c) = c + 90 - 180... verificato con build_render (230 -> 310)
    cam = sc['cam']; bad = []
    for k in cam[::max(1, int(step * 24))]:
        d = [k[2][i] - k[1][i] for i in range(3)]; az = (math.degrees(math.atan2(d[0], d[1])) + 360) % 360
        bad.append((k[0], abs((az - sun + 180) % 360 - 180) < tol))
    runs = []; cur = None
    for t, b in bad:
        if b:
            if cur and t - cur[1] <= step + 1e-6: cur[1] = t
            else: cur = [t, t]; runs.append(cur)
    return [(a, b) for a, b in runs if b - a + step >= run_s]

if __name__ == '__main__':
    for slug in [a for a in sys.argv[1:] if not a.startswith('--')]:
        sc = json.load(open(f'schedule_{slug}.json')); g, m = check(sc, hover_ok=2.0 if '--aware' in sys.argv else 0.0, path='--aware' in sys.argv)
        print(f"{slug}: tempo morto >10 s: {len(g)} " + ', '.join(f"{a:.0f}-{b:.0f}" for a, b in g))
        print(f"{slug}: camera ferma >8 s con anno +10: {len(m)} " + ', '.join(f"{a:.0f}-{b:.0f}s (+{y:.0f}a)" for a, b, y in m))

    if '--vuota' in sys.argv:
        from kit import geo
        for slug in [a for a in sys.argv[1:] if not a.startswith('--')]:
            sc = json.load(open(f'schedule_{slug}.json')); S = Scena(geo.data_dir(geo.load_story(slug)))
            out, runs = inquadratura_vuota(sc, S)
            print(f"{slug}: inquadratura vuota > 3 s: {len(runs)} " + ', '.join(f"{a:.0f}-{b + 1:.0f}s (anno {out[int(a)][1]:.0f})" for a, b in runs) + ('  FAIL' if runs else '  OK'))
