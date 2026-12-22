from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,math,subprocess,os
W,H=1080,1920; rng=np.random.default_rng(7)
PB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
SER='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
SERI='/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf'
def paper(base,amt=14,wr=True):
  n=rng.normal(0,1,(H//8,W//8)); im=Image.fromarray(((n-n.min())/np.ptp(n)*255).astype(np.uint8)).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))
  a=np.asarray(im).astype(np.float32)/255-0.5
  if wr:
    e=np.asarray(im.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)/255; a=a-e*3
  g=rng.normal(0,3,(H,W))
  out=np.array(base,np.float32)[None,None,:]+(a*amt*2+g)[...,None]
  return Image.fromarray(np.clip(out,0,255).astype(np.uint8))
def ctext(d,y,lines,f,fill,sh=None,lh=1.25):
  for l in lines:
    w=d.textlength(l,font=f)
    if sh: d.text(((W-w)/2+3,y+4),l,font=f,fill=sh)
    d.text(((W-w)/2,y),l,font=f,fill=fill); y+=int(f.size*lh)
  return y
def trishul(d,cx,cy,s,c):
  d.line([(cx,cy-s),(cx,cy+s*1.6)],fill=c,width=int(s*.09))
  for dx in(-1,1):
    pts=[(cx+dx*s*.55,cy-s*.9),(cx+dx*s*.6,cy-s*.2),(cx+dx*s*.3,cy+s*.15),(cx,cy+s*.2)]
    d.line(pts,fill=c,width=int(s*.08),joint='curve')
  d.polygon([(cx,cy-s*1.25),(cx-s*.1,cy-s*.95),(cx+s*.1,cy-s*.95)],fill=c)
  for dx in(-1,1): d.polygon([(cx+dx*s*.55,cy-s*1.15),(cx+dx*s*.47,cy-s*.85),(cx+dx*s*.63,cy-s*.85)],fill=c)
  d.ellipse([cx-s*.22,cy+s*.45,cx+s*.22,cy+s*.75],outline=c,width=int(s*.06))  # damru knot
def moon(im,cx,cy,r,c,bg):
  d=ImageDraw.Draw(im); d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=c); d.ellipse([cx-r*.55,cy-r*1.05,cx+r*1.35,cy+r*.85],fill=bg)
def damru(d,cx,cy,s,c,c2):
  d.polygon([(cx-s,cy-s*1.1),(cx+s,cy-s*1.1),(cx+s*.12,cy),(cx-s*.12,cy)],fill=c)
  d.polygon([(cx-s,cy+s*1.1),(cx+s,cy+s*1.1),(cx+s*.12,cy),(cx-s*.12,cy)],fill=c)
  d.rectangle([cx-s*1.02,cy-s*1.2,cx+s*1.02,cy-s*1.05],fill=c2); d.rectangle([cx-s*1.02,cy+s*1.05,cx+s*1.02,cy+s*1.2],fill=c2)
  for dx in(-1,1):
    d.line([(cx,cy),(cx+dx*s*1.5,cy+s*.3)],fill=c2,width=5); d.ellipse([cx+dx*s*1.5-14,cy+s*.3-14,cx+dx*s*1.5+14,cy+s*.3+14],fill=c2)
def rudraksha(d,cx,cy,r,c):
  for i in range(19):
    a=math.pi*(0.1+0.8*i/18); x=cx+math.cos(a)*r*1.6; y=cy-r*.6+math.sin(a)*r*1.2
    d.ellipse([x-24,y-24,x+24,y+24],fill=c); d.arc([x-18,y-18,x+18,y+18],200,340,fill=(180,110,60),width=3)
  d.ellipse([cx-70,cy+r*.6-70,cx+70,cy+r*.6+70],fill=c)
  for k in range(5): d.arc([cx-60+k*8,cy+r*.6-62,cx+60-k*8,cy+r*.6+62],-80,80,fill=(170,100,50),width=3)
def letterbox(im,bar=190):
  d=ImageDraw.Draw(im); d.rectangle([0,0,W,bar],fill=(0,0,0)); d.rectangle([0,H-bar,W,H],fill=(0,0,0)); return im
def glow(im,layer,r=18):
  g=layer.filter(ImageFilter.GaussianBlur(r)); im.alpha_composite(g); im.alpha_composite(layer)
fT=ImageFont.truetype(PB,88); fS=ImageFont.truetype(SER,68); fI=ImageFont.truetype(SERI,74); fK=ImageFont.truetype(SER,40)
cards=[]
# intro
im=paper((238,236,232),16).convert('RGBA'); d=ImageDraw.Draw(im)
y=ctext(d,300,["Screenshot lo —","Mahadev aapse kya","keh rahe hain"],fT,(15,15,15),sh=(0,0,0,70))
trishul(d,W//2,y+130,70,(20,20,20))
# back view: ash-blue shoulders, jata bun, moon, rudraksha
sh=Image.new('RGBA',(W,H),(0,0,0,0)); s=ImageDraw.Draw(sh)
s.ellipse([90,1650,990,2300],fill=(120,140,165))
s.rectangle([440,1500,640,1720],fill=(120,140,165))
for i in range(60):
  a=rng.uniform(0,2*math.pi); rr=rng.uniform(150,260); x=540+math.cos(a)*rr*1.05; yy=1430+math.sin(a)*rr*.9
  s.ellipse([x-80,yy-80,x+80,yy+80],fill=(28,22,20))
s.ellipse([330,1180,750,1620],fill=(30,24,22))
s.ellipse([420,1000,660,1240],fill=(34,27,24))  # bun
for k in range(14): s.arc([360+k*6,1200+k*4,720-k*6,1600-k*4],200+k*3,330-k*2,fill=(60,48,40),width=3)
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(1.5))); d=ImageDraw.Draw(im)
moon(im,600,1040,62,(250,245,225),(34,27,24))
for i in range(15):
  a=math.pi*(0.15+0.7*i/14); x=540+math.cos(a)*230; yy=1580+math.sin(a)*120; d.ellipse([x-17,yy-17,x+17,yy+17],fill=(110,55,30))
cards.append((im.convert('RGB'),4.3))
D=7.15/6
def card(bg,draw_sym,text,col=(25,20,18),lb=True,font=fS,ty=1180):
  im=paper(bg,16,wr=(bg!=(0,0,0))).convert('RGBA'); d=ImageDraw.Draw(im); draw_sym(im,d)
  ctext(d,ty,text,font,col,sh=(0,0,0,110) if not lb else None)
  if lb: letterbox(im)
  return im.convert('RGB')
cards.append((card((226,206,168),lambda im,d:trishul(d,540,700,170,(60,35,20)),["Jo gaya,","use jaane do."]),D))
cards.append((card((196,160,118),lambda im,d:moon(im,560,760,190,(245,240,225),tuple(np.array(im)[700,300][:3])),["Tum akele","nahi ho."]),D))
cards.append((card((244,242,238),lambda im,d:damru(d,540,780,150,(150,70,40),(60,40,30)),["Dhairya rakho,","sab apne samay par."]),D))
cards.append((card((176,178,182),lambda im,d:rudraksha(d,540,720,190,(95,45,22)),["Bharosa rakho,","raasta banega."]),D))
def omsym(im,d):
  L=Image.new('RGBA',(W,H),(0,0,0,0)); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',420)
  ImageDraw.Draw(L).text((540,720),"ॐ",font=f,fill=(255,200,90),anchor='mm') if False else None
  ld=ImageDraw.Draw(L); 
  for r,a in[(330,40),(250,70),(170,120)]: ld.ellipse([540-r,720-r,540+r,720+r],fill=(255,190,80,a))
  trishul(ld,540,700,150,(255,236,190,255)); glow(im,L,30)
cards.append((card((30,32,78),omsym,["Chinta chhodo,","main saath hoon."],col=(255,248,235),lb=False,font=fI),D))
def kailash(im,d):
  for y in range(H):
    t=y/H; d.line([(0,y),(W,y)],fill=(int(20+60*t),int(25+50*t),int(70+40*t)))
  moon(im,760,420,110,(255,235,180),(int(20+60*420/H),int(25+50*420/H),int(70+40*420/H)))
  d.polygon([(0,1500),(260,1080),(420,1220),(560,880),(720,1180),(860,1060),(1080,1400),(1080,1920),(0,1920)],fill=(225,230,245))
  d.polygon([(560,880),(500,1010),(600,1000),(640,1060),(720,1180),(640,1100)],fill=(180,190,215))
  d.polygon([(0,1600),(1080,1560),(1080,1920),(0,1920)],fill=(20,24,50))
cards.append((card((0,0,0),kailash,["Main har pal saath hoon.","Har Har Mahadev"],col=(255,240,200),lb=False,font=fI,ty=1660),D))
os.makedirs('fr',exist_ok=True); lst=open('fr/list.txt','w')
for i,(c,dur) in enumerate(cards):
  c.save(f'fr/c{i}.png'); lst.write(f"file 'c{i}.png'\nduration {dur:.3f}\n")
lst.write(f"file 'c{len(cards)-1}.png'\n"); lst.close()
