import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
raw, out = sys.argv[1], sys.argv[2]
font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
L = [(.25, 1.0, "EJECTION SEAT"), (1.05, 1.6, "SIDE CONSOLES"), (1.62, 2.0, "TWIN THROTTLES"), (2.05, 2.95, "INSTRUMENT PANEL"),
     (3.05, 3.98, "AIRFRAME"), (4.1, 5.3, "9-STAGE COMPRESSOR"), (5.35, 6.0, "8 COMBUSTORS"), (6.02, 6.3, "2-STAGE TURBINE"),
     (6.35, 6.98, "6 BYPASS TUBES"), (7.0, 8.0, "AFTERBURNER")]
for f in sorted(glob.glob(raw + "/f*.png")):
    n = int(os.path.basename(f)[1:5]); t = n / 24
    c = Image.open(f).convert("RGB"); W, H = c.size
    d = ImageDraw.Draw(c)
    big = ImageFont.truetype(font, W // 15); small = ImageFont.truetype(font, W // 30)
    st = W // 160
    d.text((W / 2, H * .085), "SR-71 COCKPIT" if t < 4 else "PRATT & WHITNEY J58", font=small, fill=(255, 196, 40), anchor="mm", stroke_width=st, stroke_fill=(12, 18, 28))
    for a, b, s in L:
        if a <= t < b:
            d.text((W / 2, H * .125), s, font=big, fill="white", anchor="mm", stroke_width=st, stroke_fill=(12, 18, 28))
    c.save(f"{out}/{n:04d}.png")
