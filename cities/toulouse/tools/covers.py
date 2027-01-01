# Copertine (formula Siviglia: un fotogramma, "anno -> 2026" in alto, bandiera e citta' in basso). Uso: python covers.py IN.png OUT.jpg ANNO
import subprocess, sys, tempfile, os
from PIL import Image, ImageDraw, ImageFont
EQ = 'eq=saturation=0.80:contrast=1.03:brightness=0.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07'
src, dst, year = sys.argv[1:4]
tmp = os.path.join(tempfile.mkdtemp(), 'c.png'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', EQ, tmp], check=True)
im = Image.open(tmp).convert('RGB'); tall = im.height > im.width
W, H = (1080, 1920) if tall else (1280, 720); im = im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def txt(xy, s, size, anchor='mm'):
    d.text(xy, s, font=ImageFont.truetype(F, size), fill=(250, 248, 240), anchor=anchor, stroke_width=max(6, size // 14), stroke_fill=(20, 20, 20))
ty, fs = (330, 118) if tall else (80, 104)
f = ImageFont.truetype(F, fs); w1, w2 = d.textlength(year, font=f), d.textlength('2026', font=f); AW = 150
x = (W - (w1 + w2 + AW + 60)) / 2
txt((x, ty), year, fs, 'lm'); ax = x + w1 + 30
d.rectangle([ax, ty - 9, ax + AW - 40, ty + 9], fill=(240, 180, 70)); d.polygon([(ax + AW - 45, ty - 28), (ax + AW, ty), (ax + AW - 45, ty + 28)], fill=(240, 180, 70))
txt((ax + AW + 30, ty), '2026', fs, 'lm')
name = 'TOULOUSE'; ns = 118 if tall else 112; f = ImageFont.truetype(F, ns); w = d.textlength(name, font=f); x0 = (W - (w + 144)) / 2; by = 1500 if tall else 640
for i, c in enumerate([(0, 85, 164), (255, 255, 255), (239, 65, 53)]): d.rectangle([x0 + 38 * i, by - 40, x0 + 38 * (i + 1), by + 40], fill=c)
txt((x0 + 144, by), name, ns, 'lm')
im.save(dst, quality=93)
