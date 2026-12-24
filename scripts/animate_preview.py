"""Build the README animation from actual demo-mode UI captures."""
from pathlib import Path
from PIL import Image, ImageDraw
root=Path(__file__).resolve().parents[1]
a=Image.open(root/"assets/dashboard.png").convert("RGB")
b=Image.open(root/"assets/processes.png").convert("RGB")
w,h=a.size
frames=[];durations=[]
def add(img,ms):
    frame=img.resize((960,round(960*h/w)),Image.Resampling.LANCZOS)
    frames.append(frame);durations.append(ms)
add(a,1400)
for i in range(10):
    f=b.crop((0,round((b.height-h)*i/9),w,round((b.height-h)*i/9)+h))
    # Keep the sticky sidebar in view as the main document scrolls.
    f.paste(a.crop((0,0,235,h)),(0,0))
    add(f,130 if i<9 else 1700)
for i in range(1,3):
    y=round((b.height-h)*(1-i/3))
    f=b.crop((0,y,w,y+h));f.paste(a.crop((0,0,235,h)),(0,0));add(f,65)
add(a,650)
palette=frames[0].quantize(colors=128)
frames=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
frames[0].save(root/"assets/walkthrough.gif",save_all=True,append_images=frames[1:],duration=durations,loop=0,optimize=True,disposal=1)
