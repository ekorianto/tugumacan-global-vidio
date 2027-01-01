# Overlay rapi: satu label garis penunjuk ke silinder boom + ILUSTRASI 3D kecil.
import os, glob
from PIL import Image, ImageDraw, ImageFont
BASE = os.path.expanduser("~/workspace/clips/pilot-eevee-upgrade-20270101")
SRC = os.path.join(BASE, "frames"); DST = os.path.join(BASE, "frames_overlay")
os.makedirs(DST, exist_ok=True)
BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
f_title = ImageFont.truetype(BOLD, 40)
f_sub = ImageFont.truetype(REG, 30)
f_small = ImageFont.truetype(BOLD, 24)
for path in sorted(glob.glob(os.path.join(SRC, "f_*.png"))):
    im = Image.open(path).convert("RGB"); W, H = im.size
    sx, sy = W / 900, H / 1600
    d = ImageDraw.Draw(im, "RGBA")
    # ILUSTRASI 3D kecil pojok kanan atas
    txt = "ILUSTRASI 3D"
    tw = d.textlength(txt, font=f_small)
    d.text((W - tw - 28*sx, 26*sy), txt, font=f_small, fill=(255, 255, 255, 210),
           stroke_width=2, stroke_fill=(0, 0, 0, 160))
    # label kotak hitam kiri-tengah, garis siku ke titik silinder
    x0, y0 = 44*sx, 700*sy
    title, sub = "3  SILINDER BOOM", "piston memanjang, boom terangkat"
    tw1 = d.textlength(title, font=f_title); tw2 = d.textlength(sub, font=f_sub)
    bw, bh = max(tw1, tw2) + 44*sx, 118*sy
    d.rounded_rectangle([x0, y0, x0+bw, y0+bh], radius=16*sx, fill=(8, 10, 14, 225))
    d.text((x0+22*sx, y0+14*sy), title, font=f_title, fill=(255, 205, 40))
    d.text((x0+22*sx, y0+66*sy), sub, font=f_sub, fill=(245, 245, 245))
    # titik part di barrel silinder (perkiraan frame tengah; kamera orbit pelan)
    px, py = 345*sx, 1015*sy
    ex, ey = x0 + bw*0.55, y0 + bh
    d.line([ex, ey, ex, py, px, py], fill=(255, 255, 255), width=max(3, int(4*sx)))
    r = 13*sx
    d.ellipse([px-r, py-r, px+r, py+r], outline=(0, 225, 255), width=max(3, int(5*sx)))
    d.ellipse([px-4*sx, py-4*sy, px+4*sx, py+4*sy], fill=(0, 225, 255))
    im.save(os.path.join(DST, os.path.basename(path)))
print("overlay selesai", len(glob.glob(os.path.join(DST, '*.png'))))
