import sys,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S="/home/claude/ai/skillset/stock/mahadev/"
W,H,FPS,B,PH=1080,1920,30,0.667,0.396;DUR=12.8;N=7;SW=W/N
F=["s1_kedarnath","m3_bells","m1_flame","s4_nandi","m2_diya","s6_aarti","m4_ganga"]
LAB=["Kedarnath","Mandir ki ghanti","Aarti ki jyot","Nandi","Diya","Ganga Aarti","Kashi"]
FX=[.5,.5,.5,.5,.5,.5,.5]
SER="/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf";BO="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def cover(im,w,h,fx=.5):
    sc=max(w/im.width,h/im.height);im=im.resize((int(im.width*sc+1),int(im.height*sc+1)),Image.LANCZOS)
    x=int(min(max(im.width*fx-w/2,0),im.width-w));y=(im.height-h)//2;return im.crop((x,y,x+w,y+h))
def warm(im):
    a=np.asarray(im).astype(np.float32)/255;a=a**0.95*np.array([1.06,1,.88]);a=(a-.5)*1.08+.5
    return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
IM=[Image.open(S+f+".jpg").convert("RGB") for f in F]
STR=[cover(im,int(SW)+3,H) for im in IM];FULL=[warm(cover(im,int(W*1.2),int(H*1.2))) for im in IM]
LF=ImageFont.truetype(SER,72);LB=ImageFont.truetype(BO,88)
def beat(t): return (t-PH)/B+1
def shade(a):
    g=np.ones((H,1),np.float32);g[H-900:,0]=np.linspace(1,.25,900);return (a*g[...,None]).astype(np.uint8)
def full(k,f):
    im=FULL[k];z=(1.0+0.04*f if k%2 else 1.04-0.04*f)+0.04*max(0,1-f/0.12)
    w,h=int(W*z),int(H*z);r=im.resize((w,h))
    x=(r.width-W)//2;y=(r.height-H)//2;fr=Image.fromarray(shade(np.asarray(r.crop((x,y,x+W,y+H))).astype(np.float32)))
    d=ImageDraw.Draw(fr);a=min(1,f/0.2);d.text((W//2,H-360),LAB[k].upper(),font=LB,anchor="mm",fill=(255,int(214*a),0),stroke_width=4,stroke_fill=(30,12,0))
    return fr
ENDBG=Image.fromarray((np.asarray(FULL[0].resize((W,H)).filter(ImageFilter.GaussianBlur(14))).astype(np.float32)*0.4).astype(np.uint8))
def endcard(s):
    fr=ENDBG.copy();d=ImageDraw.Draw(fr)
    def A(t0): return min(1,max(0,(s-t0)/0.3))
    a=A(0);d.text((W//2,760),"M A H A D E V",font=ImageFont.truetype(SER,86),anchor="mm",fill=(int(246*a),int(206*a),int(120*a)))
    a=A(B);d.text((W//2,960),"Is hafte Mahadev ka sandesh",font=ImageFont.truetype(SER,52),anchor="mm",fill=(int(255*a),)*3)
    d.text((W//2,1030),"jaanne ke liye",font=ImageFont.truetype(SER,52),anchor="mm",fill=(int(255*a),)*3)
    e=A(2*B)
    if e: sc=1.2-0.2*e;d.text((W//2,1170),"CONSULTATION",font=ImageFont.truetype(BO,int(100*sc)),anchor="mm",fill=(255,int(214*e),0),stroke_width=4,stroke_fill=(30,12,0))
    e=A(3*B)
    if e:
        p=1+0.04*np.sin((s-3*B)/B*np.pi);bw,bh=int(700*p),int(130*p);cy=1340
        d.rounded_rectangle((W//2-bw//2,cy-bh//2,W//2+bw//2,cy+bh//2),radius=bh//2,fill=(int(205*e),int(30*e),int(35*e)),outline=(int(255*e),)*3,width=5)
        d.text((W//2,cy),"Book karein: Link in Bio",font=ImageFont.truetype(BO,48),anchor="mm",fill=(int(255*e),)*3)
    return fr
def frame(t):
    b=beat(t)
    if b>=16: return endcard(t-(PH+15*B))
    if b>=9: k=int(b)-9;return full(k,b-int(b))
    can=Image.new("RGB",(W,H))
    for i in range(N):
        if b>=i+1: can.paste(STR[i],(int(round(i*SW)),0))
    if b>=8:
        d=ImageDraw.Draw(can);a=min(1,(b-8)/0.12)
        for i,ch in enumerate("MAHADEV"): d.text((int(i*SW+SW/2),int(H*.76)),ch,font=LF,anchor="mm",fill=(int(255*a),)*3,stroke_width=2,stroke_fill=(0,0,0))
    f=b-int(b)
    if 1<=b<9 and f<0.08: can=Image.blend(can,Image.new("RGB",(W,H),(255,)*3),0.25*(1-f/0.08))
    return can
OUT=sys.argv[1]
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-t",str(DUR),"-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-shortest",OUT],stdin=subprocess.PIPE)
for k in range(int(DUR*FPS)): p.stdin.write(np.asarray(frame(k/FPS).convert("RGB")).tobytes())
p.stdin.close();p.wait()
