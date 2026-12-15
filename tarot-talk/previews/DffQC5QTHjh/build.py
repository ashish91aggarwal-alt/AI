# python3 build.py <painting_full.jpg> <outdir>  (painting: Wellcome V0018247, public domain)
import sys,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
im=Image.open(sys.argv[1]).convert('RGB');out=sys.argv[2];k=im.width/1000
x0,y0,w=372,250,392;h=w*16/9
c=im.crop([int(v*k) for v in(x0,y0,x0+w,y0+h)]).resize((1080,1920),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2))
a=np.asarray(c).astype(float)/255
l=a.mean(2,keepdims=True)
blue=np.clip((a[...,2:]-a[...,:1])*3,0,1)*(l<.27)                       # navy ground only
a=a*(1-blue*.75)+blue*.75*(l*np.array([.45,1.75,1.05]))                 # -> emerald
a=a*(1+np.array([.07,.0,-.17])*l)                                       # warm highlights
a=np.clip(a,0,1);a=a*.93-.05*np.sin(2*np.pi*a)*.6
yy,xx=np.mgrid[0:1920,0:1080];r=np.hypot((xx-540)/760,(yy-800)/1250)
a*=(1-.8*np.clip(r-.4,0,1)**1.1)[...,None]
a+=np.random.default_rng(1).normal(0,.012,a.shape[:2])[...,None]
b=Image.fromarray((np.clip(a,0,1)*255).astype('uint8'));b.save(out+'/s_base.png')
t=Image.new('RGBA',b.size);g=np.zeros((1920,1080,4),'uint8');g[...,3]=(165*np.exp(-((yy-1400)/190.)**2)).astype('uint8');t=Image.fromarray(g)
d=ImageDraw.Draw(t);f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf',62)
for i,s in enumerate(['Jiska intezaar hai,','woh bhi soch raha hai']):d.text((500,1365+i*84),s,font=f,fill='#fbeecb',anchor='mm')
t.save(out+'/s_text.png')
subprocess.run(['ffmpeg','-y','-loglevel','error','-loop','1','-t','10','-r','30','-i',out+'/s_base.png','-loop','1','-t','10','-r','30','-i',out+'/s_text.png','-filter_complex','[1]format=rgba,fade=t=in:st=7:d=0.5:alpha=1[t];[0][t]overlay,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','18',out+'/s_silent.mp4'],check=True)
