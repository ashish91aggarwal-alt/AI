# python3 build.py <preview-id> ; builds both nightly previews from skillset/stock/mahadev stills
import sys,subprocess,numpy as np,scipy.io.wavfile as wf
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R='/home/claude/ai'; ST=R+'/skillset/stock/mahadev'; T='/tmp/claude-0/-home-claude-ai/da31cc94-47a6-512f-b361-1dc34656f284/scratchpad/b'
FB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'; FM='/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
P={'Dej_GhPKrkm':dict(top=True,shots=[('s6_aarti',5.5,[('Mata Rani, 2027 mein',FB,68),('jo meri lanka lagaye…',FB,68)]),
   ('m2_diya',4.5,[('…uske peeche apna',FB,68),('SHER chhod dena',FB,92),('',FB,30),('Meen, Mesh, Vrishabh',FB,44),('(Shani sade sati, June 2027 se):',FB,40),('Tathastu',FB,52)])],audio=True),
 'Df3B81PyAE-':dict(top=False,shots=[('s6_aarti',5,[('Dhool maathe lagayi,',FM,54),('tilak ho gaya',FM,54)]),('m3_bells',5,[('Dard ko swar mila',FM,54),('to bhajan ho gaya',FM,54)]),('m4_ganga',5,[('Ant mein Shiv hi',FM,54),('mera pita ho gaya',FM,54)])],audio=False)}
pid=sys.argv[1]; c=P[pid]; out=f'{R}/tarot-talk/previews/{pid}'; parts=[]
for i,(img,dur,lines) in enumerate(c['shots']):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); y=330 if c['top'] else 1250
    sh=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(sh); pos=[]
    for t,f,s in lines:
        F=ImageFont.truetype(f,s); pos.append((t,F,y)); d.text((540,y),t,font=F,fill=(0,0,0,255),anchor='mm',stroke_width=14); y+=int(s*1.3)
    a=sh.getchannel('A').filter(ImageFilter.GaussianBlur(24)).point(lambda v:int(v*.6)); im.paste((0,0,0,255),(0,0),a); d=ImageDraw.Draw(im)
    for t,F,yy in pos: d.text((540,yy),t,font=F,fill='white',anchor='mm')
    im.save(f'{T}/{pid}t{i}.png'); n=int(dur*30); o=f'{T}/{pid}s{i}.mp4'; parts.append(o)
    vf=(f"[0]scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,zoompan=z='1+0.07*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s=1080x1920:fps=30,"
        f"eq=saturation=1.15:gamma=0.9:brightness=-0.12,colorbalance=rs=.05:bs=-.06:rm=.06:bm=-.06,vignette=PI/5[v];[1]format=rgba,fade=in:st=0:d=0.3:alpha=1[t];[v][t]overlay,format=yuv420p")
    subprocess.run(['ffmpeg','-y','-loglevel','error','-loop','1','-i',f'{ST}/{img}.jpg','-loop','1','-i',f'{T}/{pid}t{i}.png','-filter_complex',vf,'-frames:v',str(n),'-c:v','libx264','-preset','veryfast','-crf','20','-r','30',o],check=True)
open(f'{T}/{pid}l.txt','w').write(''.join(f"file '{p}'\n" for p in parts)); END=sum(s[1] for s in c['shots'])
xf=[]; # crossfade-free hard cuts as in ref
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{T}/{pid}l.txt','-c','copy',f'{T}/{pid}silent.mp4'],check=True)
if c['audio']:
    sr=48000;N=int(END*sr);x=np.zeros(N+sr*4);rng=np.random.default_rng(3);tt=np.arange(N)/sr
    def add(s,at,g):
        k=int(at*sr); x[k:k+len(s)]+=s[:len(x)-k]*g
    def bell(f):
        n=int(3*sr);t=np.arange(n)/sr; return sum(np.sin(2*np.pi*f*r*t)*np.exp(-t/d) for r,d in((1,1.4),(2.76,.6),(5.4,.3),(8.9,.15)))
    def dhol():
        n=int(.4*sr);t=np.arange(n)/sr; return np.sin(2*np.pi*(70*t+6*(1-np.exp(-t/.03))))*np.exp(-t/.12)
    rise=0.8; dr=np.zeros(N)
    for f in (130.8,196,261.6): dr+=np.sin(2*np.pi*f*tt+np.sin(2*np.pi*.2*tt))*.08
    x[:N]+=dr*np.clip((tt-rise+.3)/.6,0,1)
    n=int(rise*sr); add(rng.normal(0,1,n)*np.linspace(0,1,n)**3*.3,0,1)  # riser into the music start
    B=60/96
    for k in range(int((END-rise)/B)):
        t0=rise+k*B; add(dhol(),t0,.5 if k%2==0 else .3)
        if k%4==0: add(bell(880),t0,.18)
        if k%2: add(dhol(),t0+B/2,.2)
    x=x[:N]; x*=np.clip((END-tt)/1.8,0,1); x=np.tanh(x); x*=.8/np.abs(x).max()
    wf.write(f'{T}/{pid}a.wav',sr,(np.stack([x,x],1)*32767).astype(np.int16))
    A=R+'/tarot-talk/assets/audio/sfx-library'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{T}/{pid}silent.mp4','-i',f'{T}/{pid}a.wav','-i',f'{A}/whoosh-long-low-01.wav','-i',f'{A}/whoosh-long-mid-01.wav','-filter_complex','[2]aresample=48000,aformat=channel_layouts=stereo,volume=.4[w1];[3]aresample=48000,aformat=channel_layouts=stereo,volume=.3[w2];[1][w1][w2]amix=inputs=3:normalize=0:duration=first,alimiter=limit=.9[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-movflags','+faststart',f'{out}/preview.mp4'],check=True)
else: subprocess.run(['cp',f'{T}/{pid}silent.mp4',f'{out}/preview.mp4'])
subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(END-2),'-i',f'{out}/preview.mp4','-frames:v','1',f'{out}/poster.jpg'])
