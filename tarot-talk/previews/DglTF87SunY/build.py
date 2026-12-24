import sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
src,out=sys.argv[1],sys.argv[2];W,H,FPS,T=1080,1920,30,11
F=lambda s,b=True:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf'%('-Bold' if b else ''),s)
im=Image.open(src).convert('RGB');r=max(W/im.width,H/im.height)*1.05
im=im.resize((int(im.width*r),int(im.height*r)));im=ImageEnhance.Color(im).enhance(0.65).filter(ImageFilter.GaussianBlur(6))
ov=Image.new('RGB',im.size,(255,170,90));im=Image.blend(im,ov,0.12)
hook=['Aap Bhagwan ke paas aaye the','taaki woh halaat badal dein…','par Unhone aapko hi badal diya:']
items=[(1.5,'Aapki soch.'),(2.5,'Aapka dil.'),(3.5,'Aapki aadatein.'),(4.5,'Aapke rishte.'),(5.5,'Aapki praathmiktaayein.'),(6.2,'Aapka nazariya.'),(6.9,'Aapka maqsad.'),(7.7,'Aapka sabr.')]
def txt(d,y,s,f,fill):
  w=d.textlength(s,font=f);x=(W-w)/2
  for o in(3,2):d.text((x+o,y+o),s,font=f,fill=(0,0,0,150))
  d.text((x,y),s,font=f,fill=fill)
for i in range(T*FPS):
  t=i/FPS;z=1+0.04*t/T;cw,ch=int(W/z*im.width/(W*1.05*im.width/im.width)),0
  s=im.width/z/1.0;cw=int(im.width/z);chh=int(im.height/z)
  x0=(im.width-cw)//2;y0=(im.height-chh)//2
  fr=im.crop((x0,y0,x0+cw,y0+chh)).resize((W,H)).convert('RGBA')
  L=Image.new('RGBA',(W,H));d=ImageDraw.Draw(L)
  d.rectangle((0,0,W,H),fill=(20,5,10,110))
  for k,l in enumerate(hook):txt(d,300+k*62,l,F(48),(255,244,228,255))
  y=560
  for (ts,s) in items:
    if t>=ts:
      a=int(255*min(1,(t-ts)/0.12));txt(d,y,s,F(50,False),(255,244,228,a))
    y+=78
  if t>=8.5:
    a=int(255*min(1,(t-8.5)/0.15));txt(d,y+20,'Aapki ZINDAGI.',F(92),(255,200,70,a))
  if t>=9.4:
    a=int(230*min(1,(t-9.4)/0.3));d.rounded_rectangle((70,1560,W-70,1780),30,fill=(60,15,20,a))
    txt(d,1585,'2027 mein aapke liye kya hai, jaaniye',F(42),(255,244,228,a))
    txt(d,1650,'Session book karein',F(42,False),(255,244,228,a))
    txt(d,1710,'WhatsApp 70429 07118',F(44),(255,200,70,a))
  Image.alpha_composite(fr,L).convert('RGB').save(f'{out}/{i:04d}.jpg',quality=90)
