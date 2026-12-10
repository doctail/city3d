"""Fogli di fotogrammi VERI della regia vantage: un fotogramma ogni STEP s (default 2) per tutta la durata, 480x270, CPU, schedule reale
(schedule_marseille.json: stessa camera e stessi anni del video). Una sola costruzione scena. Uso (python con bpy, dalla radice):
   python cities/marseille/qa/vantage/sheet.py [out_dir] [step_s] [samples]
Poi: python cities/marseille/qa/vantage/sheet.py --compose [out_dir]   (solo i fogli, dai fotogrammi gia' fatti)"""
import json, os, subprocess, sys, time
import numpy as np
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..')); sys.path.insert(0, R)
from kit import qa
a = sys.argv[1:]; compose_only = '--compose' in a; a = [x for x in a if x != '--compose']
out = a[0] if a else os.path.join(R, 'cities/marseille/qa/vantage/frames'); step = float(a[1]) if len(a) > 1 else 2.0; samples = a[2] if len(a) > 2 else '4'
sc = json.load(open(R + '/schedule_marseille.json')); FPS = 24
Y = np.array(sc['years'], float); yat = lambda t: float(np.interp(t, Y[:, 0], Y[:, 1]))
T = np.arange(0.0, sc['duration'] - 1e-6, step); F = [int(round(t * FPS)) + 1 for t in T]
os.makedirs(out, exist_ok=True)
if not compose_only:
    cmd = [qa._bpy_python(), R + '/build_render.py', '--', R + '/data_marseille', out, '--frames', '1', str(int(sc['duration'] * FPS) + 1), '--only', ','.join(map(str, F)),
           '--res', '480', '270', '--samples', samples, '--denoiser', 'none', '--device', 'CPU', '--schedule', R + '/schedule_marseille.json', '--city', R + '/city_marseille.json']
    t0 = time.time()
    with open(out + '/render.log', 'w') as lf: subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, cwd=R, env=dict(os.environ, LOOK=os.environ.get('LOOK', '')))
    print('render', round(time.time() - t0), 's', len(F), 'fotogrammi')
from PIL import Image, ImageDraw
cols, per = 6, 36; W, H = 480, 270; hov = [(s[0], s[1]) for s in (sc.get('drone') or {}).get('stays', []) if s[4] != 'finale']
sheets = []
for k in range(0, len(F), per):
    idx = list(range(k, min(len(F), k + per))); rows = -(-len(idx) // cols)
    im = Image.new('RGB', (cols * W, rows * (H + 18)), (18, 18, 18)); dr = ImageDraw.Draw(im)
    for j, i in enumerate(idx):
        f = f'{out}/{F[i]:05d}.jpg'; x, y = (j % cols) * W, (j // cols) * (H + 18)
        if os.path.exists(f): im.paste(Image.open(f).convert('RGB').resize((W, H)), (x, y + 18))
        h = any(a0 <= T[i] <= b0 for a0, b0 in hov)
        dr.text((x + 4, y + 3), f't={T[i]:.0f}s  anno {yat(T[i]):.0f}' + ('  [HOVER]' if h else ''), fill=(255, 200, 80) if h else (230, 230, 230))
    p = f'{out}/foglio_{len(sheets) + 1:02d}.jpg'; im.save(p, quality=86); sheets.append(p)
print('\n'.join(sheets))
