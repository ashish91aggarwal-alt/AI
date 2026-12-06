import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W,H=1080,1920
y0,y1=1330,560
rng=np.random.default_rng(7)
def lin(c1,c2,n): return [tuple(int(c1[i]+(c2[i]-c1[i])*k/(n-1)) for i in range(3)) for k in range(n)]
# heaven
heav=Image.new('RGB',(W,H)); d=ImageDraw.Draw(heav)
for y,c in enumerate(lin((95,150,225),(250,205,150),1400)): d.line([(0,y),(W,y)],fill=c)
glow=Image.new('L',(W,H),0); ImageDraw.Draw(glow).ellipse([60,250,560,800],fill=255); glow=glow.filter(ImageFilter.GaussianBlur(90))
heav=Image.composite(Image.new('RGB',(W,H),(255,240,190)),heav,glow.point(lambda v:int(v*0.8)))
cl=Image.new('L',(W,H),0); cd=ImageDraw.Draw(cl)
for _ in range(45):   # cloud bank along the seam, under Vishnu ji
    x=rng.uniform(-80,W*0.95); y=y0+(y1-y0)*x/W-rng.uniform(20,140); r=rng.uniform(55,120)
    cd.ellipse([x-r*1.5,y-r,x+r*1.5,y+r],fill=255)
for _ in range(18):   # his seat cloud
    x=rng.uniform(120,480); y=rng.uniform(870,960); r=rng.uniform(45,85); cd.ellipse([x-r*1.6,y-r,x+r*1.6,y+r],fill=255)
for _ in range(10):   # a few far clouds
    x=rng.uniform(450,1000); y=rng.uniform(330,520); r=rng.uniform(25,50); cd.ellipse([x-r*2,y-r,x+r*2,y+r],fill=235)
cl=cl.filter(ImageFilter.GaussianBlur(10))
shade=Image.new('RGB',(W,H),(255,255,255)); 
heav=Image.composite(shade,heav,cl)
v=Image.open('/tmp/ds/v_0.png').convert('RGBA'); a=np.array(v)[...,3]; rows=np.where(a.max(1)>0)[0]; cols=np.where(a.max(0)>0)[0]
# drop the ground shadow: keep rows above the first empty gap from the bottom
gaps=[r for r in range(rows[-1],rows[0],-1) if a[r].max()==0]; bottom=gaps[0] if gaps else rows[-1]
v=v.crop((cols[0],rows[0],cols[-1]+1,bottom)); v=v.crop(v.getbbox())
s=640/v.height; v=v.resize((int(v.width*s),640),Image.LANCZOS)
heav=heav.convert('RGBA'); heav.alpha_composite(v,(int(300-v.width/2),330))
# earth room
earth=Image.new('RGB',(W,H)); d=ImageDraw.Draw(earth)
for y,c in enumerate(lin((236,214,186),(205,175,140),H)): d.line([(0,y),(W,y)],fill=c)
d.rectangle([620,700,1000,1100],fill=(250,240,215)); d.rectangle([620,700,1000,1100],outline=(150,110,80),width=14); d.line([(810,700),(810,1100)],fill=(150,110,80),width=10)
d.rectangle([0,1600,W,H],fill=(160,110,75)); d.rounded_rectangle([300,1400,1080,1750],radius=60,fill=(120,60,70))
m=Image.open('/tmp/rvm/m/0075.png').convert('RGBA'); SH=1250; m=m.resize((int(576*SH/1024),SH),Image.LANCZOS)
f=np.array(m).astype(np.float32); f[...,:3]*=np.array([1.04,1.0,0.93]); m=Image.fromarray(f.clip(0,255).astype(np.uint8))
earth=earth.convert('RGBA'); earth.alpha_composite(m,(430,H-SH+120))
# diagonal mask: line from (0,y0) to (W,y1)
def mask(edge='clean'):
    mk=Image.new('L',(W,H),0); md=ImageDraw.Draw(mk)
    if edge=='torn':
        pts=[(0,0),(W,0),(W,y1)]
        n=60
        for i in range(n,-1,-1):
            x=W*i/n; y=y0+(y1-y0)*x/W+rng.uniform(-14,14); pts.append((x,y))
        md.polygon(pts,fill=255)
    else: md.polygon([(0,0),(W,0),(W,y1),(0,y0)],fill=255)
    if edge=='cloud':
        c2=Image.new('L',(W,H),0); c2d=ImageDraw.Draw(c2)
        for i in range(40):
            x=rng.uniform(-40,W+40); y=y0+(y1-y0)*x/W+rng.uniform(-10,30); r=rng.uniform(40,90)
            c2d.ellipse([x-r*1.5,y-r,x+r*1.5,y+r],fill=255)
        mk=Image.fromarray(np.maximum(np.array(mk),np.array(c2.filter(ImageFilter.GaussianBlur(6)))))
    return mk
def caption(img):
    dr=ImageDraw.Draw(img)
    try: fb=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',56); fc=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',38)
    except: fb=fc=None
    dr.text((540,250),"VRISHABH 2027",font=fb,fill='white',anchor='mm',stroke_width=6,stroke_fill=(60,30,10))
    dr.rounded_rectangle([110,1450,970,1520],radius=16,fill=(0,0,0,180))
    dr.text((540,1485),"Teri kismat theek karun ya teri aadatein?",font=fc,fill='white',anchor='mm')
outs=[]
for name,edge in [('A','clean'),('B','cloud'),('C','torn')]:
    mk=mask(edge); img=Image.composite(heav,earth,mk).convert('RGBA')
    if edge=='clean':
        g=Image.new('L',(W,H),0); ImageDraw.Draw(g).line([(0,y0),(W,y1)],fill=255,width=10); g=g.filter(ImageFilter.GaussianBlur(4))
        img=Image.composite(Image.new('RGBA',(W,H),(255,215,110,255)),img,g)
    if edge=='torn':
        sh=mk.filter(ImageFilter.GaussianBlur(14)); sh=Image.fromarray((np.clip(np.array(sh,np.int16)-np.array(mk,np.int16),0,255)*0.9).astype(np.uint8))
        img=Image.composite(Image.new('RGBA',(W,H),(40,25,15,255)),img,sh.transform((W,H),Image.AFFINE,(1,0,-6,0,1,-10)))
    caption(img); img.convert('RGB').save(f'/tmp/ds/split_{name}.jpg',quality=90); outs.append(img.convert('RGB').resize((540,960)))
c=Image.new('RGB',(1620,960),'white'); [c.paste(o,(i*540,0)) for i,o in enumerate(outs)]; c.save('/tmp/ds/split_options_A_B_C.jpg',quality=88)
