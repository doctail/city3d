"""Regia "vantage" (opt-in, `regia.mode = "vantage"`, camera drone): UN punto di vista per tutta la citta'.

Idea (ordine del proprietario, dic 2026): niente voli fra bersagli. La camera parte bassa e vicina al nucleo che nasce, e si allontana e sale lungo UN
percorso unico (direzione di vista fissa: nessuna virata, nessun volo laterale, nessuna inversione) in modo che la citta' DELL'ANNO occupi sempre
una frazione quasi costante del quadro. Fuori dagli hover l'anno scorre come da schedule e la camera si muove sempre (rotta minima). Negli hover
(soste con bersaglio: l'anno si ferma) la camera si avvicina in modo limitato al luogo dell'evento e poi torna sul percorso (<= ~8 s).

Misura della "citta'": celle di 60 m con almeno 4 edifici vivi nel vicinato 3x3 (le case sparse in campagna non contano come citta'); il raggio per anno e'
il percentile 90 della distanza dal centro degli edifici nelle celle dense. La frazione di quadro = pixel (griglia 64x36) il cui raggio colpisce una cella densa.
Il modulo non usa Blender: solo numpy/scipy. Chiamato da kit/regia_kit.py (modo vantage); gli strumenti di verifica sono in cities/<slug>/qa/vantage/.
"""
import json, math, os
import numpy as np
from scipy.ndimage import uniform_filter, gaussian_filter1d, binary_closing, binary_dilation, label

FPS = 24
CELL = 60.0
SENSOR_W, SENSOR_H = 36.0, 20.25     # sensore di Blender (fit orizzontale), quadro 16:9


def smooth(x):
    x = np.clip(x, 0.0, 1.0); return x * x * (3.0 - 2.0 * x)


class CityMask:
    """Edifici vivi per anno -> griglia booleana delle celle 'citta''."""
    def __init__(self, ddir, half=9600.0, dy=2.0, thr=12.0, close_it=2):
        B = []
        for fn in ('buildings.json', 'hist.json'):
            p = os.path.join(ddir, fn)
            if os.path.exists(p): B += json.load(open(p))
        self.cx = np.array([sum(q[0] for q in o['r']) / len(o['r']) for o in B]); self.cy = np.array([sum(q[1] for q in o['r']) / len(o['r']) for o in B])
        self.y = np.array([float(o['y']) for o in B]); self.d = np.array([float(o.get('d', 9999.0)) for o in B]); del B
        self.half, self.dy, self.thr, self.close_it = half, dy, thr, close_it; self.thr_fn = None; self.ddir = ddir; self._land = None
        self.n = int(2 * half / CELL); self.x0 = -half
        self.edges = np.linspace(-half, half, self.n + 1); self._c = {}
        self.xc = (self.edges[:-1] + self.edges[1:]) / 2

    def sea_at(self, x, y):
        """True dove c'e' mare (fuori da land.json)."""
        if self._land is None:
            import shapely; from shapely.geometry import Polygon; from shapely.ops import unary_union
            land = unary_union([Polygon(r['ext'], r.get('holes', [])).buffer(0) for r in json.load(open(os.path.join(self.ddir, 'land.json')))]); shapely.prepare(land); self._land = land
        import shapely
        return ~shapely.contains_xy(self._land, np.clip(x, -1e5, 1e5), np.clip(y, -1e5, 1e5))

    def at(self, year):
        """(mask booleana [iy, ix], punti-cella densi (N,2), centro (2,), raggio p90)"""
        k = int(round(year / self.dy))
        if k in self._c: return self._c[k]
        yy = k * self.dy; m = (self.y <= yy) & (self.d > yy)
        H, _, _ = np.histogram2d(self.cy[m], self.cx[m], bins=[self.edges, self.edges])
        thr_ = self.thr_fn(yy) if self.thr_fn else self.thr
        dense = uniform_filter(H, 3, mode='constant') * 9.0 >= thr_
        dense &= H > 0
        # area urbanizzata: chiusura di 4 celle (240 m: strade, parchi, giardini fra gli isolati) e via le macchie piccole (< 25 celle = 9 ha)
        if dense.sum() > 25 and self.close_it > 0:
            ci = self.close_it; cl = binary_dilation(dense, iterations=ci); cl = ~binary_dilation(~cl, iterations=ci) | dense   # chiusura (dilata 3, erodi 3)
            lab, nl = label(cl); sz = np.bincount(lab.ravel()); keep = sz >= 25; keep[0] = False; dense = keep[lab]
        iy, ix = np.nonzero(dense)
        if len(iy) < 3:
            r = (np.zeros((self.n, self.n), bool), np.zeros((0, 2)), np.array([0.0, 0.0]), 80.0)
        else:
            # raggio p90: distanza dal centro degli edifici che stanno in celle dense
            inb = dense[np.clip(((self.cy[m] - self.x0) / CELL).astype(int), 0, self.n - 1), np.clip(((self.cx[m] - self.x0) / CELL).astype(int), 0, self.n - 1)]
            bx, by = self.cx[m][inb], self.cy[m][inb]; c = np.array([np.median(bx), np.median(by)])
            rad = float(np.percentile(np.hypot(bx - c[0], by - c[1]), 90))
            pts = np.c_[self.xc[ix], self.xc[iy]]
            r = (dense, pts, c, max(rad, 60.0))
        self._c[k] = r
        return r


def basis(P, L):
    """Camera -> (f, right, up) ortonormali (up del mondo = z)."""
    f = np.asarray(L, float) - np.asarray(P, float); f = f / np.maximum(np.linalg.norm(f, axis=-1, keepdims=True), 1e-9)
    right = np.cross(f, np.array([0.0, 0.0, 1.0])); right = right / np.maximum(np.linalg.norm(right, axis=-1, keepdims=True), 1e-9)
    up = np.cross(right, f)
    return f, right, up


def project(pts, P, L, lens):
    """Punti 3D (N,3) -> NDC (u, v) in [-1,1] sul quadro, e profondita'. P, L: (3,)"""
    f, r, u = basis(P, L); v = pts - P; z = v @ f
    z = np.maximum(z, 1e-6)
    return (v @ r) / z * lens / (SENSOR_W / 2), (v @ u) / z * lens / (SENSOR_H / 2), z


def ray_ground(P, L, lens, dem, nu=64, nv=36, zhint=0.0):
    """Punto a terra dei raggi di una griglia nu x nv del quadro: (x, y, valido). valido=False sopra l'orizzonte."""
    f, r, up = basis(P, L)
    us = (np.arange(nu) + 0.5) / nu * 2 - 1; vs = (np.arange(nv) + 0.5) / nv * 2 - 1
    U, V = np.meshgrid(us, vs)
    dr = f[None, None, :] + U[..., None] * (SENSOR_W / 2 / lens) * r + V[..., None] * (SENSOR_H / 2 / lens) * up
    dr = dr.reshape(-1, 3)
    ok = dr[:, 2] < -1e-4
    zg = np.full(len(dr), zhint)
    for _ in range(3):
        t = np.where(ok, (zg - P[2]) / np.where(ok, dr[:, 2], -1.0), 0.0)
        x = P[0] + t * dr[:, 0]; y = P[1] + t * dr[:, 1]
        zg = dem(np.clip(x, -1e5, 1e5), np.clip(y, -1e5, 1e5))
    return x, y, ok


def city_share(M, year, P, L, lens, dem, grid=(64, 36)):
    """Frazione del quadro occupata dalla citta' dell'anno; poi frazione cielo."""
    dense = M.at(year)[0]
    x, y, ok = ray_ground(P, L, lens, dem, *grid)
    ix = np.floor((x - M.x0) / CELL).astype(int); iy = np.floor((y - M.x0) / CELL).astype(int)
    inb = ok & (ix >= 0) & (ix < M.n) & (iy >= 0) & (iy < M.n)
    hit = np.zeros(len(x), bool); hit[inb] = dense[iy[inb], ix[inb]]
    return float(hit.mean()), float((~ok).mean())


def cam_pos(T, D, el, az):
    e, a = math.radians(el), math.radians(az)
    return np.array([T[0] + D * math.cos(e) * math.sin(a), T[1] + D * math.cos(e) * math.cos(a), T[2] + D * math.sin(e)])


def fit_year(M, year, az, el, lens, dem, frac=0.84, lo=2.0, hi=98.0, T0=None, npts=3500):
    """Posizione di vista per un anno: bersaglio T (a terra) e distanza D tali che gli edifici delle celle dense (percentili lo..hi) stiano in |u|,|v| <= frac.
    Ritorna (T(3), D)."""
    _, pts, c, rad = M.at(year)
    if len(pts) == 0: pts = np.array([c]); 
    if len(pts) > npts: pts = pts[:: int(math.ceil(len(pts) / npts))]
    z = dem(pts[:, 0], pts[:, 1]); P3 = np.c_[pts, z]
    T = np.array([c[0], c[1], float(dem(c[0], c[1]))]) if T0 is None else np.array(T0, float)
    a = math.radians(az); right_xy = np.array([-math.cos(a), math.sin(a)]); fwd_xy = np.array([-math.sin(a), -math.cos(a)])
    D = max(150.0, 2.0 * rad)
    for it in range(8):
        # D: bisezione sul rapporto di estensione
        def ext(D_):
            P = cam_pos(T, D_, el, az); u, v, zz = project(P3, P, T, lens)
            uu = np.percentile(u, [lo, hi]); vv = np.percentile(v, [lo, hi])
            return uu, vv
        a_, b_ = 60.0, 150000.0
        for _ in range(40):
            m = math.sqrt(a_ * b_); uu, vv = ext(m)
            if max(abs(uu).max(), abs(vv).max()) > frac: a_ = m
            else: b_ = m
        D = b_; uu, vv = ext(D)
        um, vm = uu.mean(), vv.mean()
        T[:2] += right_xy * um * D * (SENSOR_W / 2 / lens) + fwd_xy * vm * D * (SENSOR_H / 2 / lens) / max(math.sin(math.radians(el)), 0.2)
        T[2] = float(dem(T[0], T[1]))
    return T, D


def _share_T(M, year, T, D, el, az, lens, dem, grid=(48, 27)):
    """Frazione di quadro a (T, D) e baricentro nel quadro (u, v) dei pixel-citta'."""
    P = cam_pos(T, D, el, az)
    dense = M.at(year)[0]
    x, y, ok = ray_ground(P, T, lens, dem, *grid)
    ix = np.floor((x - M.x0) / CELL).astype(int); iy = np.floor((y - M.x0) / CELL).astype(int)
    inb = ok & (ix >= 0) & (ix < M.n) & (iy >= 0) & (iy < M.n)
    hit = np.zeros(len(x), bool); hit[inb] = dense[iy[inb], ix[inb]]
    return hit, x, y


def fit_share(M, year, az, el, lens, dem, target=0.55, T0=None):
    """Distanza D e bersaglio T tali che la citta' dell'anno occupi `target` del quadro (T ricentrato sul baricentro dei pixel-citta')."""
    _, pts, c, rad = M.at(year)
    T = np.array([c[0], c[1], float(dem(c[0], c[1]))]) if T0 is None else np.array(T0, float)
    a_, b_ = 80.0, 90000.0; best = None
    for _ in range(26):
        D = math.sqrt(a_ * b_)
        for _it in range(4):                                  # ricentra T sul baricentro dei pixel-citta' (nel mondo)
            hit, x, y = _share_T(M, year, T, D, el, az, lens, dem)
            if hit.sum() < 3: break
            T[0], T[1] = 0.5 * T[0] + 0.5 * float(x[hit].mean()), 0.5 * T[1] + 0.5 * float(y[hit].mean()); T[2] = float(dem(T[0], T[1]))
        hit, x, y = _share_T(M, year, T, D, el, az, lens, dem)
        s = float(hit.mean())
        if s > target: a_ = D
        else: b_ = D
        best = (T.copy(), D, s)
    return best


# ======================================================================================================== percorso
DEFAULT = dict(az=205.0, el0=12.0, el1=42.0, el_pow=0.8, share=0.66, frac=0.80, lo=10.0, hi=90.0, orbit=10.0, t_sigma=5.0, lens=32.0,
               vmin=0.0027, slack_lo=0.25, slack_hi=0.25, sigma_s=2.0,            # velocita' minima di allontanamento (ln D al secondo) e quanto D puo' superare il valore d'inquadratura
               k_near=0.70, k_far=0.88, d_near=1500.0, d_far=8000.0,   # fattore di distanza in hover (piu' vicino a citta' piccola, piu' prudente a citta' grande)
               edge=0.90, bump_max=9.6, ramp=3.6, arrive=0.3,   # escursione di hover: arriva a t0+arrive, parte a t1-arrive; al massimo bump_max s in tutto
               
               late_g=0.35, late_y=1900.0, core_y0=1700.0, core_y1=1950.0, core_thr=110.0, sea_max=0.15, out_max=0.12, start_D=450.0, start_el=38.0, d_min=0.0, start_clear=25.0, f_card=1.25, hover_share=0.45, card_edge=0.92)   # d_min 0 = automatico: la camera parte dove non c'e' nessun edificio (2026 e primo anno) a meno di start_clear m


def cfg_of(R):
    c = dict(DEFAULT); c.update({k: float(v) for k, v in ((R.get('vantage') or {}).items()) if k in DEFAULT}); return c


def year_grid(y0):
    g = list(np.arange(max(y0, -700.0), 1000.0, 25.0)) + list(np.arange(1000.0, 1800.0, 12.0)) + list(np.arange(1800.0, 2026.0, 3.0)) + [2026.0]
    return np.array(sorted(set(round(x, 2) for x in g + [y0])))


def fit_global(M, year, az, el, lens, dem, frac, lo, hi, share, npts=3000):
    """Bersaglio T = baricentro degli edifici vivi dell'anno (ricentrato sul quadro) e D tale che i percentili lo..hi degli edifici stiano in |u|,|v| <= frac."""
    _, pts, c, rad = M.at(year); weak = len(pts) < 40
    if weak:      # citta' rada (maschera densa vuota): si usano gli edifici vivi (quelli entro 3 raggi dalla mediana)
        mk = (M.y <= year) & (M.d > year); bx, by = M.cx[mk], M.cy[mk]
        if len(bx) < 3: return fit_share(M, year, az, el, lens, dem, 0.5)[:2]
        c0 = np.array([np.median(bx), np.median(by)]); rr = np.hypot(bx - c0[0], by - c0[1]); k = rr <= max(3.0 * np.percentile(rr, 60), 150.0); pts = np.c_[bx[k], by[k]]; lo, hi = 2.0, 98.0
    if len(pts) > npts: pts = pts[:: int(math.ceil(len(pts) / npts))]
    x, y = pts[:, 0], pts[:, 1]; P3 = np.c_[x, y, dem(x, y)]; c0_ = np.array([np.median(x), np.median(y)]); rad_ = max(rad, float(np.percentile(np.hypot(x - c0_[0], y - c0_[1]), 90)))
    T = np.array([np.median(x), np.median(y), 0.0]); T[2] = float(dem(T[0], T[1]))
    a = math.radians(az); right_xy = np.array([-math.cos(a), math.sin(a)]); fwd_xy = np.array([-math.sin(a), -math.cos(a)])
    for it in range(6):
        def ext(D_):
            P = cam_pos(T, D_, el, az); u, v, zz = project(P3, P, T, lens)
            return np.percentile(u, [lo, hi]), np.percentile(v, [lo, hi])
        a_, b_ = 40.0, 150000.0
        for _ in range(40):
            mm = math.sqrt(a_ * b_); uu, vv = ext(mm)
            if max(abs(uu).max(), abs(vv).max()) > frac: a_ = mm
            else: b_ = mm
        D = b_; uu, vv = ext(D)
        T[:2] += right_xy * uu.mean() * D * (SENSOR_W / 2 / lens) + fwd_xy * vv.mean() * D * (SENSOR_H / 2 / lens) / max(math.sin(math.radians(el)), 0.2)
        T[2] = float(dem(T[0], T[1]))
    d_ = T[:2] - c0_; nn_ = float(np.hypot(*d_)); lim_ = 0.15 * max(rad_, 100.0)
    if nn_ > lim_: T[:2] = c0_ + d_ * (lim_ / nn_); T[2] = float(dem(T[0], T[1]))      # il bersaglio non si allontana dal baricentro della citta' oltre 0.15 raggi
    if weak: return T, D
    Dg = np.geomspace(100.0, 30000.0, 48); sh = np.array([city_share(M, year, cam_pos(T, d_, el, az), T, lens, dem, (48, 27))[0] for d_ in Dg])
    tgt = min(share, 0.85 * float(sh.max()))      # D finale: la citta' occupa `share` del quadro (o l'85% del massimo raggiungibile se la maschera e' rada), T sul baricentro globale
    ok_ = np.nonzero(sh >= tgt)[0]
    return T, (float(Dg[ok_.max()]) if len(ok_) else D)


def refine_pose(M, year, T, D, el, cfg, dem):
    """Cerca T (spostamento nel piano del quadro) e D (scala 0.55..1) che tengono il mare <= sea_max e la citta' tagliata <= out_max, massimizzando la quota-citta'."""
    az, lens = cfg['az'], cfg['lens']
    def ev(T_, D_):
        P = cam_pos(T_, D_, el, az); x, y, ok = ray_ground(P, T_, lens, dem, 48, 27)
        sea = float((ok & M.sea_at(x, y)).mean()); sh = city_share(M, year, P, T_, lens, dem, (48, 27))[0]
        return sh, sea
    _, pts, c, rad = M.at(year)
    if len(pts) < 20: return T, D
    sh0, sea0 = ev(T, D)
    if sea0 <= cfg['sea_max'] and year < cfg['core_y0']: return T, D
    p_ = pts[:: max(1, len(pts) // 800)]; P3 = np.c_[p_[:, 0], p_[:, 1], dem(p_[:, 0], p_[:, 1])]
    a = math.radians(az); right_xy = np.array([-math.cos(a), math.sin(a)]); fwd_xy = np.array([-math.sin(a), -math.cos(a)]); best = None
    for sc in (1.0, 0.9, 0.8, 0.7, 0.6, 0.55):
        for du in (-0.30, -0.15, 0.0, 0.15, 0.30):
            for dv in (-0.30, -0.15, 0.0, 0.15, 0.30):
                T_ = T.copy(); T_[:2] = T[:2] + (right_xy * du + fwd_xy * dv) * D * sc; T_[2] = float(dem(T_[0], T_[1])); D_ = D * sc
                sh, sea = ev(T_, D_); u, v, _z = project(P3, cam_pos(T_, D_, el, az), T_, lens); out = float((np.maximum(abs(u), abs(v)) > 0.95).mean())
                score = sh - 3.0 * max(0.0, sea - cfg['sea_max']) - 1.5 * max(0.0, out - cfg['out_max']) - cfg.get('refine_pen', 0.5) * (abs(du) + abs(dv)) - 0.3 * (1.0 - sc) * (year < cfg['core_y0'])
                if best is None or score > best[0]: best = (score, T_, D_)
    return best[1], best[2]


def fit_table(M, dem, y_start, cfg):
    """Per ogni anno della griglia: (D, T, el) d'inquadratura (D con il massimo cumulato: la camera non rientra mai)."""
    c0_, c1_, ct_ = cfg['core_y0'], cfg['core_y1'], cfg['core_thr']
    M.thr_fn = lambda y: 22.0 + (ct_ - 22.0) * smooth((y - c0_) / max(c1_ - c0_, 1.0)); M._c = {}
    yg = year_grid(y_start); rad = np.array([M.at(float(y))[3] for y in yg]); radc = np.maximum.accumulate(rad)
    r0, r1 = float(radc[0]), float(radc[-1])
    el = cfg['el0'] + (cfg['el1'] - cfg['el0']) * np.clip(np.log(radc / r0) / max(np.log(r1 / r0), 1e-6), 0, 1) ** cfg['el_pow']
    T = np.zeros((len(yg), 3)); D = np.zeros(len(yg)); S = np.zeros(len(yg))
    prev = None
    for i, y in enumerate(yg):
        Ti, Di = fit_global(M, float(y), cfg['az'], float(el[i]), cfg['lens'], dem, cfg['frac'], cfg['lo'], cfg['hi'], cfg['share']); si = city_share(M, float(y), cam_pos(Ti, Di, float(el[i]), cfg['az']), Ti, cfg['lens'], dem)[0]
        Ti, Di = refine_pose(M, float(y), Ti, Di, float(el[i]), cfg, dem)
        si = city_share(M, float(y), cam_pos(Ti, Di, float(el[i]), cfg['az']), Ti, cfg['lens'], dem)[0]
        T[i], D[i], S[i] = Ti, Di, si; prev = Ti
    d0 = cfg['d_min'] or auto_d_min(M, dem, T[0], float(y_start), el[0], cfg)
    D = np.maximum(D, d0)
    return dict(y=yg, rad=radc, el=el, T=T, D=D, share=S, d_min=float(d0))


def auto_d_min(M, dem, T0, y_start, el0, cfg):
    """Distanza minima di partenza: la prima (a passi di 10 m) per cui la camera sta ad almeno start_clear m da ogni edificio vivo nel 2026 e nel primo anno."""
    from scipy.spatial import cKDTree
    a26 = (M.y <= 2026.0) & (M.d > 2026.0); a0 = (M.y <= y_start + 1.0) & (M.d > y_start + 1.0)
    t26 = cKDTree(np.c_[M.cx[a26], M.cy[a26]]); t0 = cKDTree(np.c_[M.cx[a0], M.cy[a0]]) if a0.any() else None
    for D in np.arange(120.0, 1500.0, 10.0):
        P = cam_pos(T0, D, el0, cfg['az'])
        if t26.query(P[:2])[0] >= cfg['start_clear'] and (t0 is None or t0.query(P[:2])[0] >= cfg['start_clear']): return D
    return 1500.0


def straight_T(tab, sigma=2.0):
    """Bersaglio T su UNA retta: dal punto di partenza al centro dell'inquadratura 2026; s = avanzamento monotono lungo la retta."""
    T = tab['T']; Ts, Te = T[0, :2], T[-1, :2]; ax = (Te - Ts) / max(np.linalg.norm(Te - Ts), 1.0)
    s = (T[:, :2] - Ts) @ ax / max(np.linalg.norm(Te - Ts), 1.0)
    s = np.clip(np.maximum.accumulate(s), 0.0, 1.0); s = np.maximum.accumulate(gaussian_filter1d(s, sigma, mode='nearest'))
    return Ts, Te, s


def dirvec(el, az):
    e, a = math.radians(el), math.radians(az)
    return np.array([math.cos(e) * math.sin(a), math.cos(e) * math.cos(a), math.sin(e)])


def plan(M, dem, year_at, DUR, title_t, y_start, stays, cfg, fps=FPS, tab=None, cards=()):
    """Camera vantage: (ts, P, L, info). stays = [dict(t0, t1, x, y, name)] (hover: anno fermo). P, L: (N,3)."""
    ts = np.arange(0.0, DUR + 1e-9, 1.0 / fps); n = len(ts)
    yt = np.array([year_at(t) for t in ts])
    tab = tab or fit_table(M, dem, y_start, cfg)
    lamG = np.maximum.accumulate(np.log(tab['D'])); Ts, Te, sG = straight_T(tab)
    lamU0 = lamG + 1e-7 * np.arange(len(lamG)); Tsm = gaussian_filter1d(tab['T'][:, :2], cfg['t_sigma'], axis=0, mode='nearest')
    Tyr = lambda y: np.stack([np.interp(y, tab['y'], Tsm[:, 0]), np.interp(y, tab['y'], Tsm[:, 1])], -1)    # bersaglio = baricentro della citta' VIVA dell'anno
    y_eff = np.maximum(np.where(ts < title_t, y_start, yt), y_start)      # durante il rewind la camera resta sul nucleo: l'anno che scorre non la muove
    b = np.maximum.accumulate(np.interp(y_eff, tab['y'], lamG)); b = gaussian_filter1d(b, 1.5 * fps, mode='nearest')
    tl = float(ts[np.argmax(y_eff >= cfg['late_y'])]) if (y_eff >= cfg['late_y']).any() else DUR      # dolly-out visibile e continuo nella fase moderna
    b = b + cfg['late_g'] * np.clip((ts - tl) / max(DUR - tl, 1.0), 0.0, 1.0)
    # schede con bersaglio: la citta' e' gia' tutta in quadro; se il luogo della scheda resta fuori, la distanza sale (al massimo x f_card, quadro-citta' >= ~40%) finche' c'e'
    lift = np.zeros(n); card_log = []
    for cd in cards:
        i0, i1 = int(max(0, (cd['t0'] - 1.0) * fps)), int(min(n - 1, (cd['t1'] + 1.0) * fps)); im = (i0 + i1) // 2
        if i1 <= i0: continue
        Dm = math.exp(float(b[im]) + 0.10); T_ = Tyr(float(y_eff[im]))
        e_ = float(np.interp(b[im] + 0.10, lamG + 1e-7 * np.arange(len(lamG)), tab['el'])); Lm = np.array([T_[0], T_[1], float(dem(T_[0], T_[1]))]); Ev = np.array([cd['x'], cd['y'], float(dem(cd['x'], cd['y']))])
        f_ = 1.0; fit = False
        for f_ in np.linspace(1.0, cfg['f_card'], 26):
            Pm = Lm + f_ * Dm * dirvec(e_, cfg['az']); u, v, _z = project(Ev[None, :], Pm, Lm, cfg['lens'])
            if max(abs(u[0]), abs(v[0])) <= cfg['card_edge']: fit = True; break
        card_log.append(dict(name=cd.get('name', ''), t0=cd['t0'], t1=cd['t1'], f=round(float(f_), 2), ok=fit, xy=[round(cd['x']), round(cd['y'])]))
        if fit and f_ > 1.0:
            w = np.zeros(n); r_ = 1.5 * fps
            for i in range(i0, i1 + 1): w[i] = min(smooth((i - i0) / r_), 1.0 - smooth((i - (i1 - r_)) / r_))
            lift = np.maximum(lift, math.log(f_) * w)
    b = np.maximum.accumulate(b + lift)
    # rotta minima: ln D cresce almeno di vmin al secondo (quando la citta' e' ferma), ma mai oltre slack_hi sopra l'inquadratura
    c = np.empty(n); dt = 1.0 / fps; lo_, hi_ = cfg['slack_lo'], cfg['slack_hi']; c[0] = b[0] - lo_
    j = 0
    for i in range(1, n):
        while j < n - 1 and (b[j] - b[i] < 0.12 and j < n - 1): j += 1       # fine del tratto in cui la citta' non cresce: il creep lo percorre per intero (velocita' uniforme)
        Trem = max(ts[j] - ts[i], 2.0)
        sl = max(cfg['vmin'], (b[i] + hi_ - c[i - 1]) / Trem) if c[i - 1] < b[i] + hi_ else 0.0
        c[i] = min(b[i] + hi_, max(b[i] - lo_, c[i - 1] + sl * dt))
    c = gaussian_filter1d(c, cfg['sigma_s'] * fps, mode='nearest')
    lamU = lamG + 1e-7 * np.arange(len(lamG))
    s = np.interp(c, lamU, sG); el = np.interp(c, lamU, tab['el']); Dd = np.exp(c)
    s = gaussian_filter1d(s, 3.0 * fps, mode='nearest'); el = gaussian_filter1d(el, 3.0 * fps, mode='nearest')    # le tabelle hanno gradini (anni con la stessa distanza): niente scatti del bersaglio
    if cfg['start_D'] > 0 and title_t > 0:      # apertura: dal 2026 visto da piu' in alto, scende sul nucleo durante il rewind (nessun livello strada)
        w0 = 1.0 - smooth(ts / title_t); Dd = Dd * np.exp(w0 * max(math.log(cfg['start_D'] / Dd[0]), 0.0)); el = el + w0 * max(cfg['start_el'] - el[0], 0.0)
    Lb = np.zeros((n, 3)); Lb[:, :2] = gaussian_filter1d(Tyr(y_eff), 3.0 * fps, axis=0, mode='nearest'); Lb[:, 2] = dem(Lb[:, 0], Lb[:, 1])
    ca, sa = np.cos(np.radians(el)), np.sin(np.radians(el)); a = math.radians(cfg['az'])
    azt = np.radians(cfg['az'] + (ts / DUR - 0.5) * cfg['orbit']); a = azt     # orbita lenta totale <= 'orbit' gradi
    Pb = Lb + Dd[:, None] * np.stack([ca * np.sin(a), ca * np.cos(a), sa], 1)
    # rotta monotona: l'avanzamento lungo l'asse non arretra mai (traslazione rigida di P e L, la vista non cambia)
    i0_ = int(np.searchsorted(ts, max(title_t, 0.0))); axv = Pb[-1, :2] - Pb[i0_, :2]; axv = axv / max(np.linalg.norm(axv), 1.0)
    sp_ = (Pb[:, :2] - Pb[i0_, :2]) @ axv; sp_[:i0_] = sp_[i0_]; fix = gaussian_filter1d(np.maximum.accumulate(sp_) - sp_, 1.0 * fps, mode='nearest'); fix[:i0_] = 0.0
    fix = np.maximum(fix, np.maximum.accumulate(sp_) - sp_ - 20.0)
    Pb[:, :2] += fix[:, None] * axv[None, :]; Lb[:, :2] += fix[:, None] * axv[None, :]; Pb[:, 2] += 0.0
    # hover
    dP = np.zeros((n, 3)); dL = np.zeros((n, 3)); Wsum = np.zeros(n); wins = []
    for st in stays:
        t0, t1 = float(st['t0']), float(st['t1']); r = cfg['ramp']
        a_ = t0 + cfg['arrive'] - r; pe = t1 - cfg['arrive']; mid = 0.5 * (a_ + r + pe)     # inizio salita, fine plateau
        w = smooth((ts - a_) / r) * (1.0 - smooth((ts - pe) / r)); Lw = pe + r - a_
        i = int(np.argmin(abs(ts - mid))); Tb_, Dm, em = Lb[i], Dd[i], float(el[i])
        Ev = np.array([st['x'], st['y'], float(dem(st['x'], st['y']))])
        k = cfg['k_near'] + (cfg['k_far'] - cfg['k_near']) * float(np.clip(math.log(Dm / cfg['d_near']) / math.log(cfg['d_far'] / cfg['d_near']), 0, 1))
        dv = dirvec(em, float(np.degrees(azt[i]))); best = None; ymid = float(year_at(mid))
        for kk in np.linspace(k, 1.0, 7):          # tutte le pose (zoom, spostamento dello sguardo): evento in quadro (bordo <= 0.93) e quota-citta' massima, preferendo >= 0.40
            for bb in np.linspace(0.0, 1.0, 21):
                Lh = Tb_ + bb * (Ev - Tb_); Ph = Lh + kk * Dm * dv
                u, v, _z = project(Ev[None, :], Ph, Lh, cfg['lens'])
                e_ = max(abs(u[0]), abs(v[0]))
                if e_ > 0.89: continue
                sh_ = city_share(M, ymid, Ph, Lh, cfg['lens'], dem, (48, 27))[0] - 0.15 * max(0.0, e_ - 0.80) - 0.02 * (1.0 - kk)
                if best is None or sh_ > best[0] + 1e-9: best = (sh_, kk, bb, Ph, Lh)
        if best is None:
            Lh = Ev.copy(); Ph = Lh + Dm * dv; best = (0.0, 1.0, 1.0, Ph, Lh)
        _s, k, beta, Ph, Lh = best
        dP += w[:, None] * (Ph - Pb[i])[None, :]; dL += w[:, None] * (Lh - Lb[i])[None, :]; Wsum += w
        wins.append(dict(name=st.get('name', ''), t0=t0, t1=t1, a=a_, b=pe + r, k=round(k, 2), beta=round(beta, 2), D=round(Dm), ev=[round(Ev[0], 1), round(Ev[1], 1)]))
    sc_ = 1.0 / np.maximum(Wsum, 1.0)[:, None]      # bump sovrapposti: media
    P = Pb + dP * sc_; L = Lb + dL * sc_
    info = dict(cards=card_log, tab=tab, lam_fit=b, lam=c, s=s, el=el, D=Dd, wins=wins, Pb=Pb, Lb=Lb, y=yt)
    return ts, P, L, info
