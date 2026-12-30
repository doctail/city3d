#!/usr/bin/env python3
"""Copertine formula Siviglia (ordine 24/12): UN fotogramma, colori naturali, anni con freccia, bandiera, nome.
Uso (radice repo): python cities/valencia/delivery/copertine/componi_single.py DIR_FOTOGRAMMI"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont
F, OUT = sys.argv[1], 'cities/valencia/delivery/copertine'
FONT = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
NAT = 'eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07'   # come il montaggio di Siviglia


def natural(name, size):
    t = tempfile.mktemp('.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(F, name, '0001.jpg'), '-vf', NAT, t], check=True)
    return Image.open(t).convert('RGB').resize(size, Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))


def txt(d, xy, s, size, maxw=10000, anchor='mm'):
    f = ImageFont.truetype(FONT, size)
    while d.textlength(s, font=f) > maxw: size -= 4; f = ImageFont.truetype(FONT, size)
    d.text(xy, s, font=f, fill=(250, 248, 240), anchor=anchor, stroke_width=max(6, size // 14), stroke_fill=(20, 20, 20))


im = natural('long_one', (1280, 720)); d = ImageDraw.Draw(im)
txt(d, (385, 80), '1238', 100); txt(d, (900, 80), '2026', 100)
d.rectangle([535, 76, 700, 88], fill=(240, 180, 70)); d.polygon([(697, 62), (737, 82), (697, 102)], fill=(240, 180, 70))
name = 'V A L E N C I A'; f = ImageFont.truetype(FONT, 108); w = d.textlength(name, font=f); x0 = (1280 - (w + 120)) / 2
for i, c in enumerate([(170, 21, 27), (241, 191, 0), (170, 21, 27)]):
    d.rectangle([x0, 590 + [0, 16, 48][i], x0 + 92, 590 + [16, 48, 64][i]], fill=c)
txt(d, (x0 + 120, 624), name, 108, anchor='lm')
im.save(f'{OUT}/valencia_long_cover_1280x720.jpg', quality=93)

for n, top, bottom in (('short1', '479 YEARS', 'ONE CATHEDRAL'), ('short2', 'VALENCIA MOVED', 'ITS RIVER')):
    im = natural(n, (1080, 1920)); d = ImageDraw.Draw(im)
    txt(d, (540, 330), top, 170, 990); txt(d, (540, 500), bottom, 140, 990)
    im.save(f'{OUT}/valencia_{n}_cover_1080x1920.jpg', quality=93)
