"""Frame real demo-mode captures in an illustrative desktop scenario."""
from pathlib import Path
import math
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
root=Path(__file__).resolve().parents[1]
W,H=1440,960
def font(n,b=False,mono=False):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/"+("DejaVuSansMono.ttf" if mono else "DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf"),n)
def text(d,xy,s,n=18,c="#e9ebed",b=False,mono=False):
    d.text(xy,s,fill=c,font=font(n,b,mono))
y,x=np.mgrid[0:H,0:W];u=x/W;v=y/H
# Quiet abstract desktop background in graphite and cool blue.
s1=np.exp(-((v-.14-.49*u-.055*np.sin(u*9))/.16)**2)
s2=np.exp(-((v-.28-.49*u-.045*np.sin(u*8+1.4))/.11)**2)
s3=np.exp(-((v-.46-.48*u-.08*np.sin(u*6+2))/.15)**2)
glow=np.exp(-((u-.83)**2+(v-.55)**2)/.4)
bg=np.array([13,22,32])+s1[...,None]*np.array([12,36,68])+s2[...,None]*np.array([8,24,44])+s3[...,None]*np.array([5,15,28])+glow[...,None]*np.array([4,8,15])
wall=Image.fromarray(np.uint8(np.clip(bg,0,255)),"RGB")
d=ImageDraw.Draw(wall)
d.rectangle((0,H-48,W,H),fill="#18232d")
d.line((0,H-48,W,H-48),fill="#344450")
# Windows-like taskbar, no copied wallpaper or external assets.
gx=636;gy=H-24
for xx,yy in ((gx-8,gy-8),(gx+1,gy-8),(gx-8,gy+1),(gx+1,gy+1)):d.rectangle((xx,yy,xx+7,yy+7),fill="#9dcaff")
d.rounded_rectangle((gx+27,gy-13,gx+99,gy+13),radius=12,fill="#2a3a47")
d.ellipse((gx+37,gy-6,gx+48,gy+5),outline="#d9e3ed",width=2);d.line((gx+47,gy+4,gx+53,gy+10),fill="#d9e3ed",width=2)
text(d,(gx+57,gy-8),"Search",12,"#d1dae4")
d.rounded_rectangle((gx+114,gy-12,gx+140,gy+12),radius=4,fill="#e1af5f")
d.rectangle((gx+119,gy-7,gx+135,gy+7),fill="#a37938")
d.rounded_rectangle((gx+153,gy-12,gx+180,gy+12),radius=4,fill="#324552")
text(d,(gx+160,gy-10),"L·",16,"#f0b56d",True)
text(d,(W-143,H-40),"10:42",13);text(d,(W-143,H-22),"Desktop",11,"#b7c1cc")
def shadow(im,box):
    layer=Image.new("RGBA",im.size)
    sd=ImageDraw.Draw(layer);sd.rounded_rectangle((box[0]-5,box[1]+6,box[2]+5,box[3]+7),radius=12,fill=(0,0,0,150))
    return Image.alpha_composite(im.convert("RGBA"),layer.filter(ImageFilter.GaussianBlur(18))).convert("RGB")
def window(im,x,y,w,h,title,content=None,active=True):
    im=shadow(im,(x,y,x+w,y+h));d=ImageDraw.Draw(im)
    d.rounded_rectangle((x,y,x+w,y+h),radius=8,fill="#1b1f23",outline="#596069",width=1)
    d.rounded_rectangle((x+1,y+1,x+w-1,y+39),radius=7,fill="#252a30")
    d.rectangle((x+1,y+23,x+w-1,y+39),fill="#252a30")
    text(d,(x+13,y+10),title,14,"#d7dce0")
    for dx,s in ((-100,"−"),(-63,"□"),(-28,"×")):text(d,(x+w+dx,y+9),s,17,"#d6dbe0")
    if content is not None: im.paste(content,(x+1,y+40))
    return im
# Draw a simple editor illustration only for the setup, not a purported capture of another product.
def editor():
    im=window(wall.copy(),160,100,1120,680,"website — Code editor")
    d=ImageDraw.Draw(im)
    d.rectangle((161,140,365,779),fill="#242931");d.rectangle((366,140,1279,779),fill="#1b1f24")
    text(d,(181,157),"EXPLORER",12,"#a2afbb",True)
    for i,(name,c) in enumerate([("website","#e4e6e9"),("  src","#c3cdd5"),("    server.js","#bfdaae"),("  package.json","#c3cdd5"),("  README.md","#c3cdd5")]):
        text(d,(184,191+i*30),name,14,c)
    text(d,(388,157),"server.js",14,"#d4dbe2",True)
    lines=[("import express from 'express';","#89bcea"),("const app = express();","#cdd7df"),("app.get('/', (req, res) => {","#cdd7df"),("  res.send('Ready');","#b4d998"),("});","#cdd7df"),("app.listen(3000);","#e6be8d")]
    for i,(line,c) in enumerate(lines):
        text(d,(389,217+35*i),str(i+1),14,"#76828d",mono=True)
        text(d,(438,217+35*i),line,19,c,mono=True)
    d.line((366,605,1277,605),fill="#414851")
    text(d,(388,622),"TERMINAL",12,"#a5afba",True);text(d,(391,665),"> npm run dev",17,"#c8d2dc",mono=True)
    text(d,(391,701),"Local:  http://localhost:3000",17,"#a8cba3",mono=True)
    text(d,(391,738),"Watching for changes...",15,"#8595a3",mono=True)
    return im
def caption(im,title,sub):
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((235,799,1205,895),radius=8,fill="#181e25",outline="#394650")
    text(d,(257,816),title,26,"#f0f3f5",True)
    text(d,(257,854),sub,17,"#b6c3ce")
    return im
def pointer(im,x,y):
    d=ImageDraw.Draw(im)
    d.polygon([(x,y),(x+3,y+22),(x+8,y+15),(x+15,y+25),(x+19,y+22),(x+12,y+12),(x+22,y+10)],fill="#ffffff",outline="#17212a")
    return im
def app_capture(path):
    im=Image.open(path).convert("RGB")
    # Keep the actual top of the UI; windowed view can scroll.
    new_w=1160
    im=im.resize((new_w,round(im.height*new_w/im.width)),Image.Resampling.LANCZOS)
    if im.height>700:im=im.crop((0,0,new_w,700))
    if im.height<700:
        box=Image.new("RGB",(new_w,700),"#181a1d");box.paste(im,(0,0));im=box
    return im
first=app_capture(root/"assets/dashboard.png")
second=app_capture(root/"assets/processes.png")
x0,y0=139,49
def app(c):return window(wall.copy(),x0,y0,1162,742,"Leftover",c)
frames=[];dur=[]
def add(im,ms):
    frames.append(im.resize((1280,853),Image.Resampling.LANCZOS));dur.append(ms)
e=editor()
add(caption(e.copy(),"You close the editor.","The development server was running on port 3000."),1500)
add(pointer(caption(e.copy(),"You close the editor.","The development server was running on port 3000."),1251,119),550)
for i in range(1,5):add(Image.blend(e,wall,i/4),45)
add(caption(wall.copy(),"But closing a window isn't stopping a process.","Open Leftover to see what stayed behind."),1500)
a=app(first);b=app(second)
add(caption(a.copy(),"3 possible leftovers.","See which projects still have running processes."),2100)
# Highlight the real candidate count and a project. No fake process actions.
im=a.copy();d=ImageDraw.Draw(im)
scale=1160/1440
def coord(x,y):return round(x0+1+x*scale),round(y0+40+y*scale)
p,q=coord(330,151),coord(493,188);d.rounded_rectangle((*p,*q),radius=5,outline="#f0b56d",width=3)
add(caption(im,"3 possible leftovers.","These are candidates, not processes to kill automatically."),1500)
p=coord(61,379)
add(pointer(caption(a.copy(),"Inspect a project.","Find the individual PID, memory and listening port."),*p),500)
add(caption(b.copy(),"Website · port 3000","Inspect the process before deciding whether to stop it."),2400)
p,q=coord(32,356),coord(950,413);im=b.copy();ImageDraw.Draw(im).rounded_rectangle((*p,*q),radius=4,outline="#f0b56d",width=3)
add(caption(im,"The process is still there.","Now you know where the remaining resource usage comes from."),1800)
palette_src=Image.new("RGB",(1280,853*3))
for j,k in enumerate([0,7,len(frames)-1]):palette_src.paste(frames[k],(0,853*j))
palette=palette_src.quantize(colors=256)
frames=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
frames[0].save(root/"assets/desktop-demo.gif",save_all=True,append_images=frames[1:],duration=dur,loop=0,optimize=True,disposal=1)
frames[-1].convert("RGB").save("/tmp/desktop-walkthrough.png")
