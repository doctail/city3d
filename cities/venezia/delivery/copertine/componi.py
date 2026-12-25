#!/usr/bin/env python3
"""Copertina formula Siviglia: un fotogramma, anni con freccia, bandiera, nome. Uso: python componi.py FOTOGRAMMA.jpg"""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
FONT = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
im = Image.open(sys.argv[1]).convert('RGB').resize((1280, 720), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
d = ImageDraw.Draw(im)
def txt(xy, s, size, anchor='mm'):
    d.text(xy, s, font=ImageFont.truetype(FONT, size), fill=(250, 248, 240), anchor=anchor, stroke_width=max(6, size // 14), stroke_fill=(20, 20, 20))
txt((385, 60), '900', 104); txt((900, 60), '2026', 104)
d.rectangle([525, 55, 700, 67], fill=(240, 180, 70)); d.polygon([(697, 41), (737, 61), (697, 81)], fill=(240, 180, 70))
name = 'V E N I C E'; size = 128; f = ImageFont.truetype(FONT, size); w = d.textlength(name, font=f); x0 = (1280 - (w + 120)) / 2
for i, c in enumerate([(0, 146, 70), (255, 255, 255), (206, 43, 55)]):
    d.rectangle([x0 + i * 31, 592, x0 + (i + 1) * 31, 658], fill=c)
txt((x0 + 120, 626), name, size, anchor='lm')
im.save('cities/venezia/delivery/copertine/venezia_long_cover_1280x720.jpg', quality=93)
