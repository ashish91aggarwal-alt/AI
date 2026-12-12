from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
import numpy as np,math
Image.MAX_IMAGE_PIXELS=None
im=Image.open('img/galaxy_l.jpg').convert('RGB'); W,H=im.size
cx,cy=int(0.3875*W),int(0.477*H); s=int(0.477*H)-5
src=im.crop((cx-s,cy-s,cx+s,cy+s)).resize((2600,2600),Image.LANCZOS)
a=np.asarray(src).astype(np.float32)/255
# warm amber grade
a[...,0]=a[...,0]**0.85; a[...,1]=a[...,1]**0.95; a[...,2]=a[...,2]**1.15
a=np.clip((a-0.08)*1.3,0,1)**1.25
from PIL import Image as I
hsv=np.asarray(I.fromarray((a*255).astype(np.uint8)).convert('HSV')).astype(np.int16)
h=hsv[...,0]; red=(h>220)|(h<20); hsv[...,0]=np.where(red,(h+14)%256,h); hsv[...,1]=np.clip(hsv[...,1]*np.where(red,1.15,1.0),0,255)
a=np.asarray(I.fromarray(hsv.astype(np.uint8),'HSV').convert('RGB')).astype(np.float32)/255
yy,xx=np.mgrid[0:2600,0:2600]; r=np.hypot(xx-1300,yy-1300)/1300
core=np.clip((r-0.08)/0.5,0,1)**2.2  # dark core
a*=(0.0+1.0*core)[...,None]
src=Image.fromarray((a*255).astype(np.uint8))
src=Image.blend(src,src.filter(ImageFilter.GaussianBlur(12)),0.35)  # bloom-ish
# text layer
T=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(T)
f=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf',50)
f2=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf',36)
f3=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',22)
lines=["“Jo aapke liye bana hai,","woh aapse guzar ke","nahi jaata… woh aapke","aas-paas ghoomta rehta hai,","jab tak aap taiyaar","na ho jaayein.”"]
y=960-len(lines)*66//2-30
for l in lines:
  w=d.textlength(l,font=f); d.text(((1080-w)/2,y),l,font=f,fill=(255,255,255,255)); y+=66
y+=20; l="— Brahmand ✦"; w=d.textlength(l,font=f2); d.text(((1080-w)/2,y),"— Brahmand",font=f2,fill=(255,240,215,255))
c="Image: NASA, ESA, S. Beckwith (STScI), Hubble Heritage Team (STScI/AURA) · CC BY 4.0"
w=d.textlength(c,font=f3); d.text(((1080-w)/2,1920-150),c,font=f3,fill=(255,255,255,140))
sh=T.split()[3].filter(ImageFilter.GaussianBlur(6)); shadow=Image.new('RGBA',T.size,(0,0,0,0)); shadow.putalpha(sh.point(lambda v:int(v*0.8)))
N=300
for i in range(N):
  t=i/30; ang=-1.5*t; z=1+0.12*i/(N-1)
  fr=src.rotate(ang,resample=Image.BILINEAR)
  side=int(2100/z); o=(2600-side)//2
  fr=fr.crop((o,o,o+side,o+side)).resize((1920,1920),Image.BILINEAR).crop((420,0,1500,1920)).convert('RGBA')
  fr.alpha_composite(shadow); fr.alpha_composite(T)
  g=np.asarray(fr.convert('RGB')).astype(np.int16); g+=np.random.randint(-5,6,g.shape[:2])[...,None]
  Image.fromarray(np.clip(g,0,255).astype(np.uint8)).save(f'gal/{i:04d}.jpg',quality=92)
