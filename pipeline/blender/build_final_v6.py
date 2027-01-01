#!/usr/bin/env python3
"""Rakit excavator v3: seg1/2/8 visual lama, seg3-7 visual_v3 close-up,
label garis penunjuk per kalimat, hook + penutup v2, suara sama persis."""
import json, os, subprocess, sys
BASE=os.path.expanduser("~/workspace/clips/global-excavator-hydraulic-20261231")
os.chdir(BASE)
tim=json.load(open("timings.json"))
GROUPS=[0,2,4,6,8,10,11,12]           # kalimat awal tiap segmen
SEG_SENT=[[0,1],[2,3],[4,5],[6,7],[8,9],[10],[11],[12,13]]
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
HOOK={"id":("MESIN KECIL,","ANGKAT BERTON-TON?!"),"en":("SMALL ENGINE,","LIFTS TONS?!")}
CLOSE={"id":"MESIN APA BERIKUTNYA?","en":"WHAT MACHINE NEXT?"}
ILLUS={"id":"ILUSTRASI 3D","en":"3D ILLUSTRATION"}
def seg_src(i):  # 0-based
    return f"visual_v6/seg{i+1}.mp4" if 2<=i<=6 else f"visual_v6/seg{i+1}.mp4"
for lang in ("id","en"):
    starts=tim[lang]["starts"]; total=tim[lang]["total"]
    bounds=[0.0]+[starts[g][0] for g in GROUPS[1:]]+[total]
    durs=[round(bounds[i+1]-bounds[i],3) for i in range(8)]
    print(lang,"durs",durs,"sum",round(sum(durs),3),flush=True)
    inputs=[]
    for i in range(8): inputs+=["-i",seg_src(i)]
    inputs+=["-i",f"audio-{lang}-final.wav"]
    label_inputs=[]
    for seg in range(1,9):
        for idx in range(2):
            label_inputs.append(f"labels_v6/label-{lang}-seg{seg}-{idx}.png")
    for p in label_inputs: inputs+=["-i",p]
    for step in range(1,6): inputs+=["-i",f"labels_v6/inset-{lang}-step{step}.png"]
    fc=[]
    for i,d in enumerate(durs):
        fc.append(f"[{i}:v]setpts={d/10.0:.5f}*PTS,trim=duration={d},setpts=PTS-STARTPTS,fps=30,scale=1080:1920:flags=lanczos,format=yuv420p[v{i}]")
    fc.append("".join(f"[v{i}]" for i in range(8))+"concat=n=8:v=1:a=0[vc0]")
    fc.append("[vc0]eq=saturation=1.15:contrast=1.08:gamma=0.96,vignette=angle=PI/3.2[vc]")
    chain="[vc]"; cur="vc"; n=0
    # overlay label garis per kalimat
    for seg in range(8):
        sents=SEG_SENT[seg]
        for idx,sent in enumerate(sents):
            if idx>1: break
            s=starts[sent][0]+0.15
            e=(starts[sents[idx+1]][0]-0.10) if idx+1<len(sents) else bounds[seg+1]-0.15
            if seg==0 and idx==0: s=3.35  # setelah hook
            if seg==7 and idx==1: e=total-6.65  # label terakhir berhenti sebelum teks penutup
            inp=9+seg*2+idx
            fc.append(f"[{cur}][{inp}:v]overlay=0:0:eof_action=repeat:enable='between(t,{s:.2f},{e:.2f})'[o{n}]")
            cur=f"o{n}"; n+=1
    for seg in range(2,7):
        inp=9+16+(seg-2)
        fc.append(f"[{cur}][{inp}:v]overlay=0:0:eof_action=repeat:enable='between(t,{bounds[seg]+0.2:.2f},{bounds[seg+1]-0.15:.2f})'[o{n}]")
        cur=f"o{n}"; n+=1
    h1,h2=HOOK[lang]
    txt=(f"drawtext=expansion=none:fontfile={FONT}:text='{ILLUS[lang]}':fontsize=25:fontcolor=white@0.82:"
         f"borderw=2:bordercolor=black@0.55:x=w-text_w-34:y=34,"
         f"drawtext=expansion=none:fontfile={FONT}:text='{h1}':fontsize=70:fontcolor=white:borderw=4:bordercolor=black:"
         f"box=1:boxcolor=black@0.72:boxborderw=20:x=(w-text_w)/2:y=132:enable='between(t,0.1,3.2)',"
         f"drawtext=expansion=none:fontfile={FONT}:text='{h2}':fontsize=70:fontcolor=0xFFD600:borderw=4:bordercolor=black:"
         f"box=1:boxcolor=black@0.72:boxborderw=20:x=(w-text_w)/2:y=238:enable='between(t,0.1,3.2)',"
         f"drawtext=expansion=none:fontfile={FONT}:text='{CLOSE[lang]}':fontsize=58:fontcolor=0xFFD600:borderw=4:bordercolor=black:"
         f"box=1:boxcolor=black@0.72:boxborderw=18:x=(w-text_w)/2:y=150:enable='between(t,{total-6.5:.2f},{total-0.2:.2f})',"
         f"drawtext=expansion=none:fontfile={FONT}:text='{'OLI' if lang=='id' else 'OIL'} >>>':fontsize=52:fontcolor=0x00E5FF:borderw=4:bordercolor=black:box=1:boxcolor=black@0.45:boxborderw=12:x='70+mod(t*300,780)':y=1108:enable='between(t,{bounds[2]:.2f},{bounds[7]:.2f})',"
         f"ass=subs-{lang}.ass[vout]")
    fc.append(f"[{cur}]{txt}")
    out=f"excavator-hydraulic-{lang}-v6.mp4"
    cmd=["ffmpeg","-y","-v","error","-stats"]+inputs+["-filter_complex",";".join(fc),
         "-map","[vout]","-map","8:a","-t",f"{total:.3f}","-c:v","libx264","-preset","veryfast","-crf","19",
         "-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","160k","-movflags","+faststart",out]
    print("render",out,flush=True); subprocess.run(cmd,check=True)
    subprocess.run(["ffmpeg","-y","-v","error","-i",out,"-vf","scale=720:1280","-c:v","libx264",
        "-preset","veryfast","-b:v","540k","-maxrate","600k","-bufsize","1200k","-c:a","aac","-b:a","96k",
        "-movflags","+faststart",f"excavator-hydraulic-{lang}-v6-preview.mp4"],check=True)
    print(lang,"done",flush=True)
