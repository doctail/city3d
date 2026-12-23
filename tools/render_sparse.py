#!/usr/bin/env python3
"""Render rado + ricostruzione (14/12/2026): si renderizza solo una parte dei fotogrammi e gli altri si ricostruiscono con
ffmpeg minterpolate (movimento compensato). Misure (CPU, 540x960): orbita lenta 31-35 dB a 1 su 4, zoom 17 dB (NO), Short a 4 gradi/s 29 dB (NO).
Vedi cities/nyc/orbit/RISPARMIO_RENDER.md.

  plan   schedule.json piano.json [--step 4] [--full 0:20 590:700] [--zoom-pad 3]
         -> piano.json con 'render' (fotogrammi da renderizzare) e il comando --only per build_render
  fill   piano.json cartella_render cartella_finale [--jobs 4]
         -> cartella_finale con TUTTI i fotogrammi (renderizzati copiati, gli altri ricostruiti), stessi nomi (4 o 5 cifre)
  only   piano.json  -> stampa la lista per `build_render.py ... --only $(python3 tools/render_sparse.py only piano.json)`
Zoom = intervalli [lm_year.t0 - pad, lm_year.t0] e [lm_year.t1, lm_year.t1 + pad] dello schedule (camera che entra/esce dal monumento): sempre completi.
"""
import json, os, shutil, subprocess, sys, tempfile


def link(src, dst):
    """collegamento a basso costo: symlink, poi hardlink, poi copia (Windows senza privilegi: niente symlink)"""
    for fn in (os.symlink, os.link):
        try: return fn(src, dst)
        except OSError: pass
    shutil.copyfile(src, dst)
from concurrent.futures import ThreadPoolExecutor

FPS = 24


def parse_ranges(vals):
    out = []
    for v in vals:
        a, b = v.split(':'); out.append((float(a), float(b)))
    return out


def plan(sched_path, out_path, step=4, full=None, pad=3.0, fps=FPS):
    s = json.load(open(sched_path)); n = int(round(s['duration'] * fps))
    full_r = list(full or [(0.0, 20.0)])
    for a, b, *_ in s.get('lm_year', []):
        full_r += [(a - pad, a), (b, b + pad)]
    for a, b, *_ in s.get('zoom_t', []):   # zoom su monumento senza fasi proprie (es. Marsiglia): ingresso e uscita sempre completi
        full_r += [(a, a + pad), (b - pad, b)]
    need = set()
    for a, b in full_r:
        for f in range(max(1, int(a * fps)), min(n, int(b * fps) + 1) + 1): need.add(f)
    render = set(need)
    for f in range(1, n + 1):
        if (f - 1) % step == 0: render.add(f)
    render.add(n)
    P = {'f0': 1, 'n': n, 'step': step, 'nw': 5 if n > 9999 else 4, 'render': sorted(render),
         'quota': round(len(render) / n, 3)}
    json.dump(P, open(out_path, 'w'))
    print(f"fotogrammi {n}, da renderizzare {len(render)} ({100 * len(render) / n:.0f}%), step {step}")
    return P


def chunks(P):
    """Tratti consecutivi di fotogrammi ricostruiti: (a, b) con a e b renderizzati e nulla in mezzo."""
    R = P['render']; out = []
    for a, b in zip(R, R[1:]):
        if b - a > 1: out.append((a, b))
    return out


def fill(plan_path, src, dst, jobs=4):
    P = json.load(open(plan_path)); nw = P['nw']; R = P['render']; os.makedirs(dst, exist_ok=True)
    name = lambda f: os.path.join(src, f'{f:0{nw}d}.jpg')
    miss = [f for f in R if not os.path.exists(name(f))]
    if miss: raise SystemExit(f'mancano {len(miss)} fotogrammi renderizzati (primo: {miss[0]}) in {src}')
    for f in R: shutil.copy(name(f), os.path.join(dst, f'{f:0{nw}d}.jpg'))
    # piano con 'intervals' (fortfix, 16 dic): solo dentro ogni intervallo; tra gli intervalli NON si ricostruisce nulla
    groups = [[f for f in R if a <= f <= b] for a, b in P['intervals']] if P.get('intervals') else [R]
    blocks = []
    for G in groups:
        if not G: continue
        cur = [G[0]]
        for f in G[1:]:
            if len(cur) >= 2 and f - cur[-1] != cur[-1] - cur[-2]:
                blocks.append(cur); cur = [cur[-1], f] if f - cur[-1] > 1 else [f]
            else: cur.append(f)
        blocks.append(cur)
    blocks = [b for b in blocks if len(b) >= 2 and b[1] - b[0] > 1]
    weak = []
    def work(b):
        if all(os.path.exists(os.path.join(dst, f'{f:0{nw}d}.jpg')) for f in range(b[0], b[-1] + 1)): return len(b)   # gia' fatto: si riprende
        gap = b[1] - b[0]; fps_in = FPS / gap
        with tempfile.TemporaryDirectory() as t:
            for k, f in enumerate(b): link(os.path.abspath(name(f)), os.path.join(t, f'{k:05d}.jpg'))
            link(os.path.abspath(name(b[-1])), os.path.join(t, f'{len(b):05d}.jpg'))   # copia dell'ultimo: l'uscita arriva fino a b[-1]
            o = os.path.join(t, 'o'); os.makedirs(o)
            # 23 dic (Valencia su Windows): minterpolate puo' andare in crash (0xC0000005). Due tentativi, poi dissolvenza semplice solo su quel tratto.
            mci = f'minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1'; blend = f'minterpolate=fps={FPS}:mi_mode=blend'
            for n_try, vf in enumerate((mci, mci, blend, f'fps={FPS}')):
                for old in os.listdir(o): os.remove(os.path.join(o, old))
                r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', f'{fps_in:g}', '-i', os.path.join(t, '%05d.jpg'),
                                    '-vf', vf, '-q:v', '2', os.path.join(o, '%05d.jpg')])
                if r.returncode == 0 and os.listdir(o): break
                print(f'tratto {b[0]}-{b[-1]}: ffmpeg fallito ({r.returncode}), tentativo {n_try + 1}', flush=True)
            else: raise SystemExit(f'ERRORE: tratto {b[0]}-{b[-1]} non ricostruito')
            if n_try >= 2: weak.append((b[0], b[-1]))
            outs = sorted(os.listdir(o)); span = b[-1] - b[0]
            for j in range(span + 1):
                f = b[0] + j
                if f in set(b): continue
                src_f = os.path.join(o, outs[j] if j < len(outs) else outs[-1])
                shutil.copy(src_f, os.path.join(dst, f'{f:0{nw}d}.jpg'))
        return len(b)
    with ThreadPoolExecutor(jobs) as ex: list(ex.map(work, blocks))
    tot = len([x for x in os.listdir(dst) if x.endswith('.jpg')])
    if weak: print(f'tratti senza compensazione del movimento: {len(weak)} {sorted(weak)}')
    print(f"finale: {tot}/{P['n']} fotogrammi in {dst}"); return tot


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(1)
    if a[0] == 'plan':
        step = int(a[a.index('--step') + 1]) if '--step' in a else 4
        pad = float(a[a.index('--zoom-pad') + 1]) if '--zoom-pad' in a else 3.0
        full = parse_ranges(a[a.index('--full') + 1:]) if '--full' in a else None
        if full: full = [r for r in full]
        plan(a[1], a[2], step, full, pad)
    elif a[0] == 'subset':   # subset piano.json out.json lo hi -> solo i fotogrammi renderizzati tra lo e hi (inclusi); aggiunge gli estremi
        P = json.load(open(a[1])); lo, hi = int(a[3]), int(a[4])
        R = [f for f in P['render'] if lo <= f <= hi]
        if P.get('intervals'):   # fortfix: intervalli tagliati a [lo, hi]; gli estremi sono quelli degli intervalli, non lo/hi
            iv = [[max(x, lo), min(y, hi)] for x, y in P['intervals'] if y >= lo and x <= hi]; P['intervals'] = iv
            for x, y in iv:
                for e in (x, y):
                    if e not in R: R.append(e)
        else:
            for e in (lo, hi):
                if e not in R: R.append(e)
        P['render'] = sorted(R); json.dump(P, open(a[2], 'w')); print(f'subset {lo}-{hi}: {len(R)} fotogrammi da renderizzare')
    elif a[0] == 'only':
        R = json.load(open(a[1]))['render']
        if '--of' in a:   # 17 dic: N processi in parallelo sulla stessa GPU, ognuno un blocco contiguo: only piano.json --part I --of N
            n, i = int(a[a.index('--of') + 1]), int(a[a.index('--part') + 1]); R = R[i * len(R) // n:(i + 1) * len(R) // n]
        print(','.join(map(str, R)))
    elif a[0] == 'fill':
        fill(a[1], a[2], a[3], int(a[a.index('--jobs') + 1]) if '--jobs' in a else 4)
    else: print(__doc__); sys.exit(1)
