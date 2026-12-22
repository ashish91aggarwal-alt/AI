# python3 build.py ; 12 s wedding-ritual dialogue text meme from Pexels 7685286
import subprocess,numpy as np,scipy.io.wavfile as wf
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R='/home/claude/ai'; SRC=R+'/tarot-talk/assets/stock-video/hindu_couple.mp4'
import os; T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'.scratch'); os.makedirs(T,exist_ok=True); OUT=R+'/tarot-talk/previews/Dc8aycwJzJU'
FB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'; END=12.0
def card(lines,cx,y,name):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); sh=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(sh); F=ImageFont.truetype(FB,54); pos=[]
    for t in lines: pos.append((t,y)); d.text((cx,y),t,font=F,fill=(0,0,0,255),anchor='mm',stroke_width=12); y+=72
    a=sh.getchannel('A').filter(ImageFilter.GaussianBlur(20)).point(lambda v:int(v*.55)); im.paste((0,0,0,255),(0,0),a); d=ImageDraw.Draw(im)
    for t,yy in pos: d.text((cx,yy),t,font=F,fill='white',anchor='mm')
    im.save(f'{T}/{name}.png')
# her: left, above her head; him: right, above his head (frames checked: bride left third, groom right half)
card(['Tum serious hi','nahi ho mere liye'],270,900,'her')
card(['Haan, tabhi toh','kundli milwa ke','baitha hoon'],800,820,'him')
# fix round: A = src 0-4.8 s (incl. face-covering laugh) -> 0-6 s; B = src 4.8-8.6 s (hands at the table) -> 6-12 s, blended slow-mo
# crop 1.25x biased to top (y=120 of 2400) so faces/hands fill the frame and the table is ~15% of height; slow push 1.00->1.04
vf=("[0]trim=0:4.8,setpts=(PTS-STARTPTS)*6/4.8[a0];[0]trim=4.8:8.6,setpts=(PTS-STARTPTS)*6/3.8[b0];[a0][b0]concat=n=2:v=1,minterpolate=fps=30:mi_mode=blend,"
    "scale=1350:2400,crop=1080:1920:135:120,zoompan=z='1+0.04*on/360':x='iw/2-iw/zoom/2':y='0':d=1:s=1080x1920:fps=30,"
    "eq=saturation=1.08:gamma=0.97,colorbalance=rs=.04:bs=-.05:rm=.04:bm=-.04,vignette=PI/6[v];"
    "[1]format=rgba,fade=in:st=0.3:d=0.3:alpha=1[a];[2]format=rgba,fade=in:st=6.0:d=0.3:alpha=1[b];"
    "[v][a]overlay[v1];[v1][b]overlay=enable='gte(t,6)',format=yuv420p[vo]")
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',SRC,'-loop','1','-t','12','-i',f'{T}/her.png','-loop','1','-t','12','-i',f'{T}/him.png',
  '-filter_complex',vf,'-map','[vo]','-t','12','-an','-c:v','libx264','-preset','veryfast','-crf','20','-r','30',f'{T}/silent.mp4'],check=True)
# soft romantic bed: Fmaj7-Am7-Dm7-Bbmaj7 pads + plucked arpeggio, 76 bpm, 1.8 s fade + reverb-like tail
sr=48000;N=int(END*sr);x=np.zeros(N+sr*3);tt=np.arange(len(x))/sr
chords=[(174.6,220,261.6,329.6),(220,261.6,329.6,392),(146.8,174.6,220,261.6),(116.5,146.8,174.6,220)]
B=60/76; bar=4*B
for k in range(int(END/bar)+1):
    s=int(k*bar*sr); n=int(bar*1.3*sr); t=np.arange(n)/sr; env=np.minimum(t/.6,1)*np.exp(-np.maximum(t-bar,0)/.5)
    pad=sum(np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*2.003*t) for f in chords[k%4])*env*.05
    e=min(len(x),s+n); x[s:e]+=pad[:e-s]
    for j in range(8):
        f=chords[k%4][[0,1,2,3,2,1,3,2][j]]*2; p=int((k*bar+j*B/2)*sr); m=int(1.5*sr); t2=np.arange(m)/sr
        pl=(np.sin(2*np.pi*f*t2)+.4*np.sin(2*np.pi*f*2*t2))*np.exp(-t2/.35)*.06; e=min(len(x),p+m); x[p:e]+=pl[:e-p]
for d,g in((.11,.35),(.23,.22),(.37,.12)): k=int(d*sr); x[k:]+=x[:-k]*g   # soft echo
x=x[:N]; tN=tt[:N]; x*=np.clip(tN/0.8,0,1)*np.clip((END-tN)/1.8,0,1)**1.5; x=np.tanh(x*1.2); x*=.7/np.abs(x).max()
wf.write(f'{T}/a.wav',sr,(np.stack([x,x],1)*32767).astype(np.int16))
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{T}/silent.mp4','-i',f'{T}/a.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'{OUT}/preview.mp4'],check=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-ss','8','-i',f'{OUT}/preview.mp4','-frames:v','1',f'{OUT}/poster.jpg'],check=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{OUT}/preview.mp4','-vf','fps=0.5,scale=360:640,tile=6x1','-frames:v','1',f'{OUT}/contact.jpg'],check=True)
