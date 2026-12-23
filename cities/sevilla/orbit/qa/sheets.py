"""Fogli di controllo (uno ogni 2,5 s). Uso: python3 cities/sevilla/orbit/qa/sheets.py frames_dir [schedule]"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
H_ = os.path.dirname(os.path.abspath(__file__))
fr = sys.argv[1]; sc = json.load(open(sys.argv[2] if len(sys.argv) > 2 else H_ + '/../long/schedule_long.json')); Y = np.array(sc['years'])
W, H, cols, rows = 480, 270, 3, 4
fs = sorted(f for f in os.listdir(fr) if f.endswith('.jpg'))
for si in range(0, len(fs), cols * rows):
    sh = Image.new('RGB', (cols * W, rows * (H + 16)), (20, 20, 20)); d = ImageDraw.Draw(sh)
    for k, f in enumerate(fs[si:si + cols * rows]):
        t = (int(f[:-4]) - 1) / 24; y = float(np.interp(t, Y[:, 0], Y[:, 1]))
        card = next((c['title'] for c in sc['cards'] if c['t_in'] <= t <= c['t_out']), '') or next((s[4] for s in sc['soste'] if s[0] <= t <= s[1]), '')
        z = next((' Z[' + z[2][:16] + ']' for z in sc['zoom_t'] if z[0] <= t <= z[1]), '')
        x, yy = (k % cols) * W, (k // cols) * (H + 16)
        sh.paste(Image.open(os.path.join(fr, f)).convert('RGB').resize((W, H)), (x, yy + 16)); d.text((x + 3, yy + 2), f't{t:5.1f} y{y:6.0f} {card[:40]}{z}', fill=(255, 255, 255))
    sh.save(f'{H_}/sheet_{si // (cols * rows):02d}.jpg', quality=82)
print(len(fs), 'fotogrammi')
