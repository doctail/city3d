"""Fogli a contact sheet dei fotogrammi QA (uno ogni 2 s). Uso: python3 cities/marseille/orbit/qa/sheets.py [frames_dir] [schedule] [out_dir]"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
fr = sys.argv[1] if len(sys.argv) > 1 else R + '/cities/marseille/orbit/qa/frames'
sc = json.load(open(sys.argv[2] if len(sys.argv) > 2 else R + '/cities/marseille/orbit/out/schedule_marseille.json'))
out = sys.argv[3] if len(sys.argv) > 3 else R + '/cities/marseille/orbit/qa'
Y = np.array(sc['years']); lm = sc.get('lm_year', [])
W, H, cols, rows = 384, 216, 5, 6
fs = sorted(f for f in os.listdir(fr) if f.endswith('.jpg'))
for si in range(0, len(fs), cols * rows):
    sh = Image.new('RGB', (cols * W, rows * (H + 16)), (20, 20, 20)); d = ImageDraw.Draw(sh)
    for k, f in enumerate(fs[si:si + cols * rows]):
        n = int(f[:-4]); t = (n - 1) / 24; y = float(np.interp(t, Y[:, 0], Y[:, 1]))
        tag = ''.join(f' [{l[2][:14]}]' for l in lm if l[0] - 3 <= t <= l[1] + 3)
        x, yy = (k % cols) * W, (k // cols) * (H + 16)
        sh.paste(Image.open(os.path.join(fr, f)).convert('RGB').resize((W, H)), (x, yy + 16)); d.text((x + 3, yy + 2), f't{t:5.0f}s y{y:7.1f}{tag}', fill=(255, 255, 255))
    sh.save(f'{out}/sheet_{si // (cols * rows):02d}.jpg', quality=82)
print(len(fs), 'fotogrammi')
