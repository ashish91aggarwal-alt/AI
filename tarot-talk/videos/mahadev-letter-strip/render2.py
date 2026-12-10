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
        k=int(b)-9;idx=CUTS[k%7];im=FULL[idx];z=1+0.06*(b-int(b))
        fr=im.resize((int(W*z),int(H*z))).crop((int(W*(z-1)/2),int(H*(z-1)/2),int(W*(z-1)/2)+W,int(H*(z-1)/2)+H))
        return np.asarray(overlay(fr,LAB[idx],b-int(b)))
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
LAB=["Kedarnath","Trishul","Damru","Nandi","Rudraksh","Ganga Aarti","Chandra","Ganga Aarti"]
TOPF=ImageFont.truetype(FONT,44);LABF=ImageFont.truetype(FB,58)
def shade(fr,top=True):
    a=np.asarray(fr).astype(np.float32);g=np.ones((H,1),np.float32)
    g[:420,0]=np.linspace(0.35,1,420)
    g[H-1000:,0]=np.minimum(g[H-1000:,0],np.linspace(1,0.12,1000)**0.7)
    return Image.fromarray((a*g[...,None]).astype(np.uint8))
def overlay(fr,lab,f):
    fr=shade(fr);d=ImageDraw.Draw(fr)
    d.rounded_rectangle((W//2-330,190,W//2+330,270),radius=40,fill=(20,10,4));d.text((W//2,230),"SOMVAR  ·  SHIV ASHIRWAD",font=TOPF,anchor="mm",fill=(246,206,120))
    a=int(255*min(1,f/0.25));d.text((W//2,H-330),lab,font=LABF,anchor="mm",fill=(a,a,a))
    return fr
def endcard(s):
    # hold the last cut's frame and keep pushing in slowly while the vocal continues
    z=1.06+0.05*min(s/8,1);im=FULL[CUTS[6]]
    fr=im.resize((int(W*z),int(H*z))).crop((int(W*(z-1)/2),int(H*(z-1)/2),int(W*(z-1)/2)+W,int(H*(z-1)/2)+H))
    fr=shade(fr);d=ImageDraw.Draw(fr)
    def fade(t0,d0=0.35): return int(255*min(1,max(0,(s-t0)/d0)))
    d.rounded_rectangle((W//2-330,190,W//2+330,270),radius=40,fill=(20,10,4));d.text((W//2,230),"SOMVAR  ·  SHIV ASHIRWAD",font=TOPF,anchor="mm",fill=(246,206,120))
    A=fade(0.3);d.text((W//2,H-760),"Om Namah Shivaya",font=ImageFont.truetype(FB,78),anchor="mm",fill=(A,A,A))
    A=fade(B*2);d.text((W//2,H-650),"Is hafte Mahadev ka sandesh",font=ImageFont.truetype(FONT,52),anchor="mm",fill=(A,A,A))
    A=fade(B*3);d.text((W//2,H-575),"aapki rashi ke liye",font=ImageFont.truetype(FONT,52),anchor="mm",fill=(A,A,A))
    e=min(1,max(0,(s-B*5)/0.3))
    if e>0:
        p=1+0.035*np.sin((s-B*5)/B*np.pi)  # pulses on the beat
        bw,bh=int(700*p),int(140*p);cy=H-410
        d.rounded_rectangle((W//2-bw//2,cy-bh//2,W//2+bw//2,cy+bh//2),radius=bh//2,fill=(int(200*e),int(125*e),int(30*e)))
        d.text((W//2,cy),"Bio link par click karein",font=ImageFont.truetype(FB,52),anchor="mm",fill=(int(255*e),)*3)
        A=fade(B*6);d.text((W//2,H-300),"Apni kundli ka Shiv upay paayein",font=ImageFont.truetype(FONT,44),anchor="mm",fill=(A,A,A))
    return np.asarray(fr)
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
