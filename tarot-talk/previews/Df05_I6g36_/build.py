import math, subprocess, sys, os, numpy as np, wave
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
OUT=sys.argv[1]; W,H,FPS,DUR=1080,1920,30,8.0
HERE=os.path.dirname(os.path.abspath(__file__))
rng=np.random.default_rng(3)
def noise(sc,sig):
    n=rng.normal(0,1,(H//sc+1,W//sc+1)); im=Image.fromarray(((n-n.min())/(n.max()-n.min())*255).astype('uint8')).resize((W,H),Image.BICUBIC)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(sig)),float)/255-0.5
g=0.5*noise(2,0.6)+0.35*noise(6,1.5)+0.25*noise(24,6)+0.2*noise(120,40)
emb=np.asarray(Image.fromarray(((g+1)*127).clip(0,255).astype('uint8')).filter(ImageFilter.EMBOSS),float)-128
lum=np.clip(g*10+emb*0.35,-30,30)
paper=np.stack([247+lum,246+lum,242+lum],-1)
PAPER=Image.fromarray(np.clip(paper,0,255).astype('uint8')).convert('RGBA')
# faint uneven wash
wash=Image.new('L',(W,H),0); wd=ImageDraw.Draw(wash)
for k in range(9): r=380+rng.uniform(-60,40); dx,dy=rng.uniform(-60,60,2); wd.ellipse([540+dx-r,880+dy-r,540+dx+r,880+dy+r],fill=14)
wash=wash.filter(ImageFilter.GaussianBlur(40))
PAPER=Image.composite(Image.new('RGBA',(W,H),(250,226,140,255)),PAPER,wash)
FT=ImageFont.truetype(HERE+'/fonts/Caveat.ttf',54); FC=ImageFont.truetype(HERE+'/fonts/Caveat.ttf',50)
INK=(68,68,68); CX,CY=540,880
def girl():
    S=1000; c=S/2; im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im,'RGBA'); r2=np.random.default_rng(7)
    # dress: layered translucent strokes, jittered petals
    for layer,(col,R) in enumerate([((246,190,30),420),((250,205,50),380),((252,222,90),320),((248,196,40),250)]):
        for i in range(260):
            t=r2.uniform(0,2*math.pi); rr=R*(0.92+0.08*abs(math.sin(5*t)))+r2.normal(0,10)
            d.line([(c+20*math.cos(t),c+20*math.sin(t)),(c+rr*math.cos(t),c+rr*math.sin(t))],fill=col+(int(r2.uniform(70,140)),),width=int(r2.uniform(6,16)))
    for i in range(160):  # crayon hatch
        t=r2.uniform(0,2*math.pi); a=r2.uniform(120,380); L=r2.uniform(20,50); u=t+0.6
        x,y=c+a*math.cos(t),c+a*math.sin(t); d.line([(x,y),(x+L*math.cos(u),y+L*math.sin(u))],fill=(205,140,15,110),width=2)
    for k in range(2):  # sketchy outline
        pts=[]
        for i in range(181):
            t=i/180*2*math.pi; rr=415*(0.92+0.08*abs(math.sin(5*t)))+r2.normal(0,4)
            pts.append((c+rr*math.cos(t),c+rr*math.sin(t)))
        for i in range(180):
            if r2.random()<0.85: d.line([pts[i],pts[i+1]],fill=(55,50,45,int(r2.uniform(120,220))),width=int(r2.choice([2,3,4])))
    # arms
    for s in(-1,1):
        x2=c+s*430; y2=c-40
        d.line([(c+s*60,c-60),(x2,y2)],fill=(240,196,168,255),width=30); d.ellipse([x2-22,y2-22,x2+22,y2+22],fill=(240,196,168,255))
        for f in range(4): d.line([(x2,y2),(x2+s*34,y2-24+f*16)],fill=(240,196,168,255),width=8)
        d.line([(c+s*60,c-50),(x2,y2+12)],fill=(80,70,60,150),width=2)
    # bodice
    d.ellipse([c-80,c-110,c+80,c+50],fill=(240,175,25,235)); d.arc([c-80,c-110,c+80,c+50],0,360,fill=(60,55,50,200),width=3)
    # hair spread around head
    hx,hy=c,c-170
    for i in range(120):
        t=r2.uniform(math.pi*0.9,math.pi*2.1); L=r2.uniform(90,150)
        d.line([(hx,hy),(hx+L*math.cos(t),hy+L*math.sin(t))],fill=(70,45,30,int(r2.uniform(90,200))),width=int(r2.uniform(4,10)))
    d.ellipse([hx-78,hy-92,hx+78,hy+80],fill=(75,48,32,255))
    # face (upside: chin toward body)
    d.ellipse([hx-62,hy-62,hx+62,hy+76],fill=(246,208,180,255),outline=(70,60,55,220),width=3)
    for s in(-1,1): d.arc([hx+s*26-16,hy-2,hx+s*26+16,hy+22],200,340,fill=(50,40,35,255),width=4); d.ellipse([hx+s*40-14,hy+24,hx+s*40+14,hy+40],fill=(240,140,130,110))
    d.arc([hx-24,hy+18,hx+24,hy+58],20,160,fill=(160,60,55,255),width=4)
    return im
G=girl().resize((840,840),Image.LANCZOS)
def sparkle(d,cx,cy,r,col=(230,170,50)):
    p=[]
    for i in range(8):
        a=i*math.pi/4; rr=r if i%2==0 else r*0.28; p.append((cx+rr*math.cos(a-math.pi/2),cy+rr*math.sin(a-math.pi/2)))
    d.polygon(p,fill=col)
TEXT="aapki khushi, aapki zimmedari"
R=470
def arc_text(img,s,frac):
    widths=[FT.getlength(ch) for ch in s]; a=-sum(widths)/R/2; n=int(len(s)*frac)
    for i,ch in enumerate(s[:n]):
        aa=a+(widths[i]/2)/R; x=CX+R*math.sin(aa); y=CY-R*math.cos(aa)
        t=Image.new('RGBA',(120,120)); ImageDraw.Draw(t).text((60,60),ch,font=FT,fill=INK,anchor='mm')
        t=t.rotate(-math.degrees(aa),resample=Image.BICUBIC); img.alpha_composite(t,(int(x-60),int(y-60))); a+=widths[i]/R
    return a
frames=int(DUR*FPS); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-crf','18',OUT+'/silent.mp4'],stdin=subprocess.PIPE)
for f in range(frames):
    t=f/FPS; img=PAPER.copy()
    g=G.rotate(30+t*10,resample=Image.BICUBIC)  # CCW 10 deg/s
    img.alpha_composite(g,(CX-420,CY-420))
    frac=min(1,max(0,(t-0.6)/3.0)); end=arc_text(img,TEXT,frac)
    d=ImageDraw.Draw(img,'RGBA')
    if frac>=1:
        k=min(1,(t-3.6)/0.4); sparkle(d,CX+R*math.sin(end+0.05),CY-R*math.cos(end+0.05)-8,12*k)
    if t>6.5:
        a=int(255*min(1,(t-6.5)/0.4)); d.text((CX,CY+500),"aaj ka tarot message: comment HAPPY",font=FC,fill=INK+(a,),anchor='mm')
    fr=img.convert('RGB'); p.stdin.write(fr.tobytes())
    if f==int(7.2*FPS): fr.save(OUT+'/poster.jpg',quality=90)
p.stdin.close(); p.wait()
# piano: soft additive notes + reverb, fade out
sr=44100; N=int(sr*DUR); a=np.zeros(N)
def note(m,st,dur=3.0,v=0.25):
    f0=440*2**((m-69)/12); n=int(sr*dur); tt=np.arange(n)/sr
    s=sum((0.6**h)*np.sin(2*np.pi*f0*(h+1)*tt)*np.exp(-tt*(2.5+h)) for h in range(5))*np.minimum(1,tt*200)
    i=int(st*sr); e=min(N,i+n); a[i:e]+=v*s[:e-i]
mel=[(76,0.2),(79,1.0),(81,1.8),(79,2.6),(76,3.4),(74,4.2),(76,5.0),(72,5.8)]
for m,s in mel: note(m,s)
for m,s in [(48,0.2),(55,0.2),(57,2.0),(64,2.0),(53,4.0),(60,4.0),(48,5.8),(55,5.8),(64,5.8)]: note(m,s,4,0.15)
ir=np.random.default_rng(1).normal(0,1,int(sr*2.2))*np.exp(-np.arange(int(sr*2.2))/sr*2.4)*0.02
wet=np.convolve(a,ir)[:N]; o=0.75*a+wet
fo=int(sr*2.0); o[-fo:]*=np.linspace(1,0,fo)**2; o=o/np.abs(o).max()*0.7
with wave.open(OUT+'/piano.wav','w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((o*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',OUT+'/silent.mp4','-i',OUT+'/piano.wav','-c:v','copy','-c:a','aac','-b:a','160k','-shortest',OUT+'/preview.mp4'],check=True)
