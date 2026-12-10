import sys,numpy as np,wave,subprocess,glob
from PIL import Image,ImageDraw,ImageFont
P=sys.argv[1];W,H=1080,1920;fps=30;bpm=112;beat=60/bpm
fp=(glob.glob("/usr/share/fonts/**/Poppins-Bold.ttf",recursive=True)+glob.glob("/usr/share/fonts/**/DejaVuSans-Bold.ttf",recursive=True))[0]
fr=(glob.glob("/usr/share/fonts/**/Poppins-Medium.ttf",recursive=True)+glob.glob("/usr/share/fonts/**/DejaVuSans.ttf",recursive=True))[0]
L=[("Shukra:","Pyaar kar lo ❤",(255,150,170)),("Shani:","Pehle career.",(170,190,255)),("Rahu:","Paisa kamao.",(255,210,120)),("Ketu:","Sab moh-maya hai.",(200,200,200)),("Budh:","Pehle soch lo.",(150,230,170)),("Main:","Bhai, meri life ka final decision kaun lega? 😂",(255,255,255))]
fa=ImageFont.truetype(fp,64);fb=ImageFont.truetype(fr,58);fs=ImageFont.truetype(fr,34)
T0=0.6;starts=[T0+i*2*beat for i in range(len(L))];dur=12.0;N=int(dur*fps)
def wrap(t,f,w):
    out,cur=[], ""
    for wd in t.split():
        s=(cur+" "+wd).strip()
        if f.getlength(s)>w and cur: out.append(cur);cur=wd
        else: cur=s
    return out+[cur]
for n in range(N):
    t=n/fps;im=Image.new("RGB",(W,H),(58,14,22));d=ImageDraw.Draw(im)
    for y in range(H): pass
    d.rounded_rectangle([60,420,W-60,H-420],40,fill=(78,20,30),outline=(120,40,50),width=3)
    d.text((W//2,520),"Kundli ka group chat 🪐".replace(" 🪐",""),font=ImageFont.truetype(fp,48),fill=(255,214,150),anchor="mm")
    y=640
    for i,(a,b,c) in enumerate(L):
        if t<starts[i]: break
        k=min(1,(t-starts[i])/0.25);off=int((1-k)*40)
        lines=wrap(b,fb,W-220-fa.getlength(a))
        d.text((110,y+off),a,font=fa,fill=c)
        for j,ln in enumerate(lines):
            tx=ln.replace(" ❤","").replace(" 😂","");x0=130+fa.getlength(a);d.text((x0,y+off+6+j*70),tx,font=fb,fill=(245,240,235))
            ex=x0+fb.getlength(tx)+22;ey=y+off+40+j*70
            if "❤" in ln:
                d.ellipse([ex,ey-18,ex+24,ey+6],fill=(235,50,80));d.ellipse([ex+18,ey-18,ex+42,ey+6],fill=(235,50,80));d.polygon([(ex+1,ey-2),(ex+41,ey-2),(ex+21,ey+22)],fill=(235,50,80))
            if "😂" in ln:
                if ex+50>W-90: ex,ey=x0,ey+70
                d.ellipse([ex,ey-25,ex+50,ey+25],fill=(255,204,51));d.arc([ex+10,ey-14,ex+22,ey-2],200,340,fill=(80,40,0),width=4);d.arc([ex+28,ey-14,ex+40,ey-2],200,340,fill=(80,40,0),width=4);d.chord([ex+10,ey,ex+40,ey+18],0,180,fill=(120,30,30));d.ellipse([ex-4,ey-6,ex+6,ey+8],fill=(90,180,255));d.ellipse([ex+44,ey-6,ex+54,ey+8],fill=(90,180,255))
        y+=70*len(lines)+60
    pass
    im.save(f"{P}/f/{n:04d}.png")
sr=44100;tt=np.arange(int(dur*sr))/sr;a=np.zeros_like(tt)
for b in np.arange(0,dur,beat):
    i=int(b*sr);e=np.exp(-np.arange(int(0.25*sr))/sr*18);k=np.sin(2*np.pi*(55+60*e)*np.arange(len(e))/sr)*e
    a[i:i+len(e)]+=k[:len(a)-i]*0.6
for b in np.arange(beat/2,dur,beat):
    i=int(b*sr);m=int(0.06*sr);a[i:i+m]+=np.random.randn(min(m,len(a)-i))*np.exp(-np.arange(min(m,len(a)-i))/sr*60)*0.15
a+=0.06*np.sin(2*np.pi*220*tt)
a/=np.abs(a).max()*1.1;open(f"{P}/a.raw","wb").write((a*32767).astype("<i2").tobytes())
fade=dur-1.8
subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(fps),"-i",f"{P}/f/%04d.png","-f","s16le","-ar",str(sr),"-ac","1","-i",f"{P}/a.raw","-af",f"afade=t=out:st={fade:.2f}:d=1.8","-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-shortest",f"{P}/preview.mp4"],check=True)
Image.open(f"{P}/f/{N-5:04d}.png").resize((540,960)).save(f"{P}/poster.jpg",quality=88)
print(dur)
