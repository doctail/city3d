# Copertina Boston (un fotogramma a tutto schermo). Uso dalla radice: python3 cities/boston/delivery/copertine/componi.py out/cv_sh/11400.jpg
import sys, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont
FONT = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; OUT = 'cities/boston/delivery/copertine/boston_copertina_long.jpg'
NAT = 'eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07'
t = tempfile.mktemp('.png'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', sys.argv[1], '-vf', NAT, t], check=True)
im = Image.open(t).convert('RGB')
im = im.crop((150, 40, 1770, 951)).resize((1280, 720), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
d = ImageDraw.Draw(im)
def txt(xy, s, size, anchor='mm'):
    d.text(xy, s, font=ImageFont.truetype(FONT, size), fill=(250, 248, 240), anchor=anchor, stroke_width=max(6, size // 14), stroke_fill=(20, 20, 20))
txt((355, 78), '1630', 110); txt((925, 78), '2026', 110)
d.rectangle([550, 72, 710, 86], fill=(240, 180, 70)); d.polygon([(706, 56), (750, 79), (706, 102)], fill=(240, 180, 70))
name = 'B O S T O N'; w = d.textlength(name, font=ImageFont.truetype(FONT, 108)); x0 = (1280 - (w + 140)) / 2
d.rectangle([x0 - 4, 590, x0 + 114, 662], fill=(20, 20, 20))   # bandiera USA (13 strisce)
for i in range(13): d.rectangle([x0, 594 + round(i * 64 / 13), x0 + 110, 594 + round((i + 1) * 64 / 13)], fill=(178, 34, 52) if i % 2 == 0 else (245, 245, 245))
d.rectangle([x0, 594, x0 + 50, 628], fill=(45, 48, 100))
for r in range(5):
    for c in range(6): d.ellipse([x0 + c * 8 + 2, 596 + r * 7, x0 + c * 8 + 6, 600 + r * 7], fill=(245, 245, 245))
txt((x0 + 140, 624), name, 108, 'lm')
im.save(OUT, quality=93)
