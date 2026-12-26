"""Poster frame for the reel: the stone half in flower, small Poppins title. usage: poster.py out.png frame"""
import sys; sys.path.insert(0,'/tmp/yr'); o,k=sys.argv[1],int(sys.argv[2]); sys.argv=['x']
import cv2,numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageFilter
im=Image.fromarray((lambda c:(c.set(1,k),c.read()[1])[1])(cv2.VideoCapture('/tmp/yr/v4/pic.mp4'))[...,::-1]); W,H=im.size; f=lambda w,s:ImageFont.truetype(f'/tmp/hv/fonts/poppins-latin-{w}-normal.ttf',s)
L=[([('Shani mein ','#fff'),('jitna sukh,','#FFC94D')],600,76,350),([('Shukra mein utni hi ','#fff'),('mushkil','#A9C8FF')],600,76,450),([('Dono 3 saal 2 mahine','#fff')],500,52,565)]
sh=Image.new('L',(W,H),0); d=ImageDraw.Draw(sh); T=[]
for parts,w,s,y in L:
    ft=f(w,s); tot=sum(ft.getlength(t) for t,_ in parts)
    while tot>W-150: s-=2; ft=f(w,s); tot=sum(ft.getlength(t) for t,_ in parts)
    x=(W-tot)/2
    for t,c in parts: d.text((x,y),t,font=ft,fill=255); T.append((x,y,t,ft,c)); x+=ft.getlength(t)
g=np.asarray(sh.filter(ImageFilter.GaussianBlur(26))).astype('f')/255; g=np.clip(g*1.5,0,.72)[...,None]; im=Image.fromarray((np.asarray(im)*(1-g)).astype('uint8')); d=ImageDraw.Draw(im)
for x,y,t,ft,c in T: d.text((x,y),t,font=ft,fill=c)
im.save(o)
