# Fotogrammi CPU a ogni sosta + alcuni istanti, in un foglio unico: python cities/palermo/tools/shots.py OUTDIR
import json, os, subprocess, sys, glob
from PIL import Image, ImageDraw
out = sys.argv[1]; s = json.load(open('schedule_palermo.json'))
t = [2, 100, 200] + [(a[0] + a[1]) / 2 for a in s['soste']] + [30, 330, 450, 560, 620, 655]
fr = ','.join(str(int(x * 24) + 1) for x in sorted(t))
os.makedirs(out, exist_ok=True)
for f in glob.glob(out + '/*.jpg'): os.remove(f)
with open(out + '/render.log', 'w') as log:
    subprocess.run([sys.executable, 'build_render.py', '--', 'data_palermo', out, '--frames', '1', str(int(s['duration'] * 24)), '--only', fr, '--res', '640', '360',
                    '--samples', '6', '--denoiser', 'none', '--device', 'CPU', '--schedule', 'schedule_palermo.json', '--city', 'city_palermo.json'], stdout=log, stderr=log, check=True)
f = sorted(glob.glob(out + '/[0-9]*.jpg')); W, H = 480, 270
S = Image.new('RGB', (W * 3, H * ((len(f) + 2) // 3)), 'black')
for i, p in enumerate(f):
    im = Image.open(p).resize((W, H)); d = ImageDraw.Draw(im); sec = int(p.split('/')[-1][:-4]) / 24
    d.rectangle([0, 0, 90, 16], fill='black'); d.text((4, 3), f'{int(sec // 60)}:{int(sec % 60):02d}', fill='white'); S.paste(im, ((i % 3) * W, (i // 3) * H))
S.save(out + '.jpg', quality=88); print(out + '.jpg')
