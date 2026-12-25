from PIL import Image, ImageDraw, ImageFont
import glob, subprocess, os
F=subprocess.check_output(['fc-match','-f','%{file}','DejaVu Sans:bold']).decode()
big,mid=ImageFont.truetype(F,190),ImageFont.truetype(F,52)
os.makedirs('out4',exist_ok=True)
for o in range(1,193):
    if o<=18: year=1398
    else:
        t=(o-19)/173; f=1+251*t/.62 if t<=.62 else 360
        year=1392+int(6*min(1,max(0,(f-20)/225)))
    im=Image.open(f'frames4/f_{o:04d}.png').convert('RGB').resize((1080,1920),Image.LANCZOS); d=ImageDraw.Draw(im)
    def put(y,txt,font,w): d.text((540,y),txt,font=font,fill=(255,250,240),anchor='mm',stroke_width=w,stroke_fill=(20,14,10))
    put(250,str(year),big,7); put(390,'VALENCIA',mid,4)
    if o>145 or o<=18: put(1500,'TORRES DE SERRANS',mid,4)
    im.save(f'out4/f_{o:04d}.png')
