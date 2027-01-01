# frames for DghwM7JuY2F preview: 13 s, 30 fps, 1080x1920
import math,sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
S='/home/claude/ai/skillset/stock/skyswap/';O=sys.argv[1];os.makedirs(O,exist_ok=True)
W,H,F=1080,1920,30
def plate(p,bright,cool):
  im=Image.open(S+p).convert('RGB');r=max(W*1.12/im.width,H*1.12/im.height)
  im=im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
  im=ImageEnhance.Brightness(im).enhance(bright)
  if cool: 
    b=Image.new('RGB',im.size,(20,40,80));im=Image.blend(im,b,0.25)
  return im
A=plate('05.jpg',1.7,False);A=Image.blend(A,Image.new('RGB',A.size,(255,200,150)),0.22);B=plate('11.jpg',1.0,True)
fb=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',64)
fs=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',34)
try: fe=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109)
except: fe=None
def vign(im,k):
  m=Image.radial_gradient('L').resize((W,H)).point(lambda v:int(min(255,v*k)))
  return Image.composite(Image.new('RGB',(W,H)),im,m)
def text(d,lines,y,emoji=False,alpha=255):
  for i,l in enumerate(lines):
    w=d.textlength(l,font=fb);x=(W-w)/2
    if emoji and i==len(lines)-1: x-=40
    d.text((x,y+i*84),l,font=fb,fill=(255,255,255,alpha),stroke_width=5,stroke_fill=(0,0,0,alpha))
  return x+w,y+(len(lines)-1)*84
def figure(d,t,mode):
  # stand-in silhouette for Sakshi's take, lower zone
  cx=540;by=1750
  if mode=='dance':
    sw=math.sin(t*2*math.pi*2.1)*40;ar=math.sin(t*2*math.pi*2.1+1)*60
    d.ellipse((cx-70+sw,by-760,cx+70+sw,by-600),fill=(30,30,40,200))
    d.rounded_rectangle((cx-110+sw*0.6,by-600,cx+110+sw*0.6,by-220),40,fill=(70,85,50,210))
    d.line((cx-100+sw*0.6,by-560,cx-230,by-700-ar),fill=(30,30,40,210),width=38)
    d.line((cx+100+sw*0.6,by-560,cx+230,by-700+ar),fill=(30,30,40,210),width=38)
    d.rectangle((cx-100,by-220,cx+100,by),fill=(200,110,50,200))
  else:
    nod=math.sin(t*1.3)*8
    d.ellipse((cx-80,by-560+nod,cx+80,by-380+nod),fill=(25,25,35,210))
    d.rounded_rectangle((cx-150,by-380,cx+150,by),50,fill=(55,65,45,215))
    d.line((cx+120,by-320,cx+60,by-470+nod),fill=(25,25,35,215),width=40)
for f in range(13*F):
  t=f/F
  if t<4:
    z=1+0.03*t/4;src=A;mode='dance'
  else:
    z=1+0.06*(t-4)/9;src=B;mode='sad'
  cw,ch=int(W*1.12/z),int(H*1.12/z);ox=(src.width-cw)//2;oy=(src.height-ch)//2
  im=src.crop((ox,oy,ox+cw,oy+ch)).resize((W,H),Image.BILINEAR)
  im=(im if t<4 else vign(im,0.7))
  ov=Image.new('RGBA',(W,H));d=ImageDraw.Draw(ov)
  figure(d,t,mode)
  d.text((40,1850),'stand-in: Sakshi '+('dancing carefree' if t<4 else 'sitting, overthinking'),font=fs,fill=(255,255,255,150))
  if t<4: text(d,['Kark / Vrishchik / Meen','jab koi unhe hurt kare'],300)
  else:
    a=int(255*min(1,(t-4)/0.25))
    ex,ey=text(d,['Kark / Vrishchik / Meen jab','kisi ko hurt kar dein'],300,False,a)
    if fe and a>0:
      e=Image.new('RGBA',(140,140));ImageDraw.Draw(e).text((0,0),'\U0001F97A',font=fe,embedded_color=True)
      e=e.resize((70,70));ov.alpha_composite(e,(int(ex)+10,int(ey)+8))
    if t>10.2:
      b=int(255*min(1,(t-10.2)/0.4))
      w=d.textlength('Water rashi ho toh tag karo',font=fs)
      d.rounded_rectangle(((W-w)/2-30,1440,(W+w)/2+30,1520),30,fill=(255,255,255,int(b*0.9)))
      d.text(((W-w)/2,1455),'Water rashi ho toh tag karo',font=fs,fill=(20,40,80,b))
  if t>=4: d.text((40,1750),'Photo: Simo Räsänen, CC BY-SA 4.0',font=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',24),fill=(255,255,255,140))
  d.text((40,1800),'@tarottalkbysakshi',font=fs,fill=(255,255,255,170))
  im=Image.alpha_composite(im.convert('RGBA'),ov).convert('RGB')
  im.save(f'{O}/{f:04d}.jpg',quality=90)
