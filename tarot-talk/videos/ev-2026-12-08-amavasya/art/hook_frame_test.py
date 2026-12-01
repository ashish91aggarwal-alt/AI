from PIL import Image, ImageDraw, ImageFilter, ImageFont
import random
W,H=1080,1920
bg=Image.new('RGB',(W,H)); d=ImageDraw.Draw(bg)
for y in range(H):
    t=y/H; d.line([(0,y),(W,y)],fill=(int(10+26*t),int(11+16*t),int(38+44*t)))
random.seed(9)
for i in range(160):
    x,y=random.randint(0,W),random.randint(0,H); r=random.choice([1,1,2,2,3]); d.ellipse([x-r,y-r,x+r,y+r],fill=(255,255,255))
cx,cy,R=520,1110,360
glow=Image.new('L',(W,H),0); ImageDraw.Draw(glow).ellipse([cx-R-80,cy-R-80,cx+R+80,cy+R+80],fill=210); glow=glow.filter(ImageFilter.GaussianBlur(70))
bg=Image.composite(Image.new('RGB',(W,H),(255,196,100)),bg,glow.point(lambda v:int(v*0.6)))
d=ImageDraw.Draw(bg); d.ellipse([cx-R-5,cy-R-5,cx+R+5,cy+R+5],fill=(255,216,140)); d.ellipse([cx-R,cy-R,cx+R,cy+R],fill=(13,13,38))
k=Image.open('art/krishna_2_close_raw.png').convert('RGBA'); s=0.86
k=k.resize((int(k.width*s),int(k.height*s)),Image.LANCZOS)
bg=bg.convert('RGBA'); bg.alpha_composite(k,(W//2-k.width//2-50,H-k.height+70))
# diya glow bottom-left foreground hint
f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf',100)
f2=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf',76)
txt=Image.new('RGBA',(W,H),(0,0,0,0)); t=ImageDraw.Draw(txt)
line1='8 DEC KI AMAVASYA'
w=t.textlength(line1,font=f); x=(W-w)/2; y=250
for dx,dy in [(8,10)]: t.text((x+dx,y+dy),line1,font=f,fill=(0,0,0,170))
t.text((x,y),line1,font=f,fill=(255,208,96),stroke_width=7,stroke_fill=(0,0,0))
line2='KRISHNA KA MAHINA'; w2=t.textlength(line2,font=f2); bx=(W-w2)/2-28; by=380
t.polygon([(bx+14,by),(bx+w2+70,by),(bx+w2+56,by+118),(bx,by+118)],fill=(206,30,40))
t.text((bx+28,by+6),line2,font=f2,fill=(255,255,255),stroke_width=5,stroke_fill=(0,0,0))
txt=txt.rotate(3,resample=Image.BICUBIC,center=(W/2,400))
bg.alpha_composite(txt)
out=bg.convert('RGB'); out.save('art/hook_frame_test.jpg',quality=92)
# safe-zone overlay check copy
o=out.copy(); od=ImageDraw.Draw(o,'RGBA'); od.rectangle([0,0,W,220],fill=(255,0,0,60)); od.rectangle([0,H-420,W,H],fill=(255,0,0,60)); od.rectangle([940,900,W,1500],fill=(255,0,0,60)); o.save('art/hook_frame_safezones.jpg',quality=80)
