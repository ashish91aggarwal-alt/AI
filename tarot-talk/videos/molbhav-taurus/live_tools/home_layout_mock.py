import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W,H=1080,1920; rng=np.random.default_rng(11)
def lin(c1,c2,n): return [tuple(int(c1[i]+(c2[i]-c1[i])*k/(n-1)) for i in range(3)) for k in range(n)]
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
# ---------- heaven (top) ----------
heav=Image.new('RGB',(W,H)); d=ImageDraw.Draw(heav)
for y,c in enumerate(lin((80,135,215),(255,214,160),1000)): d.line([(0,y),(W,y)],fill=c)
glow=Image.new('L',(W,H),0); ImageDraw.Draw(glow).ellipse([190,40,890,760],fill=255); glow=glow.filter(ImageFilter.GaussianBlur(110))
heav=Image.composite(Image.new('RGB',(W,H),(255,236,180)),heav,glow)
cl=Image.new('L',(W,H),0); cd=ImageDraw.Draw(cl)
for _ in range(55):   # cloud bank he sits on, spreading across the frame
    x=rng.uniform(-60,W+60); y=rng.uniform(800,930); r=rng.uniform(60,120); cd.ellipse([x-r*1.6,y-r,x+r*1.6,y+r],fill=255)
for _ in range(14):
    x=rng.uniform(-50,W+50); y=rng.uniform(250,560); r=rng.uniform(30,60)
    if 150<x<930: continue
    cd.ellipse([x-r*2,y-r,x+r*2,y+r],fill=230)
cl=cl.filter(ImageFilter.GaussianBlur(9))
heav=Image.composite(Image.new('RGB',(W,H),(255,252,248)),heav,cl).convert('RGBA')
v=Image.open('/tmp/ds/v2x_0.png').convert('RGBA'); a=np.array(v)[...,3]; rows=np.where(a.max(1)>0)[0]; cols=np.where(a.max(0)>0)[0]
gaps=[r for r in range(rows[-1],rows[0],-1) if a[r].max()==0]; bottom=gaps[0] if gaps else rows[-1]
v=v.crop((cols[0],rows[0],cols[-1]+1,rows[0]+int((bottom-rows[0])*0.66)))   # head to waist only: big enough to read the face on a phone
VH=800; v=v.resize((int(v.width*VH/v.height),VH),Image.LANCZOS)
heav.alpha_composite(v,(540-v.width//2,110))
# re-lay the front clouds over his lap so he sits IN the cloud
front=Image.new('L',(W,H),0); fd=ImageDraw.Draw(front)
for _ in range(30):
    x=rng.uniform(120,960); y=rng.uniform(840,900); r=rng.uniform(50,85); fd.ellipse([x-r*1.7,y-r,x+r*1.7,y+r],fill=255)
front=front.filter(ImageFilter.GaussianBlur(8))
heav=Image.composite(Image.new('RGBA',(W,H),(255,252,248,255)),heav,front)
# ---------- home (bottom) ----------
def home(style):
    im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im)
    if style=='A':   # modern living room
        for y,c in enumerate(lin((240,226,205),(214,190,160),H)): d.line([(0,y),(W,y)],fill=c)
        d.rectangle([60,900,420,1400],fill=(250,246,232)); d.rectangle([60,900,420,1400],outline=(120,95,70),width=12); d.line([(240,900),(240,1400)],fill=(120,95,70),width=8)
        for i in range(5): d.ellipse([20+i*30,1230-i*20,140+i*30,1420],fill=(70+i*10,120+i*8,70))
        d.rectangle([640,930,960,1150],fill=(205,160,110)); d.rectangle([660,950,940,1130],fill=(240,215,170))
        d.rectangle([700,1220,1060,1240],fill=(150,110,75))
        for i,c in enumerate([(180,70,60),(60,90,140),(210,170,80),(90,130,90)]): d.rectangle([720+i*70,1150,770+i*70,1220],fill=c)
        d.ellipse([930,1000,1010,1080],fill=(255,240,200)); d.line([(970,1080),(970,1300)],fill=(90,70,50),width=8)
        d.rounded_rectangle([-40,1500,W+40,1900],radius=80,fill=(150,120,100))
    elif style=='B': # puja / reading room
        for y,c in enumerate(lin((250,228,200),(225,180,140),H)): d.line([(0,y),(W,y)],fill=c)
        d.rounded_rectangle([60,950,400,1480],radius=30,fill=(190,130,70)); d.polygon([(60,960),(230,860),(400,960)],fill=(170,110,55))
        d.rectangle([110,1080,350,1400],fill=(120,40,40)); d.ellipse([200,1140,260,1200],fill=(255,210,90))
        for x in (130,330): d.ellipse([x-12,1410,x+12,1440],fill=(255,200,80)); d.ellipse([x-6,1385,x+6,1412],fill=(255,240,150))
        for i in range(9): d.ellipse([70+i*38,945,100+i*38,975],fill=(240,150,40))
        d.rectangle([680,940,1020,1220],fill=(80,50,80)); d.text((700,960),"",fill='white')
        for i in range(3): d.rounded_rectangle([720+i*95,990,800+i*95,1130],radius=8,fill=(230,200,140)); d.ellipse([740+i*95,1030,780+i*95,1070],fill=(120,60,110))
        d.rectangle([0,1560,W,H],fill=(140,90,60))
    else:            # cozy study
        for y,c in enumerate(lin((222,230,226),(190,200,190),H)): d.line([(0,y),(W,y)],fill=c)
        for r in range(4):
            d.rectangle([40,880+r*150,420,890+r*150],fill=(130,95,65))
            x=50
            while x<400:
                w=rng.integers(22,40); hgt=rng.integers(90,135); d.rectangle([x,880+r*150-hgt,x+w,880+r*150],fill=tuple(int(v) for v in rng.integers(60,220,3))); x+=w+4
        d.rectangle([700,900,1040,1300],fill=(245,245,235)); d.rectangle([700,900,1040,1300],outline=(110,110,100),width=12)
        d.ellipse([760,1380,1000,1500],fill=(60,110,70))
        d.rectangle([0,1580,W,H],fill=(120,90,70))
    return im.filter(ImageFilter.GaussianBlur(7)).convert('RGBA')   # out-of-focus room behind her
m=Image.open('/tmp/rvm/m/0075.png').convert('RGBA'); SH=1300; m=m.resize((int(576*SH/1024),SH),Image.LANCZOS)
f=np.array(m).astype(np.float32); f[...,:3]*=np.array([1.04,1.0,0.94]); m=Image.fromarray(f.clip(0,255).astype(np.uint8))
mask=Image.new('L',(W,H),0); md=ImageDraw.Draw(mask)
for y in range(H): md.line([(0,y),(W,y)],fill=int(255*np.clip((1010-y)/120,0,1)))   # heaven above ~740, blends 740-900
outs=[]
for st in 'ABC':
    img=Image.composite(heav,home(st),mask)
    img.alpha_composite(m,(540-m.width//2+40,H-SH+170))
    dr=ImageDraw.Draw(img); fb=ImageFont.truetype(FB,58); fc=ImageFont.truetype(FB,38)
    dr.rounded_rectangle([250,935,830,1010],radius=14,fill=(170,20,40,235)); dr.text((540,972),"VRISHABH 2027",font=fb,fill='white',anchor='mm')
    dr.rounded_rectangle([110,1450,970,1520],radius=16,fill=(0,0,0,190)); dr.text((540,1485),"Teri kismat theek karun ya teri aadatein?",font=fc,fill='white',anchor='mm')
    img.convert('RGB').save(f'/tmp/ds/home_{st}.jpg',quality=90); outs.append(img.convert('RGB').resize((540,960)))
c=Image.new('RGB',(1620,960)); [c.paste(o,(i*540,0)) for i,o in enumerate(outs)]; c.save('/tmp/ds/home_options_A_B_C.jpg',quality=88)
