"""Works out the answers of the sum drills a second time with the astro engine and its own code. node check.js | python3 check.py"""
import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__));E=os.environ.get("ASTRO_ENGINE",H+"/../../../astro-engine");sys.path[:0]=[E+"/engine",E+"/rules"]
from strength import d7
from chart import navamsa_sign,SIGNS as S
from notes_layer import bija_kshetra
O=json.load(sys.stdin);bad=0;n=0
L="Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split()
NAK="Ashwini,Bharani,Krittika,Rohini,Mrigashira,Ardra,Punarvasu,Pushya,Ashlesha,Magha,Purva Phalguni,Uttara Phalguni,Hasta,Chitra,Swati,Vishakha,Anuradha,Jyeshtha,Mula,Purva Ashadha,Uttara Ashadha,Shravana,Dhanishta,Shatabhisha,Purva Bhadrapada,Uttara Bhadrapada,Revati".split(",")
def t(c,*w):
    global bad,n
    n+=1
    if not c:bad+=1;print("WRONG",*w)
for r in O["fifth"]:i=(S.index(r[1])+4)%12;t(r[2]==S[i] and r[3]==L[i],r)
for r in O["lordplace"]:t(r[3]==L[(S.index(r[1])+4)%12] and r[4]==(S.index(r[2])-S.index(r[1]))%12+1,r)
for r in O["d7"]:
    g,d,m=re.match(r"(\w+) (\d+)° (\d+)′",r[2]).groups();x=S.index(g)*30+int(d)+int(m)/60;t(S[d7(x+.004)]==r[5].strip("*"),r)
for r in O["putra"]:v=sorted((-float(a.split()[1]),a.split()[0]) for a in r[1].split(", "));t(v[4][1]==r[2].strip("*"),r)
for w in("man","woman"):
    for r in O[w]:
        a,b,c=map(float,r[1].split(" + "));s=(a+b+c)%360
        lon=dict(Sun=a,Venus=b,Jupiter=c,Moon=0,Mars=0) if w=="man" else dict(Moon=a,Mars=b,Jupiter=c,Sun=0,Venus=0);e=bija_kshetra(lon)["bija_sphuta" if w=="man" else "kshetra_sphuta"]
        t(S[int(s//30)]==r[3] and S[navamsa_sign(s)]==r[4] and (e["favourable"]==(r[5]=="Good")),r,e)
for r in O["touch"]:
    h=S.index(r[1])
    for col,asp in((2,(4,6,8)),(3,(2,6,9))):t({x for x in range(12) if (h-x)%12 in (0,)+asp}=={S.index(q) for q in re.split(r", | or ",r[col])},r)
for r in O["star"]:t((NAK.index(r[2])-NAK.index(r[1]))%27+1==r[3],r)
for r in O["ceremony"]:
    k=int(r[2][:-1])//12+1;t((k if k<16 else k-15)==r[3] and (r[4]=="Bright")==(k<16),r)
print(n,"answers checked,",bad,"wrong")
