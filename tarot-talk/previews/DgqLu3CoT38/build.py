# python3 build.py <workdir with the Pexels clips named below> <out.mp4>
import sys,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import scipy.io.wavfile as wf
W,OUT=sys.argv[1:3]; B=60/109; FPS=30; END=12.6
# file, in-point s, crop x centre (0-1), zoom, extra eq, lines
SH=[('open',1,.50,1.18,0,'brightness=0',['2027 ke liye aapko','dher saara Vitamin C:']),
('cash',1,.50,1.0,.6,'brightness=-0.05:saturation=0.75,colorbalance=rm=.06:gm=-.05',['Cash']),('car2',2,.335,1.12,.6,'brightness=0.05:contrast=1.15,colorbalance=rm=.06:bm=-.05',['Career']),
('conf2',0,.50,1.9,.6,'saturation=0.6:gamma=1.15',['Confidence']),('cla',2,.5,1.0,.6,'brightness=-0.08',['Clarity']),
('calm',2,.27,1.05,.3,'brightness=0.06:contrast=1.1,colorbalance=rm=.05:bm=-.04',['Calm']),('cel2',4.5,.55,1.25,.6,'brightness=0.06:contrast=1.15,colorbalance=rm=.07:bm=-.06',['Celebration']),
('con2',2,.55,1.2,.6,'brightness=-0.03',['Connection']),('cos',0,.50,1.0,.6,'brightness=0.05:contrast=1.15',['Cosmic','blessings'])]
cuts=[0]+[round((6+2*i)*B*FPS) for i in range(8)]+[round(END*FPS)]
print([c/FPS for c in cuts])
F=f'{W}/Playfair.ttf'
parts=[]
for i,(n,ss,cx,z,cy,eq,tx) in enumerate(SH):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); f=ImageFont.truetype(F,78 if i==0 else 104); f.set_variation_by_axes([600])
    y0=200 if i==0 else 960-(len(tx)-1)*62; lh=100 if i==0 else 124
    sh=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(sh)
    for k,l in enumerate(tx): d.text((540,y0+k*lh),l,font=f,fill=(0,0,0,255),anchor='mm',stroke_width=16)
    a=sh.getchannel('A').filter(ImageFilter.GaussianBlur(26)).point(lambda v:int(min(255,v*1.0)*(.62 if i!=1 else .9))); im.paste((0,0,0,255),(0,0),a)
    s2=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(s2)
    for k,l in enumerate(tx): d.text((540,y0+k*lh+3),l,font=f,fill=(0,0,0,170),anchor='mm')
    im.alpha_composite(s2.filter(ImageFilter.GaussianBlur(4))); d=ImageDraw.Draw(im)
    for k,l in enumerate(tx): d.text((540,y0+k*lh),l,font=f,fill='white',anchor='mm')
    im.save(f'{W}/t{i}.png'); nf=cuts[i+1]-cuts[i]
    rt=eval(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=avg_frame_rate','-of','csv=p=0',f'{W}/{n}.mp4'],capture_output=True,text=True).stdout.strip().strip(','))
    pre='fps=30' if rt>31 else 'setpts=N/30/TB'  # play 24/25 fps clips frame-for-frame at 30 (no duplicate-frame judder)
    vf=f"[0]{pre},scale='trunc(max(1080,1920*iw/ih)*{z}/2)*2':'trunc(max(1920,1080*ih/iw)*{z}/2)*2':flags=lanczos,crop=1080:1920:'min(max(iw*{cx}-540,0),iw-1080)':'(ih-1920)*{cy}',eq={eq},eq=saturation=1.08,colorbalance=rs=.04:bs=-.05:rm=.07:bm=-.07:rh=.04:bh=-.05,setsar=1[v];[v][1]overlay,format=yuv420p"
    o=f'{W}/s{i}.mp4'; parts.append(o)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(ss),'-i',f'{W}/{n}.mp4','-loop','1','-i',f'{W}/t{i}.png','-filter_complex',vf,'-frames:v',str(nf),'-an','-c:v','libx264','-preset','veryfast','-crf','21','-r','30',o],check=True)
open(f'{W}/l.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{W}/l.txt','-c','copy',f'{W}/silent.mp4'],check=True)
# groove: dhol low/high, shaker, plucked melody (D major pentatonic)
sr=48000; N=int(END*sr); x=np.zeros(N+sr*3); rng=np.random.default_rng(5)
def add(s,at,g):
    i=int(at*sr); 
    if 0<=i<N: x[i:i+len(s)]+=s[:len(x)-i]*g
def env(n,d): return np.exp(-np.arange(n)/sr/d)
def low(): n=int(.35*sr); t=np.arange(n)/sr; return np.sin(2*np.pi*(62*t+ 5*(1-np.exp(-t/.03))))*env(n,.11)
def high(): n=int(.12*sr); t=np.arange(n)/sr; return (np.sin(2*np.pi*330*t)+.6*np.sin(2*np.pi*545*t)+.5*rng.normal(0,1,n))*env(n,.025)
def shk(): n=int(.05*sr); s=rng.normal(0,1,n); return np.diff(s,prepend=0)*env(n,.012)
def pl(fr,d=.45):
    n=int(1.8*sr); t=np.arange(n)/sr; return sum(np.sin(2*np.pi*fr*k*t)*np.exp(-t*k/d/1.6)/k**1.3 for k in range(1,7))*np.minimum(1,t/.003)
nt=lambda m:440*2**((m-69)/12)
last=20 # beat of the final cut (11.0 s); drums resolve there
for b in range(last+1):
    t=b*B; full=b>=6
    add(low(),t,.55 if b%2==0 else .30)
    if b==last: break
    if full:
        for o in (.5,.75): add(high(),t+o*B,.13)
        if b%2: add(high(),t,.18)
        add(low(),t+.5*B,.22)
        for o in (0,.25,.5,.75): add(shk(),t+o*B,.05)
    else:
        add(shk(),t+.5*B,.05); add(high(),t+.5*B,.09)
mel=[74,78,81,78,76,78,83,81,78,76,74,76,78,81,86,83,81,78,76,78]
for b,m in enumerate(mel): add(pl(nt(m)),b*B,.15); (b>=6) and add(pl(nt(m-12)),(b+.5)*B,.07)
for k,m in enumerate((74,78,81,86)): add(pl(nt(m),1.3),last*B+k*.07,.17)
for b in range(0,last,2): add(pl(nt((50,45,47,43)[(b//2)%4])),b*B,.16)
add(pl(nt(38),1.6),last*B,.22)
n=int(.28*sr); add(np.diff(rng.normal(0,1,n),prepend=0)*np.linspace(0,1,n)**3,6*B-.28,.14)
x=x[:N]; ir=np.zeros(int(.9*sr)); ir[0]=1; ir+=rng.normal(0,1,len(ir))*env(len(ir),.22)*.012
from scipy.signal import fftconvolve
x=fftconvolve(x,ir)[:N]; x=np.tanh(x*1.2); t=np.arange(N)/sr; x*=np.clip((END-t)/1.5,0,1); x*=.8/np.abs(x).max()
wf.write(f'{W}/a.wav',sr,(np.stack([x,x],1)*32767).astype(np.int16))
A='/home/claude/ai/tarot-talk/assets/audio/sfx-library'
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{W}/silent.mp4','-i',f'{W}/a.wav','-i',f'{A}/whoosh-short-mid-01.wav','-filter_complex',f'[2]aresample=48000,aformat=channel_layouts=stereo,volume=.35[w];[1][w]amix=inputs=2:normalize=0:duration=first,volume=-5.5dB,alimiter=limit=.9[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(END),'-movflags','+faststart',OUT],check=True)
