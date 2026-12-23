"""Adds the karmic facts of each made-up person: exact longitudes, soul planet order, karakamsha, D60 parts, karma star. python karmic.py <folder>"""
import sys,os,json
ENG=os.environ.get("ASTRO_ENGINE",os.path.expanduser("~/ai/tarot-talk/astro-engine"))
sys.path[:0]=[os.path.join(ENG,d) for d in("engine","rules")]
from chart import BirthData, vedic_chart, navamsa_sign, SIGNS
import vargas
NAK="Ashwini,Bharani,Krittika,Rohini,Mrigashira,Ardra,Punarvasu,Pushya,Ashlesha,Magha,Purva Phalguni,Uttara Phalguni,Hasta,Chitra,Swati,Vishakha,Anuradha,Jyeshtha,Mula,Purva Ashadha,Uttara Ashadha,Shravana,Dhanishta,Shatabhisha,Purva Bhadrapada,Uttara Bhadrapada,Revati".split(",")
S7="Sun,Moon,Mars,Mercury,Jupiter,Venus,Saturn".split(",")
d=sys.argv[1];out={}
def mk(t,dm=0):
    y,m,dd,H,M,la,lo,pl=t;x=H*60+M+dm;return vedic_chart(BirthData(y,m,dd,x//60,x%60,5.5,la,lo,place=pl))
for k,t in json.load(open(d+"/people.json")).items():
    if k=="_today":continue
    c=mk(t);L={p["name"]:p["longitude"] for p in c["planets"]};L["Lagna"]=c["lagna"]["longitude"]
    ak=sorted(S7,key=lambda p:-(L[p]%30))
    d60=lambda l:(int(l//30)+int(l%30*2))%12
    def part(l):
        n=int(l%30*2)+1;return 61-n if int(l//30)%2 else n
    ks=navamsa_sign(L[ak[0]]);d9={p:navamsa_sign(l) for p,l in L.items()}
    ln=[int(mk(t,x)["lagna"]["longitude"]*2) for x in(-2,-1,0,1,2)]
    out[k]={"lon":{p:round(l,3) for p,l in L.items()},"karakas":[[p,round(L[p]%30,2)] for p in ak],"karakamsha":SIGNS[ks],"k12":[SIGNS[(ks-1)%12],[p for p in d9 if d9[p]==(ks-1)%12 and p!="Lagna"]],
     "kin":[p for p in d9 if d9[p]==ks and p not in("Lagna",)],
     "d60":{p:[int(l%30*2)+1,part(l),SIGNS[d60(l)],(d60(l)-d60(L["Lagna"]))%12+1] for p,l in L.items()},"d60lagna_steps":ln,
     "nak":{p:[NAK[int(l//(40/3))],int(l%(40/3)//(10/3))+1] for p,l in L.items()},"karmastar":NAK[(int(L["Moon"]//(40/3))+9)%27],"adhana":NAK[(int(L["Moon"]//(40/3))+18)%27]}
json.dump(out,open(d+"/karmic.json","w"),indent=0)
