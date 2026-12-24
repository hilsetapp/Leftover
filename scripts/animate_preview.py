"""Generate an illustrative GIF using the project's vector preview.
Requires Inkscape and Pillow. No real process data is used.
"""
from pathlib import Path
import math, tempfile, subprocess, shutil
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
font="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
bold="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def text(d,xy,s,size=16,color="#e6edf2",strong=False):
    d.text(xy,s,font=ImageFont.truetype(bold if strong else font,size),fill=color)
def cursor(d,x,y):
    d.polygon([(x,y),(x+3,y+22),(x+9,y+15),(x+16,y+25),(x+20,y+22),(x+13,y+12),(x+23,y+10)],fill="#f1fbff",outline="#18242f",width=1)
with tempfile.TemporaryDirectory() as tmp:
    png=Path(tmp)/"preview.png"
    subprocess.run(["inkscape",str(root/"assets/preview.svg"),"--export-type=png",f"--export-filename={png}"],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    base=Image.open(png).convert("RGB")
    frames=[];durations=[]
    for i in range(34):
        frame=base.copy();d=ImageDraw.Draw(frame)
        if i<9:
            x=1125+(300-1125)*min(1,i/7);y=450+(640-450)*min(1,i/7)
            cursor(d,round(x),round(y))
        elif i<22:
            d.rounded_rectangle((267,620,1235,748),radius=8,fill="#1d2b37",outline="#436855",width=2)
            text(d,(282,631),"AI Assistant",18,strong=True)
            text(d,(465,633),"12 tracked processes",14,"#93a5b4")
            text(d,(302,664),"PID",12,"#93a5b4",True);text(d,(425,664),"PROCESS",12,"#93a5b4",True)
            text(d,(686,664),"RAM",12,"#93a5b4",True);text(d,(840,664),"STATUS",12,"#93a5b4",True)
            for k,(pid,n,ram,status) in enumerate([(1000,"codex","267 MB","Tracked"),(1001,"node","267 MB","Parent exited"),(1002,"python","267 MB","Tracked")]):
                y=686+k*18
                text(d,(302,y),str(pid),12);text(d,(425,y),n,12);text(d,(686,y),ram,12);text(d,(840,y),status,12,"#ffd08c" if k==1 else "#94e6bd")
            cursor(d,round(300+(870-300)*min(1,(i-9)/7)),round(640+(707-640)*min(1,(i-9)/7)))
        else:
            d.rounded_rectangle((277,354,1226,478),radius=5,outline="#436855",width=2)
            x=280+round((1220-280)*min(1,(i-22)/9));y=453-round((453-355)*min(1,(i-22)/9))
            d.line((x,355,x,472),fill="#627b80",width=1)
            d.ellipse((x-5,y-5,x+5,y+5),fill="#94e6bd")
            cursor(d,x+7,y-15)
        frames.append(frame.resize((960,600),Image.Resampling.LANCZOS).quantize(colors=80))
        durations.append(115 if i not in (0,15,33) else 680)
    frames[0].save(root/"assets/walkthrough.gif",save_all=True,append_images=frames[1:],duration=durations,loop=0,optimize=True,disposal=1)
