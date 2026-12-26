# DemTDbUILgs preview: Pexels pond clip slowed 0.78x + PIL text overlays + repo Yaman track. ffmpeg -preset veryfast.
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT=os.path.dirname(os.path.abspath(__file__)); W,H=1080,1920
SRC=sys.argv[1]; MUS=os.path.join(OUT,'../../assets/audio/music/indian-calm-yaman-D-48s.mp3')
FB=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',s)
def layer(lines,anchor_x,y,align,size=46,extra=None):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); f=FB(size)
    for i,l in enumerate(lines):
        w=d.textlength(l,font=f); x=anchor_x-w if align=='r' else anchor_x
        d.text((x,y+i*int(size*1.32)),l,font=f,fill=(255,255,255,255))
    sh=im.split()[3].filter(ImageFilter.GaussianBlur(6)); shadow=Image.new('RGBA',(W,H),(0,0,0,0)); shadow.putalpha(sh.point(lambda v:int(v*0.75)))
    base=Image.new('RGBA',(W,H),(0,0,0,0)); base.alpha_composite(shadow,(3,4)); base.alpha_composite(im); return base
q=['"Machli ko lagta tha','ki jaise woh tadapti hai','paani ke liye,','paani bhi waise hi','uske liye','tadapta hoga."']
layer(q,1010,520,'r').save(f'{OUT}/t1.png')
layer(['Machli bholi thi.'],90,1180,'l',50).save(f'{OUT}/t2.png')
m=layer(['Tarot Talk By Sakshi'],540-ImageDraw.Draw(Image.new('L',(1,1))).textlength('Tarot Talk By Sakshi',font=FB(34))/2,1700,'l',34); m.save(f'{OUT}/t3.png')
fc=("[0:v]setpts=PTS/0.78,fps=30,scale=1080:1920,eq=saturation=1.25:gamma=0.95:contrast=1.06,colorbalance=rs=0.06:gs=0.05:bs=-0.10:rm=0.08:gm=0.06:bm=-0.10:rh=0.04:bh=-0.05,vignette=PI/5[v];"
    "[v][1:v]overlay=0:0[a];[2:v]format=rgba,fade=in:st=4.5:d=0.08:alpha=1[b];[a][b]overlay=0:0:enable='gte(t,4.5)'[c];"
    "[3:v]format=rgba,fade=in:st=7.6:d=0.3:alpha=1[m];[c][m]overlay=0:0:enable='gte(t,7.6)',format=yuv420p[vo];"
    "[4:a]atrim=0:9,afade=t=in:d=0.3,afade=t=out:st=7.3:d=1.7,volume=0.8[ao]")
subprocess.run(['ffmpeg','-y','-v','error','-i',SRC,'-loop','1','-i',f'{OUT}/t1.png','-loop','1','-i',f'{OUT}/t2.png','-loop','1','-i',f'{OUT}/t3.png','-i',MUS,
 '-filter_complex',fc,'-map','[vo]','-map','[ao]','-t','9','-c:v','libx264','-preset','veryfast','-crf','21','-c:a','aac','-b:a','160k','-movflags','+faststart',f'{OUT}/preview.mp4'],check=True)
subprocess.run(['ffmpeg','-y','-v','error','-ss','6','-i',f'{OUT}/preview.mp4','-frames:v','1','-q:v','3',f'{OUT}/poster.jpg'],check=True)
for t in ('t1','t2','t3'): os.remove(f'{OUT}/{t}.png')
