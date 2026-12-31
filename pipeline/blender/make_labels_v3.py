#!/usr/bin/env python3
"""Label garis penunjuk v3: kotak label + garis siku + titik penanda di part.
Koordinat titik dalam ruang 720x1280 (still segmen), diskala ke 1080x1920."""
import os
from PIL import Image, ImageDraw, ImageFont
BASE=os.path.expanduser("~/workspace/clips/global-excavator-hydraulic-20261231")
OUT=os.path.join(BASE,"labels_v3"); os.makedirs(OUT,exist_ok=True)
W,H=1080,1920; S=1.5
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
# seg -> list of (side, point720, id_title, id_sub, en_title, en_sub)
LABELS={
1:[("L",(430,430),"BUCKET","tanah basah berton-ton","BUCKET","tons of wet soil"),
   ("R",(300,430),"BOOM","lengan baja raksasa","BOOM","giant steel arm")],
2:[("L",(490,660),"MASALAH: BEBAN","berton-ton harus terangkat","PROBLEM: THE LOAD","tons must lift together"),
   ("R",(220,330),"MOTOR SAJA","tidak akan cukup kuat","ENGINE ALONE","never strong enough")],
3:[("L",(210,700),"1  POMPA","menekan oli hidrolik","1  PUMP","pressurizes the oil"),
   ("R",(445,395),"SELANG","oli bertekanan mengalir","HOSE","pressurized oil flows")],
4:[("L",(170,660),"2  PISTON KECIL","dorongan pada bidang sempit","2  SMALL PISTON","push on a narrow area"),
   ("R",(510,660),"PISTON LUAS","tekanan jadi gaya besar","WIDE PISTON","pressure becomes big force")],
5:[("L",(410,620),"3  SILINDER BOOM","seal rapat, piston memanjang","3  BOOM CYLINDER","sealed piston extends"),
   ("R",(470,385),"BOOM TERANGKAT","beban berton-ton ikut naik","BOOM LIFTS","tons of load rise with it")],
6:[("L",(110,900),"JOYSTICK","perintah dari operator","JOYSTICK","the operator's command"),
   ("R",(380,610),"4  KATUP KONTROL","spool mengatur arah oli","4  CONTROL VALVE","spool directs the oil")],
7:[("L",(170,620),"FILTER + PENDINGIN","oli dibersihkan & didinginkan","FILTER + COOLER","oil cleaned & cooled"),
   ("R",(610,620),"5  TANGKI","oli balik, siklus berulang","5  TANK","oil returns, cycle repeats")],
8:[("L",(490,360),"HASIL","angkat halus dan presisi","RESULT","smooth, precise lifting"),
   ("R",(160,520),"JOYSTICK KECIL","tenaga besar terkendali","SMALL JOYSTICK","big power under control")],
}
def make(lang,seg,idx,side,pt,title,sub):
    img=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    ft=ImageFont.truetype(FB,46); fs=ImageFont.truetype(FB,35)
    tw=max(d.textlength(title,font=ft),d.textlength(sub,font=fs))
    bw,bh=int(tw)+56,128
    bx=44 if side=="L" else W-44-bw
    by=210 if idx==0 else 210
    px,py=int(pt[0]*S),int(pt[1]*S)
    # garis siku: dari bawah kotak -> turun -> diagonal ke titik
    sx=bx+bw//2; sy=by+bh
    elbow_y=min(sy+150,py-120) if py>sy+220 else sy+70
    pts=[(sx,sy),(sx,elbow_y),(px,py)]
    d.line(pts,fill=(0,0,0,230),width=13,joint="curve")
    d.line(pts,fill=(255,255,255,255),width=6,joint="curve")
    # titik penanda: cincin cyan + inti putih
    r=26
    d.ellipse([px-r,py-r,px+r,py+r],outline=(0,0,0,255),width=10)
    d.ellipse([px-r,py-r,px+r,py+r],outline=(0,229,255,255),width=7)
    d.ellipse([px-8,py-8,px+8,py+8],fill=(255,255,255,255),outline=(0,0,0,255),width=3)
    # kotak label
    d.rounded_rectangle([bx,by,bx+bw,by+bh],radius=22,fill=(0,0,0,218),outline=(0,229,255,255),width=4)
    d.text((bx+28,by+16),title,font=ft,fill=(255,214,0,255))
    d.text((bx+28,by+74),sub,font=fs,fill=(255,255,255,255))
    p=os.path.join(OUT,f"label-{lang}-seg{seg}-{idx}.png"); img.save(p); return p
for lang in ("id","en"):
    for seg,items in LABELS.items():
        for idx,(side,pt,it,isub,et,esub) in enumerate(items):
            title,sub=(it,isub) if lang=="id" else (et,esub)
            print(make(lang,seg,idx,side,pt,title,sub))
