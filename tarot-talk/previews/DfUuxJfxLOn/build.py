# python3 build.py <workdir with o5.jpg (iNat 613499459) and sky.mp4 (Pexels 12279909)> <out.mp4>
import sys,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFilter,ImageFont
W=sys.argv[1]; OUT=sys.argv[2]; D=8; FPS=30; S=1.5
im=cv2.resize(cv2.imread(f'{W}/o5.jpg'),(1200,800),interpolation=cv2.INTER_AREA)
m=np.full((800,1200),cv2.GC_BGD,np.uint8)
hull=np.array([[330,330],[400,220],[520,165],[640,185],[730,240],[785,320],[800,420],[860,540],[905,650],[915,800],[200,800],[225,680],[300,560],[335,440]])
cv2.fillPoly(m,[hull],cv2.GC_PR_FGD)
core=np.array([[380,350],[430,250],[530,205],[640,220],[710,270],[740,340],[760,440],[820,560],[860,660],[870,800],[250,800],[270,700],[350,570],[385,450]])
cv2.fillPoly(m,[core],cv2.GC_FGD)
cv2.grabCut(im,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
a=((m==1)|(m==3)).astype(np.float32)
a=cv2.ximgproc.guidedFilter(im,a,9,1e-4*255*255) if hasattr(cv2,'ximgproc') else cv2.GaussianBlur(a,(0,0),2)
a=cv2.GaussianBlur(np.clip((a-.32)/.62,0,1),(0,0),1.1)
# sad-face warp: (cx,cy,radius,dx,dy) = move content by dx,dy
yy,xx=np.mgrid[0:800,0:1200].astype(np.float32); mx,my=xx.copy(),yy.copy()
for cx,cy,r,dx,dy in [(585,335,26,2,-13),(622,335,24,-2,-13),(520,340,24,-2,9),(688,335,22,2,9),(560,515,20,-5,13),(668,510,20,5,13),(615,508,20,0,-7),(550,395,24,0,5),(652,390,24,0,5)]:
    g=np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*r*r)); mx-=dx*g; my-=dy*g
im=cv2.remap(im,mx,my,cv2.INTER_CUBIC)
K=2; w,h=int(1200*S),int(800*S)
rgba=np.dstack([cv2.cvtColor(im,cv2.COLOR_BGR2RGB),(a*255).astype(np.uint8)])
mk=Image.fromarray(rgba).resize((w*K,h*K),Image.LANCZOS)
P=lambda x,y:(x*S*K,y*S*K)
def layer(): return Image.new('RGBA',mk.size,(0,0,0,0))
def blob(pts,fill,blur):
    l=layer(); ImageDraw.Draw(l).polygon([P(*p) for p in pts],fill=fill); return l.filter(ImageFilter.GaussianBlur(blur))
def line(pts,width,fill,blur):
    l=layer(); d=ImageDraw.Draw(l); q=[P(*p) for p in pts]; d.line(q,fill=fill,width=int(width*S*K),joint='curve')
    for x,y in (q[0],q[-1]): r=width*S*K/2; d.ellipse([x-r,y-r,x+r,y+r],fill=fill)
    return l.filter(ImageFilter.GaussianBlur(blur))
def smooth(pts):
    from scipy.interpolate import make_interp_spline
    p=np.array(pts,float); k=min(3,len(p)-1); u=np.linspace(0,1,len(p)); return [tuple(v) for v in make_interp_spline(u,p,k=k)(np.linspace(0,1,40))]
# wet eyes + tear tracks
tr=[[(538,388),(534,415),(538,445),(533,480),(538,512)],[(566,390),(570,420),(566,450)],[(652,382),(660,412),(657,445),(664,480),(660,505)]]
for t in map(smooth,tr):
    for wd,c,b in ((8,(110,20,30,80),6),(5.5,(220,235,250,85),4),(1.5,(255,255,255,170),2.5)): mk.alpha_composite(line(t,wd,c,b))
drops=[]
for x,y in ((538,516),(660,509)):
    l=layer(); d=ImageDraw.Draw(l); X,Y=P(x,y); r=5.2*S*K
    d.polygon([(X-r*.8,Y),(X,Y-2.4*r),(X+r*.8,Y)],fill=(205,228,250,200)); d.ellipse([X-r,Y-r,X+r,Y+r],fill=(205,228,250,215)); d.ellipse([X-r*.5,Y-r*.5,X,Y+r*.1],fill=(255,255,255,255))
    l=l.filter(ImageFilter.GaussianBlur(2)); drops.append(l)
for x,y in ((550,377),(652,371)): mk.alpha_composite(line(smooth([(x-17,y-2),(x,y+6),(x+17,y-3)]),4.5,(235,245,255,170),4))
for x,y in ((543,362),(645,356)):
    l=layer(); X,Y=P(x,y); r=4.5*S*K; ImageDraw.Draw(l).ellipse([X-r,Y-r,X+r,Y+r],fill=(255,255,255,240)); mk.alpha_composite(l.filter(ImageFilter.GaussianBlur(1.5)))
# phone in its own upright canvas, then rotated
def phone():
    pw,ph=250,760; l=Image.new('RGBA',(pw,ph),(0,0,0,0))
    g=np.zeros((ph,pw,4),np.uint8); x=np.linspace(0,1,pw)
    v=150+75*np.exp(-((x-.28)/.13)**2)+25*np.exp(-((x-.85)/.08)**2)-55*np.clip((x-.45)/.5,0,1)
    n=np.random.default_rng(1).normal(0,7,(ph,pw)); n=cv2.GaussianBlur(n,(0,0),1.2)*1.6+12*np.sin(np.linspace(0,3,ph))[:,None]; base=np.clip(v[None]+n,0,255)
    g[...,0]=base*.97; g[...,1]=base*.985; g[...,2]=np.clip(base*1.03,0,255); g[...,3]=255
    mask=Image.new('L',(pw,ph),0); d=ImageDraw.Draw(mask); d.rounded_rectangle([12,10,pw-12,372],46,fill=255); d.rounded_rectangle([12,384,pw-12,ph-10],46,fill=255); d.rectangle([40,360,pw-40,396],fill=255)
    l.paste(Image.fromarray(g),(0,0),mask); d=ImageDraw.Draw(l)
    d.rounded_rectangle([12,10,pw-12,372],46,outline=(95,98,108,255),width=5); d.rounded_rectangle([12,384,pw-12,ph-10],46,outline=(95,98,108,255),width=5)
    d.rounded_rectangle([30,358,pw-30,398],18,fill=(120,124,134,255),outline=(70,72,80,255),width=4); d.line([44,370,pw-44,370],fill=(225,228,235,255),width=5)
    d.rounded_rectangle([58,80,pw-58,210],16,fill=(28,32,44,255),outline=(215,218,226,255),width=5); d.polygon([(66,88),(130,88),(90,202),(66,202)],fill=(80,92,120,255))
    d.ellipse([105,255,145,295],fill=(30,32,40,255),outline=(220,222,230,255),width=5); d.ellipse([116,264,126,274],fill=(150,170,210,255))
    d.rounded_rectangle([190,-20,222,30],8,fill=(60,62,70,255))
    return l.filter(ImageFilter.GaussianBlur(1.6))
ph=phone().resize((int(250*.56*K),int(760*.56*K)),Image.LANCZOS).rotate(24,expand=True,resample=Image.BICUBIC)
px,py=int(P(358,0)[0]),int(P(0,362)[1])
def put(l,x,y,op=1):
    b=layer(); b.paste(l,(x,y),l); return b
sh=put(ph,px+14*K,py+16*K); al=np.array(sh)[...,3]; s=np.zeros((*al.shape,4),np.uint8); s[...,:3]=(45,20,15); s[...,3]=al*.55
sh=Image.fromarray(s).filter(ImageFilter.GaussianBlur(14*K)); A=np.array(mk)[...,3]; t=np.array(sh); t[...,3]=np.minimum(t[...,3],A); mk.alpha_composite(Image.fromarray(t))
# forearm: the monkey's own chest fur, masked to an arm shape
arm=np.zeros(A.shape,np.uint8); cv2.fillPoly(arm,[np.array([P(*p) for p in [(240,860),(262,700),(300,610),(350,548),(405,545),(425,590),(418,660),(412,740),(415,860)]],np.int32)],255)
fr=np.random.default_rng(3).normal(0,1,A.shape).astype(np.float32); fr=cv2.GaussianBlur(fr,(0,0),3); fr=np.clip(fr/fr.std(),-2.2,2.2)
soft=cv2.GaussianBlur(arm.astype(np.float32)/255,(0,0),9); soft=np.clip((soft-.5+fr*.13)/.22+.5,0,1); soft=cv2.GaussianBlur(soft,(0,0),2)
src=np.array(mk); off=int(150*S*K); tex=np.roll(src[...,:3],-off,1); xs=np.linspace(0,1,A.shape[1])
edge=cv2.GaussianBlur(soft,(0,0),22); shade=1.2+.25*edge
hand=layer()
rim=Image.fromarray(np.dstack([np.full((*A.shape,3),(40,28,20),np.uint8),np.clip(cv2.GaussianBlur(soft,(0,0),16)*90*(A/255),0,255).astype(np.uint8)])); 
armim=Image.fromarray(np.dstack([np.clip(tex*shade[...,None],0,255).astype(np.uint8),(np.clip(soft,0,1)*255).astype(np.uint8)]))
mk.alpha_composite(put(ph,px,py)); mk.alpha_composite(rim); mk.alpha_composite(armim)
# four curled fingers over the phone back
def finger(x0,y0,x1,y1,wd):
    for dw,c,b,ox,oy in ((7,(30,16,12,120),9,2,5),(0,(104,66,58,255),1.5,0,0),(-9,(146,98,86,255),5,-1,-3),(-20,(190,142,126,190),6,-2,-5)):
        if wd+dw>2: mk.alpha_composite(line([(x0+ox,y0+oy),((x0+x1)/2+ox,(y0+y1)/2-4+oy),(x1+ox,y1+oy)],wd+dw,c,b))
    mk.alpha_composite(line([(x1-1,y1-4),(x1+5,y1-1)],9,(62,44,42,235),2)); mk.alpha_composite(line([(x1-1,y1-6),(x1+3,y1-4)],2.5,(200,175,168,200),2))
    for k in (.35,.42): 
        xx_=x0+(x1-x0)*k; yy_=y0+(y1-y0)*k; mk.alpha_composite(line([(xx_-3,yy_-wd*.35),(xx_+3,yy_+wd*.3)],1.3,(80,45,40,150),2))
for f in ((377,566,442,540,25),(384,545,450,512,27),(380,521,446,483,27),(374,499,434,456,25)): finger(*f)
# fur tuft hides the knuckle join
tuft=np.zeros(A.shape,np.uint8); cv2.fillPoly(tuft,[np.array([P(*p) for p in [(300,640),(335,530),(358,492),(378,500),(388,540),(392,590),(380,640)]],np.int32)],255)
ts=cv2.GaussianBlur(tuft.astype(np.float32)/255,(0,0),9); ts=cv2.GaussianBlur(np.clip((ts-.5+fr*.16)/.2+.5,0,1),(0,0),1.6)
mk.alpha_composite(Image.fromarray(np.dstack([np.clip(tex*1.35,0,255).astype(np.uint8),(np.clip(ts,0,1)*255).astype(np.uint8)])))
mk=mk.resize((w,h),Image.LANCZOS)
# warm the cut-out to the dawn light
q=np.array(mk).astype(np.float32); q[...,0]*=1.10; q[...,1]*=.99; q[...,2]*=.90; q[...,:3]=(q[...,:3]/255-.5)*1.12*255+.51*255; mk=Image.fromarray(np.clip(q,0,255).astype(np.uint8))
mon=Image.new('RGBA',(1080,1920),(0,0,0,0)); mon.paste(mk,(540-int(555*S),1920-h),mk)
# text
tx=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(tx)
f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',66)
for i,l in enumerate(['Me calling Bhagwan to','make sure I\u2019m not on his','\u201cStrongest Soldiers\u201d','list for 2027']): d.text((540,530+i*88),l,font=f,fill='white',anchor='mm',stroke_width=7,stroke_fill=(15,8,10))
fb=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',330)
big=Image.new('RGBA',(1080,1920),(0,0,0,0)); ImageDraw.Draw(big).text((540,285),'2027',font=fb,fill=(255,244,214,105),anchor='mm'); big=big.filter(ImageFilter.GaussianBlur(5))
big.save(f'{W}/big.png'); mon.save(f'{W}/mon.png')
for i,l in enumerate(drops):
    o=Image.new('RGBA',(1080,1920),(0,0,0,0)); l=l.resize((w,h),Image.LANCZOS); o.paste(l,(540-int(555*S),1920-h),l); o.save(f'{W}/d{i}.png'); tx.save(f'{W}/tx.png')
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{W}/sky.mp4','-loop','1','-i',f'{W}/big.png','-loop','1','-i',f'{W}/mon.png','-loop','1','-i',f'{W}/tx.png','-loop','1','-i',f'{W}/d0.png','-loop','1','-i',f'{W}/d1.png','-filter_complex',
 "[0]fps=30,scale=1188:2112,crop=1080:1920:54:96,split[u][l];[u]eq=contrast=1.1:saturation=1.1,colorbalance=rs=.14:bs=-.06:rm=.22:gm=.02:bm=-.16:rh=.08:bh=-.14,format=gbrp[u1];[l]eq=contrast=1.12:saturation=1.5,colorbalance=rs=.28:gs=-.04:bs=.12:rm=.34:gm=-.13:bm=.07:rh=.10:gh=-.05:bh=-.10,format=gbrap,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*clip((Y-880)/160,0,1)'[l1];[u1][l1]overlay=format=gbrp[s];[s][1]overlay[a];[a][2]overlay[b0];[4]fps=30,format=rgba[p];[5]fps=30,format=rgba[q];[b0][p]overlay=y='-178+178*min(mod(t,2.6)/1.9,1)'[b1];[b1][q]overlay=y='-178+178*min(mod(t+1.2,2.6)/1.9,1)'[b];[b][3]overlay,format=yuv420p[v]",'-map','[v]','-t',str(D),'-c:v','libx264','-preset','veryfast','-crf','18',f'{W}/silent.mp4'],check=True)
# audio: Indian ring-back (400 Hz x 25 Hz, 0.4/0.2/0.4/2.0) + soft A-minor pad that swells in
sr=48000; t=np.arange(D*sr)/sr; c=t%3.0; g=((c<.4)|((c>=.6)&(c<1.0))).astype(float); g=np.convolve(g,np.hanning(480)/np.hanning(480).sum(),'same')
ring=np.sin(2*np.pi*400*t)*(.6+.4*np.sin(2*np.pi*25*t))*g*.20
pad=np.zeros_like(t)
for st,ch in ((0,(110,220,261.6,329.6)),(4,(87.3,174.6,220,261.6))):
    e=np.clip((t-st+ (1 if st else 0))/1.6,0,1)*np.clip((st+5-t)/1.6,0,1)
    for fq in ch:
        for dt in (-.35,.35): pad+=np.sin(2*np.pi*(fq+dt)*t)*e*.028
x=(ring+pad)*np.clip((D-t)/1.5,0,1)
x=np.stack([x,x],1); import scipy.io.wavfile as wf; wf.write(f'{W}/a.wav',sr,(np.clip(x,-1,1)*32767).astype(np.int16))
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{W}/silent.mp4','-i',f'{W}/a.wav','-c:v','copy','-c:a','aac','-b:a','192k','-af','volume=5dB,alimiter=limit=0.9','-shortest','-movflags','+faststart',OUT],check=True)
