# Copertine Palermo, formula Siviglia. Uso: componi.py LONG.jpg SHORT_MASSIMO.jpg SHORT_CATALDO.jpg
import sys, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont
FONT='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; OUT='cities/palermo/delivery/copertine'
NAT='eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07'
def nat(p,size):
    t=tempfile.mktemp('.png'); subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-vf',NAT,t],check=True)
    return Image.open(t).convert('RGB').resize(size,Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2))
def txt(d,xy,s,size,maxw=10000,anchor='mm'):
    f=ImageFont.truetype(FONT,size)
    while d.textlength(s,font=f)>maxw: size-=4; f=ImageFont.truetype(FONT,size)
    d.text(xy,s,font=f,fill=(250,248,240),anchor=anchor,stroke_width=max(6,size//14),stroke_fill=(20,20,20))
im=nat(sys.argv[1],(1280,720)); d=ImageDraw.Draw(im)
txt(d,(355,78),'734 BC',100); txt(d,(940,78),'2026',100)
d.rectangle([555,74,735,86],fill=(240,180,70)); d.polygon([(732,60),(772,80),(732,100)],fill=(240,180,70))
name='P A L E R M O'; f=ImageFont.truetype(FONT,108); w=d.textlength(name,font=f); x0=(1280-(w+130))/2
for i,c in enumerate([(0,140,69),(244,245,240),(205,33,42)]): d.rectangle([x0+i*32,592,x0+(i+1)*32,656],fill=c)
txt(d,(x0+130,624),name,108,anchor='lm')
im.save(f'{OUT}/palermo_copertina_long.jpg',quality=93)
for n,p,top,bot in (('massimo',sys.argv[2],'22 YEARS','TEATRO MASSIMO'),('san_cataldo',sys.argv[3],'PALERMO 1160','THREE RED DOMES')):
    im=nat(p,(1080,1920))
    if n=='massimo': im=im.crop((200,460,880,1669)).resize((1080,1920),Image.LANCZOS)   # monumento grande
    d=ImageDraw.Draw(im)
    txt(d,(540,300),top,170,990); txt(d,(540,470),bot,140,990)
    im.save(f'{OUT}/palermo_copertina_short_{n}.jpg',quality=93)
