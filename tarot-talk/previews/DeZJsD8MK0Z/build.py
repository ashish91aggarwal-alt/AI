# build.py: DeZJsD8MK0Z preview. python3 build.py  (run from this folder)
import base64, os, subprocess
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
def b64(p): return base64.b64encode(open(p, 'rb').read()).decode()
CARDS = [
 [("ants2","चीटियाँ","11th","आय, लाभ"),("fish2","मछलियाँ","12th","मानसिक शांति, आध्यात्मिकता"),("pigeon1","कबूतर","7th","रिश्ते, साझेदारी")],
 [("monkey0","बंदर","3rd","साहस, पराक्रम"),("bull1","बैल","10th","कर्म, करियर"),("sparrow0","गौरैया","5th","बुद्धि, संतान"),("elephant2","हाथी","9th","भाग्य, गुरु कृपा")],
 [("cow2","गाय","4th","सुख, माता, घर"),("dog2","कुत्ता","6th","शत्रु, रोग, सुरक्षा"),("crow2","कौआ","8th","पितृ, अचानक घटनाएँ")],
]
CSS = f"""
@font-face{{font-family:MB;src:url(data:font/ttf;base64,{b64('Mukta-ExtraBold.ttf')})}}
@font-face{{font-family:MM;src:url(data:font/ttf;base64,{b64('Mukta-Medium.ttf')})}}
*{{margin:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;font-family:MB;color:#fbf1dc;
background:radial-gradient(circle at 50% 35%,#e08a2e 0%,#b2471c 45%,#5e1512 100%)}}
.dots{{position:absolute;inset:0;background-image:radial-gradient(rgba(255,220,140,.16) 2px,transparent 2.5px);background-size:46px 46px}}
.ban{{position:absolute;top:110px;left:50px;right:50px;padding:30px 24px 26px;border:5px solid #e0b450;border-radius:60px 60px 28px 28px;
background:linear-gradient(#6b1416,#3e0b10);text-align:center;box-shadow:0 0 40px rgba(224,180,80,.35)}}
.t1{{font-size:100px;line-height:1.15}} .t2{{font-family:MB;font-size:56px;color:#f5c75a;margin-top:6px}}
.list{{position:absolute;top:560px;left:50px;right:50px;bottom:230px;padding:10px 40px;background:rgba(251,241,220,.95);border:5px solid #e0b450;border-radius:40px;display:flex;flex-direction:column;justify-content:space-evenly}}
.row{{display:flex;align-items:center;gap:44px}}
.ph{{flex:none;border-radius:50%;border:8px solid #e0b450;background-size:cover;background-position:center;box-shadow:0 0 30px rgba(224,180,80,.4)}}
.num{{display:inline-flex;width:66px;height:66px;border-radius:50%;background:#2d4fb3;border:3px solid #e0b450;align-items:center;justify-content:center;font-size:44px;margin-right:18px;vertical-align:middle}}
.nm{{font-size:86px;color:#5e1512;line-height:1.1}} .bh{{font-size:72px;color:#b2471c;line-height:1.2}} .mn{{font-family:MM;font-size:48px;color:#4a2a1c;line-height:1.2}}
.rule{{position:absolute;left:0;right:0;bottom:0;height:150px;background:repeating-radial-gradient(circle at 40px 120px,#f29a1f 0 26px,#e5730f 26px 36px,transparent 36px 80px);opacity:.9}}
.ft{{position:absolute;bottom:160px;width:100%;text-align:center;font-family:MB;font-size:42px;color:#fbf1dc}}
"""
def html(rows):
    d = 360 if len(rows) == 3 else 265
    r = "".join(f'<div class="row"><div class="ph" style="width:{d}px;height:{d}px;background-image:url(data:image/jpeg;base64,{b64("photos/"+p+".jpg")})"></div>'
                f'<div><div class="nm"><span class="num">{i+1}</span>{n}</div><div class="bh">→ {h} भाव</div><div class="mn">({m})</div></div></div>'
                for i, (p, n, h, m) in enumerate(rows))
    return f'<html><head><style>{CSS}</style></head><body><div class="dots"></div><div class="ban"><div class="t1">किस जीव को<br>भोजन कराने से</div><div class="t2">✦ कौन-सा भाव मज़बूत माना जाता है? ✦</div></div><div class="list">{r}</div><div class="ft">Tarot Talk By Sakshi · WhatsApp 70429 07118</div><div class="rule"></div></body></html>'
os.makedirs('build', exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width':1080,'height':1920})
    for i, rows in enumerate(CARDS):
        pg.set_content(html(rows)); pg.wait_for_timeout(300); pg.screenshot(path=f'build/card{i}.png')
    b.close()
# segments: card durations incl. 0.2 s transitions
D = [3.5, 4.5, 4.0]; T = 0.2
seg = []
for i, d in enumerate(D):
    o = f'build/s{i}.mp4'
    vf = (f"scale=w='trunc(2160*(1+0.03*t/{d})/2)*2':h=-2:eval=frame,crop=2160:3840,scale=1080:1920,setsar=1,fps=30")
    subprocess.run(['ffmpeg','-y','-loglevel','error','-loop','1','-t',str(d),'-i',f'build/card{i}.png','-vf',vf,'-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-r','30',o], check=True)
    seg.append(o)
# vertical motion-blur slide transition: xfade slideup + gblur ramp
f = "[0][1]xfade=transition=slideup:duration=0.2:offset=3.3[a];[a][2]xfade=transition=slideup:duration=0.2:offset=7.6,"
f += "gblur=sigma=0:sigmaV=40:enable='between(t,3.25,3.55)+between(t,7.55,7.85)'[v]"
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',seg[0],'-i',seg[1],'-i',seg[2],'-filter_complex',f,'-map','[v]','-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','build/silent.mp4'], check=True)
subprocess.run(['bash','../mix_calm.sh','build/silent.mp4','preview.mp4','11.6','1.6'], check=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-ss','5','-i','preview.mp4','-frames:v','1','-q:v','3','poster.jpg'], check=True)
print('ok')
