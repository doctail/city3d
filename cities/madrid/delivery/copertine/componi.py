#!/usr/bin/env python3
"""Copertina formula Siviglia (un fotogramma): anni con freccia, bandiera, nome. Colore naturale (CLAUDE.md). Uso: python componi.py FOTOGRAMMA.jpg USCITA.jpg"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont
EQ = 'eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07'
tmp = os.path.join(tempfile.mkdtemp(), 'c.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', sys.argv[1], '-vf', EQ, tmp], check=True)
FONT = next(f for f in ('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(f))
im = Image.open(tmp).convert('RGB').resize((1280, 720), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
d = ImageDraw.Draw(im)
def txt(xy, s, size, anchor='mm'):
    d.text(xy, s, font=ImageFont.truetype(FONT, size), fill=(250, 248, 240), anchor=anchor, stroke_width=max(6, size // 14), stroke_fill=(20, 20, 20))
txt((385, 66), '860', 100); txt((895, 66), '2026', 100)
d.rectangle([520, 60, 695, 72], fill=(240, 180, 70)); d.polygon([(692, 46), (732, 66), (692, 86)], fill=(240, 180, 70))
name = 'M A D R I D'; size = 112; f = ImageFont.truetype(FONT, size); w = d.textlength(name, font=f); x0 = (1280 - (w + 130)) / 2
for y0, y1, c in [(612, 628, (198, 11, 30)), (628, 660, (255, 196, 0)), (660, 676, (198, 11, 30))]:
    d.rectangle([x0, y0, x0 + 100, y1], fill=c)
txt((x0 + 130, 644), name, size, anchor='lm')
im.save(sys.argv[2], quality=93)
