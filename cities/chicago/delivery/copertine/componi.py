# Copertine Chicago, formula Siviglia. Uso (dalla radice di city3d): componi.py LONG.jpg WILLIS.jpg HANCOCK.jpg MARINA.jpg
# Fotogrammi (passata giorno, build_render con VIEWS=[[nome, anno, cam, bersaglio, 35]]):
#   Willis ingrandita SOLO in copertina: copia di data_chicago con le parti 'Willis Tower' di landmarks.json x2.4 in pianta, x1.5 in altezza (centro -671 -336)
#   long 1920x1080: anno 2026, azimut 135, elevazione 30, distanza 1870, bersaglio -671 -336 430, schedule_chicago.json
#   Short Willis 1080x1920: anno 1974, azimut 160, elevazione 28, distanza 1430, bersaglio -671 -336 400, sched.json dello Short, stessa copia ingrandita
#   Short Hancock e Marina City: inquadratura u=0 di tools/monument_short/chicago_scene.py, anni 1969 / 1964
import sys, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont
FONT='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; OUT='cities/chicago/delivery/copertine'
NAT='eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07'
def nat(p,size):
    t=tempfile.mktemp('.png'); subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-vf',NAT,t],check=True)
    return Image.open(t).convert('RGB').resize(size,Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2))
def txt(d,xy,s,size,maxw=10000,anchor='mm'):
    f=ImageFont.truetype(FONT,size)
    while d.textlength(s,font=f)>maxw: size-=4; f=ImageFont.truetype(FONT,size)
    d.text(xy,s,font=f,fill=(250,248,240),anchor=anchor,stroke_width=max(6,size//14),stroke_fill=(20,20,20))
def flag(d,x,y,w,h):   # bandiera USA
    d.rectangle([x-4,y-4,x+w+4,y+h+4],fill=(20,20,20))
    for i in range(13): d.rectangle([x,y+round(i*h/13),x+w,y+round((i+1)*h/13)],fill=(178,34,52) if i%2==0 else (245,245,245))
    cw,ch=round(w*.45),round(h*7/13); d.rectangle([x,y,x+cw,y+ch],fill=(45,48,100))
    for r in range(5):
        for c in range(6):
            sx,sy=x+(c+.5)*cw/6,y+(r+.5)*ch/5; d.ellipse([sx-2,sy-2,sx+2,sy+2],fill=(245,245,245))
im=nat(sys.argv[1],(1280,720)); d=ImageDraw.Draw(im)
txt(d,(350,70),'1833',100); txt(d,(930,70),'2026',100)
d.rectangle([535,64,717,76],fill=(240,180,70),outline=(20,20,20),width=2); d.polygon([(712,48),(758,70),(712,92)],fill=(240,180,70),outline=(20,20,20))
name='C H I C A G O'; f=ImageFont.truetype(FONT,108); w=d.textlength(name,font=f); x0=(1280-(w+148))/2
flag(d,x0,614,120,66); txt(d,(x0+148,647),name,108,anchor='lm')
im.save(f'{OUT}/chicago_copertina_long.jpg',quality=93)
for n,p,top,bot in (('willis',sys.argv[2],'1974','WILLIS TOWER'),('875_north_michigan',sys.argv[3],'1969','875 N MICHIGAN'),('marina_city',sys.argv[4],'1964','MARINA CITY')):
    im=nat(p,(1080,1920)); d=ImageDraw.Draw(im)
    txt(d,(540,165),top,200,990); txt(d,(540,340),bot,140,990)
    im.save(f'{OUT}/chicago_copertina_short_{n}.jpg',quality=93)
