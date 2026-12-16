"""kit gate, controllo "monumenti su acqua" (16/12/2026, dopo Marsiglia: Fort Saint-Jean sul mare).

Per ogni monumento della story che il kit mette in scena con un modello (DATA/landmarks.json) e per ogni anno di campionamento in cui
esiste, misura quanti m2 (e che %) della sua impronta (+ margine 2 m) cadono su ACQUA dell'anno. L'acqua e' il complemento della terra
che usa build_render.py: land.json chiusa con city.land_close, MENO i poligoni di landphases.json e reclaim.json, PIU' i landphases attivi
nell'anno (from <= y < to, +1,5 m) e i reclaim gia' nati. Le basi rocciose gia' presenti (history.water c=rock, es. 'Fort Saint-Jean rock base')
sono landphases e quindi contano come terra.
Soglie: FAIL se > 5% dell'impronta o > 150 m2 su acqua; WARN da 1% a 5%; altrimenti PASS.
Esclusi: ponti (kind bridge*), mura (non sono monumenti con sagoma), parti piscina/acqua del modello, monumenti con "water_ok": true nella story
(per moli o strutture volutamente sull'acqua: va motivato).

Uso:  python -m kit gate <slug> --water-only [--data DIR] [--pod-data]     (solo questo controllo, nessuno schedule necessario)
      python -m kit.monument_water <slug> [--data DIR] [--pod-data] [--out DIR]
--pod-data: ricostruisce i dati come sul pod (gunzip di data_<slug>_src + hist_<slug>.py + restore_after_build.sh) e misura quelli:
e' l'unico modo di misurare in un clone pulito (data_<slug>/ non e' nel repo). Senza opzioni usa data_<slug>/ se esiste, altrimenti --pod-data.
Il gate completo (kit gate <slug>) lo esegue sempre e aggiunge la tabella al DOSSIER; FAIL = exit 1 = niente GO.
"""
import csv, gzip, json, os, shutil, subprocess, sys, tempfile

from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union

from . import geo, qa

PASS, WARN, FAIL = qa.PASS, qa.WARN, qa.FAIL
MARGIN = 2.0          # m attorno all'impronta
FAIL_PCT, FAIL_M2, WARN_PCT = 5.0, 150.0, 1.0
GRID_STEP = 50        # anni: griglia di campionamento oltre agli anni di nascita/fine parti e dei landphases
CLIP = 1500.0         # m attorno ai monumenti: la terra si ritaglia (la chiusura land_close e' locale)
NOT_MODELS = ('bridge',)
WATER_COLS = {'#4aa3c4', '#2f6fb3', '#7fb2d0', '#5f93b5'}   # parti-piscina/fontana del modello (colore acqua del preset)


def _ring_poly(r):
    return (Polygon(r['ext'], r.get('holes', [])) if isinstance(r, dict) else Polygon(r)).buffer(0)


def part_footprint(p):
    """Impronta 2D di una parte di landmarks.json (come landmarks_kit.part_shape, in piu' dome/cyl con raggio)."""
    t = p.get('t')
    if p.get('r'): return Polygon(p['r']).buffer(0)
    if t in ('cyl', 'dome'): return Point(p['cx'], p['cy']).buffer(p['rad'], 8)
    if t == 'cone': return Point(p['cx'], p['cy']).buffer(max(p['r0'], p['r1']), 8)
    if t == 'helix': return Point(p['cx'], p['cy']).buffer(max(p['r0'], p['r1']) + p.get('w', 0), 8)
    if t == 'beam':
        a, b = p['p0'][:2], p['p1'][:2]
        return LineString([a, b]).buffer(max(p.get('w', 0.4) / 2, 0.2), cap_style=2) if a != b else Point(a).buffer(p.get('w', 0.4) / 2)
    return None


class Land:
    """Terra dell'anno come la costruisce build_render (land.json chiusa, landphases, reclaim), ritagliata attorno ai monumenti."""

    def __init__(self, D, land_close, clip):
        j = lambda n, d: json.load(open(os.path.join(D, n))) if os.path.exists(os.path.join(D, n)) else d
        raw = j('land.json', [])
        self.ok = bool(raw)
        cb = clip.buffer(max(land_close * 4, 200))
        polys = [q for q in (_ring_poly(r).intersection(cb) for r in raw if len(r) >= 1) if not q.is_empty]
        lg = unary_union(polys).buffer(land_close, join_style=2).buffer(-land_close, join_style=2) if polys else Polygon()
        self.lg_full = lg
        self.PH = [(Polygon(p['r']).buffer(0), p.get('from', -9e9), p.get('to', 9e9), p) for p in j('landphases.json', [])]
        self.RC = [(Polygon(r['r']).buffer(0), r['y']) for r in j('reclaim.json', [])]
        cut = [g for g, *_ in self.PH] + [g for g, _ in self.RC]
        self.base = lg.difference(unary_union(cut)) if cut else lg
        self._rc = [(lg.intersection(g), y) for g, y in self.RC]
        self._cache = {}

    def at(self, Y):
        key = (tuple(i for i, (_, a, b, _) in enumerate(self.PH) if a <= Y < b), tuple(i for i, (_, y) in enumerate(self._rc) if y <= Y))
        if key not in self._cache:
            parts = [self.base] + [self.PH[i][0].buffer(1.5, join_style=2) for i in key[0]] + [self._rc[i][0] for i in key[1]]
            self._cache[key] = unary_union(parts)
        return self._cache[key]

    def years(self):
        ys = {a for _, a, b, _ in self.PH if abs(a) < 1e5} | {b for _, a, b, _ in self.PH if abs(b) < 1e5} | {y for _, y in self.RC}
        return ys


def _models(story, LM):
    """nome monumento -> parti di modello (esclusi ponti, mura, water_ok)."""
    skip = set(); names = []
    for lm in story.get('landmarks') or []:
        n = lm.get('name')
        if not n: continue
        if lm.get('water_ok') or str(lm.get('kind', '')).startswith(NOT_MODELS): skip.add(n)
        else: names.append(n)
    out = {n: [p for p in LM.get('parts', []) if p.get('name') == n and p.get('c') not in WATER_COLS] for n in names}
    return {n: ps for n, ps in out.items() if ps}, skip


def measure(story, D, city_json=None, years=None):
    """-> (rows, info). rows = [{landmark, year, fp_m2, water_m2, pct, status}] (un anno di campionamento per riga)."""
    LMp = os.path.join(D, 'landmarks.json')
    if not os.path.exists(LMp): return [], {'error': 'landmarks.json missing in ' + D}
    LM = json.load(open(LMp))
    models, skipped = _models(story, LM)
    if not models: return [], {'error': 'no landmark models', 'skipped': sorted(skipped)}
    cj = city_json or {}
    cjp = os.path.join(geo.ROOT, f"city_{story['city'].get('slug')}.json")
    if not cj and os.path.exists(cjp): cj = json.load(open(cjp))
    lc = float(cj.get('land_close', 45))
    shapes = {n: [(p, part_footprint(p)) for p in ps] for n, ps in models.items()}
    allfp = unary_union([s for v in shapes.values() for _, s in v if s is not None and not s.is_empty])
    land = Land(D, lc, box(*allfp.buffer(CLIP).bounds))
    if not land.ok: return [], {'error': 'land.json missing/empty in ' + D}
    rows = []
    for n, plist in shapes.items():
        ys0 = [p['y'] for p, _ in plist]; ysd = [p['d'] for p, _ in plist if p.get('d') is not None]
        y0 = min(ys0); y1 = max(ysd) if ysd and len(ysd) == len(plist) else None
        end = float(story['city'].get('end_year', 2026))
        cand = set(ys0) | {d - 0.01 for d in ysd} | {y for y in land.years() if y0 <= y <= (y1 or end)} | {y + 0.01 for y in land.years() if y0 <= y <= (y1 or end)}
        cand |= {float(g) for g in range((int(y0) // GRID_STEP + 1) * GRID_STEP, int(y1 or end) + 1, GRID_STEP)} | {float(y1 - 0.01) if y1 else end}
        if years: cand = set(years) | set(ys0)
        for Y in sorted(c for c in cand if y0 <= c < (y1 or 1e9)):
            alive = [s for p, s in plist if p['y'] <= Y and (p.get('d') is None or p['d'] > Y) and s is not None and not s.is_empty]
            if not alive: continue
            fp = unary_union(alive).buffer(MARGIN)
            w = fp.difference(land.at(Y))
            wa = float(w.area); fa = float(fp.area); pct = 100.0 * wa / fa if fa else 0.0
            st = FAIL if (pct > FAIL_PCT or wa > FAIL_M2) else WARN if pct >= WARN_PCT else PASS
            rows.append({'landmark': n, 'year': round(float(Y), 2), 'fp_m2': round(fa), 'water_m2': round(wa), 'pct': round(pct, 1), 'status': st})
    return rows, {'skipped': sorted(skipped), 'models': len(models), 'margin': MARGIN, 'land_close': lc}


def summarize(rows):
    """-> (stato, riga di dettaglio) per Report.add."""
    f = [r for r in rows if r['status'] == FAIL]; w = [r for r in rows if r['status'] == WARN]
    names = lambda L: sorted({r['landmark'] for r in L})
    if f:
        worst = {}
        for r in f:
            if r['landmark'] not in worst or r['water_m2'] > worst[r['landmark']]['water_m2']: worst[r['landmark']] = r
        return FAIL, '; '.join(f"{n}: {r['water_m2']} m2 ({r['pct']}%) at {r['year']:g}" for n, r in worst.items()) + f' (limit {FAIL_PCT:g}% or {FAIL_M2:g} m2)'
    if w: return WARN, f"{len(w)} sample(s) at {WARN_PCT:g}-{FAIL_PCT:g}%: " + ', '.join(names(w))
    return PASS, f"0 FAIL over {len(rows)} landmark-year samples ({len({r['landmark'] for r in rows})} landmarks, max {max([r['water_m2'] for r in rows] or [0])} m2)"


def table_md(rows, full=False):
    """Tabella markdown: righe consecutive identiche (stessi m2) di un monumento sono unite in un intervallo di anni.
    Solo righe con acqua > 0 (tutte con full), piu' un conteggio dei campioni a 0 m2."""
    sel = [r for r in rows if full or r['water_m2'] > 0]
    grp = []
    for r in sel:
        g = grp[-1] if grp else None
        if g and g['landmark'] == r['landmark'] and (g['fp_m2'], g['water_m2'], g['status']) == (r['fp_m2'], r['water_m2'], r['status']): g['y1'] = r['year']; g['n'] += 1
        else: grp.append(dict(r, y0=r['year'], y1=r['year'], n=1))
    out = ['| landmark | year | footprint m2 | on water m2 | % | status |', '|---|---|---|---|---|---|']
    out += [f"| {g['landmark']} | {g['y0']:g}" + (f"-{g['y1']:g} ({g['n']} samples)" if g['n'] > 1 else '') + f" | {g['fp_m2']} | {g['water_m2']} | {g['pct']} | {g['status']} |" for g in grp]
    if not sel: out.append('| (none) | | | 0 | 0 | PASS |')
    zero = len(rows) - len(sel)
    if zero: out.append(f'\n{zero} further landmark-year samples at 0 m2 on water (full list in monument_water.csv).')
    return out


def pod_data(slug, root=None, keep=None):
    """Ricostruisce i dati come sul pod in una cartella (gunzip di data_<slug>_src + hist_<slug>.py + restore_after_build.sh). Ritorna la cartella."""
    root = root or geo.ROOT; src = os.path.join(root, f'data_{slug}_src')
    if not os.path.isdir(src): raise RuntimeError(f'data_{slug}_src missing: no data to measure')
    pd = keep or tempfile.mkdtemp(prefix=f'mw_{slug}_'); os.makedirs(pd, exist_ok=True)
    for g in sorted(os.listdir(src)):
        if g.endswith('.gz'):
            with gzip.open(os.path.join(src, g), 'rb') as i, open(os.path.join(pd, g[:-3]), 'wb') as o: shutil.copyfileobj(i, o)
        elif g.endswith('.json') and not os.path.exists(os.path.join(pd, g)): shutil.copy(os.path.join(src, g), os.path.join(pd, g))
    stub = os.path.join(root, f'hist_{slug}.py')
    if os.path.exists(stub):
        r = subprocess.run([sys.executable, stub, pd], cwd=root, capture_output=True, text=True)
        if r.returncode: print('[monument_water] hist step failed:', (r.stderr or r.stdout)[-300:], file=sys.stderr)
        rs = os.path.join(root, 'cities', slug, 'qa', 'fix', 'restore_after_build.sh')
        if not r.returncode and os.path.exists(rs) and 'YB_DATA' in open(rs).read():
            subprocess.run(['sh', rs], cwd=root, capture_output=True, text=True, env=dict(os.environ, PY=sys.executable, YB_DATA=pd))
    return pd


def write_outputs(rows, out):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'monument_water.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['landmark', 'year', 'fp_m2', 'water_m2', 'pct', 'status']); w.writeheader(); [w.writerow(r) for r in rows]


def run(slug, data=None, out=None, use_pod=False, story=None):
    """Esegue il controllo su una citta'. Ritorna (stato, dettaglio, rows, info)."""
    story = story or geo.load_story(slug); slug = story['city'].get('slug') or slug
    D = data
    tmp = None
    if D is None:
        d0 = geo.data_dir(story)
        if use_pod or not os.path.isdir(d0): D = tmp = pod_data(slug)
        else: D = d0
    try:
        rows, info = measure(story, D)
    finally:
        if tmp: shutil.rmtree(tmp, ignore_errors=True)
    if info.get('error'): return WARN, 'not measured: ' + info['error'], rows, info
    st, det = summarize(rows)
    if out: write_outputs(rows, out)
    return st, det, rows, info


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if not a or a[0].startswith('-'): print(__doc__); return 2
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    slug = a[0]
    st, det, rows, info = run(slug, data=opt('--data'), out=opt('--out'), use_pod='--pod-data' in a)
    print(f'[monument_water] {slug}: {st} - {det}')
    for l in table_md(rows): print(l)
    return 1 if st == FAIL else 0


if __name__ == '__main__':
    sys.exit(main())
