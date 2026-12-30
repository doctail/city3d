import sys, subprocess, tempfile, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont
FONT='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
if not os.path.exists(FONT): sys.exit('no font')
NAT='eq=saturation=0.80:contrast=1.03,colorbalance=rm=-0.05:bm=0.05:rh=-0.07:gh=-0.01:bh=0.07'
t=tempfile.mktemp('.png'); subprocess.run(['ffmpeg','-v','error','-y','-i',sys.argv[1],'-vf',NAT,t],check=True)
im=Image.open(t).convert('RGB').resize((1280,720),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.5,40,2)); d=ImageDraw.Draw(im)
def txt(xy,s,size,anchor='mm'):
    f=ImageFont.truetype(FONT,size); d.text(xy,s,font=f,fill=(250,248,240),anchor=anchor,stroke_width=max(6,size//14),stroke_fill=(20,20,20))
txt((345,78),'59 BC',100); txt((940,78),'2026',100)
d.rectangle([545,74,735,86],fill=(240,180,70)); d.polygon([(732,60),(772,80),(732,100)],fill=(240,180,70))
name='F L O R E N C E'; f=ImageFont.truetype(FONT,104); w=d.textlength(name,font=f); x0=(1280-(w+130))/2
for i,c in enumerate([(0,140,69),(244,245,240),(205,33,42)]): d.rectangle([x0+i*32,594,x0+(i+1)*32,658],fill=c)
txt((x0+130,626),name,104,'lm')
im.save(sys.argv[2],quality=93)
