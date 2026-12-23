import sys,math
from PIL import Image,ImageDraw,ImageFont
O=sys.argv[1]; W,H,FPS=1080,1920,30
F='/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'
B=lambda s:ImageFont.truetype(F%'-Bold',s); R=lambda s:ImageFont.truetype(F%'',s)
SE=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109)
def emoji(ch,size):
  im=Image.new('RGBA',(136,128));ImageDraw.Draw(im).text((0,0),ch,font=SE,embedded_color=True)
  return im.crop(im.getbbox()).resize((size,size),Image.LANCZOS)
def txt(im,xy,s,font,fill,esz=None):
  # text with trailing emoji tokens marked as {x}
  d=ImageDraw.Draw(im);x,y=xy
  for part in s.split('|'):
    if part.startswith('@'):
      e=emoji(part[1:],esz or font.size);im.paste(e,(int(x),int(y+font.size*0.1)),e);x+=e.width+6
    else: d.text((x,y),part,font=font,fill=fill);x+=d.textlength(part,font=font)
  return x
def width(s,font,esz=None):
  d=ImageDraw.Draw(Image.new('RGB',(1,1)));return sum((esz or font.size)+6 if p.startswith('@') else d.textlength(p,font=font) for p in s.split('|'))
# background: warm low-angle room placeholder
bg=Image.new('RGB',(W,H));d=ImageDraw.Draw(bg)
for y in range(H):
  t=y/H;d.line([(0,y),(W,y)],fill=(int(214-60*t),int(196-62*t),int(176-60*t)))
d.polygon([(0,0),(W*0.55,0),(0,H*0.33)],fill=(232,220,204))
d.rounded_rectangle([70,780,W-70,1800],44,outline=(150,120,100),width=3)
beats=[(0,5,'Sakshi: gasp, covers mouth, taps'),(5,10,'Sakshi: smile → fake crying'),(10,13,'Sakshi to camera, deadpan')]
def panel(t):
  p=Image.new('RGBA',(840,440),(0,0,0,0));dr=ImageDraw.Draw(p)
  dr.rounded_rectangle([0,0,839,439],34,fill=(17,27,33,245))
  dr.text((40,30),'Chats',font=B(56),fill='white')
  x=40
  for i,s in enumerate(['All','Unread 12','Favourites','Groups']):
    w=dr.textlength(s,font=R(30))+44
    dr.rounded_rectangle([x,120,x+w,172],26,fill=(0,92,75) if i==0 else (32,44,51))
    dr.text((x+22,146),s,font=R(30),fill=(220,248,198) if i==0 else (200,210,215),anchor='lm');x+=w+14
  if 3.8<=t<4.4:
    r=int(40+300*(t-3.8));a=int(160*(1-(t-3.8)/0.6))
    ov=Image.new('RGBA',p.size);ImageDraw.Draw(ov).ellipse([420-r,310-r*0.4,420+r,310+r*0.4],fill=(255,255,255,a));p=Image.alpha_composite(p,ov);dr=ImageDraw.Draw(p)
  dr.ellipse([40,240,150,350],fill=(100,120,130));dr.ellipse([75,258,115,298],fill=(200,210,215));dr.pieslice([55,300,135,380],180,360,fill=(200,210,215))
  txt(p,(180,240),'Ex |@❤️',B(42),'white',40)
  txt(p,(180,300),'Come please |@🥺',R(38),(200,210,215),38)
  dr.text((800,252),'5:34 PM',font=R(28),fill=(37,211,102),anchor='ra')
  dr.ellipse([758,300,796,338],fill=(37,211,102));dr.text((777,319),'1',font=B(26),fill=(17,27,33),anchor='mm')
  return p
def card():
  p=Image.new('RGBA',(840,700),(0,0,0,0));dr=ImageDraw.Draw(p)
  dr.rounded_rectangle([0,0,839,560],30,fill=(251,245,233,255),outline=(196,158,92),width=6)
  dr.rounded_rectangle([22,22,817,538],22,outline=(196,158,92),width=2)
  S=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf'%s,1)
  ser=lambda s,b='':ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf'%b,s)
  dr.text((420,80),'WITH THE BLESSINGS OF OUR FAMILIES',font=ser(24),fill=(140,110,70),anchor='mm')
  dr.text((420,190),'Rahul',font=ser(84,'-Bold'),fill=(150,40,50),anchor='mm')
  dr.text((420,262),'weds',font=ser(38,'-Italic'),fill=(140,110,70),anchor='mm')
  dr.text((420,334),'Simran',font=ser(84,'-Bold'),fill=(150,40,50),anchor='mm')
  dr.line([260,395,580,395],fill=(196,158,92),width=2)
  dr.text((420,440),'SUNDAY · 14 FEBRUARY 2027 · 7 PM',font=ser(28,'-Bold'),fill=(60,50,40),anchor='mm')
  dr.text((420,488),'Hotel Shubh Vivah',font=ser(30),fill=(60,50,40),anchor='mm')
  bw=int(width('Come please |@🥺',R(36),36))+180
  dr.rounded_rectangle([840-bw-10,590,830,680],22,fill=(0,92,75))
  x=txt(p,(840-bw+20,610),'Come please |@🥺',R(36),'white',36)
  dr.text((x+12,628),'5:34 PM ✓✓',font=R(22),fill=(170,220,200))
  return p
P0=[panel(t/FPS) for t in range(0)] ; C=card()
def caption(im,lines,y):
  f=B(46);dr=ImageDraw.Draw(im)
  ws=[width(l,f,46) for l in lines];bw=max(ws)+80;h=len(lines)*64+40
  dr.rounded_rectangle([(W-bw)/2,y,(W+bw)/2,y+h],28,fill='white')
  for i,l in enumerate(lines): txt(im,((W-ws[i])/2,y+20+i*64),l,f,'black',46)
for i in range(13*FPS):
  t=i/FPS;im=bg.copy();dr=ImageDraw.Draw(im)
  for a,b,s in beats:
    if a<=t<b: dr.text((W/2,1290),s,font=B(36),fill=(130,100,85),anchor='mm')
  if 0.4<=t<5:
    p=panel(t);k=min(1,(t-0.4)/0.25);y=int(-460+(200+460)*(1-(1-k)**3));im.paste(p,(120,y),p)
  elif 5<=t<10:
    k=min(1,(t-5)/0.2);sc=0.96+0.04*k;c=C.resize((int(840*sc),int(700*sc)));c.putalpha(c.getchannel('A').point(lambda v:int(v*min(1,0.4+k))))
    im.paste(c,(int(540-c.width/2),170),c)
  elif t>=10:
    L=Image.new('RGBA',im.size,(0,0,0,0));caption(L,['Abbe, ab toh saal badal raha hai…','ab toh chhod de |@😤'],170)
    L.putalpha(L.getchannel('A').point(lambda v:int(v*min(1,(t-10)/0.25))));im.paste(L,(0,0),L)
    if t>=11.3:
      L=Image.new('RGBA',im.size,(0,0,0,0));caption(L,['2027 mein naya chapter |@✨','Comment NEW · reading DM mein'],400)
      L.putalpha(L.getchannel('A').point(lambda v:int(v*min(1,(t-11.3)/0.25))));im.paste(L,(0,0),L)
  dr=ImageDraw.Draw(im);dr.text((W/2,1860),'Tarot Talk By Sakshi',font=B(32),fill=(90,70,60),anchor='mm')
  im.save(f'{O}/f{i:04d}.png')
