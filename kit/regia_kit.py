"""Regia automatica generica (generalizza regia_copenhagen.py).

Input
  story.json  regia.{duration, night, open, soste, rmin, rmax, music, anchors, anchors_auto, b_start, night_t,
                     night_shots, wide_every, az}
  DATA        landmarks.json (bersagli per prefisso del nome, come lmc()), buildings.json + hist.json (attivita' per
              anno ed estensione della citta'), fires.json / landmarks.fires (bersagli "fire:<nome>")
  musica      kit/music/<regia.music>.json (modello: b_start, night_t, slots con ruoli hook/drop/release/climax/...)

Bersagli di una sosta ("target")
  "<prefisso>"            parti di landmarks.json il cui nome inizia col prefisso (mediana dei centri, altezza max)
  "fire:<nome>"           incendio di fires.json / landmarks.fires / story.history.fires (centro del poligono)
  "area:[lat,lon,raggio]" un cerchio sulla mappa
  "water:<nome>"          fase di story.history.water (anche senza prefisso, se nessun landmark ha quel nome): rettangolo che la contiene
  (le inquadrature "wide" hanno un tetto: estensione del bersaglio + margine, al massimo WIDE_MAX = 3500 m)
  "xy:[x,y(,raggio)]"     punto in metri locali (estensione, utile per fixture e casi speciali)

Sosta: {"y0","y1","dur","caption":"Titolo (data)","target","shot":"close|medium|wide|top","fx","force"?,"role"?,
        "az"?: gradi o [az0, az1], "cam"?: {"d","el","az":[a0,a1],"mm"}}
  - "force" (0-10) o, se manca, dalla "fx" (boom/fire/battle/quake = 8, crowd/firework = 6, ...); conta per le ancore.
  - "role": aggancia la sosta a quel ruolo musicale (es. "climax").

Ancore musicali (FIXED)
  Automatiche: le soste piu' forti vanno sui punti forti della musica (programmazione dinamica che rispetta l'ordine
  cronologico e i limiti di velocita' rmin/rmax). La sosta del climax e' posta in modo da coprire il cambio di traccia.
  Override: regia.anchors = [{"t": 184.0 | "drop" | "A:184" | "B:25", "year": 1852.0} oppure {"t": ..., "sosta":
  "<inizio della didascalia>"}]; regia.anchors_auto=false disattiva le automatiche.

Pacing "story" (regia.pacing, default "buildings" = comportamento storico)
  Il contatore SI FERMA su ogni cartello (story.montaggio.cards[{y,title,lines,hold_s=5,target?,shot?}], e le soste contano come
  cartelli) a HOLD_RATE = 0,2 anni/s e CORRE tra un cartello e l'altro (tetto SPRINT_CAP = 25 anni/s). Niente ancore musicali,
  night=false di default; dopo il titolo c'e' una pausa regia.open.story_lead (3,4 s). Il budget di tempo e' regia.duration.
  regia.camera = "continuous": un solo piano sequenza (PCHIP) per i waypoint dei bersagli di cartelli/soste, senza stacchi.
  montaggio.recap {seconds}: negli ultimi secondi (prima di CTA + fonti) un punto di vista alto fisso, anni start->end.
  Lo schedule guadagna: cards[{t_in,t_out,y,title,lines,chapter,src}], title_t, end_plan{recap,cta,sources}, pacing.

Output
  schedule_<slug>.json, schedule_<slug>_night.json (radice del repo, o --out), cities/<slug>/regia.txt e regia.png.

Uso: python kit/regia_kit.py <slug | story.json> [--data DIR] [--out DIR] [--regia-dir DIR] [--music NAME|file.json]
"""
import json, math, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit.geo import ROOT, load_story, Proj, data_dir as story_data_dir, apply_preset   # noqa: E402

FPS = 24
HOLD_RATE = 0.2       # anni/s sui cartelli (pacing story)
SPRINT_CAP = 25.0     # anni/s massimi tra i cartelli (pacing story)
FX_FORCE = {'boom': 8, 'fire': 8, 'battle': 8, 'quake': 8, 'crash': 7, 'crowd': 6, 'firework': 6, 'rocket': 6, 'peal': 5,
            'bell': 5, 'horn': 5, 'water': 4, 'hammer': 4, 'whoosh': 4, 'ding': 3, 'click': 3, 'city_hum': 3}
DISASTER_FX = {'boom', 'fire', 'battle', 'quake', 'crash'}
DISASTER_WORDS = ('FIRE', 'BOMB', 'burns', 'siege', 'Siege', 'sack', 'Sack', 'earthquake', 'Earthquake', 'flood', 'Flood',
                  'razes', 'destroy', 'war', 'War', 'plague', 'Plague', 'blitz', 'Blitz')
SHOT = {   # moltiplicatore di distanza, elevazione (gradi)
    'close': (0.72, 20), 'medium': (1.0, 24), 'wide': (1.65, 30), 'top': (1.25, 62)}
STRONG = 6.0          # forza minima di un "evento forte"
WIDE_MIN = 600.0       # m: distanza minima del tetto delle inquadrature 'wide' (regia.wide_min, 15 nov: Lione, camera troppo vicina)
WIDE_MAX = 3500.0     # m: distanza massima di un'inquadratura 'wide' (oltre, la citta' non si legge)


def card_hold(c, reading=None):
    """Tempo di lettura di un cartello. Senza `regia.reading` (default): hold_s esplicito o 5 s, invariato.
    Con `regia.reading = {wps, base, min, max}` e senza hold_s esplicito: clamp(base + parole(titolo + righe) / wps, min, max)."""
    if 'hold_s' in c or not reading: return float(c.get('hold_s', 5.0))
    words = len(' '.join([str(c.get('title', ''))] + [str(x) for x in c.get('lines', []) or []]).split())
    h = float(reading.get('base', 3.6)) + words / float(reading.get('wps', 11.0))
    return float(min(max(h, float(reading.get('min', 4.0))), float(reading.get('max', 9.0))))


def ease(u):
    return u * u * (3 - 2 * u)


def fmt_t(t):
    return f'{int(t // 60)}:{t % 60:04.1f}'


# ======================================================================================================== dati
class Data:
    def __init__(self, story, ddir):
        self.story, self.dir = story, ddir
        self.proj = Proj.of(story)
        p = os.path.join(ddir, 'landmarks.json')
        self.LM = json.load(open(p)) if os.path.exists(p) else {'parts': []}
        fires = []
        p = os.path.join(ddir, 'fires.json')
        if os.path.exists(p): fires += json.load(open(p))
        fires += self.LM.get('fires', []) or []
        for f in (story.get('history', {}) or {}).get('fires', []) or []:
            if f.get('ring'): fires.append({'name': f['name'], 'y': f.get('y'), 'poly': self.proj.ring(f['ring'])})
        self.fires = fires
        B = json.load(open(os.path.join(ddir, 'buildings.json')))
        hp = os.path.join(ddir, 'hist.json')
        H = json.load(open(hp)) if os.path.exists(hp) else []
        H = [o for o in H if o.get('kit') != 'block']   # blocks_pass (geometria da pianta storica): non contano come attivita', il ritmo della regia non cambia
        self.has_hist = os.path.exists(hp)
        y = np.array([o['y'] for o in B] + [o['y'] for o in H], float)
        d = np.array([9999.0] * len(B) + [o.get('d', 9999) for o in H], float)
        self.cx = np.array([sum(q[0] for q in o['r']) / len(o['r']) for o in B + H])
        self.cy = np.array([sum(q[1] for q in o['r']) / len(o['r']) for o in B + H])
        self.by, self.bd = y, d
        self._dem = None   # rilievo (DATA/dem.npz): usato solo dalla camera orbit_high con orbit.terrain_z
        _dp = os.path.join(ddir, 'dem.npz')
        if os.path.exists(_dp):
            _z = np.load(_dp); self._dem = (_z['D'].astype(float), float(_z['x0']), float(_z['y0']), float(_z['cell']))
        ymin = min(float(np.nanmin(y)) if len(y) else 0, float(story['city'].get('start_year', 0)))
        self.OFF = int(max(0, -math.floor(ymin))) + 10
        act = np.zeros(2030 + self.OFF)
        yi = np.floor(y).astype(int) + self.OFF
        np.add.at(act, np.clip(yi, 0, len(act) - 1), 1.0)
        dd = d[d < 2027]
        np.add.at(act, np.clip(np.floor(dd).astype(int) + self.OFF, 0, len(act) - 1), 0.6)
        self.act = np.convolve(act, np.ones(5) / 5, 'same')     # lisciata su 5 anni (anni tondi dei catasti)
        del B, H

    def act_at(self, years):
        return self.act[np.clip(np.asarray(years, int) + self.OFF, 0, len(self.act) - 1)]

    def lmc(self, name):
        ps = [p for p in self.LM['parts'] if p['name'].startswith(name)]
        if not ps: return None

        def ctr(p):
            if 'cx' in p: return p['cx'], p['cy']
            r = p.get('r') or ([p['p0'], p['p1']] if 'p0' in p else [[0, 0]])
            return sum(q[0] for q in r) / len(r), sum(q[1] for q in r) / len(r)
        cs = np.array([ctr(p) for p in ps])
        x, y = float(np.median(cs[:, 0])), float(np.median(cs[:, 1]))
        h = max(p.get('z1', p.get('z0', 0) + p.get('hz', 0)) for p in ps)
        pts = []
        for p in ps:
            if 'r' in p and isinstance(p['r'], list): pts += [q[:2] for q in p['r']]
            elif 'cx' in p:
                rr = p.get('rad', p.get('r0', 5)); pts += [[p['cx'] - rr, p['cy'] - rr], [p['cx'] + rr, p['cy'] + rr]]
            elif 'p0' in p: pts += [p['p0'][:2], p['p1'][:2]]
        pts = np.array(pts) if pts else cs
        R = float(np.percentile(np.hypot(pts[:, 0] - x, pts[:, 1] - y), 85))
        born = min(p.get('y', 9999) for p in ps); built = max(p.get('y', 0) for p in ps)
        return {'x': x, 'y': y, 'z': min(40.0, h * 0.35), 'h': float(h), 'R': R, 'born': born, 'built': built, 'kind': 'landmark', 'name': name}

    def target(self, spec):
        """Bersaglio -> {x,y,z,h,R} o None."""
        if spec is None: return None
        if isinstance(spec, str) and spec.startswith('fire:'):
            nm = spec[5:].strip().lower()
            fs = [f for f in self.fires if f.get('name', '').lower() == nm] or \
                 [f for f in self.fires if f.get('name', '').lower().startswith(nm)] or \
                 [f for f in self.fires if nm in f.get('name', '').lower()]
            if not fs: return None
            P = np.array(fs[0].get('poly') or fs[0].get('r'))
            x, y = float(P[:, 0].mean()), float(P[:, 1].mean())
            R = float(np.percentile(np.hypot(P[:, 0] - x, P[:, 1] - y), 85))
            return {'x': x, 'y': y, 'z': 0.0, 'h': 0.0, 'R': R, 'kind': 'fire', 'name': fs[0]['name']}
        if isinstance(spec, str) and spec.startswith(('area:', 'xy:')):
            v = json.loads(spec.split(':', 1)[1])
            if spec.startswith('area:'):
                x, y = self.proj.L(v[0], v[1]); r = float(v[2]) if len(v) > 2 else 300.0
            else:
                x, y = float(v[0]), float(v[1]); r = float(v[2]) if len(v) > 2 else 300.0
            return {'x': x, 'y': y, 'z': 0.0, 'h': 0.0, 'R': r, 'kind': 'area', 'name': spec}
        if isinstance(spec, (list, tuple)) and len(spec) >= 2:     # [lat, lon, raggio]
            return self.target('area:' + json.dumps(list(spec)))
        if isinstance(spec, str) and spec.startswith('water:'):
            return self.water(spec[6:].strip())
        return self.lmc(spec) or (self.water(spec) if isinstance(spec, str) else None)

    def water(self, name):
        """Fase d'acqua/terra di story.history.water per nome (prefisso): centro e raggio dal rettangolo che la contiene."""
        nm = name.lower()
        ws = [w for w in (self.story.get('history', {}) or {}).get('water', []) or [] if w.get('ring')]
        ws = [w for w in ws if w.get('name', '').lower().startswith(nm)] or [w for w in ws if nm in w.get('name', '').lower()]
        if not ws: return None
        P = np.array([q for w in ws for q in self.proj.ring(w['ring'])])
        (x0, y0), (x1, y1) = P.min(0), P.max(0)
        return {'x': float(x0 + x1) / 2, 'y': float(y0 + y1) / 2, 'z': 0.0, 'h': 0.0, 'R': float(math.hypot(x1 - x0, y1 - y0)) / 2,
                'kind': 'water', 'name': ws[0].get('name', name)}

    def zdem(self, x, y):
        if self._dem is None: return 0.0
        D_, x0, y0, c = self._dem; i, j = int(round((y - y0) / c)), int(round((x - x0) / c))
        return float(D_[min(max(i, 0), D_.shape[0] - 1), min(max(j, 0), D_.shape[1] - 1)])

    def extent(self, y, focus=None):
        m = (self.by <= y) & (self.bd > y)
        if m.sum() < 30:
            return ((focus[0], focus[1]) if focus else (0.0, 0.0)), 120.0
        mx, my = float(np.median(self.cx[m])), float(np.median(self.cy[m]))
        r = float(np.percentile(np.hypot(self.cx[m] - mx, self.cy[m] - my), 85))
        if r < 400 and focus is not None:   # primi secoli: nel quadro sia il borgo sia il punto di fondazione
            d_ = math.hypot(mx - focus[0], my - focus[1])
            if d_ < 3000:
                mx, my = (mx + focus[0]) / 2, (my + focus[1]) / 2; r = max(r, d_ / 2 + 60)
        return (mx, my), float(max(140.0, r))


# ======================================================================================================== musica
def load_music(name):
    if name is None: return None
    p = name if str(name).endswith('.json') else os.path.join(ROOT, 'kit', 'music', f'{name}.json')
    if not os.path.exists(p): return None
    return json.load(open(p))


def sosta_force(s):
    if 'force' in s: return float(s['force'])
    f = FX_FORCE.get(s.get('fx', ''), 4.0)
    return float(f + max(0.0, min(2.0, (s['dur'] - 6.0) * 0.25)))


def sosta_is_disaster(s):
    return (s.get('fx') in DISASTER_FX or str(s.get('target', '')).startswith('fire:')
            or any(w in s.get('caption', '') for w in DISASTER_WORDS))


# ======================================================================================================== timeline
class Timeline:
    def __init__(self, data, rmin, rmax, warn):
        self.D, self.rmin, self.rmax, self.warn = data, rmin, rmax, warn

    def alloc(self, y0, y1, T):
        ys = np.arange(math.floor(y0), math.ceil(y1))
        if len(ys) == 0 or y1 - y0 < 1e-6: return [(y0, 0.0), (y1, T)]
        frac = np.array([min(y1, y + 1) - max(y0, y) for y in ys])
        w = (self.D.act_at(ys) + 3.0) ** 0.85 * frac
        lo, hi = frac / self.rmax, frac / self.rmin
        s = np.clip(w / w.sum() * T, lo, hi)
        for _ in range(60):
            err = T - s.sum()
            if abs(err) < 1e-6: break
            free = (s < hi - 1e-9) if err > 0 else (s > lo + 1e-9)
            if not free.any(): break
            s[free] += err * w[free] / w[free].sum(); s = np.clip(s, lo, hi)
        if abs(T - s.sum()) > 0.05: s *= T / s.sum()
        pts = [(y0, 0.0)]; acc = 0.0
        for y, sv in zip(ys, s):
            acc += sv; pts.append((min(y1, y + 1), acc))
        return pts

    def build(self, FIXED, SOSTE, tail):
        """FIXED [(t, anno)], SOSTE ordinate per y0 (dict). Ritorna YEARS [(t, anno)], SOSTA_T [(t0, t1, sosta)]."""
        YEARS, SOSTA_T = [], []
        for (ta, ya), (tb, yb) in zip(FIXED, FIXED[1:]):
            if yb < ya or tb - ta < 0.01 or ya == yb:
                for k in range(0, 21):
                    u = k / 20; YEARS.append((ta + (tb - ta) * u, ya + (yb - ya) * ease(u)))
                continue
            ss = [s for s in SOSTE if ya <= s['y0'] < yb]
            T_free = (tb - ta) - sum(s['dur'] for s in ss)
            pieces = []; cur = ya
            for s in ss: pieces.append((cur, s['y0'])); cur = s['y1']
            pieces.append((cur, yb))
            yrs, own = [], []
            for i, (p0, p1) in enumerate(pieces):
                for y in np.arange(math.floor(p0), math.ceil(p1)):
                    fr_ = min(p1, y + 1) - max(p0, y)
                    if fr_ > 1e-6: yrs.append((int(y), fr_)); own.append(i)
            if T_free < 0:
                self.warn(f'soste piu\' lunghe dello spazio tra le ancore {fmt_t(ta)} ({ya:.1f}) e {fmt_t(tb)} ({yb:.1f}): '
                          f'{-T_free:.1f} s di troppo')
                T_free = 0.0
            if yrs:
                w = np.array([(self.D.act_at([y])[0] + 3.0) ** 0.85 * f for y, f in yrs]); fr = np.array([f for _, f in yrs])
                lo, hi = fr / self.rmax, fr / self.rmin; sv = np.clip(w / w.sum() * T_free, lo, hi)
                for _ in range(80):
                    err = T_free - sv.sum()
                    if abs(err) < 1e-6: break
                    free = (sv < hi - 1e-9) if err > 0 else (sv > lo + 1e-9)
                    if not free.any(): break
                    sv[free] += err * w[free] / w[free].sum(); sv = np.clip(sv, lo, hi)
                if abs(T_free - sv.sum()) > 0.05:
                    k = T_free / max(1e-9, sv.sum())
                    self.warn(f'velocita\' fuori limiti tra {fmt_t(ta)} ({ya:.1f}) e {fmt_t(tb)} ({yb:.1f}): '
                              f'servirebbero {sum(f for _, f in yrs) / max(T_free, 1e-9):.2f} anni/s (limiti {self.rmin}-{self.rmax}), scala {k:.2f}')
                    sv = sv * k
                Ts = [float(sv[np.array(own) == i].sum()) for i in range(len(pieces))]
            else:
                Ts = [0.0] * len(pieces)
                if T_free > 0.05 and len(ss):   # niente anni liberi: il tempo avanzato va alle soste (nessun buco)
                    self.warn(f'{T_free:.1f} s senza anni liberi tra {fmt_t(ta)} e {fmt_t(tb)}: allungo l\'ultima sosta')
                    ss[-1] = dict(ss[-1], dur=ss[-1]['dur'] + T_free)
            t = ta
            for i, (p0, p1) in enumerate(pieces):
                for yv, dt in (self.alloc(p0, p1, Ts[i]) if p1 > p0 else [(p0, 0.0)]):
                    YEARS.append((t + dt, yv))
                t += Ts[i]
                if i < len(ss):
                    s = ss[i]; SOSTA_T.append((t, t + s['dur'], s))
                    for k in range(1, 11):
                        u = k / 10; YEARS.append((t + s['dur'] * u, s['y0'] + (s['y1'] - s['y0']) * u))
                    t += s['dur']
        YEARS += tail
        YEARS = sorted({round(float(t), 3): (round(float(t), 3), round(float(y), 4)) for t, y in YEARS}.values())
        return YEARS, SOSTA_T


def end_plan_of(story, story_mode):
    """Secondi di recap / CTA / carta delle fonti in coda al video (pacing story). Stessa regola per regia_kit e kit_city."""
    MO = story.get('montaggio', {}) or {}
    rc = MO.get('recap'); recap = float(rc.get('seconds', 20) if isinstance(rc, dict) else (20 if rc else 0)) if rc else 0.0
    cta = 4.5 if MO.get('cta') else 0.0
    sc = MO.get('sources_card')
    on = bool(sc) if sc is not None else story_mode
    src = float(sc.get('seconds', 8.0) if isinstance(sc, dict) else 8.0) if on else 0.0
    return recap, cta, src


def build_story(SOSTE, FIXED, title_t, y_start, end_t, tail, lead, warn, early=None, bands=None, gap_cap=None):
    """Pacing story: rewind fino a y_start, pausa 'lead', poi per ogni voce (cartello o sosta, per anno) corsa + sosta a 0,2 anni/s.
    Ritorna YEARS, SOSTA_T come Timeline.build. La velocita' di corsa e' ricavata dal tempo libero (tetto 25 anni/s, con avviso)."""
    YEARS, SOSTA_T = [], []
    for (ta, ya), (tb, yb) in zip(FIXED[:2], FIXED[1:3]):
        for k in range(0, 21):
            u = k / 20; YEARS.append((ta + (tb - ta) * u, ya + (yb - ya) * ease(u)))
    t0 = title_t + lead; YEARS.append((t0, y_start))
    items = []; cur = y_start
    for s in SOSTE:
        y0, y1 = float(s['y0']), float(s['y1'])   # anni ESATTI della storia (mai spostati); se una voce e' annidata in un'altra, taglio indietro
        items.append((y0, y1, s)); cur = y1
    hold_t = sum(s['dur'] for _, _, s in items)
    n_jump = sum(1 for (y0, _, _), c in zip(items, [y_start] + [i[1] for i in items[:-1]]) if c - y0 > 1e-6)
    free = end_t - t0 - hold_t - 0.04 * n_jump
    # opt-in regia.early {until_year, rate_mul}: le corse che finiscono entro until_year vanno rate_mul volte piu' veloci (anni piu' rapidi nell'inizio); assente = invariato
    E_UY, E_MUL = (float(early['until_year']), float(early.get('rate_mul', 1.0))) if early else (-1e9, 1.0)
    # opt-in regia.rate_bands [[da_anno, a_anno, mul]]: le corse che finiscono nella fascia vanno mul volte piu' veloci (mul < 1 = piu' tempo ai secoli che crescono)
    mulf = lambda y0_: E_MUL if y0_ <= E_UY else next((float(m) for a_, b_, m in (bands or []) if a_ < y0_ <= b_), 1.0)
    total = sum(max(0.0, y0 - c) / mulf(y0) for (y0, _, _), c in zip(items, [y_start] + [i[1] for i in items[:-1]])) + max(0.0, 2026.0 - cur)
    JUMP = 0.04   # taglio netto quando la voce successiva sta prima dell'anno corrente
    if free <= 0.5:
        warn(f'pacing story: i cartelli ({hold_t:.0f} s) riempiono il tempo ({end_t - t0:.0f} s): alza regia.duration o togli cartelli')
        free = max(0.5, free)
    rate = total / free
    runs = [max(0.0, y0 - c) for (y0, _, _), c in zip(items, [y_start] + [i[1] for i in items[:-1]])] + [max(0.0, 2026.0 - cur)]
    muls = [mulf(y0) for y0, _, _ in items] + [1.0]
    dts = [g / (rate * m) for g, m in zip(runs, muls)]
    if gap_cap and sum(1 for g in runs if g > 1e-6) * float(gap_cap) > free:
        # opt-in regia.gap_cap (s): nessuna corsa dura piu' di gap_cap (i secoli lunghi corrono piu' veloci), stesso tempo totale
        lo, hi = 1e-3, 1e4
        for _ in range(60):
            r_ = (lo + hi) / 2; lo, hi = (r_, hi) if sum(min(g / r_, float(gap_cap)) for g in runs) > free else (lo, r_)
        dts = [min(g / hi, float(gap_cap)) for g in runs]; rate = hi
        rate_max = max(g / d for g, d in zip(runs, dts) if d > 0)
        if rate_max > SPRINT_CAP * 1.001: warn(f'pacing story: gap_cap {gap_cap} s porta i secoli vuoti a {rate_max:.0f} anni/s')
    if rate > SPRINT_CAP * 1.001:
        warn(f'pacing story: la corsa tra i cartelli servirebbe {rate:.1f} anni/s (tetto {SPRINT_CAP:g}): alza regia.duration o accorcia hold_s')
    t = t0; cur = y_start
    for (y0, y1, s), dt_ in zip(items, dts):
        if y0 - cur > 1e-6:
            dt = dt_; YEARS += [(t, cur), (t + dt, y0)]; t += dt
        elif cur - y0 > 1e-6:
            YEARS += [(t, cur), (t + JUMP, y0)]; t += JUMP
        SOSTA_T.append((t, t + s['dur'], s))
        YEARS += [(t, y0), (t + s['dur'], y1)]; t += s['dur']; cur = y1
    if 2026.0 - cur > 1e-6:
        dt = dts[-1]; YEARS += [(t, cur), (t + dt, 2026.0)]; t += dt
    YEARS.append((max(t, end_t), 2026.0))
    YEARS += tail
    YEARS = sorted({round(float(a), 3): (round(float(a), 3), round(float(b), 4)) for a, b in YEARS}.values())
    return YEARS, SOSTA_T


def continuous_cam(wps, t_end, dt=0.25):
    """Piano sequenza: waypoint (t, (tx,ty,tz), d, el, az, mm) -> chiavi camera [t, pos, tgt, mm] con PCHIP (come regia_sevilla.py)."""
    from scipy.interpolate import PchipInterpolator
    W = []
    for w in sorted(wps, key=lambda w: w[0]):
        if not W or w[0] > W[-1][0] + 0.2: W.append(w)
    T = np.array([w[0] for w in W]); P, G, M = [], [], []
    for _, tg, d, el, az, mm in W:
        e, a = math.radians(el), math.radians(az)
        P.append((tg[0] + d * math.cos(e) * math.sin(a), tg[1] + d * math.cos(e) * math.cos(a), tg[2] + d * math.sin(e)))
        G.append(tuple(tg)); M.append(mm)
    fp, fg, fm = PchipInterpolator(T, np.array(P), axis=0), PchipInterpolator(T, np.array(G), axis=0), PchipInterpolator(T, np.array(M))
    out = []
    for tt in list(np.arange(T[0], T[-1], dt)) + [T[-1]]:
        out.append([round(float(tt), 3), [round(float(v), 1) for v in fp(tt)], [round(float(v), 1) for v in fg(tt)], round(float(fm(tt)), 1)])
    return out


def make_year_at(YEARS):
    T = np.array([a for a, _ in YEARS]); Y = np.array([b for _, b in YEARS])

    def year_at(t):
        return float(np.interp(t, T, Y))
    return year_at


# ======================================================================================================== ancore
def parse_t(v, music, b_start):
    """Tempo di un'ancora: numero, ruolo musicale, "A:184.0" o "B:25.0"."""
    if isinstance(v, (int, float)): return float(v)
    v = str(v).strip()
    if v[:2] in ('A:', 'a:'): return float(v[2:])
    if v[:2] in ('B:', 'b:'): return b_start + float(v[2:])
    if music:
        for s in music.get('slots', []):
            if s['role'] == v: return float(s['t'])
    try: return float(v)
    except ValueError: return None


def climax_t(t, dur, b_start):
    """La sosta del climax inizia sulla sfumatura di A e finisce ~2 s dopo l'ingresso di B (copre il cambio)."""
    if not b_start: return t
    return min(b_start - 1.0, max(t - 3.0, b_start + 2.0 - dur))


def find_sosta(SOSTE, key):
    k = str(key).lower()
    for s in SOSTE:
        if s['caption'].lower().startswith(k): return s
    for s in SOSTE:
        if k in s['caption'].lower(): return s
    return None


def auto_anchors(slots, cands, fixed, t_start, y_start, t_end, y_end, rmin, rmax, b_start):
    """Sceglie per ogni slot musicale al piu' una candidata (sosta) rispettando l'ordine cronologico e i limiti di
    velocita' tra ancore consecutive. fixed = ancore obbligatorie [(t, anno)]. Ritorna [(t, anno, slot, sosta)]."""
    # durata soste tra due anni: serve alla verifica di fattibilita'
    def seg_ok(ta, ya, tb, yb):
        if tb <= ta or yb <= ya: return -1e6
        ss = [c for c in cands if ya <= c['y0'] < yb]
        T = (tb - ta) - sum(c['dur'] for c in ss)
        Y = (yb - ya) - sum(min(c['y1'], yb) - c['y0'] for c in ss)
        if T < 0.5: return -1e6
        if Y <= 0: return -1e6 if T > 2 else 0.0
        r = Y / T
        if r > rmax * 1.001 or r < rmin * 0.999: return -1e6
        return -1.5 * abs(math.log(r / glob_r))
    tot_T = (t_end - t_start) - sum(c['dur'] for c in cands)
    tot_Y = (y_end - y_start) - sum(c['y1'] - c['y0'] for c in cands)
    glob_r = max(1e-3, tot_Y / max(1.0, tot_T))
    fmax = max((c['_force'] for c in cands if not c.get('_pinned')), default=0.0)
    # elementi del cammino in ordine di tempo
    elems = [('fix', t, y, None) for t, y in fixed] + [('slot', s['t'], None, s) for s in slots]
    elems.sort(key=lambda e: e[1])
    # stati: (t, y, ...) -> (punteggio, cammino)
    states = {(t_start, y_start): (0.0, [])}
    for kind, t, y, slot in elems:
        new = {}
        if kind == 'fix':
            for (ta, ya), (sc, path) in states.items():
                v = sc + seg_ok(ta, ya, t, y)
                if (t, y) not in new or v > new[(t, y)][0]: new[(t, y)] = (v, path)
            states = new; continue
        new = dict(states)   # lo slot si puo' saltare
        for (ta, ya), (sc, path) in states.items():
            for c in cands:
                if c.get('_pinned'): continue
                tt = t
                if slot['role'] == 'climax':   # il climax deve coprire il cambio di traccia
                    tt = climax_t(t, c['dur'], b_start)
                if c['y0'] <= ya or tt <= ta: continue
                if slot['role'] == 'climax' and c['_force'] < fmax - 1.0: continue   # il climax e' l'evento piu' forte
                aff = 0.8; f = c['_force']
                if slot['prefer'] == 'disaster': aff = 1.0 if c['_dis'] else 0.3
                elif slot['prefer'] == 'build':   # rinascita: un grande cantiere vale come un evento forte
                    aff = 1.0 if not c['_dis'] else 0.4; f = max(f, 6.0) if not c['_dis'] else f
                if slot['role'] == 'climax' and b_start and tt + c['dur'] < b_start + 0.5: aff *= 0.4
                gain = slot['weight'] * f * aff
                if f < 4.5: gain *= 0.3
                pen = seg_ok(ta, ya, tt, c['y0'])
                if pen <= -1e5: continue
                v = sc + gain + pen
                key = (tt, c['y0'])
                if key not in new or v > new[key][0]: new[key] = (v, path + [(tt, c['y0'], slot, c)])
        states = new
    best = None
    for (ta, ya), (sc, path) in states.items():
        v = sc + seg_ok(ta, ya, t_end, y_end)
        if best is None or v > best[0]: best = (v, path)
    return best[1] if best else []


# ======================================================================================================== regia
def drone_stay_of(s, D, focus):
    """Voce (sosta) -> tappa del drone (posizione, dimensione, distanza ed elevazione di vista, stessa formula di 'continuous') o None."""
    tg = s['_tg']
    if tg is None:
        (mx, my), r = D.extent(s['y1'], focus)
        return dict(x=mx, y=my, tzo=0.0, d=1.0 * r + (450 if r > 700 else 180), el=30.0, kind='city', R=r, name=s['caption'])
    mul, el = SHOT.get(s.get('shot', 'medium'), SHOT['medium'])
    d = mul * (180.0 + 1.3 * max(tg['R'], 0.6 * tg['h'], 40.0))
    if s.get('shot') == 'wide': d = min(d, max(WIDE_MIN, 1.15 * tg['R'] + 400.0), WIDE_MAX / 1.25)
    dfix = s.get('drone_d')   # 16 nov (Marsiglia): distanza di hover fissata per questa sosta (m), sopra drone.d_min
    if dfix: d = float(dfix)
    return dict(x=tg['x'], y=tg['y'], tzo=tg['z'], d=d, el=float(el), kind='bld' if tg['h'] > 0 else 'area', R=max(tg['R'], 0.6 * tg['h'], 40.0), name=s['caption'], dfix=bool(dfix))


def build_story_drone(SOSTE, FIXED, title_t, y_start, end_t, tail, lead, warn, D, focus, dcfg, fin, natural=False, rmin=0.5):
    """Pacing story per il drone. Ogni sosta con bersaglio e' una TAPPA: il drone arriva da fermo, resta in hover per tutta la finestra della sosta
    (anni y0 -> y1 esatti), riparte. I cartelli (e le soste scartate) NON sono tappe: scorrono durante i tratti di volo, anni fermi sull'anno
    del cartello. Tratto = max(t_leg_min, lunghezza / v_leg, cartelli + corsa degli anni); gli anni corrono fra le voci fino a rate_cap anni/s.
    Se tutto non entra nel budget (end_t), si tolgono le soste di peso minimo (`weight` della sosta, altrimenti la forza dell'fx):
    diventano cartelli senza bersaglio. Ritorna YEARS, SOSTA_T, info. `fin` = tappa finale (citta' intera) per la lunghezza dell'ultimo tratto."""
    from kit import drone_kit as DK
    YEARS, SOSTA_T = [], []
    for (ta, ya), (tb, yb) in zip(FIXED[:2], FIXED[1:3]):
        for k in range(0, 21):
            u = k / 20; YEARS.append((ta + (tb - ta) * u, ya + (yb - ya) * ease(u)))
    t0 = title_t + lead; YEARS.append((t0, y_start)); budget = end_t - t0
    items = [(float(s['y0']), float(s['y1']), s) for s in SOSTE]
    for _, _, s in items: s.pop('_rider', None)
    for _, _, s in items: s['_stay'] = None if s.get('_card') else drone_stay_of(s, D, focus)
    weight = lambda s: (1e9 if s['weight'] == 'max' else float(s['weight'])) if 'weight' in s else float(s.get('_force', 0.0))
    dropped = []
    JUMP = 0.04
    # ritmo delle costruzioni: secondi per anno = pace * (attivita' + 3)^0.85 (come il pacing 'buildings'), con anni/s fra rmin e rate_cap
    ys_ = np.arange(math.floor(y_start) - 1, 2029); sy = np.clip(dcfg['pace'] * (D.act_at(ys_) + 3.0) ** 0.85, 1.0 / dcfg['rate_cap'], 1.0 / max(rmin, 1e-3))
    Cum = np.concatenate([[0.0], np.cumsum(sy)])[:-1]
    def rt(ya, yb, rate): return (float(np.interp(yb, ys_, Cum)) - float(np.interp(ya, ys_, Cum))) if natural else (yb - ya) / rate
    is_stop = lambda s: s['_stay'] is not None and not s.get('_rider')

    def assign():
        """Cartelli che cadono negli anni di una tappa (+-2) scorrono DURANTE il suo hover (uno dopo l'altro, hover allungato fino a 1,6 x dur + 4 s);
        gli altri, e le soste scartate, scorrono nei tratti di volo. Ritorna {id(tappa): (durata hover, [cartelli])}."""
        A = {}; used = set()
        for k, (y0, y1, s) in enumerate(items):
            if not is_stop(s): continue
            cap = 2.2 * s['dur'] + 6.0; cum = 0.0; mine = []
            for cy0, cy1, c in items[k + 1:]:           # cartelli DOPO la sosta (stessa data o poco oltre): scorrono durante il suo hover
                if cy0 > y1 + 2.0: break
                if not c.get('_card') or id(c) in used: continue
                if cum + c['dur'] <= cap + 1e-6: mine.append((cum, c)); cum += c['dur']; used.add(id(c))
            A[id(s)] = (max(s['dur'], cum), mine)
        return A, used

    def legs(rate, stretch, A, used):
        """Tratti: (tempo, geom, cartelli_t, corsa, scorrevoli, da, a, anno_inizio, anno_fine). Il tratto k porta alla tappa k (l'ultimo alla finale)."""
        out = []; cur = y_start; riders = []; prev = None
        for y0, y1, s in items:
            if is_stop(s): out.append((prev, s, riders, cur, y0)); riders = []; prev = s; cur = y1
            elif id(s) in used: continue
            else: riders.append((y0, y1, s)); cur = y1
        out.append((prev, None, riders, cur, 2026.0))
        res = []
        for a, b, rid, cur0, ytarget in out:
            geom = 0.0
            if a is not None:
                tgt = fin if b is None else b['_stay']
                geom = max(dcfg['t_leg_min'], DK.leg_est(DK.dims(a['_stay'], dcfg), DK.dims(tgt, dcfg)) / dcfg['v_leg']) * stretch
            cards_t = sum(r[2]['dur'] for r in rid); cur = cur0; runs = 0.0; jumps = 0
            for y0, y1, r in rid:
                if y0 - cur > 1e-6: runs += rt(cur, y0, rate)
                elif cur - y0 > 1e-6: jumps += 1
                cur = y1
            if ytarget - cur > 1e-6: runs += rt(cur, ytarget, rate)
            elif cur - ytarget > 1e-6: jumps += 1
            res.append((max(geom, cards_t + runs + JUMP * jumps), geom, cards_t, runs, rid, a, b, cur0, ytarget))
        return res

    def emit(rate, stretch):
        A, used = assign(); L = legs(rate, stretch, A, used)
        t = t0; cur = y_start; hov = flight = 0.0; YEARS = []; SOSTA_T = []
        for tl, geom, cards_t, runs, rid, a, b, cur0, ytarget in L:
            tl0 = t
            slack = max(0.0, tl - (tl0 - tl0) - (cards_t + runs + JUMP * sum(1 for y0_, y1_, r_ in rid if False)))
            for y0, y1, r in rid:
                if y0 - cur > 1e-6: dt = rt(cur, y0, rate); YEARS += [(t, cur), (t + dt, y0)]; t += dt
                elif cur - y0 > 1e-6: YEARS += [(t, cur), (t + JUMP, y0)]; t += JUMP
                SOSTA_T.append((t, t + r['dur'], r)); YEARS += [(t, y0), (t + r['dur'], y1)]; t += r['dur']; cur = y1
            if ytarget - cur > 1e-6: dt = rt(cur, ytarget, rate) + slack; YEARS += [(t, cur), (t + dt, ytarget)]; t += dt
            elif cur - ytarget > 1e-6: YEARS += [(t, cur), (t + JUMP, ytarget)]; t += JUMP
            cur = ytarget
            t = max(t, tl0 + tl)                                   # tempo minimo del volo (anni fermi se in avanzo)
            flight += t - tl0
            if b is not None:
                hl, mine = A[id(b)]
                SOSTA_T.append((t, t + hl, b)); YEARS += [(t, b['y0']), (t + hl, b['y1'])]
                for off, c in mine: SOSTA_T.append((t + off, t + off + c['dur'], dict(c, _on_hover=True)))
                hov += hl; t += hl; cur = float(b['y1'])
        return t, YEARS, SOSTA_T, hov, flight, A

    def total(rate, stretch): return emit(rate, stretch)[0] - t0
    stretch = 1.0; rate = None
    if not natural:
        import os
        if os.environ.get('DRONE_DBG'): _e = emit(dcfg['rate_cap'], 1.0); print('DBG all kept: end', round(_e[0], 1), 'budget end', end_t, 'hover', round(_e[3]), 'flight', round(_e[4]))
        while True:
            if total(dcfg['rate_cap'], 1.0) <= budget: break
            cand = [s for _, _, s in items if is_stop(s) and s.get('weight') != 'max']
            if not cand: warn('pacing story (drone): neanche senza tappe i cartelli entrano nel tempo: alza regia.duration'); break
            base = total(dcfg['rate_cap'], 1.0); sav = {}
            for c_ in cand:
                c_['_rider'] = True; sav[id(c_)] = base - total(dcfg['rate_cap'], 1.0); c_.pop('_rider')
            d = min(cand, key=lambda s: ((weight(s) + 1.0) ** 2 / max(sav[id(s)], 0.2), s['dur'])); d['_rider'] = True; dropped.append(d)
        lo, hi = 0.05, dcfg['rate_cap']
        if total(lo, 1.0) < budget:                               # tempo in avanzo anche con gli anni lentissimi: voli piu' lenti
            a_, b_ = 1.0, 30.0
            for _ in range(50):
                m = (a_ + b_) / 2
                if total(lo, m) < budget: a_ = m
                else: b_ = m
            stretch = (a_ + b_) / 2; rate = lo
        else:
            for _ in range(60):
                m = (lo * hi) ** 0.5
                if total(m, 1.0) > budget: lo = m
                else: hi = m
            rate = hi
    t, Y2, S2, hov, flight, A = emit(rate, stretch); YEARS += Y2; SOSTA_T += S2
    end_eff = t if end_t > 1e8 else end_t
    YEARS.append((max(t, end_eff), 2026.0)); YEARS += tail
    YEARS = sorted({round(float(a), 3): (round(float(a), 3), round(float(b), 4)) for a, b in YEARS}.values())
    if not natural and t > end_t + 0.5: warn(f'pacing story (drone): la sequenza finisce a {t:.1f} s, oltre {end_t:.1f} s (soste {len(dropped)} tolte, rate {rate:.2f})')
    info = dict(dropped=[(s['caption'], s['y0'], weight(s)) for s in dropped], hover=hov, cards_on_hover=sum(len(v[1]) for v in A.values()), flight=flight, rate=rate, stretch=stretch, t_end=t, natural=natural)
    SOSTA_T.sort(key=lambda x: (x[0], bool(x[2].get('_card'))))
    return YEARS, SOSTA_T, info


def run(story, data_dir=None, out_dir=None, regia_dir=None, music=None, quiet=False, write=True):
    if isinstance(story, str): story = load_story(story)
    apply_preset(story)
    city = story['city']; slug = city['slug']; R = story.get('regia', {}) or {}
    global WIDE_MIN; WIDE_MIN = float(R.get('wide_min', 600.0))
    warnings = []

    def warn(m):
        warnings.append(m)
        if not quiet: print('  [!]', m)
    ddir = data_dir or story_data_dir(story)
    D = Data(story, ddir)
    if not D.has_hist: warn(f'{ddir}/hist.json mancante: attivita\' solo dagli edifici attuali')
    M = load_music(music or R.get('music'))
    if (music or R.get('music')) and M is None: warn(f"modello musicale {music or R.get('music')} non trovato")
    rmin, rmax = float(R.get('rmin', 0.5)), float(R.get('rmax', 8.0))
    pacing = R.get('pacing', 'buildings'); story_mode = pacing == 'story'
    if pacing not in ('buildings', 'story'): warn(f"regia.pacing sconosciuto: {pacing!r} (buildings|story)")
    cam_mode = R.get('camera', 'cuts')      # assente = stacchi (comportamento storico); i nuovi progetti scrivono "drone" (kit init)
    if cam_mode not in ('cuts', 'continuous', 'drone', 'orbit_high'): warn(f"regia.camera sconosciuta: {cam_mode!r} (cuts|continuous|drone|orbit_high)"); cam_mode = 'cuts'
    OZ = R.get('orbit', {}) or {}; ZIN = float(OZ.get('zoom_in', 3.0)); ZOUT = float(OZ.get('zoom_out', 3.0)); ZHOLD = float(OZ.get('hold_min', 6.0))
    orbit = cam_mode == 'orbit_high'   # 11 dic: camera alta che ruota piano; zoom esponenziale solo sulle soste con monumento; anno della citta' fermo, monumento con le sue fasi
    drone = cam_mode == 'drone'
    if drone and R.get('pacing', 'buildings') != 'story': warn('regia.camera="drone" richiede regia.pacing="story": uso "continuous"'); cam_mode = 'continuous'; drone = False
    cont = cam_mode in ('continuous', 'drone', 'orbit_high')
    MO_ = story.get('montaggio', {}) or {}
    recap_s, cta_s, src_s = end_plan_of(story, story_mode)
    if recap_s and not story_mode: warn('montaggio.recap richiede regia.pacing="story": ignorato'); recap_s = 0.0
    night = bool(R.get('night', False if story_mode else True))
    op = R.get('open', {}) or {}
    y_open = float(op.get('year', 2026)); y_start = float(op.get('rewind_to', city.get('start_year')))
    hold = float(op.get('hold', 3.0)); title_t = float(op.get('title_t', 9.5))
    if title_t > 9.5: warn(f'titolo all\'anno di partenza a {title_t} s (> 9,5 s)')
    dur_cfg = R.get('duration'); auto = dur_cfg in (None, 'auto', 0)
    if auto and not drone: warn('regia.duration assente: obbligatoria senza camera "drone" (uso 300 s; la musica non decide la durata)'); auto = False; dur_cfg = 300.0
    b_start = R.get('b_start', M.get('b_start') if (M and not auto) else None)
    dur_m = M.get('duration') if M else None
    DUR = 0.0 if auto else float(dur_cfg)       # auto: la durata e' il ritmo della storia (calcolata sotto); mai la durata della musica
    if M and b_start is not None and 'b_start' not in R and dur_m and not auto and DUR < dur_m - 0.5:
        b_start = DUR - (dur_m - M['b_start'])     # durata piu' corta: si accorcia A, il finale di B resta intero
        warn(f'durata {DUR} < modello {dur_m}: b_start spostato a {b_start:.1f} (le ancore di A dopo {b_start - 12:.0f} s cadono)')
    if M and dur_m and not auto and DUR > dur_m + 0.5: warn(f'durata {DUR} oltre la musica ({dur_m} s): la musica continua con rientro e dissolvenze')
    shift = (b_start - M['b_start']) if (M and b_start is not None) else 0.0
    slots = []
    if M:
        for s in M['slots']:
            t = s['t'] + (shift if s['t'] >= M['b_start'] - 15 else 0.0)
            if s['t'] < M['b_start'] - 15 and b_start is not None and t > b_start - 12: continue
            slots.append(dict(s, t=t))
    def end_times():
        nt = (float(R.get('night_t') or next((s['t'] for s in slots if s['role'] == 'night'), DUR - 50)) if night else None)
        if story_mode: et = (nt if night else DUR - recap_s - float(R.get('end_hold', (cta_s + src_s) or 4.0)))
        else: et = nt if night else DUR - float(R.get('end_hold', 8.0))
        return nt, et
    night_t, end_t = (None, None) if auto else end_times()

    # ---------- soste ----------
    SOSTE = []
    for i, s in enumerate(R.get('soste', [])):
        s = dict(s); s.setdefault('dur', 5.0); s.setdefault('y1', s['y0']); s['_i'] = i
        s['y0'], s['y1'], s['dur'] = float(s['y0']), float(s['y1']), float(s['dur'])
        if not (y_start <= s['y0'] < 2026.0):
            warn(f"sosta fuori dagli anni del video, tolta: {s['caption']} ({s['y0']})"); continue
        tg = D.target(s.get('target'))
        if tg is None:
            warn(f"sosta senza bersaglio: {s['caption']} -> target {s.get('target')!r} non trovato (uso la citta' dell'anno)")
        s['_tg'] = tg; s['_force'] = sosta_force(s); s['_dis'] = sosta_is_disaster(s)
        SOSTE.append(s)
    if story_mode:
        for i, c in enumerate(MO_.get('cards', []) or []):
            y = float(c['y'])
            if not (y_start <= y < 2026.0): warn(f"cartello fuori dagli anni del video, tolto: {c.get('title')} ({y})"); continue
            h = card_hold(c, (story.get('regia') or {}).get('reading'))
            SOSTE.append({'y0': y, 'y1': y, 'dur': h, 'caption': c['title'], '_i': 10000 + i, '_force': 0.0, '_dis': False,
                          '_card': True, '_tg': D.target(c.get('target')) if c.get('target') else None, 'shot': c.get('shot', 'medium'),
                          '_c': c})
    if orbit:   # soste/cartelli con monumento: abbastanza lunghi per zoom-in + fasi del monumento + zoom-out
        for s in SOSTE:
            if s.get('_tg') is not None and s['_tg'].get('kind') == 'landmark': s['dur'] = max(s['dur'], ZIN + ZOUT + ZHOLD)
    if story_mode and R.get('early'):   # opt-in regia.early {until_year, hold_scale, hold_min}: cartelli/soste senza monumento prima di until_year piu' brevi (solo se non sono gia' sotto hold_min)
        EA = R['early']
        for s in SOSTE:
            if s['y0'] <= float(EA['until_year']) and not (s.get('_tg') is not None and s['_tg'].get('kind') == 'landmark'):
                s['dur'] = round(min(s['dur'], max(float(EA.get('hold_min', 3.5)), s['dur'] * float(EA.get('hold_scale', 1.0)))), 2)
    SOSTE.sort(key=lambda s: (s['y0'], s['_i']))
    if story_mode and R.get('early') and float(R['early'].get('creep', 0.0)) > 0:   # opt-in early.creep (anni/s): durante i cartelli senza monumento prima di until_year l'anno scorre piano (la citta' cresce, mai fermo); mai oltre l'anno della voce successiva - 0,5
        for a, b in zip(SOSTE, SOSTE[1:]):
            if a.get('_card') and a['y1'] == a['y0'] and a['y0'] <= float(R['early']['until_year']) and not (a.get('_tg') is not None and a['_tg'].get('kind') == 'landmark') and b['y0'] - a['y0'] > 1.0:
                a['y1'] = round(min(a['y0'] + float(R['early']['creep']) * a['dur'], b['y0'] - 0.5), 2); a['_creep'] = True
    for a, b in zip(SOSTE, SOSTE[1:]):
        if b['y0'] < a['y1'] - 1e-6 and not story_mode:
            warn(f"soste sovrapposte negli anni: '{a['caption']}' ({a['y0']}-{a['y1']}) e '{b['caption']}' ({b['y0']}-{b['y1']})")
    focus = None
    for s in SOSTE:
        if s['_tg'] is not None: focus = (s['_tg']['x'], s['_tg']['y']); break

    if drone:
        from kit import drone_kit as DK
        dcfg = DK.cfg_of(R); (m26x, m26y), r26 = D.extent(2026.0); fx_, fy_ = focus if focus else (m26x, m26y); d_rc = max(5000.0, 1.8 * r26)
        fin = dict(x=m26x, y=m26y, tzo=0.0, d=d_rc, el=52.0, kind='city', R=r26) if recap_s else dict(x=(m26x + fx_) / 2, y=(m26y + fy_) / 2, tzo=0.0, d=float(R.get('fin_d', max(6000.0, 1.3 * r26))), el=34.0, kind='city', R=r26)   # regia.fin_d (opt-in): distanza della tappa finale (il volo finale con 6 km durava ~70 s senza schede)
        if R.get('fin_at'):   # opt-in: centro della tappa finale (es. 'area:[lat,lon,r]') invece della media fra 2026 e il primo bersaglio
            _ft = D.target(R['fin_at']); fin['x'], fin['y'] = _ft['x'], _ft['y']
        chy = [float(c['y']) for c in (MO_.get('chapters') or [])] + [float(c['y']) for c in (MO_.get('cards') or []) if c.get('chapter')]
        lead = float(op.get('story_lead', 3.4 + (2.8 if SOSTE and chy and min(chy) <= min(s['y0'] for s in SOSTE) else 0.0)))
        hold_tail = float(R.get('end_hold', (cta_s + src_s) or 4.0)); max_dur = R.get('max_duration')
        if auto:    # durata naturale: tutte le tappe (volo + hover), i cartelli che servono, le corse degli anni al ritmo delle costruzioni
            _, _, ti = build_story_drone(SOSTE, [(0.0, y_open), (hold, y_open), (title_t, y_start)], title_t, y_start, 1e9, [], lead, warn, D, focus, dcfg, fin, natural=True, rmin=rmin)
            end_t = ti['t_end']; night_hold = float(R.get('night_hold', 40.0)) if night else 0.0
            DUR = round(end_t + night_hold + (recap_s or 0.0) + (0.0 if night else hold_tail), 1); night_t = end_t if night else None
            natural_dur = DUR
            if max_dur and DUR > float(max_dur):
                DUR = float(max_dur); auto = False; night_t, end_t = end_times()
                warn(f'durata naturale {natural_dur:.0f} s > max_duration {DUR:.0f} s: tolgo le soste a peso minimo')
    # ---------- ancore ----------
    fixed, used_roles, anchor_log = [], set(), []
    for a in ([] if story_mode else (R.get('anchors', []) or [])):
        t = parse_t(a.get('t'), {'slots': slots}, b_start or DUR)
        if t is None: warn(f'ancora con tempo non valido: {a}'); continue
        if 'sosta' in a:
            s = find_sosta(SOSTE, a['sosta'])
            if s is None: warn(f"ancora: sosta '{a['sosta']}' non trovata"); continue
            if isinstance(a.get('t'), str) and a['t'] == 'climax' and b_start:
                t = climax_t(t, s['dur'], b_start)
            s['_pinned'] = True; y = s['y0']; lab = f"sosta '{s['caption']}'"
        else:
            y = float(a['year']); lab = a.get('note', 'anno')
        if isinstance(a.get('t'), str): used_roles.add(a['t'])
        fixed.append((t, y)); anchor_log.append((t, y, a.get('t') if isinstance(a.get('t'), str) else 'manuale', lab))
    for s in SOSTE:
        if s.get('role') and not s.get('_pinned') and not story_mode:
            t = parse_t(s['role'], {'slots': slots}, b_start or DUR)
            if t is None: warn(f"ruolo '{s['role']}' sconosciuto per '{s['caption']}'"); continue
            if s['role'] == 'climax' and b_start: t = climax_t(t, s['dur'], b_start)
            s['_pinned'] = True; used_roles.add(s['role']); fixed.append((t, s['y0']))
            anchor_log.append((t, s['y0'], s['role'], f"sosta '{s['caption']}'"))
    if R.get('anchors_auto', True) and slots and not story_mode:
        free_slots = [s for s in slots if s['role'] not in used_roles and s['role'] != 'night'
                      and title_t + 4 < s['t'] < end_t - 4 and all(abs(s['t'] - t) > 6 for t, _ in fixed)]
        cands = [s for s in SOSTE if s['y0'] > y_start + 1e-6]
        # eventi del montaggio con "force": ancore d'anno (nessuna sosta), es. le mura che cadono sulla salita di B
        evc = []
        for e in (story.get('montaggio', {}) or {}).get('events', []) or []:
            if 'force' in e and y_start < float(e['y']) < 2026:
                evc.append({'y0': float(e['y']), 'y1': float(e['y']), 'dur': 0.0, 'caption': 'evento: ' + e.get('title', ''),
                            '_force': float(e['force']), '_event': True,
                            '_dis': bool(e.get('sober')) or any(w in e.get('title', '') for w in DISASTER_WORDS)})
        cands = sorted(cands + evc, key=lambda c: c['y0'])
        path = auto_anchors(free_slots, cands, sorted(fixed), title_t, y_start, end_t, 2026.0, rmin, rmax, b_start)
        for t, y, slot, s in path:
            fixed.append((t, y)); s['_pinned'] = True
            anchor_log.append((t, y, slot['role'] + ' (auto)', f"sosta '{s['caption']}' forza {s['_force']:.1f}"))
    fixed = sorted(fixed)
    FIXED = [(0.0, y_open), (hold, y_open), (title_t, y_start)] + [f for f in fixed if title_t < f[0] < end_t] + [(end_t, 2026.0)]
    for (ta, ya), (tb, yb) in zip(FIXED[2:], FIXED[3:]):
        if yb < ya: warn(f'ancore non in ordine: {fmt_t(ta)} {ya} -> {fmt_t(tb)} {yb}')
    tail = [(end_t, 2026.0), (DUR, 2026.0)]
    if story_mode and recap_s:   # il recap riparte da y_start e rifa' tutti gli anni da un punto fisso
        tail = [(end_t, 2026.0), (end_t + 0.04, y_start)] + [(end_t + 0.04 + (recap_s - 0.04) * k / 20, y_start + (2026.0 - y_start) * ease(k / 20))
                                                              for k in range(1, 21)] + [(DUR, 2026.0)]
    if story_mode:
        chy = [float(c['y']) for c in (MO_.get('chapters') or [])] + [float(c['y']) for c in (MO_.get('cards') or []) if c.get('chapter')]
        if not drone: lead = float(op.get('story_lead', 3.4 + (2.8 if SOSTE and chy and min(chy) <= min(s['y0'] for s in SOSTE) else 0.0)))   # +2,8 s: capitolo I
        if drone:
            YEARS, SOSTA_T, tinfo = build_story_drone(SOSTE, FIXED, title_t, y_start, end_t, tail, lead, warn, D, focus, dcfg, fin, natural=auto, rmin=rmin)
        else:
            YEARS, SOSTA_T = build_story(SOSTE, FIXED, title_t, y_start, end_t, tail, lead, warn, early=R.get('early'), bands=R.get('rate_bands'), gap_cap=R.get('gap_cap'))
    else:
        TL = Timeline(D, rmin, rmax, warn)
        YEARS, SOSTA_T = TL.build(FIXED, SOSTE, tail)
    year_at = make_year_at(YEARS)
    LMY = []
    if orbit:   # soste con monumento: anno della citta' fermo da fine zoom-in a inizio zoom-out; il monumento cresce con le sue fasi (lm_year)
        YL = [tuple(p) for p in YEARS]
        for t0, t1, s_ in SOSTA_T:
            tg_ = s_.get('_tg')
            if tg_ is None or tg_.get('kind') != 'landmark' or t1 - t0 < ZIN + ZOUT + 1.0: continue
            ta, tb = t0 + ZIN, t1 - ZOUT; ya = float(np.interp(ta, [p[0] for p in YL], [p[1] for p in YL]))
            yb = float(np.interp(t1, [p[0] for p in YL], [p[1] for p in YL]))
            YL = [p for p in YL if p[0] < ta - 1e-6 or p[0] > t1 + 1e-6] + [(ta, ya), (tb, ya), (t1, yb)]
            YL.sort(key=lambda p: p[0])
            b_, e_ = float(tg_.get('born', 9999)), float(tg_.get('built', 0))
            _ex = dict(s_.get('_c') or {}); _ex.update({k_: v_ for k_, v_ in s_.items() if k_ in ('lm_y0', 'lm_y1')})   # lm_y0/lm_y1 anche sui cartelli (Lione: fasi lunghe compresse nella sosta)
            if 'lm_y0' in _ex or (y_start <= b_ and 0 < e_ - b_ <= 12.0 and not (s_.get('_card') and OZ.get('card_built'))):   # card_built (opt-in): i cartelli mostrano lo stato dell'anno, senza rifare la crescita
                LMY.append([round(ta, 2), round(tb, 2), tg_['name'], float(_ex.get('lm_y0', b_ - 0.05)), float(_ex.get('lm_y1', e_ + 0.05))])
        for t0, t1, s_ in SOSTA_T:   # cartelli (anno fermo per tutta la scheda): tengono l'anno esatto fino a 4 ms prima della fine (la rampa verso la sosta successiva non entra nella scheda)
            if not s_.get('_card') or s_.get('_creep') or t1 - t0 < 1.0: continue
            ya = float(np.interp(t0 + 0.02, [p[0] for p in YL], [p[1] for p in YL]))
            YL = [p for p in YL if not (t0 + 0.02 < p[0] <= t1 + 1e-6 and abs(p[1] - ya) < 0.5)] + [(t1 - 0.004, ya)]
            YL.sort(key=lambda p: p[0])
        YEARS = YL; year_at = make_year_at(YEARS)

    # ---------- camera ----------
    def campos(tx, ty, tz, d, el, az):
        e, a = math.radians(el), math.radians(az)
        return (tx + d * math.cos(e) * math.sin(a), ty + d * math.cos(e) * math.cos(a), tz + d * math.sin(e))
    az_def = R.get('az', 205.0)
    az_def = float(az_def[0] if isinstance(az_def, list) else az_def)
    SHOTS = []
    (m26x, m26y), r26 = D.extent(2026.0)
    fx_, fy_ = focus if focus else (m26x, m26y)
    o = R.get('open_shots')
    if o:
        for sh in o: SHOTS.append(tuple(sh[:2]) + (tuple(sh[2]),) + tuple(sh[3:]))
    else:
        d_open = float(op.get('d', max(3000.0, 1.25 * r26 + 1000)))
        oc = ((m26x + fx_) / 2, (m26y + fy_) / 2, 0.0)
        SHOTS.append((0.0, hold, oc, d_open, d_open * 0.92, 34, 32, az_def - 5, az_def + 1, 35))
        SHOTS.append((hold, title_t, (fx_ * 0.9 + oc[0] * 0.1, fy_ * 0.9 + oc[1] * 0.1, 0.0), d_open * 0.92, 1500, 32, 26, az_def + 1, az_def + 9, 35))
        SHOTS.append((title_t, title_t + 2.5, (fx_, fy_, 10.0), 1500, 420, 26, 24, az_def + 9, az_def, 35))
    open_end = SHOTS[-1][1]
    every = float(R.get('wide_every', 16.0))
    alt = 0; prev_end = open_end
    for (t0, t1, s) in ([] if cont else SOSTA_T):
        if t0 < open_end: t0 = open_end
        if t1 <= t0 + 0.5: continue
        if t0 - prev_end > 3.0:
            gap0, gap1 = prev_end, t0
            n_sub = max(1, int((gap1 - gap0) // every))
            for k in range(n_sub):
                a_, b_ = gap0 + (gap1 - gap0) * k / n_sub, gap0 + (gap1 - gap0) * (k + 1) / n_sub
                (mx, my), r = D.extent(year_at(b_), focus); alt += 1
                d = 1.0 * r + (450 if r > 700 else 180); el = 30 if alt % 2 else 22
                az0 = (az_def - 40, az_def - 5, az_def + 25, az_def - 20)[alt % 4]
                SHOTS.append((a_, b_, (mx, my, 0.0), d * 1.25, d * 0.70, el + 4, el - 4, az0, az0 + (38 if alt % 2 else -38), 35))
        tg = s['_tg']
        if tg is None:
            (mx, my), r = D.extent(s['y1'], focus); tg = {'x': mx, 'y': my, 'z': 0.0, 'h': 0.0, 'R': r}
        cam = s.get('cam') or {}
        mul, el_def = SHOT.get(s.get('shot', 'medium'), SHOT['medium'])
        d = float(cam.get('d', mul * (180.0 + 1.3 * max(tg['R'], 0.6 * tg['h'], 40.0))))
        if s.get('shot') == 'wide' and 'd' not in cam:   # 12 nov (Valencia, Plan Sur): area di 6 km -> camera a 13 km, citta' illeggibile.
            # tetto: estensione del bersaglio + margine, e al massimo WIDE_MAX all'inizio del carrello (d*1.25)
            d = min(d, max(WIDE_MIN, 1.15 * tg['R'] + 400.0), WIDE_MAX / 1.25)
        el = float(cam.get('el', el_def))
        az = cam.get('az', s.get('az', az_def))
        az0, az1 = (float(az[0]), float(az[1])) if isinstance(az, list) else (float(az), float(az) + 30.0)
        mm = float(cam.get('mm', 35))
        SHOTS.append((t0, t1, (tg['x'], tg['y'], tg['z']), d * 1.25, d * 0.75, el + 4, el, az0 - 6, az1 + 6, mm))
        prev_end = t1
    cam_end = end_t if (story_mode and recap_s) else DUR
    if cont:
        pass
    elif night:
        if night_t - prev_end > 3:
            n_sub = max(1, int((night_t - prev_end) // 15))
            for k in range(n_sub):
                a_, b_ = prev_end + (night_t - prev_end) * k / n_sub, prev_end + (night_t - prev_end) * (k + 1) / n_sub
                alt += 1; d = 0.8 * r26 + 700; el = (24, 18, 30)[alt % 3]; az0 = (az_def - 30, az_def + 10, az_def + 35)[alt % 3]
                SHOTS.append((a_, b_, ((m26x + fx_) / 2, (m26y + fy_) / 2, 0.0), d * 1.2, d * 0.75, el + 3, el - 3, az0, az0 + 36, 35))
        L = DUR - night_t
        ns = R.get('night_shots')
        if ns:   # [{"target", "dur"?, "d":[d0,d1], "el":[e0,e1], "az":[a0,a1]}]
            t = night_t
            for i, n in enumerate(ns):
                t1 = DUR if i == len(ns) - 1 else t + float(n.get('dur', L / len(ns)))
                tg = D.target(n['target'])
                if tg is None: warn(f"bersaglio notturno non trovato: {n['target']}"); tg = {'x': m26x, 'y': m26y, 'z': 0.0}
                d0, d1 = n.get('d', [900, 500]); e0, e1 = n.get('el', [24, 16]); a0, a1 = n.get('az', [az_def - 20, az_def + 30])
                SHOTS.append((t, t1, (tg['x'], tg['y'], tg['z']), d0, d1, e0, e1, a0, a1, 35)); t = t1
        else:   # alto monumento vicino al centro (tramonto), punto di fondazione, la citta' che si allontana
            best = None
            for s in SOSTE:
                tg = s['_tg']
                if tg and tg.get('kind') == 'landmark' and math.hypot(tg['x'] - m26x, tg['y'] - m26y) < max(1500, r26 / 2):
                    if best is None or tg['h'] > best['h']: best = tg
            best = best or {'x': fx_, 'y': fy_, 'z': 10.0, 'h': 40.0, 'R': 100.0}
            d1 = 180.0 + 1.3 * max(best['R'], 0.6 * best['h'])
            t_a, t_b = night_t + 0.37 * L, night_t + 0.69 * L
            SHOTS.append((night_t, t_a, (best['x'], best['y'], best['z']), d1 * 2.0, d1, 26, 17, az_def - 20, az_def + 45, 35))
            SHOTS.append((t_a, t_b, (fx_, fy_, 10.0), 1000, 520, 18, 12, az_def - 85, az_def - 20, 35))
            SHOTS.append((t_b, DUR, ((m26x + fx_) / 2, (m26y + fy_) / 2, 0.0), 3000, max(6200, 1.3 * r26), 22, 32, az_def - 15, az_def + 30, 35))
    elif cam_end - prev_end > 3:
        n_sub = max(1, int((cam_end - prev_end) // 9))
        for k in range(n_sub):
            a_, b_ = prev_end + (cam_end - prev_end) * k / n_sub, prev_end + (cam_end - prev_end) * (k + 1) / n_sub
            last = k == n_sub - 1; alt += 1
            d0 = 0.8 * r26 + 700
            SHOTS.append((a_, b_, ((m26x + fx_) / 2, (m26y + fy_) / 2, 0.0), d0 if not last else d0 * 1.2,
                          d0 * 0.75 if not last else max(6000, 1.3 * r26), 28, 22 if not last else 34, az_def - 5, az_def + 30, 35))
    d_rc = max(5000.0, 1.8 * r26)
    recap_shot = (end_t, DUR, (m26x, m26y, 0.0), d_rc, d_rc, 52, 52, az_def, az_def, 35)   # punto di vista alto e FISSO
    if story_mode and recap_s and not cont: SHOTS.append(recap_shot)
    SHOTS.sort(key=lambda s: s[0])
    cam = []; drone_info = None
    if drone:
        from kit import drone_kit as DK
        dem = DK.load_dem(ddir); obst = DK.Obstacles(ddir, dem)
        stays = [dict(drone_stay_of(s_, D, focus), t0=t0_, t1=t1_, name=s_['caption']) for t0_, t1_, s_ in SOSTA_T if s_['_stay'] is not None and not s_.get('_rider')]
        fin_t = end_t
        if story_mode and recap_s:
            fp = campos(m26x, m26y, 0.0, d_rc, 52.0, az_def)
            stays.append(dict(fin, t0=fin_t, t1=DUR, name='finale', static=(fp[0], fp[1], fp[2] - float(dem(fp[0], fp[1])))))
        else: stays.append(dict(fin, t0=fin_t, t1=DUR, name='finale'))
        yy = np.arange(float(y_start), 2027.0, 25.0); rr = np.array([D.extent(float(y_), focus)[1] for y_ in yy])
        cruise_fn = lambda y_: float(np.clip(dcfg['cruise_k'] * np.interp(y_, yy, rr) + 200.0, dcfg['cruise_min'], 1500.0))   # zoom dell'epoca: bassa sulla citta' antica, alta su quella grande
        s0 = stays[0]; az_r = math.radians(az_def)
        d0 = min(dcfg['open_dist'], 0.8 * dcfg['v_leg'] * s0['t0'])
        start = (s0['x'] + d0 * math.sin(az_r), s0['y'] + d0 * math.cos(az_r), dcfg['open_alt'], dcfg['open_speed'])
        ts_, P_, L_, dinfo = DK.fly(stays, DUR, year_at, dem, obst, cruise_fn, start, dcfg)
        # 24 nov (NYC, owner: il rewind inquadrava il mare): regia.open_look = bersaglio (area:/xy:/monumento) guardato durante il rewind; peso 1 fino a open_look_hold s,
        # poi raccordo (smoothstep) allo sguardo originale entro l'arrivo alla prima tappa. Posizione della camera invariata; dopo la prima tappa nulla cambia.
        if R.get('open_look'):
            olt = D.target(R['open_look'])
            if olt is None: warn(f"regia.open_look: bersaglio {R['open_look']!r} non trovato")
            else:
                h_ = float(R.get('open_look_hold', 7.0)); e_ = float(R.get('open_look_end', stays[0]['t0']))
                u_ = np.clip((np.asarray(ts_) - h_) / max(e_ - h_, 0.1), 0.0, 1.0); w_ = (1.0 - u_ * u_ * (3.0 - 2.0 * u_))[:, None]
                Lo = np.array(L_, float); Lt = np.array([olt['x'], olt['y'], float(dem(olt['x'], olt['y']))])
                L_ = (1.0 - w_) * Lo + w_ * Lt[None, :]
        L_ = DK.limit_pitch(ts_, P_, L_, dcfg['pitch_max'])
        # 3 dic (Marsiglia, opt-in: regia.look_city = a in 0..1; default assente = invariato): fuori dagli hover (e dai loro raccordi 3,5 s prima / 2,5 s dopo) lo sguardo
        # viene portato (opz. con un giro lento, sweep/period) verso il centro della citta' dell'anno (D.extent) con peso a: i tratti lunghi con archi laterali (drone.leg_vmin) guardavano avanti lungo la rotta, cioe' mare e campagna.
        if R.get('look_city'):
            lc_ = R['look_city'] if isinstance(R['look_city'], dict) else {'w': R['look_city']}; a_ = float(lc_.get('w', 0.8)); sw_ = float(lc_.get('sweep', 0.0)); per_ = float(lc_.get('period', 60.0)); tt_ = np.asarray(ts_); Wh = np.zeros(len(tt_)); sm_ = lambda x: np.clip(x, 0.0, 1.0) ** 2 * (3.0 - 2.0 * np.clip(x, 0.0, 1.0))
            for x_ in stays: Wh = np.maximum(Wh, sm_((tt_ - (x_['t0'] - 3.5)) / 3.5) * (1.0 - sm_((tt_ - x_['t1']) / 2.5)))
            Wc_ = a_ * (1.0 - Wh); Cc = np.zeros((len(tt_), 3))
            ix_ = list(range(0, len(tt_), 6)) + ([len(tt_) - 1] if (len(tt_) - 1) % 6 else []); ex_ = []
            for i_ in ix_: (cx_, cy_), _r = D.extent(float(year_at(tt_[i_])), focus); ex_.append((cx_, cy_, _r))
            ex_ = np.array(ex_); tx_ = tt_[ix_]; cxs = np.interp(tt_, tx_, ex_[:, 0]); cys = np.interp(tt_, tx_, ex_[:, 1]); rs_ = np.interp(tt_, tx_, ex_[:, 2]); ph_ = 2 * math.pi * tt_ / per_
            # sweep: il punto gira lentamente dentro la citta' (raggio sw x R, periodo per_ s): lo sguardo si muove, la citta' resta in quadro
            rs_ = np.minimum(rs_, float(lc_.get('rmax', 1200.0))); cxs = cxs + sw_ * rs_ * np.cos(ph_); cys = cys + sw_ * rs_ * np.sin(ph_); Cc[:, 0], Cc[:, 1], Cc[:, 2] = cxs, cys, dem(cxs, cys)
            if dcfg['pitch_max'] < 89.0:   # centro troppo sotto la camera (inclinazione > pitch_max): il punto guardato si sposta OLTRE il centro, sulla stessa direzione, alla distanza a cui l'inclinazione e' pitch_max (la citta' resta in quadro, niente salti)
                dx_ = Cc[:, 0] - P_[:, 0]; dy_ = Cc[:, 1] - P_[:, 1]; hh_ = np.maximum(np.hypot(dx_, dy_), 1.0); need_ = np.maximum(P_[:, 2] - Cc[:, 2], 1.0) / math.tan(math.radians(dcfg['pitch_max']))
                k_ = np.maximum(need_ / hh_, 1.0); Cc[:, 0] = P_[:, 0] + dx_ * k_; Cc[:, 1] = P_[:, 1] + dy_ * k_; Cc[:, 2] = dem(Cc[:, 0], Cc[:, 1])
            L_ = np.asarray(L_, float) * (1.0 - Wc_)[:, None] + Cc * Wc_[:, None]
        # 27 nov (Roma): regia.card_look = s (opt-in, default assente = invariato). Ogni cartello CON `target` che scorre durante un tratto di volo (non su un hover; i raccordi non entrano negli hover; bersagli sotto la camera oltre pitch_max+3 gradi esclusi), applicato DOPO limit_pitch (prima, la perturbazione faceva scattare limit_pitch)
        # porta lo sguardo sul suo bersaglio per la durata del cartello, con raccordi di s secondi (smoothstep); posizione della camera invariata.
        if R.get('card_look'):
            r_ = max(float(R['card_look']), 0.3); tt_ = np.asarray(ts_); Wc = np.zeros(len(tt_)); LTc = np.zeros((len(tt_), 3)); ncl = 0
            ss_ = lambda x: np.clip(x, 0.0, 1.0) ** 2 * (3.0 - 2.0 * np.clip(x, 0.0, 1.0))
            for t0_, t1_, s_ in SOSTA_T:
                if not s_.get('_card') or s_.get('_on_hover') or s_.get('_tg') is None: continue
                a_, b_ = float(t0_), float(t1_)
                for h0_, h1_ in [(x_['t0'], x_['t1']) for x_ in stays]:   # niente sguardo da cartello vicino/dentro un hover
                    if b_ > h0_ - r_ and a_ < h0_: b_ = h0_ - r_
                    if a_ < h1_ + r_ and b_ > h1_: a_ = h1_ + r_
                if b_ - a_ < 1.0: continue
                tg3_ = np.array([s_['_tg']['x'], s_['_tg']['y'], float(dem(s_['_tg']['x'], s_['_tg']['y']))]); mk_ = (tt_ >= a_) & (tt_ <= b_)
                if mk_.any() and (np.degrees(np.arctan2(P_[mk_, 2] - tg3_[2], np.hypot(P_[mk_, 0] - tg3_[0], P_[mk_, 1] - tg3_[1]))).max() > dcfg['pitch_max'] + 3.0): continue   # bersaglio troppo sotto la camera (inclinazione > pitch_max + 3): niente sguardo da cartello
                w_ = ss_((tt_ - (a_ - r_)) / r_) * (1.0 - ss_((tt_ - b_) / r_)); tg_ = s_['_tg']
                LTc += w_[:, None] * np.array([tg_['x'], tg_['y'], float(dem(tg_['x'], tg_['y']))]); Wc += w_; ncl += 1
            if ncl: L_ = np.asarray(L_, float) * (1.0 - np.minimum(Wc, 1.0))[:, None] + LTc / np.maximum(Wc, 1.0)[:, None]
        LENS_MM = float(R.get('lens', 35)); cam = DK.cam_keys(ts_, P_, L_, LENS_MM); stays = dinfo['stays']   # 15 nov: obiettivo configurabile (regia.lens, default 35 mm)
        if tinfo['dropped']: warn(f"drone: {len(tinfo['dropped'])} soste senza posto diventano cartelli (peso minimo): " + '; '.join(f"{n_[:30]} ({n_[1]:.0f})" if False else n_[0][:30] for n_ in tinfo['dropped']))
        dst = DK.stats_of(ts_, P_, L_, dem, obst, year_at)
        drone_info = {'limits': {k: dcfg[k] for k in ('vmax', 'amax', 'jmax', 'clear')}, 'stats': {k: round(v, 2) for k, v in dst.items()},
                      'sigma': dinfo['sigma'], 'cuts': [],     # tagli dichiarati: nessuno (il riavvolgimento e' degli anni, la notte e' una passata di colore)
                      'dropped': [[round(y_, 1), n_] for n_, y_, w_ in tinfo['dropped']], 'hover_s': round(tinfo['hover'], 1), 'flight_s': round(tinfo['flight'], 1),
                      'year_rate': round(tinfo['rate'], 2) if tinfo['rate'] else None, 'natural': bool(tinfo['natural']), 'stretch': round(tinfo['stretch'], 2),
                      'stays': [[round(s_['t0'], 2), round(s_['t1'], 2), round(s_['x'], 1), round(s_['y'], 1), s_['name']] for s_ in stays],
                      'legs': [[round(l_['t_a'], 2), round(l_['t_b'], 2), round(l_['L']), round(l_['vpk'])] for l_ in dinfo['legs']]}
        if dst['vmax'] > dcfg['vmax'] * 1.02: warn(f"drone: velocita' massima {dst['vmax']:.0f} m/s oltre il limite {dcfg['vmax']:.0f}")
        if dst['amax'] > dcfg['amax']: warn(f"drone: accelerazione massima {dst['amax']:.0f} m/s2 oltre {dcfg['amax']:.0f}")
        if dst['jmax'] > dcfg['jmax']: warn(f"drone: jerk massimo {dst['jmax']:.0f} m/s3 oltre {dcfg['jmax']:.0f}")
    elif orbit:
        # camera alta e semi-fissa: giro costante attorno al centro della citta' (quota costante); sulle soste con monumento zoom esponenziale (d geometrica) dentro e fuori
        deg_s = float(OZ.get('deg_s', 0.9)); H = float(OZ.get('alt', 1400.0)); el_o = float(OZ.get('el', 38.0)); d_o = H / math.sin(math.radians(el_o))
        C0 = (fx_, fy_, 0.0)
        EO = OZ.get('early') or {}   # opt-in orbit.early {until_t, deg_s, pan, pull}: nei primi until_t s giro piu' veloce (deg_s) e il centro scivola sul bersaglio di ogni scheda senza monumento (pan 0..1, pull = quota di avvicinamento); assente = invariato
        _te, _de = float(EO.get('until_t', 0.0)), float(EO.get('deg_s', deg_s))
        SPN = OZ.get('spin') or {}   # opt-in orbit.spin {until_t, deg_s, ramp}: giro piu' veloce (deg_s) nei primi until_t s, poi rallenta con smoothstep in `ramp` s; assente = invariato
        _sp_a, _sp_r, _sp_d = float(SPN.get('until_t', 0.0)) - float(SPN.get('ramp', 10.0)), float(SPN.get('ramp', 10.0)), float(SPN.get('deg_s', deg_s)) - deg_s
        def _spin(t):
            if not SPN or t <= 0: return 0.0
            if t <= _sp_a: return _sp_d * t
            u_ = min((t - _sp_a) / max(_sp_r, 1e-6), 1.0); return _sp_d * (_sp_a + _sp_r * (u_ - u_ ** 3 + u_ ** 4 / 2.0))
        azo = lambda t: az_def + deg_s * t + (_de - deg_s) * min(max(t, 0.0), _te) + _spin(t)
        _sm = lambda x: min(max(x, 0.0), 1.0) ** 2 * (3.0 - 2.0 * min(max(x, 0.0), 1.0))
        PANS = [(t0_, t1_, s_['_tg']) for t0_, t1_, s_ in SOSTA_T if EO.get('pan') and s_.get('_tg') is not None and s_['_tg'].get('kind') != 'landmark' and t0_ < _te + 6.0] if EO else []
        def panw(t):
            w_, tg_ = 0.0, None
            for a_, b_, g_ in PANS:
                v_ = _sm((t - (a_ - 2.0)) / 2.0) * (1.0 - _sm((t - b_) / 2.0))
                if v_ > w_: w_, tg_ = v_, g_
            return w_, tg_
        _dem = None
        if OZ.get('dem'):   # 16 dic (Lione, colline): opt-in `orbit.dem: true` = bersaglio sopra il suolo e camera mai dentro il rilievo; default OFF (NYC identico a prima)
            try: from kit import drone_kit as _DKo; _dem = _DKo.load_dem(ddir)
            except Exception: _dem = None
        def _gz(x_, y_): return float(_dem(x_, y_)) if _dem is not None else 0.0
        def _el_ok(T_, d_, el_, az_, clr=45.0):
            if _dem is None: return el_
            for e_ in np.arange(el_, 76.0, 3.0):
                p_ = campos(T_[0], T_[1], T_[2], d_, e_, az_)
                if p_[2] >= _gz(p_[0], p_[1]) + clr: return float(e_)
            return 75.0
        CP = OZ.get('c_path'); _ya = make_year_at(YEARS)   # centro del giro che segue la citta' che cresce: [[anno, x, y], ...] (altrimenti fisso sul fuoco)
        def Cof0(t):
            if not CP: return (C0[0], C0[1], D.zdem(C0[0], C0[1]) if TZ else 0.0)
            a, xs_, ys_ = [p[0] for p in CP], [p[1] for p in CP], [p[2] for p in CP]; y_ = _ya(t)
            x__, y__ = float(np.interp(y_, a, xs_)), float(np.interp(y_, a, ys_)); return (x__, y__, D.zdem(x__, y__) if TZ else 0.0)
        def Cof(t):
            c0_ = Cof0(t)
            if not PANS: return c0_
            w_, g_ = panw(t); w_ *= float(EO.get('pan', 0.0))
            if g_ is None or w_ <= 0: return c0_
            return (c0_[0] + (g_['x'] - c0_[0]) * w_, c0_[1] + (g_['y'] - c0_[1]) * w_, c0_[2])
        AP = OZ.get('alt_path')   # opzionale: quota che cresce con la citta' [[anno, quota_m], ...] (assente = quota costante, comportamento NYC invariato)
        def dof(t):
            if not AP: return d_o * (1.0 - float(EO.get('pull', 0.0)) * panw(t)[0] if PANS else 1.0)
            return float(np.interp(_ya(t), [p_[0] for p_ in AP], [p_[1] for p_ in AP])) / math.sin(math.radians(el_o)) * ((1.0 - float(EO.get('pull', 0.0)) * panw(t)[0]) if (PANS and OZ.get('alt_pull')) else 1.0)   # opt-in orbit.alt_pull: l'avvicinamento 'pull' vale anche con alt_path
        TZ = bool(OZ.get('terrain_z'))   # opzionale: il bersaglio del monumento include la quota del terreno (citta' con rilievo, es. Notre-Dame de la Garde)
        TP = OZ.get('t_path')   # opt-in (Siviglia 22 dic): [[t_video, x, y, quota_m], ...] centro e quota del giro per TEMPO (segue il soggetto delle schede), al posto di c_path/alt_path
        if TP:
            _tpt = [p_[0] for p_ in TP]
            def Cof(t):
                x__, y__ = float(np.interp(t, _tpt, [p_[1] for p_ in TP])), float(np.interp(t, _tpt, [p_[2] for p_ in TP])); return (x__, y__, D.zdem(x__, y__) if TZ else 0.0)
            def dof(t): return float(np.interp(t, _tpt, [p_[3] for p_ in TP])) / math.sin(math.radians(el_o))
        DK_ = OZ.get('d_keys')   # opt-in orbit.d_keys [[t, moltiplicatore]]: la camera si avvicina/allontana (non resta ferma sulla citta' piccola)
        _dk = (lambda t: float(np.interp(t, [k_[0] for k_ in DK_], [k_[1] for k_ in DK_]))) if DK_ else (lambda t: 1.0)
        wps = [(t_, Cof(t_), dof(t_) * _dk(t_), el_o, azo(t_), 35) for t_ in (sorted(set(np.arange(0.0, DUR + 0.01, 4.0).tolist() + (np.arange(0.0, _te + 8.0, 1.0).tolist() if PANS or _te else []) + (np.arange(0.0, DUR, 1.0).tolist() if TP else []))))]
        ZT = []   # intervalli di zoom su monumento (per il render rado: sempre completi)
        def lerp3(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
        for t0, t1, s in SOSTA_T:
            tg = s.get('_tg')
            if tg is None or (tg.get('kind') != 'landmark' and 'orbit_d' not in s and 'orbit_d' not in (s.get('_c') or {})) or t1 - t0 < ZIN + ZOUT + 1.0: continue   # orbit_d sulla sosta: zoom anche su aree/incendi
            mul, el = SHOT.get(s.get('shot', 'medium'), SHOT['medium'])
            _o = dict(s.get('_c') or {}); _o.update({k_: v_ for k_, v_ in s.items() if k_.startswith('orbit_')})   # opt-in per sosta/scheda: orbit_d (m), orbit_el (gradi), orbit_az (gradi, da dove guarda la camera)
            d = min(max(mul * (180.0 + 1.3 * max(tg['R'], 0.6 * tg['h'], 40.0)), 2.3 * tg['h']), 0.8 * dof(t0 + ZIN)); T3 = (tg['x'], tg['y'], (_gz(tg['x'], tg['y']) if _dem is not None else (D.zdem(tg['x'], tg['y']) if TZ else 0.0)) + min(0.45 * tg['h'], 220.0))   # torre intera nell'inquadratura verticale
            d = float(_o.get('orbit_d', d)); el = float(_o.get('orbit_el', el))
            _daz = ((float(_o['orbit_az']) - azo((t0 + t1) / 2) + 180.0) % 360.0 - 180.0) if 'orbit_az' in _o else 0.0
            def azz(t, u_, _daz=_daz): return azo(t) + _daz * u_
            wps = [w for w in wps if not (t0 - 0.5 <= w[0] <= t1 + 0.5)]
            ZT.append([round(t0, 2), round(t1, 2), tg['name']])
            _arc = float(_o.get('orbit_arc', 0.0))   # opt-in per scheda: volo piu' alto a meta' (dk * (1 + arc*sin)), per non attraversare il vuoto
            for k in range(0, 7):   # zoom-in esponenziale: d = d_o * (d/d_o)^u, bersaglio e inclinazione con smoothstep
                u = k / 6; ue = u * u * (3 - 2 * u); tt = t0 + ZIN * u; Tk = lerp3(Cof(tt), T3, ue); dk = dof(t0 + ZIN) * (d / dof(t0 + ZIN)) ** u * (1.0 + _arc * math.sin(math.pi * u))
                wps.append((tt, Tk, dk, _el_ok(Tk, dk, el_o + (el - el_o) * ue, azz(tt, ue)), azz(tt, ue), 35))
            for tt in np.arange(t0 + ZIN + 1.5, t1 - ZOUT - 0.7, 1.5): wps.append((tt, T3, d, _el_ok(T3, d, el, azz(tt, 1.0)), azz(tt, 1.0), 35))
            wps.append((t1 - ZOUT, T3, d, _el_ok(T3, d, el, azz(t1 - ZOUT, 1.0)), azz(t1 - ZOUT, 1.0), 35))
            for k in range(1, 7):
                u = k / 6; ue = u * u * (3 - 2 * u); tt = t1 - ZOUT + ZOUT * u; Tk = lerp3(T3, Cof(tt), ue); dk = d * (dof(t1) / d) ** u * (1.0 + _arc * math.sin(math.pi * u))
                wps.append((tt, Tk, dk, _el_ok(Tk, dk, el + (el_o - el) * ue, azz(tt, 1.0 - ue)), azz(tt, 1.0 - ue), 35))
        cam = continuous_cam(wps, DUR)
    elif cont:
        wps = [(0.0, SHOTS[0][2], SHOTS[0][3], SHOTS[0][5], SHOTS[0][7], 35), (title_t + 0.5, (fx_, fy_, 10.0), 1800.0, 28, az_def + 9, 35)]
        for j, (t0, t1, s) in enumerate(SOSTA_T):
            if t1 <= title_t + 1.0: continue
            tg = s['_tg']
            if tg is None:
                (mx, my), r = D.extent(s['y1'], focus); tg = {'x': mx, 'y': my, 'z': 0.0, 'h': 0.0, 'R': r}
                d = 1.0 * r + (450 if r > 700 else 180); el = 30.0
            else:
                mul, el = SHOT.get(s.get('shot', 'medium'), SHOT['medium'])
                d = mul * (180.0 + 1.3 * max(tg['R'], 0.6 * tg['h'], 40.0))
                if s.get('shot') == 'wide': d = min(d, max(WIDE_MIN, 1.15 * tg['R'] + 400.0), WIDE_MAX / 1.25)
            az0 = az_def - 20 + 20 * (j % 3)
            if wps and t0 - wps[-1][0] > 2.5:   # durante la corsa la camera si apre sull'estensione della citta' di quell'anno
                tm = (wps[-1][0] + t0) / 2; (mx, my), r = D.extent(year_at(tm), focus)
                wps.append((tm, (mx, my, 0.0), 1.0 * r + 450 + 0.3 * d, 33, az0 - 12, 35))
            wps.append((t0 + 0.3, (tg['x'], tg['y'], tg['z']), d * 1.1, el + 3, az0, 35))
            wps.append((t1 - 0.3, (tg['x'], tg['y'], tg['z']), d * 0.85, el, az0 + 18, 35))
        if story_mode and recap_s:
            wps += [(end_t + 3.0, recap_shot[2], d_rc, 52, az_def, 35), (DUR, recap_shot[2], d_rc, 52, az_def, 35)]
        else:
            wps.append((DUR, ((m26x + fx_) / 2, (m26y + fy_) / 2, 0.0), max(6000.0, 1.3 * r26), 34, az_def + 20, 35))
        cam = continuous_cam(wps, DUR)
    for i, (t0, t1, tg, d0, d1, e0, e1, a0, a1, mm) in enumerate([] if cont else SHOTS):
        n = max(2, int((t1 - t0) / 0.5))
        for k in range(n + 1):
            u = k / n; ue = ease(u) * 0.5 + u * 0.5
            tt = t0 + (t1 - t0) * u
            if k == 0 and i > 0: tt = t0 + 1.0 / FPS      # stacco netto
            p = campos(*tg, d0 + (d1 - d0) * ue, e0 + (e1 - e0) * ue, a0 + (a1 - a0) * ue)
            cam.append([round(tt, 3), [round(v, 1) for v in p], [round(float(v), 1) for v in tg], mm])
    cam.sort(key=lambda c: c[0])
    name = city.get('name', slug)
    sched = {'_doc': f'{name}, regia automatica (kit/regia_kit.py).' + (f" Musica {M['name']}" + (f", B da {b_start:.1f} s." if b_start is not None else '.') if M else ''),
             'duration': DUR, 'lens': (LENS_MM if drone else 35), 'years': [[t, y] for t, y in YEARS], 'cam': cam}
    if night: sched['night_t'] = night_t
    if drone: sched['camera'] = 'drone'; sched['drone'] = drone_info
    if orbit: sched['camera'] = 'orbit_high'; sched['lm_year'] = LMY; sched['zoom_t'] = ZT
    if (drone and tinfo['natural']) or R.get('duration_computed'): sched['duration_auto'] = True   # sfx_kit: la musica segue la durata
    if b_start is not None: sched['b_start'] = b_start
    sched['soste'] = [[round(t0, 2), round(t1, 2), s['y0'], s['y1'], s['caption']] for t0, t1, s in SOSTA_T if not s.get('_card')]
    if story_mode:
        sched['pacing'] = 'story'; sched['title_t'] = title_t
        sched['cards'] = [{'t_in': round(t0, 2), 't_out': round(t1, 2), 'y': s['_c']['y'], 'title': s['_c']['title'], 'lines': s['_c'].get('lines', []),
                           'chapter': s['_c'].get('chapter'), 'src': s['_c'].get('src'), **({'on_hover': True} if s.get('_on_hover') else {})} for t0, t1, s in SOSTA_T if s.get('_card')]
        sched['end_plan'] = {'recap': [round(end_t, 2), round(end_t + recap_s, 2)] if recap_s else None,
                             'cta': [round(DUR - src_s - cta_s, 2), round(DUR - src_s, 2)] if cta_s else None,
                             'sources': [round(DUR - src_s, 2), DUR] if src_s else None}

    # citta' sempre in campo (preset story_first o regia.city_lock): dove la camera guarderebbe il vuoto torna sul nucleo abitato
    if R.get('preset') == 'story_first' or R.get('city_lock'):
        from kit import view_gate as VG
        if (R.get('orbit') or {}).get('recap_max_d'): sched['recap_max_d'] = float(R['orbit']['recap_max_d'])   # opt-in (Venezia): recap non piu' largo di cosi' (citta' grande in campo)
        if R.get('lock_keep_disaster'):   # opt-in (Chicago): durante incendio/disastro il quartiere vuoto E' la notizia, la camera non scappa
            caps_ = {x.get('caption') for x in R.get('soste', []) if sosta_is_disaster(x)}
            sched['lock_skip'] = []
            _Y = np.array(sched['years'], float)
            for x in sched.get('soste', []):
                if x[4] not in caps_: continue
                yr_ = x[3] + max([float(f.get('rebuild_years', 3)) for f in (story.get('history') or {}).get('fires', [])] or [3]) + 0.5   # finche' non si ricostruisce
                later = _Y[(_Y[:, 0] > x[1]) & (_Y[:, 1] >= yr_), 0]
                sched['lock_skip'].append([x[0] - 3.0, float(later[0]) if len(later) else x[1] + 3.0])
        skip_ = (R.get('orbit') or {}).get('lock_skip') or []   # opt-in (Firenze): cartelli/soste (per titolo) che il city_lock non sposta (soggetto piccolo ai margini)
        if skip_:
            W_ = [(c['t_in'], c['t_out'], c['title']) for c in sched.get('cards', [])] + [(x[0], x[1], x[4]) for x in sched['soste']]
            sched['lock_skip'] = sched.get('lock_skip', []) + [[a_ - 5.0, b_ + 5.0] for a_, b_, n_ in W_ if n_ in skip_]
        P_ = VG.points(ddir); fixed_s = VG.lock(sched, P_); VG.fix_recap(sched, P_); cam = sched['cam']
        if fixed_s: warn(f'city_lock: camera riportata sulla citta\' per {fixed_s:.0f} s')
        if R.get('lm_recap'): sched['lm_recap'] = True   # opt-in: nel recap i monumenti rifanno gli anni con la citta' (build_render)
        HZ = (R.get('orbit') or {}).get('horizon')   # opt-in (Genova 23/12): viste larghe basse con orizzonte e cielo; le soste ravvicinate restano
        if HZ: cam = sched['cam'] = horizon_shots(sched, D, HZ)
        HR = (R.get('orbit') or {}).get('hero')   # opt-in (Genova 23 dic): monumenti isolati (Lanterna, forti) che il city_lock toglieva dall'inquadratura
        if HR: cam = sched['cam'] = hero_shots(sched, D, HR); warn(f'hero: {len(HR)} inquadrature dedicate ai monumenti isolati')
        ts_v, cov_v = VG.series(sched, P_)
        for a_, b_ in VG.runs(ts_v, cov_v): warn(f'citta\' assente {fmt_t(a_)}-{fmt_t(b_)}: GO vietato (kit/view_gate.py)')

    # ---------- controlli ----------
    ts = np.arange(0, DUR, 0.25); yv = np.array([year_at(t) for t in ts]); rate = np.gradient(yv, ts)
    in_stop = np.zeros(len(ts), bool)
    for t0, t1, s in SOSTA_T: in_stop |= (ts >= t0 - 0.3) & (ts <= t1 + 0.3)
    anch = np.zeros(len(ts), bool)
    for t, _ in FIXED: anch |= abs(ts - t) < 0.6
    free = (ts > title_t + 0.5) & (ts < end_t - 0.5) & ~in_stop & ~anch
    bad = free & ((np.abs(rate) > rmax * 1.08) | (np.abs(rate) < rmin * 0.9))
    if bad.any() and not story_mode:
        runs, start = [], None
        for i, b in enumerate(bad):
            if b and start is None: start = i
            if (not b or i == len(bad) - 1) and start is not None:
                if i - start >= 4: runs.append((ts[start], ts[i]))
                start = None
        for a_, b_ in runs[:8]:
            m = (ts >= a_) & (ts <= b_)
            warn(f'velocita\' fuori limiti {fmt_t(a_)}-{fmt_t(b_)}: {np.abs(rate[m]).min():.2f}-{np.abs(rate[m]).max():.2f} anni/s (limiti {rmin}-{rmax})')
    strong = [(t0, s) for t0, t1, s in SOSTA_T if s['_force'] >= STRONG]
    if story_mode: pass
    elif not strong: warn('nessun evento forte (forza >= 6) tra le soste')
    elif strong[0][0] > 45: warn(f"primo evento forte dopo 45 s: '{strong[0][1]['caption']}' a {fmt_t(strong[0][0])}")
    for (a0, a1, sa), (b0, b1, sb) in zip(SOSTA_T, SOSTA_T[1:]):
        if b0 < a1 - 0.05 and not drone: warn(f"soste sovrapposte nel video: '{sa['caption']}' e '{sb['caption']}' ({fmt_t(b0)} < {fmt_t(a1)})")
    day = end_t - title_t; tot = sum(t1 - t0 for t0, t1, _ in SOSTA_T)
    if tot > 0.4 * day and not story_mode: warn(f'soste {tot:.0f} s = {100 * tot / day:.0f}% del giorno (> 40%)')
    if b_start is not None and M and not story_mode:
        cover = [s for t0, t1, s in SOSTA_T if t0 <= b_start <= t1]
        if not cover: warn(f'nessuna sosta copre il cambio di traccia a {fmt_t(b_start)}')

    # ---------- testo e grafico ----------
    lines = [f'{name}: regia automatica (kit/regia_kit.py)',
             (f"Camera drone: {len(stays) - 1} tappe in hover ({drone_info['hover_s']} s) e voli ({drone_info['flight_s']} s), anni {drone_info['year_rate']}/s fra le voci, nessuno stacco; " + ', '.join(f'{k} {v}' for k, v in drone_info['stats'].items()) if drone else ''),
             f'Durata {int(DUR // 60)}:{DUR % 60:04.1f}  fotogrammi {int(round(DUR * FPS))}  inquadrature {len(SHOTS)}  stacco medio ogni {DUR / len(SHOTS):.1f} s',
             f"Musica: {M['name'] if M else '-'}  b_start {b_start}  notte {night_t}", '', 'ANCORE (video -> anno):']
    for t, y in FIXED:
        lab = next((f'{r_}: {l_}' for t_, y_, r_, l_ in anchor_log if abs(t_ - t) < 1e-6 and abs(y_ - y) < 1e-6), '')
        lines.append(f'  {fmt_t(t):>7}  {y:8.2f}  {lab}')
    lines += ['', 'SOSTE (video -> anni):']
    for t0, t1, s in SOSTA_T:
        lines.append(f"  {fmt_t(t0)}-{fmt_t(t1)}  {s['y0']:.1f}->{s['y1']:.1f}  {s['caption']}  [forza {s['_force']:.1f}"
                     f"{', ' + s.get('fx') if s.get('fx') else ''}]")
    evs = (story.get('montaggio', {}) or {}).get('events', [])
    if evs:
        lines += ['', 'EVENTI (didascalie):']
        T_ = np.array([a for a, _ in YEARS]); Y_ = np.array([b for _, b in YEARS])
        for e in evs:
            ok = np.where((T_ >= title_t) & (Y_ >= e['y']))[0]
            lines.append(f"  {fmt_t(T_[ok[0]]) if len(ok) else '  --  '}  {e['y']}  {e.get('title', '')}")
    lines += ['', 'ANNO OGNI 30 s:'] + [f'  {int(t // 60)}:{int(t % 60):02d}  {year_at(t):7.1f}  ({abs(rate[min(len(rate) - 1, int(t * 4))]):.2f} anni/s)'
                                       for t in range(0, int(DUR), 30)]
    fr = np.abs(rate[free]) if free.any() else np.array([0.0])
    lines += ['', f'Velocita fuori dalle soste: mediana {np.median(fr):.2f} anni/s, max {fr.max():.1f} anni/s',
              f'Soste: {len(SOSTA_T)}, {tot:.0f} s ({100 * tot / max(1, day):.0f}% del giorno)']
    lines += ['', 'AVVISI:'] + ([f'  - {w}' for w in warnings] or ['  nessuno'])
    out = {'sched': sched, 'warnings': warnings, 'soste_t': SOSTA_T, 'fixed': FIXED, 'anchors': anchor_log,
           'year_at': year_at, 'text': '\n'.join(lines), 'shots': SHOTS}
    if not write: return out
    out_dir = out_dir or ROOT
    regia_dir = regia_dir or (out_dir if out_dir != ROOT else os.path.join(ROOT, 'cities', slug))
    os.makedirs(out_dir, exist_ok=True); os.makedirs(regia_dir, exist_ok=True)
    json.dump(sched, open(os.path.join(out_dir, f'schedule_{slug}.json'), 'w'))
    if night:
        json.dump(dict(sched, years=[[0, 2026], [DUR, 2026]]), open(os.path.join(out_dir, f'schedule_{slug}_night.json'), 'w'))
    open(os.path.join(regia_dir, 'regia.txt'), 'w').write(out['text'] + '\n')
    if not quiet: print(out['text'])
    try:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 7.5), dpi=90, sharex=True)
        ax1.plot(ts / 60, yv, color='#1f6f8b', lw=2); ax1.set_ylabel('anno'); ax1.grid(alpha=0.3)
        ax2.plot(ts / 60, np.clip(abs(rate), 0, rmax * 1.5), color='#c0392b', lw=1.5); ax2.set_ylabel('anni al secondo')
        ax2.set_xlabel('minuti di video'); ax2.grid(alpha=0.3)
        ax2.axhline(rmax, color='grey', ls='--', lw=0.8); ax2.axhline(rmin, color='grey', ls='--', lw=0.8)
        span = max(1.0, 2026 - y_start)
        for t0, t1, s in SOSTA_T:
            for ax in (ax1, ax2): ax.axvspan(t0 / 60, t1 / 60, color='#f39c12' if s['_dis'] else '#27ae60', alpha=0.25)
            ax1.text(t0 / 60, year_at(t0) + span * 0.02, s['caption'].split('(')[0][:22], fontsize=7, rotation=60)
        if M:
            for sl in slots:
                ax2.axvline(sl['t'] / 60, color='#8e44ad', lw=0.6, ls=':')
                ax2.text(sl['t'] / 60, rmax * 1.3, sl['role'], fontsize=7, color='#8e44ad', rotation=90, va='top')
        for ax in (ax1, ax2):
            if b_start is not None: ax.axvline(b_start / 60, color='purple', lw=1)
            if night: ax.axvspan(night_t / 60, DUR / 60, color='#2c3e50', alpha=0.2)
        for t, y in FIXED[2:]: ax1.plot([t / 60], [y], 'o', color='#8e44ad', ms=4)
        ax1.set_title(f'{name}: anni nel video (verde = soste, arancio = catastrofi, viola = cambio traccia, punti = ancore)')
        plt.tight_layout(); plt.savefig(os.path.join(regia_dir, 'regia.png')); plt.close(fig)
    except Exception as e:
        warn(f'grafico non fatto: {e}')
    return out


def hero_shots(sched, D, HR):
    """regia.orbit.hero [{target, titles, d, h, sweep, blend, city:[x,y]}]: durante i cartelli/soste `titles` la camera sta oltre il monumento
    (lato opposto alla citta'), a distanza d (carrellata 1,25d -> 0,85d) e quota h sopra di esso, girando di `sweep` gradi; lo sguardo sta a meta'
    fra monumento e citta' (orizzonte e inclinazione), cosi' entrambi restano in campo. Il punto guardato e' portato alla quota della citta'
    (stessa direzione), perche' view_gate proietta gli edifici sul piano del bersaglio."""
    cam = sched['cam']; W = [(c['t_in'], c['t_out'], c['title']) for c in sched.get('cards', [])] + [(s[0], s[1], s[4]) for s in sched['soste']]
    ss = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1.0, max(0.0, u)))
    out = [[k[0], list(k[1]), list(k[2])] + list(k[3:]) for k in cam]
    for h in HR:
        L = D.lmc(h['target']); wins = sorted((a, b) for a, b, n in W if n in h['titles'])
        if L is None or not wins: raise SystemExit(f"regia.orbit.hero: bersaglio o titoli non trovati ({h['target']})")
        a, b = wins[0][0], max(w[1] for w in wins) + float(h.get('tail', 0.0)); IN = float(h.get('blend', 4.0))   # tail opt-in: resta un attimo in piu'
        C = h.get('city', [-250.0, 150.0]); az = math.atan2(L['y'] - C[1], L['x'] - C[0])
        zm = D.zdem(L['x'], L['y']) + L['h'] * 0.5; zc = D.zdem(*C) + 10.0; sw = math.radians(float(h.get('sweep', 40.0)))
        for k in out:
            u = ss((k[0] - (a - IN)) / IN) * (1.0 - ss((k[0] - b) / float(h.get('blend_out', IN))))
            if u <= 0: continue
            w = min(1.0, max(0.0, (k[0] - a) / max(b - a, 1e-9))); an = az - sw / 2 + sw * w; d = h.get('d', 1000.0) * (1.25 - 0.4 * w)
            p = [L['x'] + d * math.cos(an), L['y'] + d * math.sin(an), zm + h.get('h', 300.0)]
            dm = math.hypot(L['x'] - p[0], L['y'] - p[1]); dc = math.hypot(C[0] - p[0], C[1] - p[1])
            hm = math.atan2(L['y'] - p[1], L['x'] - p[0]); hc = math.atan2(C[1] - p[1], C[0] - p[0])
            yaw = hm + 0.5 * math.atan2(math.sin(hc - hm), math.cos(hc - hm))
            pitch = 0.5 * (math.atan2(p[2] - zm, dm) + math.atan2(p[2] - zc, dc))   # sotto l'orizzonte
            r = (p[2] - zc) / math.tan(pitch); tg = [p[0] + r * math.cos(yaw), p[1] + r * math.sin(yaw), zc]
            if 'cam' in h:   # opt-in (Genova): punto di vista esplicito [x,y,z] verso look [x,y] (citta' davanti, forte sul crinale dietro); gira di sweep attorno a look
                lx, ly = h['look']; an = math.atan2(h['cam'][1] - ly, h['cam'][0] - lx) - sw / 2 + sw * w; d = math.hypot(h['cam'][0] - lx, h['cam'][1] - ly)
                p = [lx + d * math.cos(an), ly + d * math.sin(an), h['cam'][2]]; tg = [lx, ly, zc]
                if 'pivot' in h:   # opt-in: camera e sguardo girano attorno al monumento (resta fermo nell'inquadratura)
                    ox, oy = h['pivot']; ca, sa = math.cos(-sw / 2 + sw * w), math.sin(-sw / 2 + sw * w)
                    rot = lambda q, z: [ox + (q[0] - ox) * ca - (q[1] - oy) * sa, oy + (q[0] - ox) * sa + (q[1] - oy) * ca, z]
                    p, tg = rot(h['cam'], h['cam'][2]), rot((lx, ly), zc)
            k[1] = [round(q + (p_ - q) * u, 1) for q, p_ in zip(k[1], p)]
            if 'mm' in h: k[3] = round(k[3] + (float(h['mm']) - k[3]) * u, 2)   # opt-in (Genova): focale lunga nell'inquadratura (avvicina la citta' lontana dietro il forte)
            k[1][2] = round(k[1][2] + float(h.get('lift', 0.0)) * 4.0 * u * (1.0 - u), 1)   # opt-in: la camera sale a meta' raccordo (niente inquadratura di solo mare)
            ut = u ** float(h.get('tg_pow_out', h.get('tg_pow', 1.0)) if k[0] > b else h.get('tg_pow', 1.0))   # opt-in: nel raccordo lo sguardo resta sulla citta' piu' a lungo (niente inquadratura di solo mare)
            k[2] = [round(q + (t_ - q) * ut, 1) for q, t_ in zip(k[2], tg)]
    return out


def horizon_shots(sched, D, HZ):
    """regia.orbit.horizon {from_year, mm, pitch, el_city, az:[a,b] gradi (0 = nord, lato da cui si guarda), period s, ramp s,
    c_path [[anno,x,y]], h_path [[anno, distanza_m]]}: fuori dagli zoom sulle soste (zoom_t) e dal recap la camera guarda la citta'
    da lato mare, bassa (el_city gradi sul centro) con lo sguardo a `pitch` gradi: orizzonte e cielo in campo, citta' nella meta' bassa.
    Il punto guardato e' sul piano della citta' (view_gate)."""
    cam = sched['cam']; year = year_at_schedule(sched); ss = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1.0, max(0.0, u)))
    cp = HZ['c_path']; hp = HZ['h_path']; ramp = float(HZ.get('ramp', 3.5)); P = math.radians(float(HZ.get('pitch', 11.0)))
    el = math.radians(float(HZ.get('el_city', 18.0))); a0, a1 = HZ.get('az', [110.0, 190.0]); per = float(HZ.get('period', 100.0))
    Z = [(z[0], z[1]) for z in sched.get('zoom_t', [])]; rc = (sched.get('end_plan') or {}).get('recap'); fy = float(HZ.get('from_year', -1e9))
    base = lambda y: (float(np.interp(y, [p[0] for p in cp], [p[1] for p in cp])), float(np.interp(y, [p[0] for p in cp], [p[2] for p in cp])),
                      float(np.interp(y, [p[0] for p in hp], [p[1] for p in hp])))
    tt = np.arange(0.0, sched['duration'] + 0.5, 0.5); S = np.array([base(year(t)) for t in tt])
    k = np.ones(13) / 13.0; S = np.column_stack([np.convolve(np.pad(S[:, i], 6, mode='edge'), k, 'valid') for i in range(3)])   # anni a scatti: centro e distanza morbidi
    t_fy = next((float(t) for t in tt if year(t) >= fy), sched['duration'])
    out = []
    for key in cam:
        t = key[0]; w = ss((t - t_fy) / ramp)
        for a, b in Z: w *= 1.0 - ss((t - (a - ramp)) / ramp) * (1.0 - ss((t - b) / ramp))
        if rc: w *= 1.0 - ss((t - (rc[0] - ramp)) / ramp)
        if w <= 0: out.append(list(key)); continue
        cx, cy, h = (float(np.interp(t, tt, S[:, i])) for i in range(3))
        az = math.radians((a0 + a1) / 2.0 + (a1 - a0) / 2.0 * (2 / math.pi) * math.asin(0.97 * math.sin(2 * math.pi * t / per)))   # oscillazione a velocita' quasi costante (mai ferma)
        zc = D.zdem(cx, cy) + 10.0
        h *= 1.0 + float(HZ.get('breath', -0.45)) * math.cos(2 * math.pi * t / per)   # in quadratura col giro: quando l'oscillazione si inverte la camera avanza o arretra
        px, py = cx + h * math.sin(az), cy + h * math.cos(az); pz = zc + h * math.tan(el)
        for i in range(10):   # mai dentro il rilievo e linea di vista libera fino al centro
            u = i / 10.0; g = D.zdem(px + (cx - px) * u, py + (cy - py) * u) + (120.0 if i == 0 else 40.0)
            if u < 0.9: pz = max(pz, (g - zc * u) / (1.0 - u))
        Pt = min(math.radians(float(HZ.get('pitch_max', 16.0))), max(P, math.atan2(pz - zc, h) - math.radians(float(HZ.get('below', 4.0)))))   # camera alzata dal rilievo: lo sguardo scende, la citta' resta a centro-basso
        r = (pz - zc) / math.tan(Pt); tg = [px - r * math.sin(az), py - r * math.cos(az), zc]
        pos = [round(q + (n - q) * w, 1) for q, n in zip(key[1], (px, py, pz))]
        look = [round(q + (n - q) * w, 1) for q, n in zip(key[2], tg)]
        mm = key[3] if len(key) > 3 else 35.0
        out.append([t, pos, look, round(mm + (float(HZ.get('mm', 30.0)) - mm) * w, 2)])
    return out


def year_at_schedule(sched):
    """year_at(t) dallo schedule (interpolazione lineare, come build_render)."""
    Y = np.array(sched['years'], float)
    return lambda t: float(np.interp(t, Y[:, 0], Y[:, 1]))


def main(argv):
    if not argv: print(__doc__); return 1
    opts = {}; pos = []
    i = 0
    while i < len(argv):
        if argv[i].startswith('--'): opts[argv[i][2:]] = argv[i + 1]; i += 2
        else: pos.append(argv[i]); i += 1
    r = run(pos[0], data_dir=opts.get('data'), out_dir=opts.get('out'), regia_dir=opts.get('regia-dir'), music=opts.get('music'))
    print(f"\n{len(r['warnings'])} avvisi")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
