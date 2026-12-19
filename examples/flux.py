"""Generate original footage, transparent typography and stereo score."""
import json
import sys
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

dest = Path(sys.argv[1])
dest.mkdir(parents=True,exist_ok=False)
W,H,F = 1280,720,30
sin,cos,pi = np.sin,np.cos,np.pi
rng = np.random.default_rng(23)
grain = rng.normal(0,1.45,(H,W))
y,x = np.mgrid[:H,:W]
bg = np.clip(np.array([5,9,21])+grain[:,:,None]+
             np.exp(-((x-880)**2+(y-355)**2)/152000)[:,:,None]*[5,18,29],0,255).astype('uint8')
paper = Image.fromarray(bg)
u = np.linspace(0,2*pi,620)
palette = np.array([[255,88,44],[255,180,94],[255,240,201],[83,251,239],[78,132,254],[145,109,255]])
ink = '#f6f4e9'


def frame(t,chapter):
    im = paper.copy()
    draw = ImageDraw.Draw(im)
    zoom = [305,182,123][chapter]*(1+.08*cos(1.9*t))
    cx = [690,815,870][chapter]
    v = np.linspace(-1,1,58)[:,None]
    a = u + .24*t
    r = 1.45+.56*cos(3*u+.88*t)+.44*v*cos(5*u+.8*t)
    X,Y,Z = r*cos(2*a),r*sin(2*a),.77*sin(3*u+.88*t)+.46*v*sin(5*u+.8*t)
    b = .7+.52*cos(.93*t)
    Y,Z = Y*cos(b)-Z*sin(b),Y*sin(b)+Z*cos(b)
    X,Z = X*cos(.45*t)+Z*sin(.45*t),Z*cos(.45*t)-X*sin(.45*t)
    scale = zoom*6/(6-Z)
    data = np.stack([cx+scale*X,360+scale*Y],axis=-1)
    intensity = .42+.58*(Z+2.5)/5
    # Short depth-sorted strips preserve crossings.
    strips = [(Z[k,start],k,start) for k in range(len(v)) for start in range(0,len(u)-1,24)]
    for depth,k,start in sorted(strips):
        q = (k/57)*4.999
        color = palette[int(q)]*(1-q%1)+palette[int(q)+1]*(q%1)
        c = tuple((color*intensity[k,start]).clip(0,255).astype(int))
        draw.line(data[k,start:start+25].flatten().tolist(),fill=c,width=2 if k%14==0 else 1)
    for k in range(1,58,7):
        idx = int((.28*t+k*.217)%1*619)
        px,py = data[k,idx]
        draw.ellipse((px-3,py-3,px+3,py+3),fill=ink)
    return im


def title(k):
    im = Image.new('RGBA',(W,H))
    d = ImageDraw.Draw(im)
    def font(n,face='DejaVuSansMono'):
        return ImageFont.truetype(face+'.ttf',n)
    if k<2:
        for x in range(640):
            d.line((x,0,x,H),fill=(4,8,18,int(236*(1-(x/640)**2)**2)))
    d.text((70,58),'F  /  0'+str(k+1)+'    +    MOTION STUDIES',font=font(16),fill=ink)
    d.text((1205,58),'FIELDWORK    001',font=font(16),anchor='ra',fill=ink)
    d.line((72,283,132,283),fill='#ff774a',width=5)
    d.text((61,294),['Flow','Twist','Flux'][k],font=font(144,'DejaVuSans-Bold'),fill=ink,stroke_width=1)
    d.text((73,488),['58 strands in motion','One continuous knot','A study in light'][k],font=font(23),fill=ink)
    for i in range(40):
        x = 72+i*29
        d.line((x,652,x,652-(15 if i%5==0 else 6)),fill='#ff774a' if i<14*(k+1) else '#727e91',width=2)
    im.save(dest/f"type{k}.png")


def score():
    sr = 48000
    t = np.arange(sr*9)/sr
    song = np.zeros((len(t),2))
    for j in range(24):
        a = t-j*.375
        hz = [146.83,220,329.63,440,554.37,659.26,440,220][j%8]
        env = (1-np.exp(-80*a.clip(0)))*np.exp(-3.6*a.clip(0))
        note = (.19*sin(2*pi*hz*a)+.055*sin(4.01*pi*hz*a))*env
        pan = .3*sin(j*2)
        song += note[:,None]*[.75+pan,.75-pan]
        if j%2==0:
            kick = .32*sin(2*pi*(48*a-2*np.exp(-28*a.clip(0))))*np.exp(-10*a.clip(0))*(a>=0)
            song += kick[:,None]
        if j%8==0:
            for freq in (73.416,110,146.83):
                song += (.122*sin(2*pi*freq*a)*(1-np.exp(-10*a.clip(0)))*np.exp(-.65*a.clip(0)))[:,None]
    with wave.open(str(dest/"pulse.wav"),"wb") as wav:
        wav.setparams((2,2,sr,0,"NONE","NONE"))
        wav.writeframes((song.clip(-1,1)*32767).astype('<i2').tobytes())


project = dict(size=[W,H],fps=F,shots=[],layers=[],audio=[dict(src="pulse.wav",fade=10)])
score()
for k in range(3):
    title(k)
    name = f"plate{k}.mp4"
    project["shots"].append(dict(src=name,frames=90))
    project["layers"].append(dict(src=f"type{k}.png",at=k*90,frames=90,fade=6))
    with subprocess.Popen(["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1280x720",
                           "-r",str(F),"-i","-","-c:v","libx264","-crf","12","-preset","veryfast",
                           "-pix_fmt","yuv420p",str(dest/name)],stdin=subprocess.PIPE) as proc:
        for j in range(90):
            proc.stdin.write(frame(3*k+j/F,k).tobytes())
    if proc.returncode:
        raise SystemExit("Plate encode failed")
(dest/"project.json").write_text(json.dumps(project,indent=2))
