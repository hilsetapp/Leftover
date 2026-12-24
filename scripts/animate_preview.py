"""Loop actual demo-mode UI captures for the README."""
from pathlib import Path
from PIL import Image,ImageOps
root=Path(__file__).resolve().parents[1]
a=Image.open(root/"assets/dashboard.png").convert("RGB")
b=Image.open(root/"assets/processes.png").convert("RGB")
w=max(a.width,b.width);h=max(a.height,b.height)
def prepare(im):
    x=Image.new("RGB",(w,h),"#181a1d");x.paste(im,(0,0))
    return x.resize((960,round(h*960/w)),Image.Resampling.LANCZOS)
a,b=prepare(a),prepare(b)
frames=[a,a]
times=[1500,300]
for i in range(1,5):
    frames.append(Image.blend(a,b,i/4));times.append(65)
frames.append(b);times.append(1800)
for i in range(1,5):
    frames.append(Image.blend(b,a,i/4));times.append(65)
palette=frames[0].quantize(colors=128)
frames=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
frames[0].save(root/"assets/walkthrough.gif",save_all=True,append_images=frames[1:],duration=times,loop=0,optimize=True,disposal=1)
