import math,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D='/tmp/claude-0/-home-claude-ai/8e5d6d5d-57e9-5fc4-8e3f-b1ce0d4cbc92/scratchpad/slot/'
W,H,FPS=1080,1920,30
G=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',100)
B=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
glyphs=[chr(0x2648+i) for i in range(12)]
moods=['Chill','Bhookh','Overthinking','Drama','Neend','Gossip']
SC=7
bg=Image.new('RGB',(W,H));d=ImageDraw.Draw(bg)
for y in range(H):
  t=y/H; d.line([(0,y),(W,y)],fill=(int(40+30*t),int(14+8*t),int(60-20*t)))
# subtle footage zone
d.rounded_rectangle([60,1060,W-60,1800],40,outline=(90,60,100),width=3)
d.text((W/2,1430),'Sakshi ka shot yahan',font=B(34),fill=(95,70,105),anchor='mm')
def ease(x): return 1-(1-x)**3
def reelpos(t,stop,final):
  if t<3: return 0
  if t>=stop: return final
  return final*ease((t-3)/(stop-3))
N=int(10*FPS)
finals=[12*4+SC,12*5+SC,6*6+2]; stops=[7.2,7.7,8.05]
mw=626; mx=(W-mw)//2-20; my=420; mh=330
widths=[150,150,mw-300]; xs=[mx,mx+150,mx+300]
HF=B(52)
for i in range(N):
  t=i/FPS; im=bg.copy(); dr=ImageDraw.Draw(im)
  # hook box
  dr.rounded_rectangle([90,90,W-90,290],36,fill=(255,255,255))
  dr.text((W/2,145),'Subah uthte hi meri rashi',font=HF,fill=(0,0,0),anchor='mm')
  dr.text((W/2,225),'decide karti hai aaj ka mood:',font=HF,fill=(0,0,0),anchor='mm')
  shake=(random.uniform(-3,3) if 3<t<8 else 0)
  if t>=8.05:
    for k in range(16):
      aa=k*math.pi/8+t; r0=280+40*(t-8); cx,cy=mx+mw/2,my+mh/2
      dr.line([cx+r0*math.cos(aa),cy+r0*math.sin(aa)*0.5,cx+(r0+60)*math.cos(aa),cy+(r0+60)*math.sin(aa)*0.5],fill=(255,230,120),width=8)
  dr.rounded_rectangle([mx-24,my-70,mx+mw+24,my+mh+56],40,fill=(170,30,60),outline=(255,200,80),width=8)
  dr.text((mx+mw/2,my-36),'RASHI-O-MATIC',font=B(40),fill=(255,215,100),anchor='mm')
  for k in range(12):
    on=(int(t*8)+k)%2==0 or t>8; x=mx-6+k*(mw+12)/11
    dr.ellipse([x-9,my+mh+20,x+9,my+mh+38],fill=(255,230,120) if on else (90,40,40))
  ch=mh/3
  for r in range(3):
    x0=xs[r]+8;x1=xs[r]+widths[r]-8
    dr.rectangle([x0,my,x1,my+mh],fill=(250,246,235))
    dr.rectangle([x0,my+ch,x1,my+2*ch],fill=(255,236,190))  # payline band behind
    p=reelpos(t,stops[r],finals[r]); base=int(p); frac=p-base
    speed=0 if t>=stops[r] or t<3 else (1-(t-3)/(stops[r]-3))
    for j in range(-2,3):
      idx=base+j; yc=my+mh/2+(j-frac)*ch+(shake if r==1 else 0)
      tile=Image.new('RGBA',(int(x1-x0),int(ch)),(0,0,0,0));td=ImageDraw.Draw(tile)
      if r<2: td.text((tile.width/2,ch/2),glyphs[idx%12],font=G,fill=(120,20,90),anchor='mm')
      else: td.text((tile.width/2,ch/2),moods[idx%6],font=B(40),fill=(120,20,90),anchor='mm')
      if speed>0.15: tile=tile.filter(ImageFilter.BoxBlur(int(12*speed)))
      win=Image.new('RGBA',im.size,(0,0,0,0));win.paste(tile,(int(x0),int(yc-ch/2)),tile)
      win=win.crop((int(x0),my,int(x1),my+mh));im.paste(win,(int(x0),my),win)
  # side arrows
  cy=my+mh/2
  dr.polygon([(mx-4,cy-16),(mx+14,cy),(mx-4,cy+16)],fill=(255,200,80))
  dr.polygon([(mx+mw+4,cy-16),(mx+mw-14,cy),(mx+mw+4,cy+16)],fill=(255,200,80))
  ang=0
  if 2.0<=t<2.5: ang=(t-2)/0.5
  elif 2.5<=t<3.0: ang=1-(t-2.5)/0.5
  lx,ly=mx+mw+30,cy; L=220; th=math.radians(-80+150*ang)
  ex,ey=lx+L*math.cos(th)*0.35,ly+L*math.sin(th)
  dr.line([lx,ly,ex,ey],fill=(200,200,210),width=14); dr.ellipse([ex-30,ey-30,ex+30,ey+30],fill=(230,40,40),outline=(255,255,255),width=4)
  if 2<=t<3: dr.text((W/2,880),'*pull*',font=B(56),fill=(255,255,255),anchor='mm',stroke_width=4,stroke_fill=(0,0,0))
  if t>=8.05:
    u=min(1,(t-8.05)/0.25); s=int(84+24*(1-u))
    dr.rounded_rectangle([170,850,W-170,1020],40,fill=(40,10,50),outline=(255,200,80),width=4)
    dr.text((W/2,895),'♏ Vrishchik =',font=B(54),fill=(255,220,90),anchor='mm')
    dr.text((W/2,970),'OVERTHINKING',font=B(min(s,84)),fill=(255,220,90),anchor='mm')
  if t>=8.6:
    dr.rounded_rectangle([70,1050,W-70,1190],30,fill=(255,255,255))
    dr.text((W/2,1092),'Aapki rashi ka aaj ka mood kya hai?',font=B(40),fill=(0,0,0),anchor='mm')
    dr.text((W/2,1150),'Comment karo',font=B(44),fill=(0,0,0),anchor='mm')
  dr.text((W/2,1860),'Tarot Talk By Sakshi · sirf masti ke liye',font=B(32),fill=(230,210,230),anchor='mm')
  im.save(D+f'f/{i:04d}.png')
