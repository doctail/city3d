#!/usr/bin/env python3
"""Copertina Long (un fotogramma): python componi.py fotogramma_1920x1080.jpg uscita.jpg"""
import sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
F = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
im = Image.open(sys.argv[1]).convert('RGB').crop((40, 30, 1640, 930)).resize((1280, 720), Image.LANCZOS)
im = ImageEnhance.Color(im).enhance(0.88); im = ImageEnhance.Contrast(im).enhance(1.04).filter(ImageFilter.UnsharpMask(2, 60, 2))
d = ImageDraw.Draw(im)
def txt(xy, s, size, anchor='mm'):
    d.text(xy, s, font=ImageFont.truetype(F, size), fill=(250, 248, 240), anchor=anchor, stroke_width=max(7, size // 13), stroke_fill=(20, 20, 20))
txt((370, 82), 'AD 20', 104); txt((925, 82), '2026', 104)
d.rectangle([545, 76, 715, 90], fill=(240, 180, 70)); d.polygon([(712, 62), (756, 83), (712, 104)], fill=(240, 180, 70))
name = 'B O R D E A U X'; f = ImageFont.truetype(F, 104); w = d.textlength(name, font=f); x = (1280 - (w + 125)) / 2
for i, c in enumerate([(0, 35, 149), (245, 245, 245), (237, 41, 57)]): d.rectangle([x + i * 32, 592, x + (i + 1) * 32 - 1, 656], fill=c)
txt((x + 125, 624), name, 104, 'lm')
im.save(sys.argv[2], quality=93)
