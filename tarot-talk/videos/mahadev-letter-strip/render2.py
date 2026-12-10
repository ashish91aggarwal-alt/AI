# MAHADEV letter-strip reveal v4, matched to reference reel DgREMTgIzmA. Pralayam beat grid B=0.6725 s.
# 0-0.67 black | strip i cuts in on beat i+1 (no slide, no divider lines) | letters all together on beat 8
# beats 8-14 full-frame cuts | beat 15 end card. Song cue: Pralayam 0:09.6 (Instagram audio).
import sys,subprocess,numpy as np,glob
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS,B=1080,1920,30,0.667
PH=0.396  # song cut starts at 5.5 s; beats at 5.896+k*0.667; vocals at 11.23 = beat 9 (first full-screen cut)
OUT=sys.argv[1];DUR=18.6;N=7;SW=W/N
src=sorted(glob.glob("src/*.jpg"));FX=[.3,.5,.55,.5,.45,.57,.49]
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf";FB="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
def cover(im,w,h,fx=.5):
    sc=max(w/im.width,h/im.height);im=im.resize((int(im.width*sc+1),int(im.height*sc+1)),Image.LANCZOS)
    x=int(min(max(im.width*fx-w/2,0),im.width-w));y=(im.height-h)//2;return im.crop((x,y,x+w,y+h))
IM=[Image.open(f).convert("RGB") for f in src]
STR=[cover(im,int(SW)+1,H,FX[i]) for i,im in enumerate(IM)]
FULL=[cover(im,W,H,FX[i]) for i,im in enumerate(IM)]+[cover(Image.open("aarti_bw.jpg").convert("RGB"),W,H,.5)]
CUTS=[5,2,6,3,7,1,4]  # aarti, damru, moon, nandi?, ... order of full-frame cuts
CUTS=[5,4,1,2,6,3,0]  # no bw aarti (watermark)
letF=ImageFont.truetype(FONT,64)
def frame(t):
    b=(t-PH)/B+1
    if b>=16: return endcard(t-(PH+15*B))
    if b>=8 and b<16 and int(b)>=9 or (b>=8.0 and int(b)>8):
        k=int(b)-9;idx=CUTS[k%7];f=b-int(b)
        z=1.10-0.05*f if k%2 else 1.04+0.05*f
        z+=0.05*max(0,1-f/0.12)  # punch-in on the hit
        fr=kb(WARM[idx],z,(-1)**k*0.02*f)
        fr=embers(fr,t)
        return np.asarray(overlay(fr,LAB[idx],f))
    can=Image.new("RGB",(W,H),(0,0,0))
    for i in range(N):
        if b>=i+1: can.paste(STR[i],(int(i*SW),0))
    if b>=8:
        d=ImageDraw.Draw(can);a=min(1,(b-8)/0.25)
        for i,ch in enumerate("MAHADEV"):
            d.text((int(i*SW+SW/2),int(H*0.76)),ch,font=letF,anchor="mm",fill=(int(255*a),)*3)
    # tiny flash on each hit
    f=b-int(b)
    if 1<=b<9 and f<0.08: can=Image.blend(can,Image.new("RGB",(W,H),(255,255,255)),0.25*(1-f/0.08))
    return np.asarray(can)
def warm(im):
    a=np.asarray(im).astype(np.float32)/255;a=a**0.95
    a=a*np.array([1.06,1.0,0.88]);a=(a-0.5)*1.08+0.5
    return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
WARM=[warm(f) for f in FULL]
def kb(im,z,dx=0):
    w,h=int(W*z),int(H*z);r=im.resize((w,h));x=int((w-W)/2+dx*W);y=(h-H)//2
    return r.crop((x,y,x+W,y+H))
rng=np.random.default_rng(3);EMB=rng.random((40,4))
def embers(fr,t):
    lay=Image.new("RGBA",(W,H));d=ImageDraw.Draw(lay)
    for x0,sp,sz,ph in EMB:
        y=H-((t*(60+90*sp)+ph*H)%(H*0.9));x=x0*W+25*np.sin(t*1.3+ph*6)
        r=2+4*sz;a=int(160*min(1,(H-y)/300)*(0.6+0.4*np.sin(t*5+ph*9)))
        d.ellipse((x-r,y-r,x+r,y+r),fill=(255,170,60,max(a,0)))
    g=lay.filter(ImageFilter.GaussianBlur(3));return Image.alpha_composite(Image.alpha_composite(fr.convert("RGBA"),g),lay).convert("RGB")
def rays(fr,s):
    lay=Image.new("L",(W//4,H//4));d=ImageDraw.Draw(lay);cx,cy=W//8,-20
    for i in range(9):
        a=np.radians(60+i*7.5+3*np.sin(s*0.6+i));L=H//2
        d.polygon([(cx,cy),(cx+L*np.cos(a-0.035),cy+L*np.sin(a-0.035)),(cx+L*np.cos(a+0.035),cy+L*np.sin(a+0.035))],fill=int(60+30*np.sin(s*1.2+i*2)))
    m=lay.filter(ImageFilter.GaussianBlur(6)).resize((W,H))
    gold=Image.new("RGB",(W,H),(255,214,140));return Image.composite(gold,fr,m.point(lambda v:int(v*0.55)))
LAB=["Kedarnath","Trishul","Damru","Nandi","Rudraksh","Ganga Aarti","Chandra","Ganga Aarti"]
TOPF=ImageFont.truetype(FONT,44);LABF=ImageFont.truetype("fonts/Poppins-Black.ttf",96)
def shade(fr,top=True):
    a=np.asarray(fr).astype(np.float32);g=np.ones((H,1),np.float32)
    g[:420,0]=np.linspace(0.35,1,420)
    g[H-1000:,0]=np.minimum(g[H-1000:,0],np.linspace(1,0.12,1000)**0.7)
    return Image.fromarray((a*g[...,None]).astype(np.uint8))
def overlay(fr,lab,f):
    fr=shade(fr).convert("RGBA");d=ImageDraw.Draw(fr);share_banner(d,fr);fr=fr.convert("RGB");d=ImageDraw.Draw(fr)
    a=int(255*min(1,f/0.2));sc=1.15-0.15*min(1,f/0.2)
    F2=ImageFont.truetype("fonts/Poppins-Black.ttf",int(92*sc));d.text((W//2,H-360),lab.upper(),font=F2,anchor="mm",fill=(255,int(214*a/255),0) if a else (0,0,0),stroke_width=3,stroke_fill=(30,12,0))
    return fr
# ---- held Shiva frame: letter dive + orbit ring (tt-selfie-studio-reel effects) ----
SP=Image.open("shiva_portrait.jpg").convert("RGB");SM=Image.open("shiva_mask.png").convert("L")
_bg=np.asarray(warm(SP)).astype(np.float32);_m=(np.asarray(SM).astype(np.float32)/255)[...,None]
_dusk=_bg*np.array([0.55,0.45,0.42])  # sky/background to dusk, statue keeps its light
SBG=Image.fromarray((_bg*_m+_dusk*(1-_m)).astype(np.uint8))
SFG=Image.merge("RGBA",(*warm(SP).split(),SM))
PB="fonts/Poppins-Black.ttf";PS="fonts/Poppins-SemiBold.ttf";DM="fonts/DMSerifDisplay-Regular.ttf"
RING="OM NAMAH SHIVAYA  ·  OM NAMAH SHIVAYA  ·  "
RF=ImageFont.truetype(PS,34)
def ring_layer(s,front):
    lay=Image.new("RGBA",(W,H));cx,cy,rx,ry=545,290,340,95;n=len(RING);rot=s*0.5
    for k,ch in enumerate(RING):
        a=rot-2*np.pi*k/n;x=cx+rx*np.cos(a);y=cy+ry*np.sin(a)
        if (np.sin(a)>0)!=front: continue
        g=Image.new("RGBA",(50,50));ImageDraw.Draw(g).text((25,25),ch,font=RF,anchor="mm",fill=(246,206,120,235 if front else 150))
        lay.alpha_composite(g,(int(x-25),int(y-25)))
    return lay
PLATE=Image.open("sh_plate.jpg").convert("RGB");SHV=Image.open("sh_shiva.png");FRONT=Image.open("sh_front.png")
_p=np.asarray(warm(PLATE)).astype(np.float32);PLATE_D=Image.fromarray((_p*np.array([0.55,0.45,0.42])).astype(np.uint8))
SHV_W=Image.merge("RGBA",(*warm(SHV.convert("RGB")).split(),SHV.split()[3]))
_f=np.asarray(warm(FRONT.convert("RGB"))).astype(np.float32)*0.8;FRONT_W=Image.merge("RGBA",(*Image.fromarray(_f.astype(np.uint8)).split(),FRONT.split()[3]))
ROOF=942
def eo(x): x=min(max(x,0),1);return 1-(1-x)**3
def halo(s):  # ring text fully behind Shiva, like a halo
    lay=Image.new("RGBA",(W,H));cx,cy,rx,ry=545,330,420,150;n=len(RING);rot=s*0.4
    for k,ch in enumerate(RING):
        a=rot-2*np.pi*k/n;x=cx+rx*np.cos(a);y=cy+ry*np.sin(a)
        g=Image.new("RGBA",(50,50));ImageDraw.Draw(g).text((25,25),ch,font=RF,anchor="mm",fill=(246,206,120,220))
        lay.alpha_composite(g,(int(x-25),int(y-25)))
    return lay
def share_banner(d,img):
    w,h,y=880,96,150
    gl=Image.new("RGBA",(W,H));gd=ImageDraw.Draw(gl);gd.rounded_rectangle((W//2-w//2-10,y-h//2-10,W//2+w//2+10,y+h//2+10),radius=58,fill=(255,170,60,120))
    img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(14)))
    d=ImageDraw.Draw(img)
    d.rounded_rectangle((W//2-w//2,y-h//2,W//2+w//2,y+h//2),radius=48,fill=(60,16,6,235),outline=(246,206,120),width=4)
    d.text((W//2,y),"Mahadev ka ashirwaad sabko bhejiye",font=ImageFont.truetype(PB,40),anchor="mm",fill=(255,226,150))
def endcard(s):
    z=1.0+0.04*min(s/8,1)
    def zz(im): return im.resize((int(W*z),int(H*z))).crop((int(W*(z-1)/2),int(H*(z-1)/2),int(W*(z-1)/2)+W,int(H*(z-1)/2)+H))
    bg=rays(zz(PLATE_D),s).convert("RGBA")
    # MAHADEV rises from behind the roof (clipped above the roof line), behind Shiva
    e=eo((s-0.3)/1.2);txt=Image.new("RGBA",(W,H));ImageDraw.Draw(txt).text((W//2,int(560+420*(1-e))),"MAHADEV",font=ImageFont.truetype(DM,215),anchor="mm",fill=(246,206,120,255))
    clip=Image.new("L",(W,H),0);ImageDraw.Draw(clip).rectangle((0,0,W,ROOF),fill=255)
    txt.putalpha(Image.fromarray(np.minimum(np.asarray(txt.split()[3]),np.asarray(clip))));bg.alpha_composite(txt)
    if s>B*2: bg.alpha_composite(halo(s))
    # Shiva rises from behind the roof; Nandi and the roof stay still in front (depth)
    off=int(320*(1-eo(s/1.8)));sh=zz(SHV_W);lay=Image.new("RGBA",(W,H));lay.alpha_composite(sh,(0,off))
    la=np.asarray(lay).copy();la[ROOF:,:,3]=0;bg.alpha_composite(Image.fromarray(la))
    bg.alpha_composite(FRONT_W)
    fr=embers(bg.convert("RGB"),s+20);fr=shade(fr)
    a=np.asarray(fr).astype(np.float32);g=np.ones((H,1),np.float32);y=np.arange(H)
    g[:,0]=1-0.55*np.clip(1-np.abs(y-1320)/420,0,1)**0.6;fr=Image.fromarray((a*g[...,None]).astype(np.uint8)).convert("RGBA")
    d=ImageDraw.Draw(fr);share_banner(d,fr);d=ImageDraw.Draw(fr)
    def fade(t0,d0=0.3): return int(255*min(1,max(0,(s-t0)/d0)))
    A=fade(B*3)
    if A:
        L=Image.new("RGBA",(W,H));ImageDraw.Draw(L).text((W//2,1080),"Is hafte Mahadev ka sandesh jaanne ke liye",font=ImageFont.truetype(PS,42),anchor="mm",fill=(255,255,255,A));fr.alpha_composite(L);d=ImageDraw.Draw(fr)
    e=min(1,max(0,(s-B*4)/0.2))
    if e>0:
        sc=1.25-0.25*e;d.text((W//2,1190),"CONSULTATION",font=ImageFont.truetype(PB,int(104*sc)),anchor="mm",fill=(255,int(214*e),0,255),stroke_width=4,stroke_fill=(30,12,0))
    e=min(1,max(0,(s-B*5.5)/0.3))
    if e>0:
        p=1+0.035*np.sin((s-B*5.5)/B*np.pi);bw,bh=int(700*p),int(130*p);cy=1340
        d.rounded_rectangle((W//2-bw//2,cy-bh//2,W//2+bw//2,cy+bh//2),radius=bh//2,fill=(int(205*e),int(30*e),int(35*e),255),outline=(int(255*e),)*3,width=5)
        d.text((W//2,cy),"Book karein: Link in Bio",font=ImageFont.truetype(PB,50),anchor="mm",fill=(int(255*e),)*3)
    return np.asarray(fr.convert("RGB"))
def _old_endcard(s):
    can=Image.fromarray(np.asarray(FULL[5].filter(ImageFilter.GaussianBlur(18)))).point(lambda v:v*0.35)
    d=ImageDraw.Draw(can);e=min(1,s/0.4);A=int(255*e)
    d.text((W//2,700),"M A H A D E V",font=ImageFont.truetype(FONT,80),anchor="mm",fill=(A,A,A))
    d.text((W//2,880),"Is hafte",font=ImageFont.truetype(FONT,64),anchor="mm",fill=(A,A,A))
    d.text((W//2,970),"Mahadev ka sandesh",font=ImageFont.truetype(FONT,64),anchor="mm",fill=(A,A,A))
    e2=min(1,max(0,(s-0.67)/0.3));A2=int(255*e2)
    if A2: d.text((W//2,1170),"Comment  OM",font=ImageFont.truetype(FB,80),anchor="mm",fill=(int(246*e2),int(206*e2),int(120*e2)))
    return np.asarray(can)
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-t",str(DUR),"-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-shortest",OUT],stdin=subprocess.PIPE)
for k in range(int(DUR*FPS)): p.stdin.write(np.ascontiguousarray(frame(k/FPS)).tobytes())
p.stdin.close();p.wait()
