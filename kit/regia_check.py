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
HUMAN_KINDS = ('people', 'food', 'legend', 'sport', 'saying', 'tradition')


def story_first_checks(story, sc, first=5.0, gap=10.0, chapters=4, human=1 / 3):
    """Gate del preset story_first: titolo che racconta, primo cartello subito, nessun vuoto, capitoli, recap, storie di persone."""
    err = []; MO = story.get('montaggio', {}) or {}; title = story['city'].get('title', '')
    if title.upper().startswith('EVOLUTION OF'): err.append(f'titolo generico ("{title}"): serve una promessa sulla citta\'')
    act = sorted([(c['t_in'], c['t_out']) for c in sc.get('cards', [])] + [(x[0], x[1]) for x in sc.get('soste', [])])
    if not act or act[0][0] > first: err.append(f'primo cartello oltre {first:g} s: il primo di montaggio.cards deve avere y = start_year')
    plan = sc.get('end_plan') or {}; end = (plan.get('recap') or plan.get('cta') or [sc['duration']])[0]
    cur = act[0][1] if act else 0.0
    for a, b in act[1:] + [(end, end)]:
        if a - cur > gap: err.append(f'vuoto {cur:.0f}-{a:.0f} s')
        cur = max(cur, b)
    cards = MO.get('cards') or []
    n = len(MO.get('chapters') or []) + sum(1 for c in cards if c.get('chapter'))
    if n < chapters: err.append(f'capitoli {n} < {chapters}')
    h = sum(1 for c in cards if c.get('kind') in HUMAN_KINDS)
    if h < human * len(cards): err.append(f'storie di persone/cibo/leggende/sport {h}/{len(cards)}: serve almeno un terzo (campo "kind")')
    if not plan.get('recap'): err.append('recap finale assente')
    return err


if __name__ == '__main__':
    argv = sys.argv[1:]; SF = None
    if '--schedule' in argv: i = argv.index('--schedule'); SF = argv[i + 1]; argv = argv[:i] + argv[i + 2:]   # opt-in: lo schedule che va davvero sul pod (es. cities/<slug>/orbit/long/schedule_long.json)
    for slug in [a for a in argv if not a.startswith('--')]:
        sc = json.load(open(SF or f'schedule_{slug}.json')); g, m = check(sc, hover_ok=2.0 if '--aware' in sys.argv else 0.0, path='--aware' in sys.argv)
        from kit.geo import load_story
        st = load_story(slug)
        if (st.get('regia') or {}).get('preset') == 'story_first':
            E = story_first_checks(st, sc)
            print(f"{slug}: story_first {'OK' if not E else 'ROSSO: ' + '; '.join(E)}")
            if E: sys.exit(1)
        print(f"{slug}: tempo morto >10 s: {len(g)} " + ', '.join(f"{a:.0f}-{b:.0f}" for a, b in g))
        print(f"{slug}: camera ferma >8 s con anno +10: {len(m)} " + ', '.join(f"{a:.0f}-{b:.0f}s (+{y:.0f}a)" for a, b, y in m))
