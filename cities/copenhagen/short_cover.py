"""Short cover 1080x1920: top 1167, bottom NOW. Usage: python short_cover.py OUT left.jpg right.jpg"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H=1080,1920; F='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
def half(p):
    im=Image.open(p).convert('RGB'); w,h=im.size
    cw=int(h*W/960); x0=(w-cw)//2
    c=im.crop((x0,0,x0+cw,h)).resize((W,960),Image.LANCZOS)
    c=ImageEnhance.Color(c).enhance(1.4); c=ImageEnhance.Contrast(c).enhance(1.2)
    return c
o=Image.new('RGB',(W,H)); o.paste(half(sys.argv[2]),(0,0)); o.paste(half(sys.argv[3]),(0,960))
d=ImageDraw.Draw(o); d.line([(0,960),(W,960)],fill=(255,255,255),width=10)
def t(xy,s,sz,fill):
    d.text(xy,s,font=ImageFont.truetype(F,sz),fill=fill,anchor='mm',stroke_width=max(6,sz//14),stroke_fill=(0,0,0))
t((W//2,150),'1167',230,(255,214,0)); t((W//2,1770),'NOW',230,(255,214,0))
t((W//2,960),'COPENHAGEN',150,(255,255,255))
o.save(sys.argv[1],quality=92)
